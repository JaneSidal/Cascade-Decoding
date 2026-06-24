"""B102PSD per-sample score/target export approval gate metadata."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Final


_FUTURE_SOURCE_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json",
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_interpretation.json",
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
)

_FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json",
    "artifacts/tables/per_sample_score_target_availability_table.csv",
    "artifacts/reports/per_sample_score_target_export_report_draft.md",
)

_FUTURE_PER_SAMPLE_EXPORT_CASES: Final[tuple[dict[str, object], ...]] = (
    {
        "case_id": "per_sample_d3_p001_shots1000_seed0",
        "source_case_id": "larger_perf_d3_p001_shots1000_seed0",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 0,
        "case_scope": "repository_internal_per_sample_export",
    },
    {
        "case_id": "per_sample_d3_p001_shots1000_seed1",
        "source_case_id": "larger_perf_d3_p001_shots1000_seed1",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 1,
        "case_scope": "repository_internal_per_sample_export",
    },
    {
        "case_id": "per_sample_d3_p003_shots1000_seed0",
        "source_case_id": "larger_perf_d3_p003_shots1000_seed0",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.003,
        "shots": 1000,
        "seed": 0,
        "case_scope": "repository_internal_per_sample_export",
    },
    {
        "case_id": "per_sample_d3_p003_shots1000_seed1",
        "source_case_id": "larger_perf_d3_p003_shots1000_seed1",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.003,
        "shots": 1000,
        "seed": 1,
        "case_scope": "repository_internal_per_sample_export",
    },
    {
        "case_id": "per_sample_d5_p001_shots1000_seed0",
        "source_case_id": "larger_perf_d5_p001_shots1000_seed0",
        "distance": 5,
        "rounds": 5,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 0,
        "case_scope": "repository_internal_per_sample_export",
    },
    {
        "case_id": "per_sample_d5_p001_shots1000_seed1",
        "source_case_id": "larger_perf_d5_p001_shots1000_seed1",
        "distance": 5,
        "rounds": 5,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 1,
        "case_scope": "repository_internal_per_sample_export",
    },
    {
        "case_id": "per_sample_d5_p003_shots1000_seed0",
        "source_case_id": "larger_perf_d5_p003_shots1000_seed0",
        "distance": 5,
        "rounds": 5,
        "physical_error_rate": 0.003,
        "shots": 1000,
        "seed": 0,
        "case_scope": "repository_internal_per_sample_export",
    },
    {
        "case_id": "per_sample_d5_p003_shots1000_seed1",
        "source_case_id": "larger_perf_d5_p003_shots1000_seed1",
        "distance": 5,
        "rounds": 5,
        "physical_error_rate": 0.003,
        "shots": 1000,
        "seed": 1,
        "case_scope": "repository_internal_per_sample_export",
    },
)

_FUTURE_PER_SAMPLE_FIELD_GROUPS: Final[tuple[dict[str, object], ...]] = (
    {
        "group_name": "per_sample_identity_group",
        "required_fields": (
            "record_type",
            "case_id",
            "source_case_id",
            "sample_index",
            "distance",
            "rounds",
            "physical_error_rate",
            "shots",
            "seed",
            "result_language_scope",
        ),
    },
    {
        "group_name": "model_score_group",
        "required_fields": (
            "model_score_available",
            "model_logit_if_available",
            "model_probability_if_available",
            "model_raw_score_if_available",
            "model_prediction_at_reference_threshold_if_available",
            "reference_threshold",
            "missing_model_score_reason_if_unavailable",
        ),
        "policy": "record_missing_model_score_without_invention",
    },
    {
        "group_name": "target_group",
        "required_fields": (
            "target_available",
            "target_value_if_available",
            "gt_obs_if_available",
            "logical_observable_target_if_available",
            "missing_target_reason_if_unavailable",
        ),
        "policy": "record_missing_target_without_invention",
    },
    {
        "group_name": "prediction_outcome_group",
        "required_fields": (
            "model_prediction_available",
            "model_prediction_if_available",
            "model_match_gt_if_available",
            "model_failure_flag_if_available",
            "missing_prediction_reason_if_unavailable",
        ),
        "policy": "compute_only_when_prediction_and_target_available",
    },
    {
        "group_name": "same_sample_baseline_group",
        "required_fields": (
            "baseline_context_available",
            "baseline_prediction_if_available",
            "baseline_match_gt_if_available",
            "baseline_failure_flag_if_available",
            "model_baseline_agree_if_available",
            "model_baseline_disagree_if_available",
            "missing_baseline_context_reason_if_unavailable",
        ),
        "policy": "aligned_per_sample_baseline_required",
    },
    {
        "group_name": "availability_group",
        "required_fields": (
            "score_available",
            "target_available",
            "prediction_available",
            "baseline_context_available",
            "record_complete_for_threshold_sweep",
            "record_complete_for_confusion_metrics",
            "record_complete_for_paired_outcome",
            "unavailable_field_reasons",
        ),
    },
    {
        "group_name": "export_summary_group",
        "required_fields": (
            "total_record_count",
            "case_record_counts",
            "score_available_count",
            "target_available_count",
            "prediction_available_count",
            "baseline_context_available_count",
            "threshold_sweep_ready_count",
            "confusion_metric_ready_count",
            "paired_outcome_ready_count",
            "missing_score_reason_counts",
            "missing_target_reason_counts",
            "missing_baseline_reason_counts",
        ),
    },
)

_APPROVAL_METADATA: Final[dict[str, object]] = {
    "approval_policy": "controlled_b102psd_per_sample_score_target_export_approval_gate",
    "approval_scope": "repository_internal_per_sample_score_target_export_approval_only",
    "export_scope": "bounded_d3_d5_per_sample_score_probability_target_export",
    "result_language_scope": "descriptive_only_no_claim",
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "repository_internal_only": True,
    "future_execution_policy": "controlled_b103psi_per_sample_score_target_export_execution",
    "future_execution_module": "cascade_decoding.evaluation.controlled_per_sample_score_target_export_execution",
    "future_execution_smoke": "scripts/smoke/controlled_per_sample_score_target_export_execution_smoke.py",
    "target_environment": "conda_env_ising",
    "future_docs_or_zip_changes": "forbidden",
    "future_paper_outcome_value_usage": "forbidden",
    "future_paper_comparison_policy": "closed_no_paper_result_comparison",
    "future_claim_language_policy": "descriptive_only_no_claim",
    "future_per_sample_export_allowed": "true_only_in_b103psi",
    "future_model_inference_allowed": "true_only_in_b103psi_target_environment",
    "future_checkpoint_loading_allowed": "true_only_in_b103psi_target_environment",
    "future_threshold_sweep_execution_allowed": False,
    "future_calibration_execution_allowed": False,
    "future_d7_execution_allowed": False,
    "future_source_artifact_paths": _FUTURE_SOURCE_ARTIFACT_PATHS,
    "future_checkpoint_policy": "use_existing_bounded_controlled_training_checkpoint_only",
    "future_checkpoint_artifact_path": "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
    "future_checkpoint_deserialization": "allowed_only_in_b103psi_target_environment",
    "future_debug_checkpoint_usage": "forbidden",
    "optional_debug_checkpoint_path": "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
    "optional_debug_checkpoint_required_absent": True,
    "future_per_sample_export_policy": "bounded_debug_only_no_raw_syndrome_dump_unless_required",
    "future_per_sample_record_limit_policy": "exact_approved_d3_d5_cases_only",
    "future_per_sample_export_format": "jsonl_records_plus_summary_json",
    "future_full_raw_input_tensor_export": "forbidden",
    "future_full_raw_syndrome_tensor_export": "forbidden_unless_later_approved",
    "future_export_sensitive_path_policy": "no_absolute_paths_no_host_user_process_timestamp_hash_leakage",
    "future_unavailable_field_policy": "record_unavailable_field_reason_without_invention",
    "future_generated_artifact_paths": _FUTURE_GENERATED_ARTIFACT_PATHS,
    "expected_future_artifact_inventory_increment": 4,
    "expected_future_artifact_inventory_count": 65,
    "future_per_sample_export_cases": _FUTURE_PER_SAMPLE_EXPORT_CASES,
    "future_expected_case_sample_count": 1000,
    "future_expected_total_record_count_if_available": 8000,
    "future_sample_index_policy": "zero_based_within_case",
    "future_per_sample_field_groups": _FUTURE_PER_SAMPLE_FIELD_GROUPS,
    "future_d7_cases_allowed": False,
    "future_d9_cases_allowed": False,
    "future_paper_aligned_targeted_benchmark_allowed": False,
    "future_arbitrary_distance_grid_allowed": False,
    "future_arbitrary_p_grid_allowed": False,
    "future_arbitrary_shots_allowed": False,
    "future_arbitrary_seeds_allowed": False,
    "future_production_scale_export_allowed": False,
    "future_training_allowed": False,
    "future_retraining_allowed": False,
    "future_checkpoint_modification_allowed": False,
    "future_new_checkpoint_creation_allowed": False,
    "future_optional_debug_checkpoint_allowed": False,
    "future_raw_input_tensor_export_allowed": False,
    "future_full_raw_syndrome_tensor_export_allowed": False,
    "future_pdf_parsing_allowed": False,
    "future_network_access_allowed": False,
    "future_paper_fetch_allowed": False,
    "future_arbitrary_source_paths_allowed": False,
    "future_arbitrary_output_paths_allowed": False,
    "future_arbitrary_case_grid_allowed": False,
    "future_arbitrary_checkpoint_paths_allowed": False,
    "future_arbitrary_export_fields_allowed": False,
}


def get_per_sample_score_target_export_approval_metadata() -> dict[str, Any]:
    """Return fixed B102PSD metadata for the future B103PSI boundary."""

    metadata = deepcopy(_APPROVAL_METADATA)
    validate_per_sample_score_target_export_approval_metadata(metadata)
    return metadata


def validate_per_sample_score_target_export_approval_metadata(metadata: dict[str, Any]) -> None:
    """Validate that B102PSD metadata keeps per-sample export fail-closed."""

    if metadata != _APPROVAL_METADATA:
        raise ValueError("B102PSD per-sample score target export approval metadata changed")

    if tuple(metadata["future_source_artifact_paths"]) != _FUTURE_SOURCE_ARTIFACT_PATHS:
        raise ValueError("B102PSD future source artifacts are not fixed")
    if tuple(metadata["future_generated_artifact_paths"]) != _FUTURE_GENERATED_ARTIFACT_PATHS:
        raise ValueError("B102PSD future generated artifacts are not fixed")
    if tuple(metadata["future_per_sample_export_cases"]) != _FUTURE_PER_SAMPLE_EXPORT_CASES:
        raise ValueError("B102PSD future export cases are not fixed")
    if tuple(metadata["future_per_sample_field_groups"]) != _FUTURE_PER_SAMPLE_FIELD_GROUPS:
        raise ValueError("B102PSD future field groups are not fixed")

    if metadata["paper_comparison_scope"] != "closed":
        raise ValueError("B102PSD paper comparison scope is open")
    if metadata["paper_reproduction_scope"] != "closed":
        raise ValueError("B102PSD paper reproduction scope is open")
    if metadata["future_paper_outcome_value_usage"] != "forbidden":
        raise ValueError("B102PSD paper outcome value usage is not forbidden")
    if metadata["future_docs_or_zip_changes"] != "forbidden":
        raise ValueError("B102PSD docs or zip changes are not forbidden")

    closed_flags = (
        "future_threshold_sweep_execution_allowed",
        "future_calibration_execution_allowed",
        "future_d7_execution_allowed",
        "future_d7_cases_allowed",
        "future_d9_cases_allowed",
        "future_paper_aligned_targeted_benchmark_allowed",
        "future_arbitrary_distance_grid_allowed",
        "future_arbitrary_p_grid_allowed",
        "future_arbitrary_shots_allowed",
        "future_arbitrary_seeds_allowed",
        "future_production_scale_export_allowed",
        "future_training_allowed",
        "future_retraining_allowed",
        "future_checkpoint_modification_allowed",
        "future_new_checkpoint_creation_allowed",
        "future_optional_debug_checkpoint_allowed",
        "future_raw_input_tensor_export_allowed",
        "future_full_raw_syndrome_tensor_export_allowed",
        "future_pdf_parsing_allowed",
        "future_network_access_allowed",
        "future_paper_fetch_allowed",
        "future_arbitrary_source_paths_allowed",
        "future_arbitrary_output_paths_allowed",
        "future_arbitrary_case_grid_allowed",
        "future_arbitrary_checkpoint_paths_allowed",
        "future_arbitrary_export_fields_allowed",
    )
    for flag in closed_flags:
        if metadata[flag] is not False:
            raise ValueError(f"B102PSD closed flag opened: {flag}")

    if metadata["future_debug_checkpoint_usage"] != "forbidden":
        raise ValueError("B102PSD optional debug checkpoint usage is not forbidden")
    if metadata["optional_debug_checkpoint_required_absent"] is not True:
        raise ValueError("B102PSD optional debug checkpoint absence is not required")
    if metadata["future_checkpoint_artifact_path"] != _FUTURE_SOURCE_ARTIFACT_PATHS[-1]:
        raise ValueError("B102PSD checkpoint path is not fixed")
    if metadata["future_checkpoint_policy"] != "use_existing_bounded_controlled_training_checkpoint_only":
        raise ValueError("B102PSD checkpoint policy is not fixed")
    if metadata["future_checkpoint_deserialization"] != "allowed_only_in_b103psi_target_environment":
        raise ValueError("B102PSD checkpoint deserialization boundary is not fixed")

    if metadata["future_expected_case_sample_count"] != 1000:
        raise ValueError("B102PSD case sample count is not fixed")
    if metadata["future_expected_total_record_count_if_available"] != 8000:
        raise ValueError("B102PSD total record count is not fixed")
    if metadata["future_sample_index_policy"] != "zero_based_within_case":
        raise ValueError("B102PSD sample index policy is not fixed")
    if metadata["expected_future_artifact_inventory_increment"] != len(
        _FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B102PSD future artifact increment mismatch")
    if metadata["expected_future_artifact_inventory_count"] != 65:
        raise ValueError("B102PSD future artifact inventory count mismatch")
    if metadata["future_full_raw_input_tensor_export"] != "forbidden":
        raise ValueError("B102PSD raw input tensor export is not forbidden")
    if metadata["future_full_raw_syndrome_tensor_export"] != "forbidden_unless_later_approved":
        raise ValueError("B102PSD raw syndrome tensor export boundary changed")

    for group in metadata["future_per_sample_field_groups"]:
        if not group["required_fields"]:
            raise ValueError("B102PSD field group missing required fields")
