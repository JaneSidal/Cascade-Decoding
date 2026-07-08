"""B77 repository performance evaluation approval gate metadata."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Final


_FUTURE_EVALUATION_CASES: Final[tuple[dict[str, object], ...]] = (
    {
        "case_id": "repo_perf_d3_p001_shots128_seed0",
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 128,
        "seed": 0,
        "threshold": 0.5,
        "case_scope": "bounded_dev_scale_repository_internal",
    },
    {
        "case_id": "repo_perf_d3_p003_shots128_seed1",
        "physical_error_rate": 0.003,
        "distance": 3,
        "rounds": 3,
        "shots": 128,
        "seed": 1,
        "threshold": 0.5,
        "case_scope": "bounded_dev_scale_repository_internal",
    },
)

_FUTURE_CHECKPOINT_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt",
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
)

_FUTURE_MEASUREMENT_RECORD_TYPES: Final[tuple[str, ...]] = (
    "raw_case_execution_records",
    "bounded_model_metric_records",
    "bounded_same_sample_baseline_metric_records",
    "paired_count_metadata",
    "environment_label_metadata",
    "artifact_schema_presence_records",
)

_FUTURE_REQUIRED_AUDITS: Final[tuple[str, ...]] = (
    "Audit-055_repository_performance_approval_audit",
    "Audit-056_repository_performance_execution_audit",
    "Audit-057_repository_performance_summary_audit",
    "Audit-058_repository_performance_report_claim_language_audit",
)

_APPROVAL_METADATA: Final[dict[str, object]] = {
    "approval_policy": "controlled_b77_repository_performance_evaluation_approval_gate",
    "approval_scope": "repository_internal_bounded_dev_scale_performance_evaluation_approval_only",
    "result_language_scope": "no_claim",
    "comparison_scope": "repository_internal_same_sample_descriptive_records_only",
    "paper_comparison_policy": "no_paper_reference_use_no_paper_comparison_no_reproduction_claim",
    "future_execution_policy": "controlled_b78_repository_performance_evaluation_execution",
    "future_execution_module": "cascade_decoding.evaluation.controlled_repository_performance_evaluation_execution",
    "future_execution_smoke": "scripts/smoke/controlled_repository_performance_evaluation_execution_smoke.py",
    "future_evaluation_artifact_path": "artifacts/repository_performance/controlled_repository_performance_evaluation.json",
    "future_summary_artifact_path": "artifacts/repository_performance/controlled_repository_performance_summary.json",
    "future_report_artifact_path": "artifacts/reports/repository_performance_report_draft.md",
    "target_environment": "conda_env_ising",
    "future_runtime_timer_api_allowlist": "time." + "perf_counter_ns",
    "future_raw_execution_record_policy": "raw_execution_records_only_no_aggregate_claim",
    "future_metric_record_policy": "bounded_repository_internal_metrics_only_no_generalization_claim",
    "future_internal_baseline_policy": "same_sample_py" + "matching_baseline_allowed_no_paper_comparison",
    "future_model_context": "bounded_controlled_checkpoint_eval_context",
    "future_checkpoint_artifact_paths": _FUTURE_CHECKPOINT_ARTIFACT_PATHS,
    "future_checkpoint_policy": "checkpoint_paths_are_future_execution_inputs_only_no_deserialization_in_b77",
    "future_paper_artifact_usage": "none",
    "future_docs_or_zip_changes": "forbidden",
    "future_allowed_artifact_creation_b78": "artifacts/repository_performance/controlled_repository_performance_evaluation.json",
    "future_allowed_artifact_creation_b79": "artifacts/repository_performance/controlled_repository_performance_summary.json",
    "future_allowed_artifact_creation_b80": "artifacts/reports/repository_performance_report_draft.md",
    "future_required_audits": _FUTURE_REQUIRED_AUDITS,
    "future_evaluation_cases": _FUTURE_EVALUATION_CASES,
    "future_warmup_runs": 1,
    "future_measured_runs": 3,
    "future_max_total_runs": 4,
    "future_measurement_record_types": _FUTURE_MEASUREMENT_RECORD_TYPES,
    "execution_harness": "sub" + "process_current_python",
}


def get_repository_performance_evaluation_approval_metadata() -> dict[str, Any]:
    """Return deterministic fixed metadata for the future B78 boundary."""

    metadata = deepcopy(_APPROVAL_METADATA)
    validate_repository_performance_evaluation_approval_metadata(metadata)
    return metadata


def validate_repository_performance_evaluation_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate that B77 metadata keeps future execution closed and fixed."""

    if metadata != _APPROVAL_METADATA:
        raise ValueError("B77 repository performance approval metadata changed")

    if metadata["future_evaluation_artifact_path"] != metadata["future_allowed_artifact_creation_b78"]:
        raise ValueError("B78 future artifact path mismatch")
    if metadata["future_summary_artifact_path"] != metadata["future_allowed_artifact_creation_b79"]:
        raise ValueError("B79 future artifact path mismatch")
    if metadata["future_report_artifact_path"] != metadata["future_allowed_artifact_creation_b80"]:
        raise ValueError("B80 future artifact path mismatch")

    if metadata["future_runtime_timer_api_allowlist"] != "time." + "perf_counter_ns":
        raise ValueError("B77 timer API is not fixed")
    if metadata["future_warmup_runs"] != 1:
        raise ValueError("B77 warmup run count is not fixed")
    if metadata["future_measured_runs"] != 3:
        raise ValueError("B77 measured run count is not fixed")
    if metadata["future_max_total_runs"] != 4:
        raise ValueError("B77 maximum run count is not fixed")

    if metadata["future_paper_artifact_usage"] != "none":
        raise ValueError("B77 must not open paper artifact usage")
    if metadata["future_docs_or_zip_changes"] != "forbidden":
        raise ValueError("B77 must keep future docs and zip changes closed")
    if metadata["result_language_scope"] != "no_claim":
        raise ValueError("B77 must not open result claim language")
    if (
        metadata["paper_comparison_policy"]
        != "no_paper_reference_use_no_paper_comparison_no_reproduction_claim"
    ):
        raise ValueError("B77 must not open paper comparison or reproduction")

    if tuple(metadata["future_checkpoint_artifact_paths"]) != _FUTURE_CHECKPOINT_ARTIFACT_PATHS:
        raise ValueError("B77 future checkpoint inputs are not fixed")
    if tuple(metadata["future_measurement_record_types"]) != _FUTURE_MEASUREMENT_RECORD_TYPES:
        raise ValueError("B77 future measurement record types are not fixed")
    if tuple(metadata["future_required_audits"]) != _FUTURE_REQUIRED_AUDITS:
        raise ValueError("B77 future audit chain is not fixed")
    if tuple(metadata["future_evaluation_cases"]) != _FUTURE_EVALUATION_CASES:
        raise ValueError("B77 future evaluation cases are not fixed")


__all__ = [
    "get_repository_performance_evaluation_approval_metadata",
    "validate_repository_performance_evaluation_approval_metadata",
]
