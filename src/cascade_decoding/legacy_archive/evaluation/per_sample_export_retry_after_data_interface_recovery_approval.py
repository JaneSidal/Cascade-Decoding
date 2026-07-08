"""B110PSX approval gate for retrying per-sample export after recovery."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b110psx_per_sample_export_retry_after_data_interface_recovery_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_per_sample_export_retry_after_recovery_approval_only"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b111psxi_per_sample_export_retry_after_data_interface_recovery_execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_per_sample_export_retry_after_data_interface_recovery"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_per_sample_export_retry_after_data_interface_recovery_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
TARGET_ENVIRONMENT: Final[str] = "controlled_bounded_per_sample_export_retry"
SOURCE_RECOVERY_POLICY: Final[str] = (
    "controlled_b109dii_data_interface_recovery_implementation"
)
SOURCE_RECOVERY_AUDIT: Final[str] = "Audit-086DII-R2"
SOURCE_RECOVERY_COMMIT: Final[str] = "28e008f35873f9a149f41186949db7d533b628d1"

SOURCE_RECOVERY_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json",
    "artifacts/reports/data_interface_recovery_implementation_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json",
    "artifacts/reports/data_interface_recovery_implementation_report.md",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_result_interpretation.json",
    "artifacts/reports/per_sample_export_data_interface_recovery_plan.md",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json",
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json",
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json",
)
FUTURE_CHECKPOINT_EXISTENCE_AND_LOAD_INPUT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
PROHIBITED_FUTURE_CHECKPOINT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json",
    "artifacts/tables/per_sample_export_retry_availability_table.csv",
    "artifacts/reports/per_sample_export_retry_after_recovery_report.md",
)
APPROVED_DISTANCES: Final[tuple[int, ...]] = (3, 5)
APPROVED_PHYSICAL_ERROR_PROBABILITIES: Final[tuple[float, ...]] = (0.001, 0.003)
APPROVED_SHOTS_PER_CASE: Final[int] = 1000
APPROVED_SEEDS: Final[tuple[int, ...]] = (0, 1)
APPROVED_CASE_IDS: Final[tuple[str, ...]] = (
    "d3_p001_shots1000_seed0",
    "d3_p001_shots1000_seed1",
    "d3_p003_shots1000_seed0",
    "d3_p003_shots1000_seed1",
    "d5_p001_shots1000_seed0",
    "d5_p001_shots1000_seed1",
    "d5_p003_shots1000_seed0",
    "d5_p003_shots1000_seed1",
)
PER_SAMPLE_RECORD_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "sample_index",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "model_score_available",
    "model_logit_if_available",
    "model_probability_if_available",
    "model_raw_score_if_available",
    "target_available",
    "target_value_if_available",
    "gt_obs_if_available",
    "model_prediction_available",
    "model_prediction_if_available",
    "reference_threshold",
    "model_match_gt_if_available",
    "model_failure_flag_if_available",
    "baseline_context_available",
    "baseline_prediction_if_available",
    "baseline_match_gt_if_available",
    "baseline_failure_flag_if_available",
    "model_baseline_agree_if_available",
    "model_baseline_disagree_if_available",
    "unavailable_field_reasons",
)
PER_CASE_UNAVAILABLE_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "attempted_after_data_interface_recovery",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_field_reasons",
    "next_debug_recommendation",
)
CLOSED_CLAIM_FLAGS: Final[tuple[str, ...]] = (
    "future_metric_claim_allowed",
    "future_repository_performance_claim_allowed",
    "future_model_vs_baseline_better_worse_claim_allowed",
    "future_statistical_significance_claim_allowed",
    "future_speedup_latency_throughput_claim_allowed",
    "future_lower_higher_ler_claim_allowed",
    "future_threshold_optimization_success_claim_allowed",
    "future_production_threshold_selection_claim_allowed",
)


@dataclass(frozen=True)
class ApprovedRetryCase:
    """Bounded case approved for future B111PSXI retry."""

    case_id: str
    distance: int
    physical_error_probability: float
    shots: int
    seed: int

    def as_dict(self) -> dict[str, int | float | str]:
        return {
            "case_id": self.case_id,
            "distance": self.distance,
            "physical_error_probability": self.physical_error_probability,
            "shots": self.shots,
            "seed": self.seed,
        }


def get_per_sample_export_retry_after_data_interface_recovery_approval_metadata() -> dict[str, Any]:
    """Return fixed B110PSX approval metadata without side effects."""

    metadata: dict[str, Any] = {
        "approval_policy": APPROVAL_POLICY,
        "approval_scope": APPROVAL_SCOPE,
        "future_execution_policy": FUTURE_EXECUTION_POLICY,
        "future_execution_module": FUTURE_EXECUTION_MODULE,
        "future_execution_smoke": FUTURE_EXECUTION_SMOKE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "target_environment": TARGET_ENVIRONMENT,
        "source_recovery_policy": SOURCE_RECOVERY_POLICY,
        "source_recovery_audit": SOURCE_RECOVERY_AUDIT,
        "source_recovery_commit": SOURCE_RECOVERY_COMMIT,
        "source_recovery_artifacts": list(SOURCE_RECOVERY_ARTIFACTS),
        "future_docs_or_zip_changes": "forbidden",
        "future_d7_execution_allowed": False,
        "future_threshold_sweep_execution_allowed": False,
        "future_calibration_execution_allowed": False,
        "future_training_or_retraining_allowed": False,
        "future_benchmark_or_evaluation_allowed": False,
        "future_timing_or_performance_measurement_allowed": False,
        "future_paper_comparison_allowed": False,
        "future_metric_claim_allowed": False,
        "future_repository_performance_claim_allowed": False,
        "future_model_vs_baseline_better_worse_claim_allowed": False,
        "future_statistical_significance_claim_allowed": False,
        "future_speedup_latency_throughput_claim_allowed": False,
        "future_lower_higher_ler_claim_allowed": False,
        "future_threshold_optimization_success_claim_allowed": False,
        "future_production_threshold_selection_claim_allowed": False,
        "future_checkpoint_presence_check_allowed": True,
        "future_checkpoint_loading_allowed": "true_only_for_approved_bounded_checkpoint",
        "future_checkpoint_deserialization_allowed": (
            "true_only_for_approved_bounded_checkpoint"
        ),
        "future_model_inference_allowed": "true_only_for_approved_bounded_cases",
        "future_stim_sampling_allowed": (
            "true_only_for_approved_bounded_cases_if_needed_for_target_generation"
        ),
        "future_pymatching_baseline_allowed": (
            "true_only_for_same_sample_baseline_context_if_available"
        ),
        "future_torch_execution_allowed": (
            "true_only_for_model_loading_and_inference_in_b111psxi"
        ),
        "future_model_behavior_change_allowed": False,
        "future_checkpoint_artifact_creation_allowed": False,
        "future_raw_tensor_export_allowed": False,
        "future_full_raw_syndrome_tensor_export_allowed": False,
        "future_paper_outcome_value_usage_allowed": False,
        "future_arbitrary_case_configuration_allowed": False,
        "future_arbitrary_source_paths_allowed": False,
        "future_arbitrary_output_paths_allowed": False,
        "future_arbitrary_checkpoint_paths_allowed": False,
        "future_arbitrary_artifact_paths_allowed": False,
        "future_materialization_attempts": [
            "model_score_logit_probability_records",
            "target_gt_obs_records",
            "model_prediction_records_at_diagnostic_reference_threshold",
            "same_sample_baseline_context_records_if_available",
            "downstream_readiness_records",
        ],
        "future_unavailable_state_required_if_materialization_fails": True,
        "approved_case_scope": _approved_case_scope(),
        "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "future_checkpoint_input": FUTURE_CHECKPOINT_EXISTENCE_AND_LOAD_INPUT,
        "prohibited_future_checkpoint_inputs": list(PROHIBITED_FUTURE_CHECKPOINT_INPUTS),
        "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "expected_future_artifact_inventory_increment": 4,
        "current_artifact_inventory_count": 71,
        "expected_future_artifact_inventory_count": 75,
        "future_output_schema": {
            "available_mode": {
                "export_record_mode": "per_sample_records_available",
                "required_fields": list(PER_SAMPLE_RECORD_FIELDS),
            },
            "unavailable_mode": {
                "export_record_mode": "per_case_unavailable_records_after_recovery",
                "required_fields": list(PER_CASE_UNAVAILABLE_FIELDS),
            },
            "unavailable_field_reasons_type": "list[dict]",
            "value_invention_policy": "forbidden",
        },
    }
    return copy.deepcopy(metadata)


def validate_per_sample_export_retry_after_data_interface_recovery_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B110PSX metadata, failing closed on drift."""

    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a dictionary")
    expected = get_per_sample_export_retry_after_data_interface_recovery_approval_metadata()
    for key, expected_value in expected.items():
        if metadata.get(key) != expected_value:
            raise ValueError(f"{key} differs from approved B110PSX policy")
    _validate_closed_boundaries(metadata)
    _validate_case_scope(metadata["approved_case_scope"])
    _validate_future_output_schema(metadata["future_output_schema"])


def _approved_cases() -> tuple[ApprovedRetryCase, ...]:
    return (
        ApprovedRetryCase("d3_p001_shots1000_seed0", 3, 0.001, 1000, 0),
        ApprovedRetryCase("d3_p001_shots1000_seed1", 3, 0.001, 1000, 1),
        ApprovedRetryCase("d3_p003_shots1000_seed0", 3, 0.003, 1000, 0),
        ApprovedRetryCase("d3_p003_shots1000_seed1", 3, 0.003, 1000, 1),
        ApprovedRetryCase("d5_p001_shots1000_seed0", 5, 0.001, 1000, 0),
        ApprovedRetryCase("d5_p001_shots1000_seed1", 5, 0.001, 1000, 1),
        ApprovedRetryCase("d5_p003_shots1000_seed0", 5, 0.003, 1000, 0),
        ApprovedRetryCase("d5_p003_shots1000_seed1", 5, 0.003, 1000, 1),
    )


def _approved_case_scope() -> dict[str, Any]:
    return {
        "approved_cases": [case.as_dict() for case in _approved_cases()],
        "allowed_distances": list(APPROVED_DISTANCES),
        "allowed_physical_error_probabilities": list(
            APPROVED_PHYSICAL_ERROR_PROBABILITIES
        ),
        "allowed_shots_per_case": APPROVED_SHOTS_PER_CASE,
        "allowed_seeds": list(APPROVED_SEEDS),
        "total_approved_cases": 8,
        "maximum_approved_total_per_sample_records": 8000,
        "d7_cases_allowed": False,
        "paper_aligned_cases_allowed": False,
    }


def _validate_closed_boundaries(metadata: dict[str, Any]) -> None:
    false_fields = (
        "future_d7_execution_allowed",
        "future_threshold_sweep_execution_allowed",
        "future_calibration_execution_allowed",
        "future_training_or_retraining_allowed",
        "future_benchmark_or_evaluation_allowed",
        "future_timing_or_performance_measurement_allowed",
        "future_paper_comparison_allowed",
        "future_model_behavior_change_allowed",
        "future_checkpoint_artifact_creation_allowed",
        "future_raw_tensor_export_allowed",
        "future_full_raw_syndrome_tensor_export_allowed",
        "future_paper_outcome_value_usage_allowed",
        "future_arbitrary_case_configuration_allowed",
        "future_arbitrary_source_paths_allowed",
        "future_arbitrary_output_paths_allowed",
        "future_arbitrary_checkpoint_paths_allowed",
        "future_arbitrary_artifact_paths_allowed",
    ) + CLOSED_CLAIM_FLAGS
    for field in false_fields:
        if metadata.get(field) is not False:
            raise ValueError(f"{field} must remain false")
    if metadata.get("paper_comparison_scope") != "closed":
        raise ValueError("paper comparison scope must remain closed")
    if metadata.get("paper_reproduction_scope") != "closed":
        raise ValueError("paper reproduction scope must remain closed")
    if metadata.get("paper_outcome_value_usage") != "forbidden":
        raise ValueError("paper outcome value usage must remain forbidden")


def _validate_case_scope(scope: dict[str, Any]) -> None:
    if not isinstance(scope, dict):
        raise ValueError("case scope must be a dictionary")
    case_ids = tuple(case["case_id"] for case in scope.get("approved_cases", ()))
    if case_ids != APPROVED_CASE_IDS:
        raise ValueError("approved case IDs differ from B110PSX policy")
    if tuple(scope.get("allowed_distances", ())) != APPROVED_DISTANCES:
        raise ValueError("approved distances differ from B110PSX policy")
    if tuple(scope.get("allowed_physical_error_probabilities", ())) != (
        APPROVED_PHYSICAL_ERROR_PROBABILITIES
    ):
        raise ValueError("approved physical error probabilities differ")
    if scope.get("allowed_shots_per_case") != APPROVED_SHOTS_PER_CASE:
        raise ValueError("approved shots differ from B110PSX policy")
    if tuple(scope.get("allowed_seeds", ())) != APPROVED_SEEDS:
        raise ValueError("approved seeds differ from B110PSX policy")
    if scope.get("total_approved_cases") != 8:
        raise ValueError("total approved cases must be 8")
    if scope.get("maximum_approved_total_per_sample_records") != 8000:
        raise ValueError("maximum per-sample records must be 8000")
    if scope.get("d7_cases_allowed") is not False:
        raise ValueError("d=7 must remain disallowed")
    if scope.get("paper_aligned_cases_allowed") is not False:
        raise ValueError("paper-aligned cases must remain disallowed")


def _validate_future_output_schema(schema: dict[str, Any]) -> None:
    if not isinstance(schema, dict):
        raise ValueError("future output schema must be a dictionary")
    available = schema.get("available_mode")
    unavailable = schema.get("unavailable_mode")
    if not isinstance(available, dict) or not isinstance(unavailable, dict):
        raise ValueError("future output modes must be dictionaries")
    if available.get("export_record_mode") != "per_sample_records_available":
        raise ValueError("available export mode differs")
    if tuple(available.get("required_fields", ())) != PER_SAMPLE_RECORD_FIELDS:
        raise ValueError("available record fields differ")
    if (
        unavailable.get("export_record_mode")
        != "per_case_unavailable_records_after_recovery"
    ):
        raise ValueError("unavailable export mode differs")
    if tuple(unavailable.get("required_fields", ())) != PER_CASE_UNAVAILABLE_FIELDS:
        raise ValueError("unavailable record fields differ")
    if schema.get("unavailable_field_reasons_type") != "list[dict]":
        raise ValueError("unavailability reasons must be list[dict]")
    if schema.get("value_invention_policy") != "forbidden":
        raise ValueError("value invention must remain forbidden")


__all__ = [
    "get_per_sample_export_retry_after_data_interface_recovery_approval_metadata",
    "validate_per_sample_export_retry_after_data_interface_recovery_approval_metadata",
]
