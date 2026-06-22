"""Controlled B74 comparability-matrix artifact writer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.comparability_matrix_policy import (
    ARTIFACT_PATH,
    ARTIFACT_POLICY,
    CLAIM_SCOPE,
    COMPARISON_POLICY,
    FUTURE_USE_POLICY,
    PAPER_REFERENCE_USAGE,
    REPOSITORY_RESULT_USAGE,
    REPRODUCTION_POLICY,
    RESULT_LANGUAGE_SCOPE,
    SCHEMA_VERSION,
    SOURCE_ARTIFACT_PATH,
    SOURCE_POLICY,
    build_comparability_matrix_policy,
)


_REQUIRED_RECORD_KEYS: Final[tuple[str, ...]] = (
    "chamberland_table_viii_uncorrelated_total_speedup_factor",
    "chamberland_table_x_correlated_total_speedup_factor",
    "gu_figure_3_surface_code_error_suppression_factor",
    "gu_abstract_gross_code_context",
)
_ENTRY_KEYS: Final[tuple[str, ...]] = (
    "repo_vs_chamberland_table_viii_uncorrelated_total_speedup_factor",
    "repo_vs_chamberland_table_x_correlated_total_speedup_factor",
    "repo_vs_gu_figure_3_surface_code_error_suppression_factor",
    "repo_vs_gu_abstract_gross_code_context",
)
_COMPARABILITY_STATUS: Final[str] = (
    "not_directly_comparable_under_current_bounded_smoke_artifacts"
)
_MEASURED_REPORT_ALLOWED_SCOPE: Final[str] = (
    "condition_alignment_summary_only_no_metric_claim"
)
_DIMENSIONS: Final[tuple[str, ...]] = (
    "code_family",
    "decoder_architecture",
    "global_decoder_context",
    "task_scale",
    "physical_error_rate",
    "code_distance",
    "syndrome_rounds",
    "shots_or_sample_count",
    "hardware_context",
    "precision_context",
    "batching_context",
    "timing_definition",
    "metric_definition",
    "statistical_treatment",
    "artifact_scope",
    "repository_execution_scope",
    "paper_source_locator",
)
_PRIMARY_BLOCKERS: Final[tuple[str, ...]] = (
    "task_scale_mismatch",
    "code_distance_mismatch",
    "physical_error_rate_mismatch",
    "shot_or_sample_count_mismatch",
    "hardware_context_mismatch",
    "precision_context_mismatch",
    "timing_definition_mismatch",
    "metric_definition_mismatch",
    "decoder_architecture_mismatch",
    "statistical_treatment_mismatch",
    "repository_result_scope_no_claim",
)
_REQUIRED_ALIGNMENT: Final[tuple[str, ...]] = (
    "same_or_explicitly_mapped_code_family",
    "same_or_explicitly_mapped_noise_model",
    "same_physical_error_rate_grid",
    "same_code_distance_grid",
    "same_round_definition",
    "same_sample_or_shot_definition",
    "same_decoder_stack_definition",
    "same_hardware_or_valid_hardware_normalization_protocol",
    "same_precision_or_valid_precision_protocol",
    "same_timing_definition",
    "same_metric_definition",
    "same_statistical_confidence_protocol",
    "approved_reproduction_protocol",
    "claim_language_audit",
)
_NO_OUTCOME_KEYS: Final[tuple[str, ...]] = (
    "rows",
    "total_speedup_factor",
    "lambda",
    "logical_error_rate_context",
    "reported_relative_context",
)


def _read_source_artifact() -> dict[str, Any]:
    path = Path(SOURCE_ARTIFACT_PATH)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("B74 source artifact must contain one object")
    return value


def _source_record_inputs(source: dict[str, Any]) -> dict[str, dict[str, str]]:
    records = source.get("reference_records")
    if not isinstance(records, list):
        raise ValueError("B74 source reference records are missing")
    by_key: dict[str, dict[str, str]] = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("B74 source record is not an object")
        record_key = record.get("record_key")
        if record_key not in _REQUIRED_RECORD_KEYS:
            continue
        for forbidden in _NO_OUTCOME_KEYS:
            if forbidden in record and forbidden in {"rows", "logical_error_rate_context", "reported_relative_context"}:
                pass
        by_key[record_key] = {
            "paper_key": _require_str(record.get("paper_key"), "paper_key"),
            "record_key": _require_str(record_key, "record_key"),
            "source_locator": _require_str(record.get("source_locator"), "source_locator"),
            "metric_label": _require_str(record.get("metric_label"), "metric_label"),
        }
    if set(by_key) != set(_REQUIRED_RECORD_KEYS):
        raise ValueError("B74 required source record keys are missing")
    return by_key


def _source_paper_inputs(source: dict[str, Any]) -> dict[str, dict[str, str]]:
    papers = source.get("papers")
    if not isinstance(papers, list):
        raise ValueError("B74 source papers are missing")
    by_key: dict[str, dict[str, str]] = {}
    for paper in papers:
        if not isinstance(paper, dict):
            raise ValueError("B74 source paper is not an object")
        paper_key = _require_str(paper.get("paper_key"), "paper_key")
        by_key[paper_key] = {
            "paper_key": paper_key,
            "comparison_relevance": _require_str(
                paper.get("comparison_relevance"), "comparison_relevance"
            ),
            "comparison_warning": _require_str(
                paper.get("comparison_warning"), "comparison_warning"
            ),
        }
    expected = {"chamberland_ai_predecoders_2026", "gu_scalable_neural_decoders_2026"}
    if set(by_key) != expected:
        raise ValueError("B74 source paper keys are not supported")
    return by_key


def _require_str(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{label} must be a non-empty string")
    return value


def _repository_condition_profile() -> dict[str, Any]:
    return {
        "profile_key": "bounded_smoke_scale_pipeline",
        "result_scope": "no_claim",
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 8,
        "target_smoke": "scripts/smoke/bounded_ler_curve_execution_smoke.py",
        "performance_measurement_target": "scripts/smoke/bounded_ler_curve_execution_smoke.py",
        "performance_artifact_path": "artifacts/performance/bounded_performance_measurement.json",
        "paper_reference_artifact_path": SOURCE_ARTIFACT_PATH,
        "performance_measurement_run_count_metadata": {
            "warmup_runs": 1,
            "measured_runs": 3,
            "total_runs": 4,
        },
        "performance_measurement_value_usage": "not_used",
        "timing_value_usage": "not_used",
        "ler_value_usage": "not_used",
    }


def _dimension_assessments(record_key: str) -> list[dict[str, str]]:
    common = {
        "code_family": "future_protocol_required",
        "decoder_architecture": "not_aligned",
        "global_decoder_context": "future_protocol_required",
        "task_scale": "not_aligned",
        "physical_error_rate": "not_aligned",
        "code_distance": "not_aligned",
        "syndrome_rounds": "future_protocol_required",
        "shots_or_sample_count": "not_aligned",
        "hardware_context": "not_aligned",
        "precision_context": "future_protocol_required",
        "batching_context": "future_protocol_required",
        "timing_definition": "not_aligned",
        "metric_definition": "not_aligned",
        "statistical_treatment": "future_protocol_required",
        "artifact_scope": "not_aligned",
        "repository_execution_scope": "not_aligned",
        "paper_source_locator": "aligned",
    }
    if record_key == "gu_abstract_gross_code_context":
        common["code_family"] = "not_aligned"
        common["timing_definition"] = "not_assessed"
    return [
        {
            "dimension": dimension,
            "status": common[dimension],
            "assessment_scope": "condition_metadata_only_no_metric_values",
        }
        for dimension in _DIMENSIONS
    ]


def _matrix_entry(
    entry_key: str,
    record: dict[str, str],
    paper: dict[str, str],
) -> dict[str, Any]:
    return {
        "entry_key": entry_key,
        "paper_key": record["paper_key"],
        "paper_reference_record_key": record["record_key"],
        "paper_source_locator": record["source_locator"],
        "paper_metric_label": record["metric_label"],
        "paper_context_label": paper["comparison_relevance"],
        "paper_warning_label": paper["comparison_warning"],
        "direct_metric_comparison_allowed": False,
        "paper_reproduction_assessment_allowed": False,
        "measured_report_allowed_scope": _MEASURED_REPORT_ALLOWED_SCOPE,
        "comparability_status": _COMPARABILITY_STATUS,
        "primary_blockers": list(_PRIMARY_BLOCKERS),
        "required_alignment_before_metric_comparison": list(_REQUIRED_ALIGNMENT),
        "dimension_assessments": _dimension_assessments(record["record_key"]),
    }


def build_controlled_comparability_matrix_artifact() -> dict[str, Any]:
    """Build the B74 comparability matrix without copying outcome values."""

    policy = build_comparability_matrix_policy()
    source = _read_source_artifact()
    records = _source_record_inputs(source)
    papers = _source_paper_inputs(source)
    matrix_entries = [
        _matrix_entry(_ENTRY_KEYS[0], records[_REQUIRED_RECORD_KEYS[0]], papers["chamberland_ai_predecoders_2026"]),
        _matrix_entry(_ENTRY_KEYS[1], records[_REQUIRED_RECORD_KEYS[1]], papers["chamberland_ai_predecoders_2026"]),
        _matrix_entry(_ENTRY_KEYS[2], records[_REQUIRED_RECORD_KEYS[2]], papers["gu_scalable_neural_decoders_2026"]),
        _matrix_entry(_ENTRY_KEYS[3], records[_REQUIRED_RECORD_KEYS[3]], papers["gu_scalable_neural_decoders_2026"]),
    ]
    payload: dict[str, Any] = {
        "schema_version": policy.schema_version,
        "artifact_policy": policy.artifact_policy,
        "source_policy": policy.source_policy,
        "result_language_scope": policy.result_language_scope,
        "comparison_policy": policy.comparison_policy,
        "reproduction_policy": policy.reproduction_policy,
        "future_use_policy": policy.future_use_policy,
        "claim_scope": policy.claim_scope,
        "repository_result_usage": policy.repository_result_usage,
        "paper_reference_usage": policy.paper_reference_usage,
        "source_artifact_paths": [SOURCE_ARTIFACT_PATH],
        "output_artifact_path": ARTIFACT_PATH,
        "repository_condition_profile": _repository_condition_profile(),
        "paper_reference_inputs": [
            {
                "paper_key": records[key]["paper_key"],
                "paper_reference_record_key": records[key]["record_key"],
                "paper_source_locator": records[key]["source_locator"],
                "paper_metric_label": records[key]["metric_label"],
                "paper_outcome_value_usage": "not_used",
            }
            for key in _REQUIRED_RECORD_KEYS
        ],
        "comparability_dimensions": list(_DIMENSIONS),
        "matrix_entries": matrix_entries,
        "non_comparison_guards": [
            "does_not_establish_metric_comparability",
            "does_not_establish_paper_reproduction",
            "does_not_establish_agreement_or_disagreement",
            "does_not_establish_speed_latency_or_throughput",
            "does_not_establish_improvement_or_regression",
            "does_not_establish_lower_or_higher_logical_error_rate",
            "does_not_establish_better_or_worse_claim",
        ],
        "b75_report_constraints": [
            "condition_alignment_language_only",
            "non_comparability_language_only",
            "no_metric_claim_without_future_controlled_work",
        ],
        "forbidden_in_b74": {
            "metric_comparison": "closed",
            "repository_vs_paper_conclusion": "closed",
            "paper_reproduction": "closed",
            "benchmark_interpretation": "closed",
            "timing_interpretation": "closed",
            "performance_interpretation": "closed",
            "training": "closed",
            "evaluation": "closed",
            "report_prose_generation": "closed",
        },
    }
    validate_controlled_comparability_matrix_payload(payload)
    return payload


def _walk_keys(obj: Any) -> tuple[str, ...]:
    keys: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            keys.append(str(key))
            keys.extend(_walk_keys(value))
    elif isinstance(obj, list):
        for value in obj:
            keys.extend(_walk_keys(value))
    return tuple(keys)


def validate_controlled_comparability_matrix_payload(payload: dict[str, Any]) -> None:
    """Validate the B74 matrix artifact shape and closed gates."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "comparison_policy": COMPARISON_POLICY,
        "reproduction_policy": REPRODUCTION_POLICY,
        "future_use_policy": FUTURE_USE_POLICY,
        "claim_scope": CLAIM_SCOPE,
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "paper_reference_usage": PAPER_REFERENCE_USAGE,
        "source_artifact_paths": [SOURCE_ARTIFACT_PATH],
        "output_artifact_path": ARTIFACT_PATH,
    }
    for key, expected_value in expected.items():
        if payload.get(key) != expected_value:
            raise ValueError(f"{key} is not supported")

    entries = payload.get("matrix_entries")
    if not isinstance(entries, list) or len(entries) != 4:
        raise ValueError("B74 requires exactly four matrix entries")
    if [entry.get("entry_key") for entry in entries] != list(_ENTRY_KEYS):
        raise ValueError("B74 entry keys are not supported")
    for entry in entries:
        if entry.get("direct_metric_comparison_allowed") is not False:
            raise ValueError("B74 metric comparison must remain closed")
        if entry.get("paper_reproduction_assessment_allowed") is not False:
            raise ValueError("B74 reproduction assessment must remain closed")
        if entry.get("comparability_status") != _COMPARABILITY_STATUS:
            raise ValueError("B74 comparability status is not supported")
        if entry.get("measured_report_allowed_scope") != _MEASURED_REPORT_ALLOWED_SCOPE:
            raise ValueError("B74 measured report scope is not supported")

    forbidden = payload.get("forbidden_in_b74")
    if not isinstance(forbidden, dict):
        raise ValueError("B74 forbidden gate metadata is missing")
    for key in (
        "metric_comparison",
        "repository_vs_paper_conclusion",
        "paper_reproduction",
        "benchmark_interpretation",
        "timing_interpretation",
        "performance_interpretation",
        "training",
        "evaluation",
        "report_prose_generation",
    ):
        if forbidden.get(key) != "closed":
            raise ValueError(f"B74 {key} gate must remain closed")

    forbidden_keys = {
        "elapsed_time_ns",
        "logical_error_rate",
        "ler_estimate",
        "wilson",
        "paired_count",
        "total_speedup_factor",
        "lambda",
        "benchmark_result",
        "performance_result",
        "paper_outcome_values",
    }
    for key in _walk_keys(payload):
        if key in forbidden_keys:
            raise ValueError(f"{key} must not appear in B74 artifact")


def write_controlled_comparability_matrix_artifact() -> Path:
    """Write the fixed B74 comparability matrix artifact."""

    payload = build_controlled_comparability_matrix_artifact()
    path = Path(ARTIFACT_PATH)
    if path.parent != Path("artifacts/comparability"):
        raise ValueError("B74 artifact parent is not supported")
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, indent=2, sort_keys=True)
    path.write_text(f"{serialized}\n", encoding="utf-8")
    validate_controlled_comparability_matrix_payload(
        json.loads(path.read_text(encoding="utf-8"))
    )
    return path


__all__ = [
    "build_controlled_comparability_matrix_artifact",
    "validate_controlled_comparability_matrix_payload",
    "write_controlled_comparability_matrix_artifact",
]
