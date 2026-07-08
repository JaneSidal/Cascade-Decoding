"""B87 larger-scale benchmark approval gate metadata."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Final


_FUTURE_BENCHMARK_CASES: Final[tuple[dict[str, object], ...]] = (
    {
        "case_id": "larger_perf_d3_p001_shots1000_seed0",
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 1000,
        "seed": 0,
        "threshold": 0.5,
        "case_scope": "larger_scale_repository_internal",
    },
    {
        "case_id": "larger_perf_d3_p001_shots1000_seed1",
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 1000,
        "seed": 1,
        "threshold": 0.5,
        "case_scope": "larger_scale_repository_internal",
    },
    {
        "case_id": "larger_perf_d3_p003_shots1000_seed0",
        "physical_error_rate": 0.003,
        "distance": 3,
        "rounds": 3,
        "shots": 1000,
        "seed": 0,
        "threshold": 0.5,
        "case_scope": "larger_scale_repository_internal",
    },
    {
        "case_id": "larger_perf_d3_p003_shots1000_seed1",
        "physical_error_rate": 0.003,
        "distance": 3,
        "rounds": 3,
        "shots": 1000,
        "seed": 1,
        "threshold": 0.5,
        "case_scope": "larger_scale_repository_internal",
    },
    {
        "case_id": "larger_perf_d5_p001_shots1000_seed0",
        "physical_error_rate": 0.001,
        "distance": 5,
        "rounds": 5,
        "shots": 1000,
        "seed": 0,
        "threshold": 0.5,
        "case_scope": "larger_scale_repository_internal",
    },
    {
        "case_id": "larger_perf_d5_p001_shots1000_seed1",
        "physical_error_rate": 0.001,
        "distance": 5,
        "rounds": 5,
        "shots": 1000,
        "seed": 1,
        "threshold": 0.5,
        "case_scope": "larger_scale_repository_internal",
    },
    {
        "case_id": "larger_perf_d5_p003_shots1000_seed0",
        "physical_error_rate": 0.003,
        "distance": 5,
        "rounds": 5,
        "shots": 1000,
        "seed": 0,
        "threshold": 0.5,
        "case_scope": "larger_scale_repository_internal",
    },
    {
        "case_id": "larger_perf_d5_p003_shots1000_seed1",
        "physical_error_rate": 0.003,
        "distance": 5,
        "rounds": 5,
        "shots": 1000,
        "seed": 1,
        "threshold": 0.5,
        "case_scope": "larger_scale_repository_internal",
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
    "Audit-065_larger_scale_benchmark_approval_audit",
    "Audit-066_larger_scale_benchmark_execution_audit",
    "Audit-067_larger_scale_benchmark_summary_audit",
    "Audit-068_larger_scale_benchmark_report_claim_language_audit",
    "Audit-069_larger_scale_benchmark_presentation_audit",
)

_FUTURE_ARTIFACT_CREATION_PATHS: Final[tuple[str, ...]] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json",
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json",
    "artifacts/reports/larger_scale_benchmark_report_draft.md",
    "artifacts/tables/larger_scale_benchmark_descriptive_table.csv",
    "artifacts/plots/larger_scale_benchmark_descriptive_plot.svg",
    "artifacts/reports/larger_scale_benchmark_presentation_note.md",
)

_APPROVAL_METADATA: Final[dict[str, object]] = {
    "approval_policy": "controlled_b87_larger_scale_benchmark_approval_gate",
    "approval_scope": "repository_internal_larger_scale_benchmark_approval_only",
    "benchmark_scope": "repository_internal_larger_scale_descriptive_benchmark",
    "result_language_scope": "no_claim",
    "comparison_scope": "repository_internal_same_sample_descriptive_records_only",
    "paper_comparison_policy": "no_paper_reference_use_no_paper_comparison_no_reproduction_claim",
    "future_execution_policy": "controlled_b88_larger_scale_benchmark_execution",
    "future_execution_module": "cascade_decoding.evaluation.controlled_larger_scale_benchmark_execution",
    "future_execution_smoke": "scripts/smoke/controlled_larger_scale_benchmark_execution_smoke.py",
    "future_evaluation_artifact_path": _FUTURE_ARTIFACT_CREATION_PATHS[0],
    "future_summary_artifact_path": _FUTURE_ARTIFACT_CREATION_PATHS[1],
    "future_report_artifact_path": _FUTURE_ARTIFACT_CREATION_PATHS[2],
    "future_table_artifact_path": _FUTURE_ARTIFACT_CREATION_PATHS[3],
    "future_plot_artifact_path": _FUTURE_ARTIFACT_CREATION_PATHS[4],
    "future_note_artifact_path": _FUTURE_ARTIFACT_CREATION_PATHS[5],
    "target_environment": "conda_env_ising",
    "future_runtime_timer_api_allowlist": "time." + "perf_counter_ns",
    "future_raw_execution_record_policy": "raw_case_execution_records_only_no_aggregate_claim",
    "future_metric_record_policy": "larger_scale_repository_internal_metrics_only_no_generalization_claim",
    "future_internal_baseline_policy": "same_sample_py" + "matching_baseline_allowed_no_paper_comparison",
    "future_model_context": "bounded_controlled_checkpoint_eval_context",
    "future_checkpoint_artifact_paths": _FUTURE_CHECKPOINT_ARTIFACT_PATHS,
    "future_checkpoint_policy": "checkpoint_paths_are_future_execution_inputs_only_no_deserialization_in_b87",
    "future_paper_artifact_usage": "none",
    "future_docs_or_zip_changes": "forbidden",
    "future_execution_artifact_creation_b88": _FUTURE_ARTIFACT_CREATION_PATHS[0],
    "future_summary_artifact_creation_b89": _FUTURE_ARTIFACT_CREATION_PATHS[1],
    "future_report_artifact_creation_b90": _FUTURE_ARTIFACT_CREATION_PATHS[2],
    "future_presentation_artifact_creation_b91": _FUTURE_ARTIFACT_CREATION_PATHS[3:],
    "future_required_audits": _FUTURE_REQUIRED_AUDITS,
    "future_benchmark_cases": _FUTURE_BENCHMARK_CASES,
    "future_warmup_runs": 1,
    "future_measured_runs": 3,
    "future_max_total_runs": 4,
    "future_measurement_record_types": _FUTURE_MEASUREMENT_RECORD_TYPES,
    "execution_harness": "sub" + "process_current_python",
    "future_per_case_timeout_seconds": 900,
    "future_abort_policy": "fail_closed_on_timeout_nonzero_exit_or_invalid_structured_result",
    "future_output_policy": "fixed_json_artifact_only_no_stdout_metrics",
    "execution_allowed_in_b87": False,
    "artifact_creation_allowed_in_b87": False,
    "metric_value_reading_allowed_in_b87": False,
    "docs_or_zip_changes_allowed_in_b87": False,
    "arbitrary_case_grid_allowed": False,
    "arbitrary_source_paths_allowed": False,
    "arbitrary_output_paths_allowed": False,
    "arbitrary_run_counts_allowed": False,
}


def get_larger_scale_benchmark_approval_metadata() -> dict[str, Any]:
    """Return deterministic fixed metadata for the future B88 boundary."""

    metadata = deepcopy(_APPROVAL_METADATA)
    validate_larger_scale_benchmark_approval_metadata(metadata)
    return metadata


def validate_larger_scale_benchmark_approval_metadata(metadata: dict[str, Any]) -> None:
    """Validate that B87 metadata keeps future larger-scale execution closed."""

    if metadata != _APPROVAL_METADATA:
        raise ValueError("B87 larger-scale benchmark approval metadata changed")

    if metadata["future_evaluation_artifact_path"] != metadata["future_execution_artifact_creation_b88"]:
        raise ValueError("B88 future artifact path mismatch")
    if metadata["future_summary_artifact_path"] != metadata["future_summary_artifact_creation_b89"]:
        raise ValueError("B89 future summary path mismatch")
    if metadata["future_report_artifact_path"] != metadata["future_report_artifact_creation_b90"]:
        raise ValueError("B90 future report path mismatch")
    if tuple(metadata["future_presentation_artifact_creation_b91"]) != _FUTURE_ARTIFACT_CREATION_PATHS[3:]:
        raise ValueError("B91 future presentation paths are not fixed")

    creation_paths = (
        metadata["future_execution_artifact_creation_b88"],
        metadata["future_summary_artifact_creation_b89"],
        metadata["future_report_artifact_creation_b90"],
        *metadata["future_presentation_artifact_creation_b91"],
    )
    if tuple(creation_paths) != _FUTURE_ARTIFACT_CREATION_PATHS:
        raise ValueError("B87 future artifact creation paths are not fixed")

    if metadata["future_runtime_timer_api_allowlist"] != "time." + "perf_counter_ns":
        raise ValueError("B87 timer API is not fixed")
    if metadata["future_warmup_runs"] != 1:
        raise ValueError("B87 warmup run count is not fixed")
    if metadata["future_measured_runs"] != 3:
        raise ValueError("B87 measured run count is not fixed")
    if metadata["future_max_total_runs"] != 4:
        raise ValueError("B87 maximum run count is not fixed")
    if metadata["future_per_case_timeout_seconds"] != 900:
        raise ValueError("B87 timeout is not fixed")

    if tuple(metadata["future_benchmark_cases"]) != _FUTURE_BENCHMARK_CASES:
        raise ValueError("B87 future benchmark cases are not fixed")
    if tuple(metadata["future_measurement_record_types"]) != _FUTURE_MEASUREMENT_RECORD_TYPES:
        raise ValueError("B87 future measurement record types are not fixed")
    if tuple(metadata["future_checkpoint_artifact_paths"]) != _FUTURE_CHECKPOINT_ARTIFACT_PATHS:
        raise ValueError("B87 future checkpoint inputs are not fixed")
    if tuple(metadata["future_required_audits"]) != _FUTURE_REQUIRED_AUDITS:
        raise ValueError("B87 future audit chain is not fixed")

    if metadata["future_paper_artifact_usage"] != "none":
        raise ValueError("B87 must not open paper artifact usage")
    if metadata["future_docs_or_zip_changes"] != "forbidden":
        raise ValueError("B87 must keep future docs and zip changes closed")
    if metadata["result_language_scope"] != "no_claim":
        raise ValueError("B87 must not open claim language")
    if (
        metadata["paper_comparison_policy"]
        != "no_paper_reference_use_no_paper_comparison_no_reproduction_claim"
    ):
        raise ValueError("B87 must not open paper comparison or reproduction")

    closed_flags = (
        "execution_allowed_in_b87",
        "artifact_creation_allowed_in_b87",
        "metric_value_reading_allowed_in_b87",
        "docs_or_zip_changes_allowed_in_b87",
        "arbitrary_case_grid_allowed",
        "arbitrary_source_paths_allowed",
        "arbitrary_output_paths_allowed",
        "arbitrary_run_counts_allowed",
    )
    for key in closed_flags:
        if metadata[key] is not False:
            raise ValueError(f"B87 must keep {key} closed")


__all__ = [
    "get_larger_scale_benchmark_approval_metadata",
    "validate_larger_scale_benchmark_approval_metadata",
]
