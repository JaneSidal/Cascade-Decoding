"""Controlled B96TR bounded retraining curve approval gate."""

from __future__ import annotations

import copy
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "bounded_retraining_curve_approval.v1"
APPROVAL_POLICY: Final[str] = "controlled_b96tr_bounded_retraining_curve_plotting_approval_gate"
APPROVAL_SCOPE: Final[str] = "repository_internal_bounded_retraining_curve_plotting_approval_only"
RETRAINING_SCOPE: Final[str] = "bounded_d3_d5_training_debug_with_curve_plotting"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
PAPER_REPRODUCTION_SCOPE: Final[str] = "closed"
FUTURE_EXECUTION_POLICY: Final[str] = "controlled_b97tri_bounded_retraining_curve_plotting_execution"
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_bounded_retraining_curve_plotting_execution"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_bounded_retraining_curve_plotting_execution_smoke.py"
)
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
FUTURE_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json",
    "artifacts/tables/bounded_retraining_curve_metrics_table.csv",
    "artifacts/plots/bounded_retraining_loss_curve.svg",
    "artifacts/plots/bounded_retraining_accuracy_curve.svg",
    "artifacts/plots/bounded_retraining_positive_metrics_curve.svg",
    "artifacts/reports/bounded_retraining_curve_diagnostic_report_draft.md",
)
OPTIONAL_CHECKPOINT_PATH: Final[str] = "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"


def _case(case_id: str, distance: int, physical_error_rate: float, scope: str) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "distance": distance,
        "rounds": distance,
        "physical_error_rate": physical_error_rate,
        "case_scope": scope,
    }


def _future_training_cases() -> list[dict[str, Any]]:
    return [
        _case("bounded_retrain_d3_p001", 3, 0.001, "bounded_training_debug"),
        _case("bounded_retrain_d3_p003", 3, 0.003, "bounded_training_debug"),
        _case("bounded_retrain_d5_p001", 5, 0.001, "bounded_training_debug"),
        _case("bounded_retrain_d5_p003", 5, 0.003, "bounded_training_debug"),
    ]


def _future_validation_cases() -> list[dict[str, Any]]:
    return [
        _case("bounded_retrain_val_d3_p001", 3, 0.001, "bounded_validation_debug"),
        _case("bounded_retrain_val_d3_p003", 3, 0.003, "bounded_validation_debug"),
        _case("bounded_retrain_val_d5_p001", 5, 0.001, "bounded_validation_debug"),
        _case("bounded_retrain_val_d5_p003", 5, 0.003, "bounded_validation_debug"),
    ]


def _training_controls() -> dict[str, Any]:
    return {
        "future_max_epochs": 10,
        "future_min_epochs": 1,
        "future_early_stopping_allowed": True,
        "future_early_stopping_monitor": "validation_loss",
        "future_training_data_bound_policy": "bounded_debug_only",
        "future_validation_split_required": True,
        "future_random_seed_policy": "fixed_and_recorded",
        "future_device_policy": "use_available_device_record_label_no_claim",
        "future_abort_policy": "fail_closed_on_training_error_invalid_metric_or_artifact_mismatch",
        "future_stdout_policy": "fixed_non_metric_status_only_no_curve_values",
    }


def _metric_group(group_id: str, required_fields: tuple[str, ...], policy: str) -> dict[str, Any]:
    return {
        "metric_group_id": group_id,
        "required_future_fields": list(required_fields),
        "policy": policy,
    }


def _future_metric_groups() -> list[dict[str, Any]]:
    return [
        _metric_group(
            "loss_curve_metrics",
            (
                "epoch",
                "train_loss",
                "validation_loss",
                "best_validation_loss",
                "best_validation_loss_epoch",
                "final_train_loss",
                "final_validation_loss",
                "loss_curve_available",
                "missing_loss_curve_reason_if_unavailable",
            ),
            "record_loss_curves_only_for_bounded_debug_training_without_performance_claim",
        ),
        _metric_group(
            "accuracy_curve_metrics",
            (
                "epoch",
                "train_accuracy",
                "validation_accuracy",
                "best_validation_accuracy",
                "best_validation_accuracy_epoch",
                "final_train_accuracy",
                "final_validation_accuracy",
                "accuracy_curve_available",
                "missing_accuracy_curve_reason_if_unavailable",
            ),
            "record_accuracy_curves_only_for_bounded_debug_training_without_performance_claim",
        ),
        _metric_group(
            "positive_class_metrics",
            (
                "epoch",
                "train_positive_precision_if_available",
                "train_positive_recall_if_available",
                "train_positive_f1_if_available",
                "validation_positive_precision_if_available",
                "validation_positive_recall_if_available",
                "validation_positive_f1_if_available",
                "train_balanced_accuracy_if_available",
                "validation_balanced_accuracy_if_available",
                "positive_label_rate",
                "class_imbalance_ratio",
                "missing_positive_metric_reason_if_unavailable",
            ),
            "record_positive_class_metrics_if_available_without_model_or_baseline_claim",
        ),
        _metric_group(
            "training_configuration_metrics",
            (
                "optimizer_name",
                "learning_rate",
                "learning_rate_schedule_if_available",
                "batch_size",
                "max_epochs",
                "actual_epochs",
                "early_stopping_used",
                "random_seed",
                "distance_distribution",
                "physical_error_rate_distribution",
                "rounds_distribution",
                "device_label",
                "checkpoint_policy",
                "debug_only_flag",
            ),
            "record_configuration_for_explainability_without_generalization_claim",
        ),
        _metric_group(
            "per_sample_diagnostic_export_policy",
            (
                "per_sample_logits_allowed",
                "per_sample_probabilities_allowed",
                "per_sample_targets_allowed",
                "per_sample_gt_obs_allowed",
                "per_sample_export_scope",
                "per_sample_export_artifact",
            ),
            "record_need_for_per_sample_export_but_do_not_create_per_sample_artifact_in_b96tr",
        ),
        _metric_group(
            "plot_artifact_requirements",
            (
                "bounded_retraining_loss_curve_svg",
                "bounded_retraining_accuracy_curve_svg",
                "bounded_retraining_positive_metrics_curve_svg",
                "plot_source_policy",
                "plot_language_scope",
                "plot_missing_metric_policy",
            ),
            "plots_must_be_repository_internal_descriptive_only_no_claim",
        ),
    ]


def _plot_artifact_requirements() -> dict[str, Any]:
    return {
        "required_plots": [
            {
                "artifact_path": "artifacts/plots/bounded_retraining_loss_curve.svg",
                "required_content": "train_loss_and_validation_loss",
            },
            {
                "artifact_path": "artifacts/plots/bounded_retraining_accuracy_curve.svg",
                "required_content": "train_accuracy_and_validation_accuracy",
            },
            {
                "artifact_path": "artifacts/plots/bounded_retraining_positive_metrics_curve.svg",
                "required_content": "positive_precision_recall_f1_or_balanced_accuracy_if_available",
            },
        ],
        "plot_source_policy": "generated_from_recorded_json_or_csv_diagnostics_only",
        "plot_format": "svg_text_artifact",
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "missing_metric_policy": "record_unavailable_metric_state_without_inventing_values",
    }


def _per_sample_diagnostic_export_policy() -> dict[str, Any]:
    return {
        "per_sample_logits_allowed": True,
        "per_sample_probabilities_allowed": True,
        "per_sample_targets_allowed": True,
        "per_sample_gt_obs_allowed": True,
        "per_sample_export_scope": "bounded_debug_only",
        "per_sample_export_artifact": "not_approved_in_b96tr_unless_explicitly_added_in_later_gate",
    }


def _future_allowed_actions() -> list[str]:
    return [
        "run_bounded_d3_d5_retraining_debug_only",
        "record_train_validation_loss_curves",
        "record_train_validation_accuracy_curves",
        "record_positive_class_metrics_if_available",
        "generate_approved_json_csv_svg_md_artifacts",
        "optionally_create_one_debug_only_checkpoint_if_explicitly_recorded",
        "use_torch_stim_pymatching_only_inside_controlled_b97tri_conda_env_ising_path",
        "record_missing_metrics_explicitly_without_invention",
    ]


def _future_forbidden_actions() -> list[str]:
    return [
        "run_d7_training",
        "run_d9_training",
        "run_paper_aligned_targeted_benchmark",
        "run_large_scale_production_training",
        "run_unbounded_training",
        "modify_existing_checkpoints",
        "overwrite_existing_checkpoint_artifacts",
        "parse_pdfs",
        "fetch_papers",
        "use_paper_outcome_values",
        "open_paper_comparison",
        "claim_paper_reproduction",
        "claim_repository_performance",
        "claim_model_vs_baseline_better_worse",
        "claim_statistical_significance",
        "claim_speedup_latency_throughput_advantage",
        "claim_lower_higher_ler",
        "regenerate_docs_zip",
        "modify_docs",
        "use_arbitrary_distance_grid",
        "use_arbitrary_physical_error_rate_grid",
        "use_arbitrary_epoch_count",
    ]


def get_bounded_retraining_curve_approval_metadata() -> dict[str, Any]:
    """Return fixed B96TR approval metadata without side effects."""

    return {
        "schema_version": SCHEMA_VERSION,
        "approval_policy": APPROVAL_POLICY,
        "approval_scope": APPROVAL_SCOPE,
        "retraining_scope": RETRAINING_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "paper_reproduction_scope": PAPER_REPRODUCTION_SCOPE,
        "repository_internal_only": True,
        "future_execution_policy": FUTURE_EXECUTION_POLICY,
        "future_execution_module": FUTURE_EXECUTION_MODULE,
        "future_execution_smoke": FUTURE_EXECUTION_SMOKE,
        "target_environment": TARGET_ENVIRONMENT,
        "future_docs_or_zip_changes": "forbidden",
        "future_paper_outcome_value_usage": "forbidden",
        "future_paper_comparison_policy": "closed_no_paper_result_comparison",
        "future_claim_language_policy": RESULT_LANGUAGE_SCOPE,
        "future_training_execution_allowed": "true_only_in_b97tri",
        "future_checkpoint_creation_allowed": "true_only_for_bounded_debug_checkpoint_if_explicitly_listed",
        "future_checkpoint_selection_policy": "record_best_validation_loss_and_final_epoch_without_performance_claim",
        "future_generated_artifact_paths": list(FUTURE_ARTIFACT_PATHS),
        "optional_future_checkpoint_artifact_path": OPTIONAL_CHECKPOINT_PATH,
        "expected_future_artifact_inventory_increment": {
            "without_optional_checkpoint": 7,
            "with_optional_checkpoint": 8,
        },
        "expected_future_artifact_inventory_count": {
            "without_optional_checkpoint": 53,
            "with_optional_checkpoint": 54,
        },
        "future_training_cases": _future_training_cases(),
        "future_validation_cases": _future_validation_cases(),
        "training_controls": _training_controls(),
        "future_metric_groups": _future_metric_groups(),
        "per_sample_diagnostic_export_policy": _per_sample_diagnostic_export_policy(),
        "plot_artifact_requirements": _plot_artifact_requirements(),
        "future_allowed_actions": _future_allowed_actions(),
        "future_forbidden_actions": _future_forbidden_actions(),
        "closed_claims": {
            "paper_comparison_opened": False,
            "paper_reproduction_claim_opened": False,
            "repository_performance_claim_opened": False,
            "model_vs_baseline_better_worse_claim_opened": False,
            "statistical_significance_claim_opened": False,
            "speed_latency_throughput_claim_opened": False,
            "lower_higher_ler_claim_opened": False,
        },
    }


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _require_keys(metadata: dict[str, Any], keys: tuple[str, ...]) -> None:
    missing = [key for key in keys if key not in metadata]
    if missing:
        raise ValueError(f"missing B96TR metadata keys: {missing}")


def validate_bounded_retraining_curve_approval_metadata(metadata: dict[str, Any]) -> None:
    """Validate B96TR approval metadata and fail closed on drift."""

    expected = get_bounded_retraining_curve_approval_metadata()
    _require_keys(metadata, tuple(expected))
    _require(metadata, expected, "B96TR approval metadata")
    _require(metadata["approval_policy"], APPROVAL_POLICY, "approval policy")
    _require(metadata["approval_scope"], APPROVAL_SCOPE, "approval scope")
    _require(metadata["retraining_scope"], RETRAINING_SCOPE, "retraining scope")
    _require(metadata["result_language_scope"], RESULT_LANGUAGE_SCOPE, "result language scope")
    _require(metadata["paper_comparison_scope"], PAPER_COMPARISON_SCOPE, "paper comparison scope")
    _require(metadata["paper_reproduction_scope"], PAPER_REPRODUCTION_SCOPE, "paper reproduction scope")
    _require(metadata["repository_internal_only"], True, "repository internal flag")
    _require(metadata["future_generated_artifact_paths"], list(FUTURE_ARTIFACT_PATHS), "future artifact paths")
    _require(metadata["future_training_cases"], _future_training_cases(), "future training cases")
    _require(metadata["future_validation_cases"], _future_validation_cases(), "future validation cases")
    _require(metadata["training_controls"], _training_controls(), "training controls")
    _require(metadata["future_metric_groups"], _future_metric_groups(), "future metric groups")
    _require(metadata["plot_artifact_requirements"], _plot_artifact_requirements(), "plot artifact requirements")
    _require(metadata["future_docs_or_zip_changes"], "forbidden", "docs or zip changes")
    _require(metadata["future_paper_outcome_value_usage"], "forbidden", "paper outcome value usage")
    _require(metadata["future_paper_comparison_policy"], "closed_no_paper_result_comparison", "paper policy")
    _require(metadata["future_training_execution_allowed"], "true_only_in_b97tri", "training execution gate")
    _require(
        metadata["future_checkpoint_creation_allowed"],
        "true_only_for_bounded_debug_checkpoint_if_explicitly_listed",
        "checkpoint creation gate",
    )
    for case in metadata["future_training_cases"] + metadata["future_validation_cases"]:
        if case["distance"] not in (3, 5):
            raise ValueError("B96TR only approves d=3,d=5 cases")
        if case["rounds"] != case["distance"]:
            raise ValueError("B96TR requires distance-matched rounds")
        if case["physical_error_rate"] not in (0.001, 0.003):
            raise ValueError("B96TR only approves the fixed p-grid")
    if metadata["training_controls"]["future_max_epochs"] != 10:
        raise ValueError("B96TR does not approve arbitrary epoch counts")
    if any(action not in metadata["future_forbidden_actions"] for action in _future_forbidden_actions()):
        raise ValueError("B96TR forbidden action list is incomplete")
    for value in metadata["closed_claims"].values():
        if value is not False:
            raise ValueError("B96TR claims must remain closed")


def build_bounded_retraining_curve_approval_metadata() -> dict[str, Any]:
    """Backward-compatible alias for the fixed B96TR approval metadata."""

    return copy.deepcopy(get_bounded_retraining_curve_approval_metadata())


__all__ = [
    "build_bounded_retraining_curve_approval_metadata",
    "get_bounded_retraining_curve_approval_metadata",
    "validate_bounded_retraining_curve_approval_metadata",
]
