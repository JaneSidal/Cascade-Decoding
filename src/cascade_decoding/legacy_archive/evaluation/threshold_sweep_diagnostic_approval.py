"""B100TS threshold sweep diagnostic approval gate metadata."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Final


_FUTURE_SOURCE_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json",
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_interpretation.json",
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
)

_FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json",
    "artifacts/tables/threshold_sweep_metrics_table.csv",
    "artifacts/plots/threshold_sweep_failure_fraction_curve.svg",
    "artifacts/plots/threshold_sweep_confusion_metrics_curve.svg",
    "artifacts/reports/threshold_sweep_diagnostic_report_draft.md",
)

_FUTURE_THRESHOLD_DIAGNOSTIC_CASES: Final[tuple[dict[str, object], ...]] = (
    {
        "case_id": "threshold_diag_d3_p001_shots1000_seed0",
        "source_case_id": "larger_perf_d3_p001_shots1000_seed0",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 0,
        "case_scope": "repository_internal_threshold_diagnostic",
    },
    {
        "case_id": "threshold_diag_d3_p001_shots1000_seed1",
        "source_case_id": "larger_perf_d3_p001_shots1000_seed1",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 1,
        "case_scope": "repository_internal_threshold_diagnostic",
    },
    {
        "case_id": "threshold_diag_d3_p003_shots1000_seed0",
        "source_case_id": "larger_perf_d3_p003_shots1000_seed0",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.003,
        "shots": 1000,
        "seed": 0,
        "case_scope": "repository_internal_threshold_diagnostic",
    },
    {
        "case_id": "threshold_diag_d3_p003_shots1000_seed1",
        "source_case_id": "larger_perf_d3_p003_shots1000_seed1",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.003,
        "shots": 1000,
        "seed": 1,
        "case_scope": "repository_internal_threshold_diagnostic",
    },
    {
        "case_id": "threshold_diag_d5_p001_shots1000_seed0",
        "source_case_id": "larger_perf_d5_p001_shots1000_seed0",
        "distance": 5,
        "rounds": 5,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 0,
        "case_scope": "repository_internal_threshold_diagnostic",
    },
    {
        "case_id": "threshold_diag_d5_p001_shots1000_seed1",
        "source_case_id": "larger_perf_d5_p001_shots1000_seed1",
        "distance": 5,
        "rounds": 5,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 1,
        "case_scope": "repository_internal_threshold_diagnostic",
    },
    {
        "case_id": "threshold_diag_d5_p003_shots1000_seed0",
        "source_case_id": "larger_perf_d5_p003_shots1000_seed0",
        "distance": 5,
        "rounds": 5,
        "physical_error_rate": 0.003,
        "shots": 1000,
        "seed": 0,
        "case_scope": "repository_internal_threshold_diagnostic",
    },
    {
        "case_id": "threshold_diag_d5_p003_shots1000_seed1",
        "source_case_id": "larger_perf_d5_p003_shots1000_seed1",
        "distance": 5,
        "rounds": 5,
        "physical_error_rate": 0.003,
        "shots": 1000,
        "seed": 1,
        "case_scope": "repository_internal_threshold_diagnostic",
    },
)

_FUTURE_THRESHOLD_GRID: Final[tuple[float, ...]] = (
    0.05,
    0.10,
    0.15,
    0.20,
    0.25,
    0.30,
    0.35,
    0.40,
    0.45,
    0.50,
    0.55,
    0.60,
    0.65,
    0.70,
    0.75,
    0.80,
    0.85,
    0.90,
    0.95,
)

_FUTURE_METRIC_GROUPS: Final[tuple[dict[str, object], ...]] = (
    {
        "group_name": "score_availability_metric_group",
        "required_fields": (
            "case_id",
            "source_case_id",
            "score_count",
            "score_available",
            "target_available",
            "score_min_if_available",
            "score_max_if_available",
            "score_mean_if_available",
            "score_std_if_available",
            "score_histogram_if_available",
            "missing_score_reason_if_unavailable",
            "missing_target_reason_if_unavailable",
        ),
        "policy": "record_score_absence_without_invention",
    },
    {
        "group_name": "threshold_failure_metric_group",
        "required_fields": (
            "case_id",
            "source_case_id",
            "threshold",
            "sample_count",
            "failure_count",
            "failure_fraction",
            "match_count",
            "match_fraction",
            "prediction_disagreement_count_if_available",
            "prediction_disagreement_fraction_if_available",
            "baseline_failure_count_if_available",
            "baseline_failure_fraction_if_available",
            "result_language_scope",
        ),
        "policy": "repository_internal_descriptive_only_no_claim",
    },
    {
        "group_name": "confusion_metric_group",
        "required_fields": (
            "case_id",
            "source_case_id",
            "threshold",
            "true_positive_count",
            "true_negative_count",
            "false_positive_count",
            "false_negative_count",
            "precision_if_available",
            "recall_if_available",
            "specificity_if_available",
            "balanced_accuracy_if_available",
            "f1_score_if_available",
            "confusion_metric_availability",
            "missing_confusion_metric_reason_if_unavailable",
        ),
        "policy": "record_target_absence_without_invention",
    },
    {
        "group_name": "paired_baseline_context_group",
        "required_fields": (
            "case_id",
            "source_case_id",
            "threshold",
            "paired_sample_count_if_available",
            "model_baseline_agree_count_if_available",
            "model_baseline_disagree_count_if_available",
            "model_only_wrong_count_if_available",
            "baseline_only_wrong_count_if_available",
            "both_correct_count_if_available",
            "both_wrong_count_if_available",
            "paired_metric_availability",
            "missing_paired_metric_reason_if_unavailable",
        ),
        "policy": "descriptive_only_no_model_vs_baseline_better_worse_claim",
    },
    {
        "group_name": "threshold_candidate_summary_group",
        "required_fields": (
            "case_id",
            "source_case_id",
            "threshold_grid",
            "minimum_observed_failure_fraction_threshold_candidate_if_available",
            "minimum_observed_failure_fraction_if_available",
            "maximum_observed_balanced_accuracy_threshold_candidate_if_available",
            "maximum_observed_balanced_accuracy_if_available",
            "candidate_selection_scope",
            "candidate_not_deployed",
            "candidate_not_performance_claim",
        ),
        "policy": "diagnostic_candidate_only_no_production_threshold_selection",
    },
    {
        "group_name": "threshold_sweep_artifact_group",
        "required_fields": (
            "generated_artifact_paths",
            "source_artifact_paths",
            "source_checkpoint_artifact_path",
            "threshold_grid",
            "diagnostic_case_count",
            "threshold_count",
            "per_threshold_record_count_if_available",
            "metric_availability_flags",
            "missing_metric_reasons",
            "closed_claims",
        ),
        "policy": "fixed_artifact_boundary_no_extra_outputs",
    },
)

_APPROVAL_METADATA: Final[dict[str, object]] = {
    "approval_policy": "controlled_b100ts_threshold_sweep_diagnostic_approval_gate",
    "approval_scope": "repository_internal_threshold_sweep_diagnostic_approval_only",
    "diagnostic_scope": "bounded_d3_d5_threshold_sweep_score_confusion_paired_context",
    "result_language_scope": "descriptive_only_no_claim",
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "repository_internal_only": True,
    "future_execution_policy": "controlled_b101tsi_threshold_sweep_diagnostic_execution",
    "future_execution_module": "cascade_decoding.evaluation.controlled_threshold_sweep_diagnostic_execution",
    "future_execution_smoke": "scripts/smoke/controlled_threshold_sweep_diagnostic_execution_smoke.py",
    "target_environment": "conda_env_ising",
    "future_docs_or_zip_changes": "forbidden",
    "future_paper_outcome_value_usage": "forbidden",
    "future_paper_comparison_policy": "closed_no_paper_result_comparison",
    "future_claim_language_policy": "descriptive_only_no_claim",
    "future_threshold_sweep_execution_allowed": "true_only_in_b101tsi",
    "future_model_inference_allowed": "true_only_in_b101tsi_target_environment",
    "future_checkpoint_loading_allowed": "true_only_in_b101tsi_target_environment",
    "future_calibration_execution_allowed": False,
    "future_d7_execution_allowed": False,
    "future_source_artifact_paths": _FUTURE_SOURCE_ARTIFACT_PATHS,
    "future_checkpoint_policy": "use_existing_bounded_controlled_training_checkpoint_only",
    "future_checkpoint_artifact_path": "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
    "future_checkpoint_deserialization": "allowed_only_in_b101tsi_target_environment",
    "future_debug_checkpoint_usage": "forbidden",
    "optional_debug_checkpoint_path": "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
    "optional_debug_checkpoint_required_absent": True,
    "future_score_extraction_policy": "extract_model_scores_or_record_unavailable_without_invention",
    "future_threshold_metric_policy": "compute_threshold_metrics_only_when_scores_and_targets_are_available",
    "future_unavailable_metric_policy": "record_unavailable_metric_reason_without_invention",
    "future_generated_artifact_paths": _FUTURE_GENERATED_ARTIFACT_PATHS,
    "expected_future_artifact_inventory_increment": 6,
    "expected_future_artifact_inventory_count": 61,
    "future_threshold_diagnostic_cases": _FUTURE_THRESHOLD_DIAGNOSTIC_CASES,
    "future_threshold_grid": _FUTURE_THRESHOLD_GRID,
    "required_threshold_count": 19,
    "future_metric_groups": _FUTURE_METRIC_GROUPS,
    "future_d7_cases_allowed": False,
    "future_d9_cases_allowed": False,
    "future_paper_aligned_targeted_benchmark_allowed": False,
    "future_arbitrary_distance_grid_allowed": False,
    "future_arbitrary_p_grid_allowed": False,
    "future_arbitrary_shots_allowed": False,
    "future_arbitrary_seeds_allowed": False,
    "future_production_scale_evaluation_allowed": False,
    "future_training_allowed": False,
    "future_retraining_allowed": False,
    "future_checkpoint_modification_allowed": False,
    "future_new_checkpoint_creation_allowed": False,
    "future_optional_debug_checkpoint_allowed": False,
    "future_pdf_parsing_allowed": False,
    "future_network_access_allowed": False,
    "future_paper_fetch_allowed": False,
    "future_arbitrary_source_paths_allowed": False,
    "future_arbitrary_output_paths_allowed": False,
    "future_arbitrary_threshold_grid_allowed": False,
    "future_arbitrary_checkpoint_paths_allowed": False,
}


def get_threshold_sweep_diagnostic_approval_metadata() -> dict[str, Any]:
    """Return fixed B100TS metadata for the future B101TSI boundary."""

    metadata = deepcopy(_APPROVAL_METADATA)
    validate_threshold_sweep_diagnostic_approval_metadata(metadata)
    return metadata


def validate_threshold_sweep_diagnostic_approval_metadata(metadata: dict[str, Any]) -> None:
    """Validate that B100TS metadata keeps threshold diagnostics fail-closed."""

    if metadata != _APPROVAL_METADATA:
        raise ValueError("B100TS threshold sweep diagnostic approval metadata changed")

    if tuple(metadata["future_source_artifact_paths"]) != _FUTURE_SOURCE_ARTIFACT_PATHS:
        raise ValueError("B100TS future source artifacts are not fixed")
    if tuple(metadata["future_generated_artifact_paths"]) != _FUTURE_GENERATED_ARTIFACT_PATHS:
        raise ValueError("B100TS future generated artifacts are not fixed")
    if tuple(metadata["future_threshold_diagnostic_cases"]) != _FUTURE_THRESHOLD_DIAGNOSTIC_CASES:
        raise ValueError("B100TS future diagnostic cases are not fixed")
    if tuple(metadata["future_threshold_grid"]) != _FUTURE_THRESHOLD_GRID:
        raise ValueError("B100TS future threshold grid is not fixed")
    if tuple(metadata["future_metric_groups"]) != _FUTURE_METRIC_GROUPS:
        raise ValueError("B100TS future metric groups are not fixed")

    if metadata["paper_comparison_scope"] != "closed":
        raise ValueError("B100TS paper comparison scope is open")
    if metadata["paper_reproduction_scope"] != "closed":
        raise ValueError("B100TS paper reproduction scope is open")
    if metadata["future_paper_outcome_value_usage"] != "forbidden":
        raise ValueError("B100TS paper outcome value usage is not forbidden")
    if metadata["future_docs_or_zip_changes"] != "forbidden":
        raise ValueError("B100TS docs or zip changes are not forbidden")

    closed_flags = (
        "future_calibration_execution_allowed",
        "future_d7_execution_allowed",
        "future_d7_cases_allowed",
        "future_d9_cases_allowed",
        "future_paper_aligned_targeted_benchmark_allowed",
        "future_arbitrary_distance_grid_allowed",
        "future_arbitrary_p_grid_allowed",
        "future_arbitrary_shots_allowed",
        "future_arbitrary_seeds_allowed",
        "future_production_scale_evaluation_allowed",
        "future_training_allowed",
        "future_retraining_allowed",
        "future_checkpoint_modification_allowed",
        "future_new_checkpoint_creation_allowed",
        "future_optional_debug_checkpoint_allowed",
        "future_pdf_parsing_allowed",
        "future_network_access_allowed",
        "future_paper_fetch_allowed",
        "future_arbitrary_source_paths_allowed",
        "future_arbitrary_output_paths_allowed",
        "future_arbitrary_threshold_grid_allowed",
        "future_arbitrary_checkpoint_paths_allowed",
    )
    for flag in closed_flags:
        if metadata[flag] is not False:
            raise ValueError(f"B100TS closed flag opened: {flag}")

    if metadata["future_debug_checkpoint_usage"] != "forbidden":
        raise ValueError("B100TS optional debug checkpoint usage is not forbidden")
    if metadata["optional_debug_checkpoint_required_absent"] is not True:
        raise ValueError("B100TS optional debug checkpoint absence is not required")
    if metadata["future_checkpoint_artifact_path"] != _FUTURE_SOURCE_ARTIFACT_PATHS[-1]:
        raise ValueError("B100TS checkpoint path is not fixed")
    if metadata["future_checkpoint_policy"] != "use_existing_bounded_controlled_training_checkpoint_only":
        raise ValueError("B100TS checkpoint policy is not fixed")
    if metadata["future_checkpoint_deserialization"] != "allowed_only_in_b101tsi_target_environment":
        raise ValueError("B100TS checkpoint deserialization boundary is not fixed")

    if metadata["required_threshold_count"] != len(_FUTURE_THRESHOLD_GRID):
        raise ValueError("B100TS threshold count mismatch")
    if metadata["expected_future_artifact_inventory_increment"] != len(_FUTURE_GENERATED_ARTIFACT_PATHS):
        raise ValueError("B100TS future artifact increment mismatch")
    if metadata["expected_future_artifact_inventory_count"] != 61:
        raise ValueError("B100TS future artifact inventory count mismatch")

    for group in metadata["future_metric_groups"]:
        if not group["required_fields"]:
            raise ValueError("B100TS metric group missing required fields")
