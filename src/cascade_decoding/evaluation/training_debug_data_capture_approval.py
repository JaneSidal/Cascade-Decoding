"""Controlled B94T training/debug data-capture approval gate."""

from __future__ import annotations

from typing import Any, Final


SCHEMA_VERSION: Final[str] = "training_debug_data_capture_approval.v1"
BATCH_ID: Final[str] = "B94T"
NEXT_BATCH: Final[str] = "B95TI"
RESULT_LANGUAGE_SCOPE: Final[str] = "repository-internal descriptive-only/no-claim"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
FUTURE_THRESHOLD_GRID: Final[tuple[float, ...]] = tuple(
    round(value / 100, 2) for value in range(5, 100, 5)
)
MISSING_DATA_STATUS_LABELS: Final[tuple[str, ...]] = (
    "available",
    "unavailable",
    "not_applicable",
    "unsupported",
    "invalid_input",
    "not_executed",
)
FUTURE_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/diagnostics/controlled_training_debug_summary.json",
    "artifacts/diagnostics/controlled_training_history_availability.json",
    "artifacts/diagnostics/controlled_score_target_capture_diagnostics.json",
    "artifacts/diagnostics/controlled_threshold_readiness_diagnostics.json",
    "artifacts/diagnostics/controlled_calibration_readiness_diagnostics.json",
    "artifacts/diagnostics/controlled_confidence_readiness_diagnostics.json",
    "artifacts/reports/training_debug_diagnostic_report_draft.md",
    "artifacts/tables/training_debug_diagnostic_summary_table.csv",
)
FUTURE_ALLOWED_ACTIONS: Final[tuple[str, ...]] = (
    "implement_training_debug_instrumentation_utilities",
    "implement_existing_training_log_history_parsers",
    "extract_existing_training_metadata_if_available",
    "record_unavailable_training_metadata_with_reason",
    "define_future_training_logging_schemas",
    "run_controlled_score_target_capture_for_existing_d3_d5_cases_if_safe",
    "read_existing_checkpoint_for_controlled_score_capture_if_safe_and_recorded",
    "record_checkpoint_loading_unavailable_with_reason_if_unsafe",
    "capture_threshold_grid_ready_score_target_records_if_available",
    "capture_calibration_ready_score_target_records_if_available",
    "capture_confidence_postselection_candidate_inputs_if_available",
    "record_label_distribution_availability",
    "verify_same_sample_pairing_key_readiness",
    "generate_b95ti_no_claim_artifacts_only_if_explicitly_approved",
)
FUTURE_FORBIDDEN_ACTIONS: Final[tuple[str, ...]] = (
    "run_d7_cases",
    "run_paper_comparison",
    "use_paper_outcome_values",
    "run_training",
    "fine_tune_model",
    "modify_checkpoints",
    "create_new_checkpoints",
    "claim_repository_performance",
    "claim_model_vs_baseline_better_worse",
    "claim_statistical_significance",
    "claim_speedup_latency_throughput",
    "claim_lower_higher_ler",
    "claim_paper_reproduction",
    "claim_paper_comparable_result",
    "compare_repository_values_against_paper_values",
)


def _approval_group(
    group_id: str,
    description: str,
    approved_fields: tuple[str, ...],
    safety_requirements: tuple[str, ...],
    missing_data_behavior: str,
) -> dict[str, Any]:
    return {
        "group_id": group_id,
        "description": description,
        "approved_fields": list(approved_fields),
        "safety_requirements": list(safety_requirements),
        "missing_data_behavior": missing_data_behavior,
    }


def _approval_groups() -> list[dict[str, Any]]:
    return [
        _approval_group(
            "training_history_availability",
            "Approve B95TI to read existing training logs/history only.",
            (
                "train_loss_per_epoch",
                "validation_loss_per_epoch",
                "train_loss_per_step_if_available",
                "final_epoch",
                "epoch_count",
                "step_count",
                "missing_training_history_inputs",
                "training_history_availability_flags",
            ),
            (
                "no_training",
                "no_fine_tuning",
                "no_fabricated_loss_values",
            ),
            "unavailable-with-reason if logs are absent",
        ),
        _approval_group(
            "checkpoint_metadata_availability",
            "Approve B95TI to inspect existing checkpoint metadata only when safe.",
            (
                "checkpoint_path_if_available",
                "checkpoint_identifier_if_available",
                "checkpoint_selection_metric",
                "best_epoch",
                "optimizer_name",
                "learning_rate_schedule",
                "batch_size",
                "weight_decay_if_available",
                "gradient_norm_if_available",
                "checkpoint_metadata_availability_flags",
                "missing_checkpoint_metadata_inputs",
            ),
            (
                "b94t_loads_no_checkpoints",
                "b95ti_checkpoint_read_or_load_only_if_safe_and_recorded",
                "no_checkpoint_modification",
                "no_checkpoint_creation",
            ),
            "unavailable-with-reason if checkpoint metadata is absent or unsafe",
        ),
        _approval_group(
            "future_training_logging_schema",
            "Approve schema definitions for future training runs.",
            (
                "loss_history_schema",
                "validation_history_schema",
                "checkpoint_selection_schema",
                "score_output_schema",
                "target_output_schema",
                "provenance_schema",
                "threshold_readiness_schema",
                "calibration_readiness_schema",
            ),
            (
                "schema_only_in_b94t",
                "no_training",
                "no_artifact_creation_in_b94t",
            ),
            "schema readiness only",
        ),
        _approval_group(
            "score_target_capture_readiness",
            "Approve B95TI score/target capture for existing d=3,d=5 controlled cases only, if safe.",
            (
                "raw_score_if_available",
                "logit_if_available",
                "probability_if_available",
                "target",
                "prediction_at_threshold_0_5",
                "case_key",
                "sample_key_if_available",
                "distance",
                "rounds",
                "physical_error_rate",
                "shots",
                "seed",
                "score_target_capture_availability_flags",
                "missing_score_target_inputs",
            ),
            (
                "existing_d3_d5_only",
                "no_d7",
                "no_paper_comparison",
                "no_performance_claim",
                "no_fabricated_score_or_probability_values",
            ),
            "unavailable-with-reason if score/target capture is unsafe or unavailable",
        ),
        _approval_group(
            "threshold_sweep_readiness",
            "Approve B95TI threshold-ready records if scores/targets are available.",
            (
                "threshold_grid",
                "score_target_record_count",
                "threshold_ready",
                "missing_threshold_inputs",
                "threshold_readiness_flags",
            ),
            (
                "readiness_candidate_only",
                "no_best_threshold_performance_claim",
                "no_test_set_optimization_claim",
            ),
            "unavailable-with-reason if scores or targets are absent",
        ),
        _approval_group(
            "calibration_readiness",
            "Approve B95TI calibration-ready records if probabilities/targets are available.",
            (
                "probability_record_count",
                "target_record_count",
                "reliability_bin_schema",
                "ece_ready",
                "mce_ready",
                "brier_ready",
                "nll_ready_if_stable",
                "missing_calibration_inputs",
                "calibration_readiness_flags",
            ),
            (
                "candidate_diagnostics_only",
                "no_operational_superiority_claim",
                "no_lower_higher_ler_claim",
            ),
            "unavailable-with-reason if probabilities or targets are absent",
        ),
        _approval_group(
            "confidence_postselection_readiness",
            "Approve B95TI confidence/post-selection candidate inputs.",
            (
                "confidence_score_if_available",
                "confidence_cutoff_grid",
                "acceptance_rate_candidate_inputs",
                "failure_fraction_at_acceptance_candidate_inputs",
                "confidence_readiness_flags",
                "missing_confidence_inputs",
            ),
            (
                "no_operational_superiority_claim",
                "no_paper_comparison",
                "no_lower_higher_ler_claim",
            ),
            "unavailable-with-reason if confidence scores are absent",
        ),
        _approval_group(
            "label_distribution_diagnostics",
            "Approve B95TI label distribution availability records.",
            (
                "positive_label_rate",
                "label_sparsity",
                "class_imbalance_ratio",
                "train_distance_distribution",
                "validation_distance_distribution",
                "train_physical_error_rate_distribution",
                "validation_physical_error_rate_distribution",
                "label_distribution_availability_flags",
                "missing_label_distribution_inputs",
            ),
            (
                "descriptive_only",
                "no_training_claim",
                "no_performance_claim",
            ),
            "unavailable-with-reason if label distribution records are absent",
        ),
        _approval_group(
            "same_sample_pairing_key_readiness",
            "Approve B95TI same-sample pairing key readiness checks.",
            (
                "case_key_fields",
                "sample_key_fields_if_available",
                "model_record_key",
                "baseline_record_key",
                "pairing_key_availability_flags",
                "missing_pairing_key_inputs",
            ),
            (
                "same_sample_only",
                "no_better_worse_conclusion",
                "no_statistical_significance_claim",
            ),
            "unavailable-with-reason if pairing keys are absent",
        ),
        _approval_group(
            "b95ti_artifact_schema",
            "Approve future B95TI artifact schemas only.",
            (
                "controlled_training_debug_summary_schema",
                "controlled_training_history_availability_schema",
                "controlled_score_target_capture_schema",
                "controlled_threshold_readiness_schema",
                "controlled_calibration_readiness_schema",
                "controlled_confidence_readiness_schema",
                "training_debug_report_draft_schema",
                "training_debug_summary_table_schema",
            ),
            (
                "b94t_creates_no_artifacts",
                "b95ti_artifacts_remain_untracked_unless_explicitly_instructed",
                "neutral_descriptive_language_only",
            ),
            "future schema approval only",
        ),
    ]


def _missing_data_policy() -> dict[str, Any]:
    return {
        "status_labels": list(MISSING_DATA_STATUS_LABELS),
        "fabrication_policy": "never_fabricate_missing_values",
        "missing_input_record_policy": "record_missing_inputs_explicitly_with_reason",
        "status_distinction_policy": (
            "distinguish_unavailable_not_applicable_unsupported_invalid_input_not_executed_where_practical"
        ),
        "availability_flag_policy": "include_metric_or_readiness_availability_flags_for_every_major_group",
    }


def build_training_debug_data_capture_approval() -> dict[str, Any]:
    """Return fixed B94T approval metadata without side effects."""

    return {
        "schema_version": SCHEMA_VERSION,
        "version": SCHEMA_VERSION,
        "batch_id": BATCH_ID,
        "next_batch": NEXT_BATCH,
        "approval_only": True,
        "artifacts_created": False,
        "diagnostics_executed": False,
        "checkpoint_loaded": False,
        "training_opened": False,
        "fine_tuning_opened": False,
        "checkpoint_modification_opened": False,
        "checkpoint_created": False,
        "d7_execution_opened": False,
        "paper_comparison_opened": False,
        "paper_outcome_values_used": False,
        "paper_reproduction_claim_opened": False,
        "repository_performance_claim_opened": False,
        "model_vs_baseline_better_worse_claim_opened": False,
        "statistical_significance_claim_opened": False,
        "speed_latency_throughput_claim_opened": False,
        "lower_higher_ler_claim_opened": False,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "future_scope": "controlled_training_debug_instrumentation_and_score_target_capture_readiness",
        "future_allowed_actions": list(FUTURE_ALLOWED_ACTIONS),
        "future_forbidden_actions": list(FUTURE_FORBIDDEN_ACTIONS),
        "future_artifact_paths": list(FUTURE_ARTIFACT_PATHS),
        "future_artifact_policy": "future_b95ti_artifacts_only_b94t_creates_none",
        "future_case_scope": {
            "allowed_distances": [3, 5],
            "forbidden_distances": [7],
            "paper_target_cases_allowed": False,
            "existing_approved_cases_only": True,
        },
        "threshold_grid": list(FUTURE_THRESHOLD_GRID),
        "approval_groups": _approval_groups(),
        "missing_data_policy": _missing_data_policy(),
        "claim_language_policy": {
            "allowed_official_wording": [
                "repository-internal descriptive-only/no-claim",
                "paper comparison remains closed",
                "model-vs-baseline better/worse conclusion remains closed",
                "training/debug data-capture approval only",
                "metric unavailable with reason",
                "score/target capture readiness only",
                "threshold/calibration readiness only",
            ],
            "forbidden_official_conclusions": [
                "model is worse",
                "baseline is better",
                "performance regression",
                "outperforms",
                "speedup",
                "latency improvement",
                "throughput improvement",
                "statistical significance",
                "lower LER",
                "higher LER",
                "paper reproduction",
                "paper-comparable result",
                "training improved performance",
                "calibration improved performance",
            ],
        },
    }


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def validate_training_debug_data_capture_approval(metadata: dict[str, Any]) -> None:
    """Validate B94T approval metadata and fail closed on drift."""

    expected = build_training_debug_data_capture_approval()
    _require(metadata, expected, "B94T approval metadata")
    _require(metadata["schema_version"], SCHEMA_VERSION, "schema version")
    _require(metadata["version"], SCHEMA_VERSION, "version")
    _require(metadata["batch_id"], BATCH_ID, "batch id")
    _require(metadata["next_batch"], NEXT_BATCH, "next batch")
    _require(metadata["approval_only"], True, "approval-only flag")
    for closed_flag in (
        "artifacts_created",
        "diagnostics_executed",
        "checkpoint_loaded",
        "training_opened",
        "fine_tuning_opened",
        "checkpoint_modification_opened",
        "checkpoint_created",
        "d7_execution_opened",
        "paper_comparison_opened",
        "paper_outcome_values_used",
        "paper_reproduction_claim_opened",
        "repository_performance_claim_opened",
        "model_vs_baseline_better_worse_claim_opened",
        "statistical_significance_claim_opened",
        "speed_latency_throughput_claim_opened",
        "lower_higher_ler_claim_opened",
    ):
        _require(metadata[closed_flag], False, closed_flag)
    group_ids = [group["group_id"] for group in metadata["approval_groups"]]
    _require(
        group_ids,
        [
            "training_history_availability",
            "checkpoint_metadata_availability",
            "future_training_logging_schema",
            "score_target_capture_readiness",
            "threshold_sweep_readiness",
            "calibration_readiness",
            "confidence_postselection_readiness",
            "label_distribution_diagnostics",
            "same_sample_pairing_key_readiness",
            "b95ti_artifact_schema",
        ],
        "approval groups",
    )
    if len(group_ids) != len(set(group_ids)) or any(not group_id for group_id in group_ids):
        raise ValueError("approval group ids must be unique and non-empty")
    labels = set(metadata["missing_data_policy"]["status_labels"])
    missing_labels = sorted(set(MISSING_DATA_STATUS_LABELS) - labels)
    if missing_labels:
        raise ValueError(f"missing data status labels are absent: {missing_labels}")
    _require(metadata["future_artifact_policy"], "future_b95ti_artifacts_only_b94t_creates_none", "artifact policy")
    _require(len(metadata["future_artifact_paths"]), len(FUTURE_ARTIFACT_PATHS), "future artifact path count")
    for forbidden in FUTURE_FORBIDDEN_ACTIONS:
        if forbidden not in metadata["future_forbidden_actions"]:
            raise ValueError(f"missing forbidden future action: {forbidden}")
    for allowed in FUTURE_ALLOWED_ACTIONS:
        if allowed not in metadata["future_allowed_actions"]:
            raise ValueError(f"missing allowed future action: {allowed}")
    _require(metadata["threshold_grid"], list(FUTURE_THRESHOLD_GRID), "threshold grid")
    _require(metadata["paper_comparison_scope"], "closed", "paper comparison scope")


__all__ = [
    "build_training_debug_data_capture_approval",
    "validate_training_debug_data_capture_approval",
]
