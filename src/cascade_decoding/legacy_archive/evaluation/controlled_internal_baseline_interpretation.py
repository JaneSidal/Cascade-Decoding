"""Controlled B84 internal baseline interpretation artifact writer."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.internal_baseline_interpretation_approval import (
    get_internal_baseline_interpretation_approval_metadata,
    validate_internal_baseline_interpretation_approval_metadata,
)
from cascade_decoding.evaluation.internal_baseline_interpretation_policy import (
    ALLOWED_SOURCE_ARTIFACTS,
    ARTIFACT_PATH,
    ARTIFACT_POLICY,
    FORBIDDEN_SOURCE_ARTIFACTS,
    FUTURE_REPORT_PATH,
    INTERPRETATION_SCOPE,
    NON_CLAIM_GUARDS,
    PAPER_ARTIFACT_USAGE,
    PAPER_COMPARISON_SCOPE,
    REPOSITORY_INTERNAL_ONLY,
    RESULT_LANGUAGE_SCOPE,
    SCHEMA_VERSION,
    SOURCE_APPROVAL_POLICY,
    SOURCE_ARTIFACT_POLICY,
    expected_internal_baseline_interpretation_policy_metadata,
)


_CASE_IDS: Final[tuple[str, ...]] = (
    "repo_perf_d3_p001_shots128_seed0",
    "repo_perf_d3_p003_shots128_seed1",
)
_DIFFERENCE_FIELDS: Final[tuple[str, ...]] = (
    "num_samples",
    "num_failures",
    "num_matches",
)
_FORBIDDEN_ACTIVE_TEXT: Final[tuple[str, ...]] = (
    "better",
    "worse",
    "improvement",
    "regression",
    "faster",
    "slower",
    "speedup",
    "latency conclusion",
    "throughput conclusion",
    "benchmark result",
    "lower",
    "higher",
    "statistically significant",
    "matches paper",
    "disagrees with paper",
    "reproduces",
)


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _read_json_object(path: str) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain one JSON object")
    return value


def _read_text(path: str) -> str:
    text = Path(path).read_text(encoding="utf-8")
    if not text.endswith("\n"):
        raise ValueError(f"{path} must end with a newline")
    return text


def _validate_b83_approval() -> dict[str, Any]:
    metadata = get_internal_baseline_interpretation_approval_metadata()
    validate_internal_baseline_interpretation_approval_metadata(metadata)
    _require(metadata["approval_policy"], SOURCE_APPROVAL_POLICY, "approval policy")
    _require(metadata["source_artifact_policy"], SOURCE_ARTIFACT_POLICY, "source artifact policy")
    _require(tuple(metadata["allowed_source_artifacts"]), ALLOWED_SOURCE_ARTIFACTS, "allowed source artifacts")
    _require(tuple(metadata["forbidden_source_artifacts"]), FORBIDDEN_SOURCE_ARTIFACTS, "forbidden source artifacts")
    _require(metadata["future_artifact_path"], ARTIFACT_PATH, "future artifact path")
    _require(metadata["future_report_path"], FUTURE_REPORT_PATH, "future report path")
    for key in (
        "repository_performance_claim_allowed",
        "model_vs_baseline_better_worse_claim_allowed",
        "paper_comparison_allowed",
        "paper_reproduction_claim_allowed",
        "statistical_significance_claim_allowed",
        "generalization_claim_allowed",
    ):
        _require(metadata[key], False, key)
    return metadata


def _validate_source_summary(source: dict[str, Any]) -> None:
    required = {
        "schema_version": "controlled_repository_performance_summary_v0",
        "artifact_policy": "controlled_b79_repository_performance_summary_artifact",
        "source_policy": "controlled_b78_repository_performance_evaluation_records_only",
        "result_language_scope": "no_claim",
        "summary_scope": "bounded_repository_internal_descriptive_summary",
        "comparison_scope": "repository_internal_same_sample_descriptive_summary_only",
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "interpretation_policy": "descriptive_summary_only_no_performance_claim",
    }
    for key, value in required.items():
        _require(source.get(key), value, f"B79 source {key}")
    if not isinstance(source.get("case_summary_records"), list) or len(source["case_summary_records"]) != 2:
        raise ValueError("B79 case summary records are not supported")
    if not isinstance(source.get("descriptive_summary_records"), list) or not source["descriptive_summary_records"]:
        raise ValueError("B79 descriptive summary records are not supported")
    guards = source.get("non_claim_guards")
    if not isinstance(guards, dict) or any(value is not False for value in guards.values()):
        raise ValueError("B79 source opened unsupported claim guard")


def _validate_b82_sources() -> None:
    table_text = _read_text(ALLOWED_SOURCE_ARTIFACTS[1])
    rows = list(csv.DictReader(io.StringIO(table_text)))
    if not rows:
        raise ValueError("B82 table has no rows")
    for row in rows:
        _require(row.get("summary_interpretation"), "descriptive_only_no_claim", "B82 table interpretation")
    plot_text = _read_text(ALLOWED_SOURCE_ARTIFACTS[2])
    if "descriptive-only/no-claim" not in plot_text or "<svg" not in plot_text:
        raise ValueError("B82 plot is not supported")
    note_text = _read_text(ALLOWED_SOURCE_ARTIFACTS[3])
    if "no repository performance claim" not in note_text or "no paper comparison" not in note_text:
        raise ValueError("B82 note did not keep claims closed")


def _case_summary_by_id(source: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(record["case_id"]): record for record in source["case_summary_records"]}


def _descriptive_by_case_group_field(source: dict[str, Any]) -> dict[tuple[str, str, str], dict[str, Any]]:
    records: dict[tuple[str, str, str], dict[str, Any]] = {}
    for record in source["descriptive_summary_records"]:
        _require(record.get("summary_interpretation"), "descriptive_only_no_claim", "B79 descriptive interpretation")
        records[(str(record["case_id"]), str(record["source_record_group"]), str(record["source_field_name"]))] = record
    return records


def _difference_records(source: dict[str, Any]) -> list[dict[str, Any]]:
    by_key = _descriptive_by_case_group_field(source)
    differences: list[dict[str, Any]] = []
    for case_id in _CASE_IDS:
        for field_name in _DIFFERENCE_FIELDS:
            model = by_key[(case_id, "bounded_model_metric_records", field_name)]
            baseline = by_key[(case_id, "bounded_same_sample_baseline_metric_records", field_name)]
            differences.append(
                {
                    "record_type": "internal_baseline_descriptive_difference_record",
                    "case_id": case_id,
                    "source_field_name": field_name,
                    "model_source_record_group": "bounded_model_metric_records",
                    "same_sample_baseline_source_record_group": "bounded_same_sample_baseline_metric_records",
                    "model_arithmetic_mean": model["arithmetic_mean"],
                    "same_sample_baseline_arithmetic_mean": baseline["arithmetic_mean"],
                    "arithmetic_difference_model_minus_same_sample_baseline": (
                        model["arithmetic_mean"] - baseline["arithmetic_mean"]
                    ),
                    "interpretation_label": "descriptive_only_no_claim",
                    "no_preferential_decoder_conclusion": True,
                    "no_statistical_significance_claim": True,
                    "no_generalization_claim": True,
                    "no_paper_comparison": True,
                }
            )
    return differences


def _case_records(source: dict[str, Any], differences: list[dict[str, Any]]) -> list[dict[str, Any]]:
    case_by_id = _case_summary_by_id(source)
    records: list[dict[str, Any]] = []
    for case_id in _CASE_IDS:
        case = case_by_id[case_id]
        case_differences = [record for record in differences if record["case_id"] == case_id]
        records.append(
            {
                "record_type": "internal_baseline_case_interpretation_record",
                "case_id": case_id,
                "physical_error_rate": case["physical_error_rate"],
                "distance": case["distance"],
                "rounds": case["rounds"],
                "shots": case["shots"],
                "seed": case["seed"],
                "threshold": case["threshold"],
                "model_records_present": True,
                "same_sample_baseline_records_present": True,
                "paired_context_present": True,
                "descriptive_difference_records_present": bool(case_differences),
                "interpretation_label": "descriptive_only_no_claim",
                "no_preferential_decoder_conclusion": True,
                "no_statistical_significance_claim": True,
                "no_generalization_claim": True,
                "no_paper_comparison": True,
            }
        )
    return records


def build_controlled_internal_baseline_interpretation_artifact() -> dict[str, Any]:
    """Build the fixed B84 interpretation artifact from approved sources only."""

    _validate_b83_approval()
    source = _read_json_object(ALLOWED_SOURCE_ARTIFACTS[0])
    _validate_source_summary(source)
    _validate_b82_sources()
    differences = _difference_records(source)
    artifact = {
        **expected_internal_baseline_interpretation_policy_metadata(),
        "allowed_source_artifacts": list(ALLOWED_SOURCE_ARTIFACTS),
        "forbidden_source_artifacts": list(FORBIDDEN_SOURCE_ARTIFACTS),
        "case_interpretation_records": _case_records(source, differences),
        "descriptive_difference_records": differences,
        "non_claim_guards": dict(NON_CLAIM_GUARDS),
    }
    validate_controlled_internal_baseline_interpretation_artifact(artifact)
    return artifact


def validate_controlled_internal_baseline_interpretation_artifact(artifact: dict[str, Any]) -> None:
    """Validate the fixed B84 interpretation artifact."""

    expected = expected_internal_baseline_interpretation_policy_metadata()
    for key, value in expected.items():
        if key in ("allowed_source_artifacts", "forbidden_source_artifacts"):
            _require(tuple(artifact.get(key)), value, key)
        else:
            _require(artifact.get(key), value, key)
    records = artifact.get("case_interpretation_records")
    if not isinstance(records, list) or len(records) != 2:
        raise ValueError("B84 case records are not supported")
    if [record.get("case_id") for record in records] != list(_CASE_IDS):
        raise ValueError("B84 case record order is not supported")
    for record in records:
        _require(record.get("record_type"), "internal_baseline_case_interpretation_record", "case record type")
        _require(record.get("model_records_present"), True, "model records present")
        _require(record.get("same_sample_baseline_records_present"), True, "baseline records present")
        _require(record.get("paired_context_present"), True, "paired context present")
        _require(record.get("descriptive_difference_records_present"), True, "difference records present")
        _require(record.get("interpretation_label"), "descriptive_only_no_claim", "case interpretation label")
        for key in (
            "no_preferential_decoder_conclusion",
            "no_statistical_significance_claim",
            "no_generalization_claim",
            "no_paper_comparison",
        ):
            _require(record.get(key), True, key)
    differences = artifact.get("descriptive_difference_records")
    if not isinstance(differences, list) or len(differences) != 6:
        raise ValueError("B84 difference records are not supported")
    for record in differences:
        _require(record.get("record_type"), "internal_baseline_descriptive_difference_record", "difference record type")
        _require(record.get("interpretation_label"), "descriptive_only_no_claim", "difference label")
        for key in (
            "no_preferential_decoder_conclusion",
            "no_statistical_significance_claim",
            "no_generalization_claim",
            "no_paper_comparison",
        ):
            _require(record.get(key), True, key)
    _require(artifact.get("non_claim_guards"), dict(NON_CLAIM_GUARDS), "non-claim guards")
    _validate_no_active_claim_text(artifact)


def _validate_no_active_claim_text(value: Any) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if key in ("forbidden_source_artifacts",):
                continue
            _validate_no_active_claim_text(item)
    elif isinstance(value, list):
        for item in value:
            _validate_no_active_claim_text(item)
    elif isinstance(value, str):
        lowered = value.lower()
        for phrase in _FORBIDDEN_ACTIVE_TEXT:
            if phrase in lowered:
                raise ValueError(f"unsupported active claim text: {phrase}")


def write_controlled_internal_baseline_interpretation_artifact() -> Path:
    """Write exactly the fixed B84 interpretation artifact."""

    artifact = build_controlled_internal_baseline_interpretation_artifact()
    path = Path(ARTIFACT_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(artifact, indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8")
    validate_controlled_internal_baseline_interpretation_artifact(
        json.loads(path.read_text(encoding="utf-8"))
    )
    return path


__all__ = [
    "build_controlled_internal_baseline_interpretation_artifact",
    "validate_controlled_internal_baseline_interpretation_artifact",
    "write_controlled_internal_baseline_interpretation_artifact",
]
