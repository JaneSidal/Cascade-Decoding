"""Controlled B79 repository performance summary artifact writer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.repository_performance_summary_policy import (
    ARTIFACT_CREATION_SCOPE,
    ARTIFACT_PATH,
    ARTIFACT_POLICY,
    CLAIM_SCOPE,
    COMPARISON_SCOPE,
    EVALUATION_CASES,
    FUTURE_REPORT_ARTIFACT_PATH,
    INTERPRETATION_POLICY,
    PAPER_ARTIFACT_USAGE,
    PAPER_COMPARISON_POLICY,
    PAPER_COMPARISON_SCOPE,
    REPOSITORY_INTERNAL_ONLY,
    REPORT_POLICY,
    RESULT_LANGUAGE_SCOPE,
    RUN_ROLES,
    SCHEMA_VERSION,
    SOURCE_APPROVAL_POLICY,
    SOURCE_ARTIFACT_PATH,
    SOURCE_ARTIFACT_POLICY,
    SOURCE_COMPARISON_SCOPE,
    SOURCE_EXECUTION_SCOPE,
    SOURCE_POLICY,
    SOURCE_SCHEMA_VERSION,
    SUMMARY_SCOPE,
)


_SOURCE_REQUIRED_FIELDS: Final[dict[str, Any]] = {
    "schema_version": SOURCE_SCHEMA_VERSION,
    "artifact_policy": SOURCE_ARTIFACT_POLICY,
    "source_approval_policy": SOURCE_APPROVAL_POLICY,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "execution_scope": SOURCE_EXECUTION_SCOPE,
    "comparison_scope": SOURCE_COMPARISON_SCOPE,
    "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
    "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
}
_GROUP_NAMES: Final[tuple[str, ...]] = (
    "raw_case_execution_records",
    "bounded_model_metric_records",
    "bounded_same_sample_baseline_metric_records",
    "paired_count_metadata",
)
_DESCRIPTIVE_FIELDS: Final[tuple[tuple[str, str], ...]] = (
    ("raw_case_execution_records", "elapsed_time_ns"),
    ("bounded_model_metric_records", "num_samples"),
    ("bounded_model_metric_records", "num_failures"),
    ("bounded_model_metric_records", "num_matches"),
    ("bounded_same_sample_baseline_metric_records", "num_samples"),
    ("bounded_same_sample_baseline_metric_records", "num_failures"),
    ("bounded_same_sample_baseline_metric_records", "num_matches"),
    ("paired_count_metadata", "paired_sample_count"),
    ("paired_count_metadata", "prediction_disagreement_count"),
)
_FORBIDDEN_SUBSTRINGS: Final[tuple[str, ...]] = (
    "speedup",
    "throughput",
    "latency",
    "benchmark_result",
    "performance_result",
    "improvement",
    "regression",
    "better",
    "worse",
    "faster",
    "slower",
    "superior",
    "inferior",
    "statistically significant",
    "paper_reproduction",
    "hostname",
    "username",
    "process_id",
    "environment_variables",
    "timestamp",
    "raw_stdout",
    "raw_stderr",
    "artifact_hash",
)


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _read_source_artifact() -> dict[str, Any]:
    path = Path(SOURCE_ARTIFACT_PATH)
    if not path.is_file():
        raise FileNotFoundError(SOURCE_ARTIFACT_PATH)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("B78 source artifact must contain one JSON object")
    validate_b78_source_artifact(value)
    return value


def validate_b78_source_artifact(source: dict[str, Any]) -> None:
    """Validate the fixed B78 source artifact before summary creation."""

    for key, value in _SOURCE_REQUIRED_FIELDS.items():
        _require(source.get(key), value, f"B78 source {key}")
    _require(source.get("evaluation_cases"), [dict(case) for case in EVALUATION_CASES], "cases")
    _require(source.get("warmup_runs"), 1, "warmup runs")
    _require(source.get("measured_runs"), 3, "measured runs")
    _require(source.get("total_runs"), 4, "total runs")
    _require(source.get("summary_policy"), "no_summary_no_aggregate_claim_b79_required", "B78 summary policy")
    _require(source.get("report_policy"), "no_report_generation_b80_required", "B78 report policy")
    if source.get("paper_comparison_policy") != PAPER_COMPARISON_POLICY:
        raise ValueError("B78 source opened unsupported paper policy")
    if source.get("paper_artifact_usage") != "none":
        raise ValueError("B78 source opened paper artifact usage")
    if source.get("paper_comparison_scope") != "closed":
        raise ValueError("B78 source opened paper comparison scope")

    for group_name in _GROUP_NAMES:
        records = source.get(group_name)
        if not isinstance(records, list) or len(records) != 8:
            raise ValueError(f"B78 source {group_name} is not supported")

    raw = source["raw_case_execution_records"]
    for case in EVALUATION_CASES:
        case_id = case["case_id"]
        case_raw = [record for record in raw if record.get("case_id") == case_id]
        if [record.get("run_index") for record in case_raw] != [0, 1, 2, 3]:
            raise ValueError("B78 source run indexes are not supported")
        if [record.get("run_role") for record in case_raw] != list(RUN_ROLES):
            raise ValueError("B78 source run roles are not supported")
    for record in raw:
        _require(record.get("record_type"), "raw_case_execution_record", "raw record type")
        _require(record.get("target_success"), True, "target success")
        _require(record.get("target_exit_code"), 0, "target exit code")
        _require(record.get("structured_result_ok"), True, "structured result")
        if not isinstance(record.get("elapsed_time_ns"), int) or record["elapsed_time_ns"] <= 0:
            raise ValueError("B78 source elapsed value is not supported")
        if "stdout" in record or "stderr" in record:
            raise ValueError("B78 source must not include process streams")


def _records_for_case(records: list[dict[str, Any]], case_id: str) -> list[dict[str, Any]]:
    return [record for record in records if record.get("case_id") == case_id]


def _measured(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [record for record in records if record.get("run_role") == "measured"]


def _count_records(source: dict[str, Any], group_name: str, case_id: str) -> int:
    return len(_records_for_case(source[group_name], case_id))


def _numeric_values(records: list[dict[str, Any]], field_name: str) -> list[int | float]:
    values: list[int | float] = []
    for record in records:
        value = record.get(field_name)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"{field_name} must be numeric")
        values.append(value)
    if not values:
        raise ValueError(f"{field_name} has no values")
    return values


def _arithmetic_mean(values: list[int | float]) -> float:
    return float(sum(values) / len(values))


def _descriptive_record(
    *,
    case_id: str,
    source_record_group: str,
    source_field_name: str,
    values: list[int | float],
) -> dict[str, Any]:
    return {
        "record_type": "repository_performance_descriptive_summary_record",
        "case_id": case_id,
        "source_record_group": source_record_group,
        "source_field_name": source_field_name,
        "run_role_filter": "measured",
        "value_count": len(values),
        "observed_values_count": len(values),
        "arithmetic_mean": _arithmetic_mean(values),
        "minimum": min(values),
        "maximum": max(values),
        "sum": sum(values),
        "all_values_non_negative": all(value >= 0 for value in values),
        "all_values_positive": all(value > 0 for value in values),
        "summary_interpretation": "descriptive_only_no_claim",
    }


def _case_summary_record(source: dict[str, Any], case: dict[str, object]) -> dict[str, Any]:
    case_id = str(case["case_id"])
    raw_records = _records_for_case(source["raw_case_execution_records"], case_id)
    model_records = _records_for_case(source["bounded_model_metric_records"], case_id)
    baseline_records = _records_for_case(
        source["bounded_same_sample_baseline_metric_records"],
        case_id,
    )
    paired_records = _records_for_case(source["paired_count_metadata"], case_id)
    return {
        "record_type": "repository_performance_case_summary_record",
        "case_id": case_id,
        "physical_error_rate": case["physical_error_rate"],
        "distance": case["distance"],
        "rounds": case["rounds"],
        "shots": case["shots"],
        "seed": case["seed"],
        "threshold": case["threshold"],
        "warmup_run_count": 1,
        "measured_run_count": 3,
        "total_run_count": 4,
        "raw_case_execution_record_count": len(raw_records),
        "model_metric_record_count": len(model_records),
        "same_sample_baseline_metric_record_count": len(baseline_records),
        "paired_count_metadata_present": len(paired_records) == 4,
        "all_raw_execution_success": all(record.get("target_success") is True for record in raw_records),
        "all_raw_exit_codes_zero": all(record.get("target_exit_code") == 0 for record in raw_records),
        "structured_results_all_ok": all(
            record.get("structured_result_ok") is True for record in raw_records
        ),
        "summary_interpretation": "descriptive_only_no_claim",
    }


def _descriptive_records(source: dict[str, Any]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for case in EVALUATION_CASES:
        case_id = str(case["case_id"])
        for group_name, field_name in _DESCRIPTIVE_FIELDS:
            source_records = _measured(_records_for_case(source[group_name], case_id))
            values = _numeric_values(source_records, field_name)
            records.append(
                _descriptive_record(
                    case_id=case_id,
                    source_record_group=group_name,
                    source_field_name=field_name,
                    values=values,
                )
            )
    return records


def _source_record_counts(source: dict[str, Any]) -> dict[str, int]:
    return {
        "raw_case_execution_records": len(source["raw_case_execution_records"]),
        "bounded_model_metric_records": len(source["bounded_model_metric_records"]),
        "bounded_same_sample_baseline_metric_records": len(
            source["bounded_same_sample_baseline_metric_records"]
        ),
        "paired_count_metadata_records": len(source["paired_count_metadata"]),
    }


def _non_claim_guards() -> dict[str, bool]:
    return {
        "repository_performance_claim_established": False,
        "repository_generalization_claim_established": False,
        "external_metric_comparison_established": False,
        "external_result_recreation_established": False,
        "runtime_relation_conclusion_established": False,
        "preferential_decoder_conclusion_established": False,
        "statistical_strength_conclusion_established": False,
    }


def _b80_report_constraints() -> dict[str, Any]:
    return {
        "human_readable_report_requires_b80": True,
        "claim_language_audit_required_before_user_facing_interpretation": True,
        "current_artifact_is_machine_readable_summary_only": True,
    }


def build_controlled_repository_performance_summary_artifact() -> dict[str, Any]:
    """Build the controlled B79 summary artifact object."""

    source = _read_source_artifact()
    payload: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "source_artifact_path": SOURCE_ARTIFACT_PATH,
        "source_schema_version": SOURCE_SCHEMA_VERSION,
        "source_artifact_policy": SOURCE_ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "summary_scope": SUMMARY_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "report_policy": REPORT_POLICY,
        "artifact_creation_scope": ARTIFACT_CREATION_SCOPE,
        "claim_scope": CLAIM_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
        "future_report_artifact_path": FUTURE_REPORT_ARTIFACT_PATH,
        "b80_report_required_before_human_claim_language": True,
        "source_record_counts": _source_record_counts(source),
        "evaluation_cases": [dict(case) for case in EVALUATION_CASES],
        "case_summary_records": [
            _case_summary_record(source, case) for case in EVALUATION_CASES
        ],
        "descriptive_summary_records": _descriptive_records(source),
        "non_claim_guards": _non_claim_guards(),
        "b80_report_constraints": _b80_report_constraints(),
    }
    validate_controlled_repository_performance_summary_artifact(payload)
    return payload


def _walk_strings(value: Any) -> tuple[str, ...]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, nested in value.items():
            found.append(str(key))
            found.extend(_walk_strings(nested))
    elif isinstance(value, list):
        for nested in value:
            found.extend(_walk_strings(nested))
    elif isinstance(value, str):
        found.append(value)
    return tuple(found)


def validate_controlled_repository_performance_summary_artifact(
    payload: dict[str, Any],
) -> None:
    """Validate the controlled B79 summary artifact object."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "source_artifact_path": SOURCE_ARTIFACT_PATH,
        "source_schema_version": SOURCE_SCHEMA_VERSION,
        "source_artifact_policy": SOURCE_ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "summary_scope": SUMMARY_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "report_policy": REPORT_POLICY,
        "artifact_creation_scope": ARTIFACT_CREATION_SCOPE,
        "claim_scope": CLAIM_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
        "future_report_artifact_path": FUTURE_REPORT_ARTIFACT_PATH,
        "b80_report_required_before_human_claim_language": True,
    }
    for key, value in expected.items():
        _require(payload.get(key), value, key)
    _require(payload.get("evaluation_cases"), [dict(case) for case in EVALUATION_CASES], "cases")
    _require(
        payload.get("source_record_counts"),
        {
            "raw_case_execution_records": 8,
            "bounded_model_metric_records": 8,
            "bounded_same_sample_baseline_metric_records": 8,
            "paired_count_metadata_records": 8,
        },
        "source counts",
    )
    case_records = payload.get("case_summary_records")
    if not isinstance(case_records, list) or len(case_records) != 2:
        raise ValueError("case summary records are not supported")
    for record in case_records:
        _require(
            record.get("record_type"),
            "repository_performance_case_summary_record",
            "case record type",
        )
        _require(record.get("warmup_run_count"), 1, "warmup count")
        _require(record.get("measured_run_count"), 3, "measured count")
        _require(record.get("total_run_count"), 4, "total count")
        _require(record.get("raw_case_execution_record_count"), 4, "raw count")
        _require(record.get("model_metric_record_count"), 4, "model count")
        _require(record.get("same_sample_baseline_metric_record_count"), 4, "baseline count")
        _require(record.get("paired_count_metadata_present"), True, "paired present")
        _require(record.get("all_raw_execution_success"), True, "raw success")
        _require(record.get("all_raw_exit_codes_zero"), True, "exit code")
        _require(record.get("structured_results_all_ok"), True, "structured result")
        _require(record.get("summary_interpretation"), "descriptive_only_no_claim", "case interpretation")
    descriptive = payload.get("descriptive_summary_records")
    if not isinstance(descriptive, list) or len(descriptive) != 18:
        raise ValueError("descriptive summary records are not supported")
    for record in descriptive:
        _require(
            record.get("record_type"),
            "repository_performance_descriptive_summary_record",
            "descriptive record type",
        )
        _require(record.get("run_role_filter"), "measured", "run role filter")
        _require(record.get("value_count"), 3, "value count")
        _require(record.get("observed_values_count"), 3, "observed values")
        _require(record.get("summary_interpretation"), "descriptive_only_no_claim", "descriptive interpretation")
        for key in ("arithmetic_mean", "minimum", "maximum", "sum"):
            if not isinstance(record.get(key), (int, float)) or isinstance(record.get(key), bool):
                raise ValueError(f"{key} must be numeric")
        if record.get("all_values_non_negative") is not True:
            raise ValueError("descriptive values must be non-negative")
    guards = payload.get("non_claim_guards")
    if not isinstance(guards, dict) or any(value is not False for value in guards.values()):
        raise ValueError("non-claim guards are not supported")
    constraints = payload.get("b80_report_constraints")
    if not isinstance(constraints, dict):
        raise ValueError("B80 constraints are not supported")
    _require(constraints.get("human_readable_report_requires_b80"), True, "B80 required")
    _require(
        constraints.get("claim_language_audit_required_before_user_facing_interpretation"),
        True,
        "claim audit required",
    )

    for text in _walk_strings(payload):
        lowered = text.lower()
        for forbidden in _FORBIDDEN_SUBSTRINGS:
            if forbidden in lowered:
                if lowered in (
                    PAPER_COMPARISON_POLICY,
                    COMPARISON_SCOPE,
                    CLAIM_SCOPE,
                    INTERPRETATION_POLICY,
                ):
                    continue
                raise ValueError(f"forbidden summary text: {forbidden}")


def write_controlled_repository_performance_summary_artifact() -> Path:
    """Write the controlled B79 summary artifact to the fixed path."""

    if Path(FUTURE_REPORT_ARTIFACT_PATH).exists():
        raise ValueError("B80 report artifact must not exist in B79")
    payload = build_controlled_repository_performance_summary_artifact()
    output = Path(ARTIFACT_PATH)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    written = json.loads(output.read_text(encoding="utf-8"))
    if not isinstance(written, dict):
        raise ValueError("B79 artifact must contain one JSON object")
    validate_controlled_repository_performance_summary_artifact(written)
    if Path(FUTURE_REPORT_ARTIFACT_PATH).exists():
        raise ValueError("B80 report artifact must not exist in B79")
    return output


__all__ = [
    "build_controlled_repository_performance_summary_artifact",
    "validate_b78_source_artifact",
    "validate_controlled_repository_performance_summary_artifact",
    "write_controlled_repository_performance_summary_artifact",
]
