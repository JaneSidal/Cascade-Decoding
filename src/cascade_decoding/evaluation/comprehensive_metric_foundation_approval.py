"""Controlled B92M comprehensive metric foundation approval gate."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Final


APPROVAL_POLICY: Final[str] = "controlled_b92m_comprehensive_metric_foundation_approval_gate"
SCHEMA_VERSION: Final[str] = "comprehensive_metric_foundation_approval.v1"
BATCH_ID: Final[str] = "B92M"
NEXT_BATCH: Final[str] = "B93MI"
APPROVAL_SCOPE: Final[str] = "repository_internal_metric_foundation_approval_only"
METRIC_FOUNDATION_SCOPE: Final[str] = (
    "training_threshold_calibration_qec_predecoder_paper_aligned_metric_definitions"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
PAPER_REPRODUCTION_SCOPE: Final[str] = "closed"
FUTURE_DIAGNOSTIC_POLICY: Final[str] = "controlled_b93mi_integrated_metric_foundation_diagnostics"
FUTURE_DIAGNOSTIC_MODULE: Final[str] = (
    "cascade_decoding.evaluation.integrated_metric_foundation_diagnostics"
)
FUTURE_DIAGNOSTIC_SMOKE: Final[str] = "scripts/smoke/integrated_metric_foundation_diagnostics_smoke.py"
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 8
FUTURE_EXPECTED_ARTIFACT_INVENTORY_COUNT: Final[int] = 37
FUTURE_DOCS_OR_ZIP_CHANGES: Final[str] = "forbidden"
FUTURE_PAPER_OUTCOME_VALUE_USAGE: Final[str] = "forbidden"
FUTURE_PAPER_COMPARISON_POLICY: Final[str] = "closed_no_paper_result_comparison"
FUTURE_CLAIM_LANGUAGE_POLICY: Final[str] = "descriptive_only_no_claim"
FUTURE_CHECKPOINT_POLICY: Final[str] = (
    "checkpoint_paths_are_future_diagnostic_inputs_only_no_deserialization_in_b92m"
)
FUTURE_CHECKPOINT_DESERIALIZATION: Final[str] = "allowed_only_in_b93mi_target_environment"
FUTURE_TRAINING_LOSS_AVAILABILITY_POLICY: Final[str] = (
    "record_available_training_loss_metadata_or_record_missing_metric_input_without_invention"
)
MISSING_DATA_STATUS_LABELS: Final[tuple[str, ...]] = (
    "unavailable",
    "not_applicable",
    "unsupported",
    "invalid_input",
    "not_executed",
)
FUTURE_SOURCE_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json",
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json",
    "artifacts/comparability/paper_aligned_comparison_gap_analysis.json",
    "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt",
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/diagnostics/controlled_training_loss_diagnostics.json",
    "artifacts/diagnostics/controlled_threshold_sweep_diagnostics.json",
    "artifacts/diagnostics/controlled_calibration_diagnostics.json",
    "artifacts/diagnostics/controlled_paired_outcome_diagnostics.json",
    "artifacts/diagnostics/controlled_qec_metric_diagnostics.json",
    "artifacts/diagnostics/controlled_predecoder_metric_diagnostics.json",
    "artifacts/reports/metric_foundation_diagnostic_report_draft.md",
    "artifacts/tables/metric_foundation_diagnostic_summary_table.csv",
)
FUTURE_THRESHOLD_GRID: Final[tuple[float, ...]] = (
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
FUTURE_CALIBRATION_BINS: Final[tuple[tuple[float, float], ...]] = (
    (0.0, 0.1),
    (0.1, 0.2),
    (0.2, 0.3),
    (0.3, 0.4),
    (0.4, 0.5),
    (0.5, 0.6),
    (0.6, 0.7),
    (0.7, 0.8),
    (0.8, 0.9),
    (0.9, 1.0),
)
FUTURE_ALLOWED_ACTIONS: Final[tuple[str, ...]] = (
    "read_approved_b88_b89i_b91p_artifacts",
    "load_approved_checkpoint_artifacts_in_conda_env_ising",
    "run_controlled_model_inference_for_approved_metric_cases_only",
    "run_threshold_sweep_on_approved_grid_only",
    "compute_calibration_metrics",
    "compute_paired_outcome_metrics",
    "compute_qec_candidate_metrics",
    "attempt_predecoder_metric_extraction_if_inputs_available",
    "record_unavailable_metric_inputs_explicitly",
)
FUTURE_FORBIDDEN_ACTIONS: Final[tuple[str, ...]] = (
    "run_d7_cases",
    "run_paper_aligned_targeted_benchmark_cases",
    "run_training",
    "modify_checkpoints",
    "create_new_checkpoints",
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
)


@dataclass(frozen=True)
class _FutureDiagnosticCase:
    case_id: str
    source_case_id: str
    distance: int
    physical_error_rate: float
    seed: int
    rounds: int
    shots: int = 1000
    threshold_reference: float = 0.5
    case_scope: str = "repository_internal_metric_diagnostic"

    def as_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "source_case_id": self.source_case_id,
            "distance": self.distance,
            "rounds": self.rounds,
            "physical_error_rate": self.physical_error_rate,
            "shots": self.shots,
            "seed": self.seed,
            "threshold_reference": self.threshold_reference,
            "case_scope": self.case_scope,
        }


def _future_diagnostic_cases() -> list[dict[str, Any]]:
    cases: list[_FutureDiagnosticCase] = []
    for distance in (3, 5):
        for rate_token, rate in (("p001", 0.001), ("p003", 0.003)):
            for seed in (0, 1):
                case_id = f"metric_diag_d{distance}_{rate_token}_shots1000_seed{seed}"
                source_case_id = f"larger_perf_d{distance}_{rate_token}_shots1000_seed{seed}"
                cases.append(
                    _FutureDiagnosticCase(
                        case_id=case_id,
                        source_case_id=source_case_id,
                        distance=distance,
                        rounds=distance,
                        physical_error_rate=rate,
                        seed=seed,
                    )
                )
    return [case.as_dict() for case in cases]


def _metric_group(group_id: str, required_future_fields: tuple[str, ...], policy: str) -> dict[str, Any]:
    return {
        "metric_group_id": group_id,
        "required_future_fields": list(required_future_fields),
        "policy": policy,
    }


def _future_metric_groups() -> list[dict[str, Any]]:
    return [
        _metric_group(
            "nn_training_diagnostics",
            (
                "train_loss_per_epoch",
                "validation_loss_per_epoch",
                "train_loss_per_step_if_available",
                "best_epoch",
                "final_epoch",
                "checkpoint_selection_metric",
                "optimizer_name",
                "learning_rate_schedule",
                "batch_size",
                "epoch_count",
                "step_count",
                "weight_decay_if_available",
                "gradient_norm_if_available",
                "train_distance_distribution",
                "validation_distance_distribution",
                "train_physical_error_rate_distribution",
                "validation_physical_error_rate_distribution",
                "positive_label_rate",
                "label_sparsity",
                "class_imbalance_ratio",
                "training_metric_availability_flags",
                "missing_training_metric_inputs",
            ),
            "If training-loss metadata is absent from existing checkpoints or artifacts, B93MI must record the absence explicitly and must not invent loss records.",
        ),
        _metric_group(
            "threshold_sweep_metrics",
            (
                "threshold",
                "failure_count",
                "failure_fraction",
                "match_count",
                "match_fraction",
                "prediction_disagreement_count",
                "prediction_disagreement_fraction",
                "true_positive_count",
                "true_negative_count",
                "false_positive_count",
                "false_negative_count",
                "precision",
                "recall",
                "specificity",
                "balanced_accuracy",
                "f1_score",
            ),
            "All threshold metrics are repository-internal descriptive-only/no-claim.",
        ),
        _metric_group(
            "calibration_metrics",
            (
                "output_score_count",
                "output_score_min",
                "output_score_max",
                "output_score_mean",
                "output_score_std",
                "output_histogram",
                "target0_score_distribution",
                "target1_score_distribution",
                "reliability_bin_records",
                "expected_calibration_error",
                "maximum_calibration_error",
                "brier_score",
                "negative_log_likelihood_if_stable",
                "confidence_cutoff_records",
                "acceptance_rate",
                "failure_fraction_at_acceptance_rate",
            ),
            "Calibration metrics do not establish paper comparison or performance claims.",
        ),
        _metric_group(
            "paired_baseline_outcome_metrics",
            (
                "both_correct_count",
                "both_wrong_count",
                "model_only_wrong_count",
                "baseline_only_wrong_count",
                "model_baseline_agree_correct_count",
                "model_baseline_agree_wrong_count",
                "model_baseline_disagree_model_correct_count",
                "model_baseline_disagree_baseline_correct_count",
                "paired_sample_count",
                "paired_outcome_fraction_records",
            ),
            "Paired metrics may describe model/baseline outcome categories but must not state better/worse conclusions.",
        ),
        _metric_group(
            "qec_logical_metric_candidates",
            (
                "logical_failure_count",
                "logical_match_count",
                "logical_failure_fraction",
                "logical_match_fraction",
                "wilson_interval_95",
                "bootstrap_interval_if_available",
                "block_error_rate_candidate",
                "logical_error_rate_candidate",
                "ler_per_round_candidate",
                "ler_per_cycle_candidate",
                "rounds_normalized_failure_fraction",
                "paper_comparable_metric_status",
            ),
            "LER/per-round/per-cycle fields are candidate metric records only unless a later paper-comparison protocol approves their use.",
        ),
        _metric_group(
            "predecoder_syndrome_metrics",
            (
                "input_syndrome_weight",
                "input_syndrome_density",
                "residual_syndrome_weight_if_available",
                "residual_syndrome_density_if_available",
                "syndrome_density_reduction_if_available",
                "correction_weight_by_channel_if_available",
                "residual_detector_count_if_available",
                "predecoder_metric_availability_flags",
                "missing_predecoder_metric_inputs",
            ),
            "If residual syndrome or correction tensors are unavailable, B93MI must record metric-input absence explicitly and must not invent pre-decoder metrics.",
        ),
        _metric_group(
            "predecoder_plus_global_decoder_metrics",
            (
                "raw_pymatching_failure_count_if_available",
                "predecoder_plus_pymatching_failure_count_if_available",
                "raw_pymatching_failure_fraction_if_available",
                "predecoder_plus_pymatching_failure_fraction_if_available",
                "raw_pymatching_runtime_ns_if_available",
                "predecoder_runtime_ns_if_available",
                "pymatching_after_predecoder_runtime_ns_if_available",
                "total_pipeline_runtime_ns_if_available",
                "combined_decoder_metric_availability_flags",
                "missing_combined_decoder_metric_inputs",
            ),
            "Combined decoder metrics remain repository-internal descriptive-only and are not paper-comparable unless later approved.",
        ),
        _metric_group(
            "runtime_normalization_metrics",
            (
                "elapsed_time_ns",
                "elapsed_time_per_shot_ns",
                "elapsed_time_per_round_ns",
                "elapsed_time_per_cycle_candidate_ns",
                "batch_size_if_available",
                "device_label_if_available",
                "target_environment_label",
                "runtime_metric_availability_flags",
            ),
            "Runtime metrics must not claim speedup, latency advantage, throughput advantage, or benchmark superiority.",
        ),
        _metric_group(
            "paper_aligned_metric_definitions",
            (
                "chamberland_alignment_metric_candidates",
                "gu_alignment_metric_candidates",
                "paper_metric_gap_records",
                "paper_metric_normalization_requirements",
                "paper_outcome_value_usage_status",
                "paper_comparison_status",
                "paper_reproduction_status",
            ),
            "Paper-aligned metric records are definition/alignment candidates only. No paper outcome values may be used in B92M or B93MI.",
        ),
        _metric_group(
            "b93mi_report_table_schema",
            (
                "summary_json_schema",
                "diagnostic_report_draft_schema",
                "diagnostic_summary_table_schema",
                "metric_availability_matrix_schema",
                "missing_input_records_schema",
                "provenance_records_schema",
                "no_claim_status_schema",
            ),
            "B92M approves only future B93MI repository-internal schema definitions; it creates no artifacts and opens no claims.",
        ),
    ]


def _paper_aligned_metric_candidates() -> dict[str, list[str]]:
    return {
        "chamberland_alignment_metric_candidates": [
            "syndrome_density_reduction",
            "predecoder_plus_pymatching_failure_fraction",
            "predecoder_runtime_per_round_candidate",
            "global_decoder_residual_runtime_candidate",
            "residual_syndrome_density",
        ],
        "gu_alignment_metric_candidates": [
            "logical_error_rate_candidate",
            "per_cycle_logical_error_rate_candidate",
            "distance_scaling_input_records",
            "suppression_factor_lambda_candidate",
            "calibration_reliability_records",
            "confidence_acceptance_records",
        ],
    }


def _missing_data_policy() -> dict[str, Any]:
    return {
        "required_status_labels": list(MISSING_DATA_STATUS_LABELS),
        "fabrication_policy": "never_fabricate_missing_values",
        "missing_input_record_policy": "record_missing_inputs_explicitly_with_reason",
        "status_distinction_policy": (
            "distinguish_unavailable_not_applicable_unsupported_invalid_input_not_executed_where_practical"
        ),
        "availability_flag_policy": "include_metric_availability_flags_for_each_major_group",
    }


def get_comprehensive_metric_foundation_approval_metadata() -> dict[str, Any]:
    """Return fixed B92M approval metadata without side effects."""

    return {
        "schema_version": SCHEMA_VERSION,
        "version": SCHEMA_VERSION,
        "batch_id": BATCH_ID,
        "next_batch": NEXT_BATCH,
        "approval_only": True,
        "artifacts_created": False,
        "diagnostics_executed": False,
        "checkpoint_loaded": False,
        "d7_execution_opened": False,
        "paper_comparison_opened": False,
        "paper_outcome_values_used": False,
        "training_opened": False,
        "checkpoint_modification_opened": False,
        "repository_performance_claim_opened": False,
        "model_vs_baseline_better_worse_claim_opened": False,
        "statistical_significance_claim_opened": False,
        "speed_latency_throughput_claim_opened": False,
        "lower_higher_ler_claim_opened": False,
        "approval_policy": APPROVAL_POLICY,
        "approval_scope": APPROVAL_SCOPE,
        "metric_foundation_scope": METRIC_FOUNDATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "paper_reproduction_scope": PAPER_REPRODUCTION_SCOPE,
        "repository_internal_only": True,
        "future_diagnostic_policy": FUTURE_DIAGNOSTIC_POLICY,
        "future_diagnostic_module": FUTURE_DIAGNOSTIC_MODULE,
        "future_diagnostic_smoke": FUTURE_DIAGNOSTIC_SMOKE,
        "target_environment": TARGET_ENVIRONMENT,
        "future_artifact_inventory_increment": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
        "future_expected_artifact_inventory_count": FUTURE_EXPECTED_ARTIFACT_INVENTORY_COUNT,
        "future_docs_or_zip_changes": FUTURE_DOCS_OR_ZIP_CHANGES,
        "future_paper_outcome_value_usage": FUTURE_PAPER_OUTCOME_VALUE_USAGE,
        "future_paper_comparison_policy": FUTURE_PAPER_COMPARISON_POLICY,
        "future_claim_language_policy": FUTURE_CLAIM_LANGUAGE_POLICY,
        "future_source_artifact_paths": list(FUTURE_SOURCE_ARTIFACT_PATHS),
        "future_checkpoint_policy": FUTURE_CHECKPOINT_POLICY,
        "future_checkpoint_deserialization": FUTURE_CHECKPOINT_DESERIALIZATION,
        "future_training_loss_availability_policy": FUTURE_TRAINING_LOSS_AVAILABILITY_POLICY,
        "missing_data_policy": _missing_data_policy(),
        "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "future_diagnostic_cases": _future_diagnostic_cases(),
        "future_threshold_grid": list(FUTURE_THRESHOLD_GRID),
        "future_calibration_bins": [list(bin_pair) for bin_pair in FUTURE_CALIBRATION_BINS],
        "future_metric_groups": _future_metric_groups(),
        "paper_aligned_metric_candidates": _paper_aligned_metric_candidates(),
        "future_allowed_actions": list(FUTURE_ALLOWED_ACTIONS),
        "future_forbidden_actions": list(FUTURE_FORBIDDEN_ACTIONS),
    }


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def validate_comprehensive_metric_foundation_approval_metadata(metadata: dict[str, Any]) -> None:
    """Validate B92M approval metadata and fail closed on drift."""

    expected = get_comprehensive_metric_foundation_approval_metadata()
    _require(metadata, expected, "B92M approval metadata")
    _require(metadata["schema_version"], SCHEMA_VERSION, "schema version")
    _require(metadata["version"], SCHEMA_VERSION, "version")
    _require(metadata["batch_id"], BATCH_ID, "batch id")
    _require(metadata["next_batch"], NEXT_BATCH, "next batch")
    for closed_flag in (
        "artifacts_created",
        "diagnostics_executed",
        "checkpoint_loaded",
        "d7_execution_opened",
        "paper_comparison_opened",
        "paper_outcome_values_used",
        "training_opened",
        "checkpoint_modification_opened",
        "repository_performance_claim_opened",
        "model_vs_baseline_better_worse_claim_opened",
        "statistical_significance_claim_opened",
        "speed_latency_throughput_claim_opened",
        "lower_higher_ler_claim_opened",
    ):
        _require(metadata[closed_flag], False, closed_flag)
    _require(metadata["approval_only"], True, "approval-only flag")
    _require(metadata["paper_comparison_scope"], "closed", "paper comparison scope")
    _require(metadata["paper_reproduction_scope"], "closed", "paper reproduction scope")
    _require(metadata["future_paper_outcome_value_usage"], "forbidden", "paper outcome usage")
    _require(metadata["future_docs_or_zip_changes"], "forbidden", "docs or zip changes")
    if any(path.endswith(".svg") for path in metadata["future_generated_artifact_paths"]):
        raise ValueError("B92M does not approve SVG plot artifacts")
    if len(metadata["future_generated_artifact_paths"]) != FUTURE_ARTIFACT_INVENTORY_INCREMENT:
        raise ValueError("future artifact inventory increment is not supported")
    if metadata["future_expected_artifact_inventory_count"] != 37:
        raise ValueError("future artifact inventory count is not supported")
    for case in metadata["future_diagnostic_cases"]:
        if case["distance"] == 7:
            raise ValueError("B92M must not approve d=7 diagnostic execution")
        _require(case["case_scope"], "repository_internal_metric_diagnostic", "case scope")
        _require(case["rounds"], case["distance"], "case rounds")
        _require(case["shots"], 1000, "case shots")
        _require(case["threshold_reference"], 0.5, "case threshold")
    group_ids = [group["metric_group_id"] for group in metadata["future_metric_groups"]]
    _require(
        group_ids,
        [
            "nn_training_diagnostics",
            "threshold_sweep_metrics",
            "calibration_metrics",
            "paired_baseline_outcome_metrics",
            "qec_logical_metric_candidates",
            "predecoder_syndrome_metrics",
            "predecoder_plus_global_decoder_metrics",
            "runtime_normalization_metrics",
            "paper_aligned_metric_definitions",
            "b93mi_report_table_schema",
        ],
        "future metric groups",
    )
    if len(group_ids) != len(set(group_ids)) or any(not group_id for group_id in group_ids):
        raise ValueError("future metric group ids must be unique and non-empty")
    missing_data_policy = metadata["missing_data_policy"]
    labels = set(missing_data_policy["required_status_labels"])
    missing_status_labels = sorted(set(MISSING_DATA_STATUS_LABELS) - labels)
    if missing_status_labels:
        raise ValueError(f"missing data policy labels are absent: {missing_status_labels}")
    _require(
        missing_data_policy["fabrication_policy"],
        "never_fabricate_missing_values",
        "missing data fabrication policy",
    )
    _require(
        missing_data_policy["missing_input_record_policy"],
        "record_missing_inputs_explicitly_with_reason",
        "missing input record policy",
    )
    _require(
        missing_data_policy["availability_flag_policy"],
        "include_metric_availability_flags_for_each_major_group",
        "availability flag policy",
    )
    for forbidden_action in FUTURE_FORBIDDEN_ACTIONS:
        if forbidden_action not in metadata["future_forbidden_actions"]:
            raise ValueError(f"missing forbidden future action: {forbidden_action}")
    text = repr(metadata).lower()
    for forbidden in (
        "paper_reproduction_open",
        "paper_outcome_values_allowed",
        "arbitrary_case_grid",
        "arbitrary_source_path",
        "arbitrary_output_path",
        "generic_benchmark_runner",
    ):
        if forbidden in text:
            raise ValueError(f"forbidden B92M metadata text: {forbidden}")


def build_comprehensive_metric_foundation_approval() -> dict[str, Any]:
    """Return fixed B92M approval metadata without side effects."""

    return get_comprehensive_metric_foundation_approval_metadata()


def validate_comprehensive_metric_foundation_approval(metadata: dict[str, Any]) -> None:
    """Validate fixed B92M approval metadata."""

    validate_comprehensive_metric_foundation_approval_metadata(metadata)


__all__ = [
    "build_comprehensive_metric_foundation_approval",
    "get_comprehensive_metric_foundation_approval_metadata",
    "validate_comprehensive_metric_foundation_approval",
    "validate_comprehensive_metric_foundation_approval_metadata",
]
