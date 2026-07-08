"""B116PSXRR approval gate for post-repair per-sample export retry."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b116psxrr_post_repair_per_sample_export_retry_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_post_repair_per_sample_export_retry_approval_only"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b117psxri_post_repair_per_sample_export_retry_execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_post_repair_per_sample_export_retry"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_post_repair_per_sample_export_retry_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b115psxri_targeted_interface_repair_implementation"
)
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-092PSXRI"
SOURCE_REPAIR_COMMIT: Final[str] = "d329c191bd63ec0e73d6c79ef5471a031296142d"
SOURCE_REPAIR_CLAIM_BOUNDARY: Final[str] = (
    "pipeline_correctness_only_weakly_trained_debug_checkpoint_no_performance_claim"
)
SOURCE_RETRY_PRIOR_MODE: Final[str] = "per_case_unavailable_records_after_recovery"
SOURCE_REPAIR_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json",
    "artifacts/reports/targeted_interface_repair_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = SOURCE_REPAIR_ARTIFACTS + (
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_unavailable_diagnosis.json",
    "artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv",
    "artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md",
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json",
    "artifacts/reports/data_interface_recovery_implementation_report.md",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json",
    "artifacts/tables/per_sample_export_retry_availability_table.csv",
    "artifacts/reports/per_sample_export_retry_after_recovery_report.md",
)
FUTURE_CHECKPOINT_INPUT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
PROHIBITED_FUTURE_CHECKPOINT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json",
    "artifacts/tables/post_repair_per_sample_export_availability_table.csv",
    "artifacts/reports/post_repair_per_sample_export_report.md",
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
    "export_record_mode",
    "case_id",
    "sample_index",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "pipeline_correctness_only",
    "weak_checkpoint_context",
    "same_sample_alignment_protocol",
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
    "export_record_mode",
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "attempted_after_targeted_interface_repair",
    "pipeline_correctness_only",
    "weak_checkpoint_context",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_field_reasons",
    "next_debug_recommendation",
)
TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "export_record_mode",
    "record_count",
    "pipeline_correctness_only",
    "weak_checkpoint_context",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "downstream_threshold_ready",
    "downstream_confusion_ready",
    "downstream_calibration_ready",
    "downstream_paired_ready",
    "unavailable_reason_count",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_model_accuracy_claim",
    "no_checkpoint_performance_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
    "no_raw_tensor_export_claim",
)
CLOSED_CLAIM_FLAGS: Final[tuple[str, ...]] = (
    "future_metric_claim_allowed",
    "future_repository_performance_claim_allowed",
    "future_model_vs_baseline_better_worse_claim_allowed",
    "future_model_accuracy_claim_allowed",
    "future_checkpoint_performance_claim_allowed",
    "future_statistical_significance_claim_allowed",
    "future_speedup_latency_throughput_claim_allowed",
    "future_lower_higher_ler_claim_allowed",
    "future_threshold_optimization_success_claim_allowed",
    "future_production_threshold_selection_claim_allowed",
)


@dataclass(frozen=True)
class ApprovedPostRepairRetryCase:
    """Bounded case approved for the future B117PSXRI retry."""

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


def get_post_repair_per_sample_export_retry_approval_metadata() -> dict[str, Any]:
    """Return fixed B116PSXRR approval metadata without side effects."""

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
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_artifacts": list(SOURCE_REPAIR_ARTIFACTS),
        "source_repair_claim_boundary": SOURCE_REPAIR_CLAIM_BOUNDARY,
        "source_retry_prior_mode": SOURCE_RETRY_PRIOR_MODE,
        "future_docs_or_zip_changes": "forbidden",
        "future_retry_scope": (
            "controlled_bounded_post_repair_per_sample_record_materialization_retry"
        ),
        "future_checkpoint_presence_check_allowed": True,
        "future_checkpoint_loading_allowed": "true_only_for_approved_bounded_checkpoint",
        "future_checkpoint_deserialization_allowed": (
            "true_only_for_approved_bounded_checkpoint"
        ),
        "future_model_inference_allowed": "true_only_for_approved_bounded_cases",
        "future_stim_execution_allowed": (
            "true_only_for_approved_bounded_cases_with_fixed_seed_same_sample_protocol"
        ),
        "future_pymatching_execution_allowed": (
            "true_only_for_same_sample_baseline_context_if_available"
        ),
        "future_torch_execution_allowed": (
            "true_only_for_model_loading_and_inference_in_b117psxri"
        ),
        "future_per_sample_export_allowed": (
            "true_only_for_approved_post_repair_retry_execution"
        ),
        "future_threshold_sweep_execution_allowed": False,
        "future_calibration_execution_allowed": False,
        "future_training_or_retraining_allowed": False,
        "future_benchmark_or_evaluation_allowed": False,
        "future_timing_or_performance_measurement_allowed": False,
        "future_d7_execution_allowed": False,
        "future_paper_comparison_allowed": False,
        "future_metric_claim_allowed": False,
        "future_repository_performance_claim_allowed": False,
        "future_model_vs_baseline_better_worse_claim_allowed": False,
        "future_model_accuracy_claim_allowed": False,
        "future_checkpoint_performance_claim_allowed": False,
        "future_statistical_significance_claim_allowed": False,
        "future_speedup_latency_throughput_claim_allowed": False,
        "future_lower_higher_ler_claim_allowed": False,
        "future_threshold_optimization_success_claim_allowed": False,
        "future_production_threshold_selection_claim_allowed": False,
        "future_model_behavior_change_allowed": False,
        "future_checkpoint_artifact_creation_allowed": False,
        "future_raw_tensor_export_allowed": False,
        "future_full_raw_syndrome_tensor_export_allowed": False,
        "future_paper_outcome_value_usage_allowed": False,
        "future_unavailable_state_as_decoder_failure_claim_allowed": False,
        "future_arbitrary_case_configuration_allowed": False,
        "future_arbitrary_source_paths_allowed": False,
        "future_arbitrary_output_paths_allowed": False,
        "future_arbitrary_checkpoint_paths_allowed": False,
        "future_arbitrary_artifact_paths_allowed": False,
        "future_materialization_attempts": [
            "target_gt_obs_records",
            "model_score_logit_probability_records",
            "model_prediction_records_at_diagnostic_reference_threshold",
            "same_sample_baseline_context_records_if_safely_available",
            "downstream_readiness_records",
        ],
        "future_unavailable_state_required_if_materialization_fails": True,
        "future_record_interpretation": "structural_pipeline_validation_only",
        "approved_case_scope": _approved_case_scope(),
        "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "future_checkpoint_input": FUTURE_CHECKPOINT_INPUT,
        "prohibited_future_checkpoint_inputs": list(PROHIBITED_FUTURE_CHECKPOINT_INPUTS),
        "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "expected_future_artifact_inventory_increment": 4,
        "current_artifact_inventory_count": 80,
        "expected_future_artifact_inventory_count": 84,
        "pipeline_correctness_boundary": _pipeline_correctness_boundary(),
        "same_sample_alignment_protocol": _same_sample_alignment_protocol(),
        "reference_threshold_policy": _reference_threshold_policy(),
        "future_output_schema": _future_output_schema(),
        "future_summary_schema": _future_summary_schema(),
        "future_table_schema": _future_table_schema(),
        "future_report_requirements": _future_report_requirements(),
        "recommended_next_audit": "Audit-094PSXRI",
        "closed_claims": list(CLOSED_CLAIMS),
    }
    return copy.deepcopy(metadata)


def validate_post_repair_per_sample_export_retry_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B116PSXRR metadata, failing closed on drift."""

    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a dictionary")
    expected = get_post_repair_per_sample_export_retry_approval_metadata()
    for key, expected_value in expected.items():
        if metadata.get(key) != expected_value:
            raise ValueError(f"{key} differs from approved B116PSXRR policy")
    _validate_closed_boundaries(metadata)
    _validate_case_scope(metadata["approved_case_scope"])
    _validate_pipeline_correctness_boundary(metadata["pipeline_correctness_boundary"])
    _validate_same_sample_alignment_protocol(metadata["same_sample_alignment_protocol"])
    _validate_future_output_schema(metadata["future_output_schema"])
    _validate_summary_schema(metadata["future_summary_schema"])
    _validate_table_schema(metadata["future_table_schema"])


def _approved_cases() -> tuple[ApprovedPostRepairRetryCase, ...]:
    return (
        ApprovedPostRepairRetryCase("d3_p001_shots1000_seed0", 3, 0.001, 1000, 0),
        ApprovedPostRepairRetryCase("d3_p001_shots1000_seed1", 3, 0.001, 1000, 1),
        ApprovedPostRepairRetryCase("d3_p003_shots1000_seed0", 3, 0.003, 1000, 0),
        ApprovedPostRepairRetryCase("d3_p003_shots1000_seed1", 3, 0.003, 1000, 1),
        ApprovedPostRepairRetryCase("d5_p001_shots1000_seed0", 5, 0.001, 1000, 0),
        ApprovedPostRepairRetryCase("d5_p001_shots1000_seed1", 5, 0.001, 1000, 1),
        ApprovedPostRepairRetryCase("d5_p003_shots1000_seed0", 5, 0.003, 1000, 0),
        ApprovedPostRepairRetryCase("d5_p003_shots1000_seed1", 5, 0.003, 1000, 1),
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
        "additional_p_values_allowed": False,
        "additional_seeds_allowed": False,
        "additional_noise_models_allowed": False,
    }


def _pipeline_correctness_boundary() -> dict[str, Any]:
    return {
        "boundary_policy": "pipeline_correctness_only",
        "current_checkpoint_context": "weakly_trained_debug_level",
        "current_checkpoint_role": "not_a_performance_checkpoint",
        "future_retry_goal": "post_repair_sample_level_record_materialization",
        "logits_probabilities_interpretation": "structural_export_values_only",
        "per_sample_records_interpretation": "pipeline_correctness_artifacts_only",
        "decoder_performance_claim": "closed",
        "model_accuracy_claim": "closed",
        "checkpoint_performance_claim": "closed",
        "lower_higher_ler_claim": "closed",
        "model_vs_baseline_better_worse_claim": "closed",
        "paper_comparison_claim": "closed",
        "paper_reproduction_claim": "closed",
        "production_readiness_claim": "closed",
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def _same_sample_alignment_protocol() -> dict[str, Any]:
    return {
        "protocol_policy": "fixed_seed_same_sample_alignment_required",
        "generate_dets_and_obs_once_per_case": True,
        "source_array": "dets_and_obs",
        "split_rule": {
            "dets": "detector_syndrome_portion",
            "gt_obs": "logical_observable_target_portion",
        },
        "same_dets_array_for_model_and_pymatching_if_enabled": True,
        "same_gt_obs_used_for_comparison": True,
        "preserve_sample_index_across": [
            "dets[i]",
            "gt_obs[i]",
            "model_score[i]",
            "model_prediction[i]",
            "pymatching_prediction[i]_if_available",
        ],
        "independent_resampling_for_model_and_pymatching": "forbidden",
        "cross_array_model_baseline_comparison": "forbidden",
        "baseline_available_condition": (
            "same_case_id_same_sample_index_same_dets_i_same_gt_obs_i"
        ),
        "fallback_if_alignment_not_guaranteed": (
            "baseline_context_available_false_with_explicit_reason"
        ),
    }


def _reference_threshold_policy() -> dict[str, Any]:
    return {
        "reference_threshold": 0.5,
        "threshold_policy_scope": "diagnostic_reference_only_not_production_selection",
        "threshold_optimization_success_claim": "closed",
        "production_threshold_selection_claim": "closed",
    }


def _future_output_schema() -> dict[str, Any]:
    return {
        "available_mode": {
            "export_record_mode": "per_sample_records_available_after_targeted_repair",
            "required_fields": list(PER_SAMPLE_RECORD_FIELDS),
        },
        "unavailable_mode": {
            "export_record_mode": "per_case_unavailable_records_after_targeted_repair",
            "required_fields": list(PER_CASE_UNAVAILABLE_FIELDS),
        },
        "unavailable_field_reasons_type": "list[dict]",
        "reason_list_required_when_unavailable": True,
        "value_invention_policy": "forbidden",
        "raw_input_tensor_export": "forbidden",
        "raw_syndrome_tensor_export": "forbidden",
        "checkpoint_content_export": "forbidden",
        "paper_value_export": "forbidden",
        "timing_value_export": "forbidden",
        "absolute_path_or_hash_export": "forbidden",
    }


def _future_summary_schema() -> dict[str, Any]:
    return {
        "schema_version": "controlled_post_repair_per_sample_export_v0",
        "artifact_policy": FUTURE_EXECUTION_POLICY,
        "source_approval_policy": APPROVAL_POLICY,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "approved_case_count": 8,
        "approved_distances": list(APPROVED_DISTANCES),
        "approved_physical_error_probabilities": list(
            APPROVED_PHYSICAL_ERROR_PROBABILITIES
        ),
        "approved_shots_per_case": APPROVED_SHOTS_PER_CASE,
        "approved_seeds": list(APPROVED_SEEDS),
        "maximum_approved_total_per_sample_records_if_fully_materialized": 8000,
        "allowed_export_record_modes": [
            "per_sample_records_available_after_targeted_repair",
            "per_case_unavailable_records_after_targeted_repair",
        ],
        "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "required_objects": [
            "checkpoint_policy",
            "inference_policy",
            "target_generation_policy",
            "same_sample_alignment_protocol",
            "baseline_policy",
            "availability_summary",
            "downstream_readiness",
            "remaining_unavailable_state",
        ],
        "availability_summary_scope": "availability_and_record_mode_only_not_performance",
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _future_table_schema() -> dict[str, Any]:
    return {
        "path": "artifacts/tables/post_repair_per_sample_export_availability_table.csv",
        "required_columns": list(TABLE_COLUMNS),
        "forbidden_columns": [
            "accuracy",
            "precision",
            "recall",
            "f1",
            "failure_fraction",
            "logical_error_rate",
            "speed",
            "latency",
            "throughput",
            "paper_comparison",
        ],
        "scope": "availability_only_not_performance_metrics",
    }


def _future_report_requirements() -> dict[str, Any]:
    return {
        "title": "# Controlled post-repair per-sample export retry report",
        "required_sections": [
            "## Scope",
            "## Approval boundary",
            "## Targeted repair input",
            "## Pipeline-correctness boundary",
            "## Weak-checkpoint context",
            "## Fixed-seed same-sample alignment",
            "## Approved case scope",
            "## Execution mode",
            "## Output record mode",
            "## Availability summary",
            "## Downstream readiness",
            "## Remaining unavailable state",
            "## Recommended next gates",
            "## What remains closed",
            "## Required next audit",
            "## Closed claims",
        ],
        "required_next_audit": "Audit-094PSXRI",
        "claim_boundary": RESULT_LANGUAGE_SCOPE,
    }


def _validate_closed_boundaries(metadata: dict[str, Any]) -> None:
    false_fields = (
        "future_threshold_sweep_execution_allowed",
        "future_calibration_execution_allowed",
        "future_training_or_retraining_allowed",
        "future_benchmark_or_evaluation_allowed",
        "future_timing_or_performance_measurement_allowed",
        "future_d7_execution_allowed",
        "future_paper_comparison_allowed",
        "future_model_behavior_change_allowed",
        "future_checkpoint_artifact_creation_allowed",
        "future_raw_tensor_export_allowed",
        "future_full_raw_syndrome_tensor_export_allowed",
        "future_paper_outcome_value_usage_allowed",
        "future_unavailable_state_as_decoder_failure_claim_allowed",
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
    if metadata.get("future_docs_or_zip_changes") != "forbidden":
        raise ValueError("docs and zip changes must remain forbidden")
    if (
        metadata.get("future_checkpoint_loading_allowed")
        != "true_only_for_approved_bounded_checkpoint"
    ):
        raise ValueError("checkpoint loading policy differs")
    if (
        metadata.get("future_checkpoint_deserialization_allowed")
        != "true_only_for_approved_bounded_checkpoint"
    ):
        raise ValueError("checkpoint deserialization policy differs")
    if metadata.get("future_model_inference_allowed") != (
        "true_only_for_approved_bounded_cases"
    ):
        raise ValueError("model inference policy differs")
    if metadata.get("future_stim_execution_allowed") != (
        "true_only_for_approved_bounded_cases_with_fixed_seed_same_sample_protocol"
    ):
        raise ValueError("Stim execution policy differs")
    if metadata.get("future_pymatching_execution_allowed") != (
        "true_only_for_same_sample_baseline_context_if_available"
    ):
        raise ValueError("PyMatching execution policy differs")
    if metadata.get("future_torch_execution_allowed") != (
        "true_only_for_model_loading_and_inference_in_b117psxri"
    ):
        raise ValueError("torch execution policy differs")
    if metadata.get("future_per_sample_export_allowed") != (
        "true_only_for_approved_post_repair_retry_execution"
    ):
        raise ValueError("future export policy differs")


def _validate_case_scope(scope: dict[str, Any]) -> None:
    if not isinstance(scope, dict):
        raise ValueError("case scope must be a dictionary")
    case_ids = tuple(case["case_id"] for case in scope.get("approved_cases", ()))
    if case_ids != APPROVED_CASE_IDS:
        raise ValueError("approved case IDs differ from B116PSXRR policy")
    if tuple(scope.get("allowed_distances", ())) != APPROVED_DISTANCES:
        raise ValueError("approved distances differ")
    if tuple(scope.get("allowed_physical_error_probabilities", ())) != (
        APPROVED_PHYSICAL_ERROR_PROBABILITIES
    ):
        raise ValueError("approved physical error probabilities differ")
    if scope.get("allowed_shots_per_case") != APPROVED_SHOTS_PER_CASE:
        raise ValueError("approved shots differ")
    if tuple(scope.get("allowed_seeds", ())) != APPROVED_SEEDS:
        raise ValueError("approved seeds differ")
    if scope.get("total_approved_cases") != 8:
        raise ValueError("total approved cases must be 8")
    if scope.get("maximum_approved_total_per_sample_records") != 8000:
        raise ValueError("maximum per-sample records must be 8000")
    for key in (
        "d7_cases_allowed",
        "paper_aligned_cases_allowed",
        "additional_p_values_allowed",
        "additional_seeds_allowed",
        "additional_noise_models_allowed",
    ):
        if scope.get(key) is not False:
            raise ValueError(f"{key} must remain false")


def _validate_pipeline_correctness_boundary(boundary: dict[str, Any]) -> None:
    if not isinstance(boundary, dict):
        raise ValueError("pipeline correctness boundary must be a dictionary")
    expected = _pipeline_correctness_boundary()
    for key, expected_value in expected.items():
        if boundary.get(key) != expected_value:
            raise ValueError("pipeline correctness boundary differs")


def _validate_same_sample_alignment_protocol(protocol: dict[str, Any]) -> None:
    if not isinstance(protocol, dict):
        raise ValueError("same-sample protocol must be a dictionary")
    expected = _same_sample_alignment_protocol()
    for key, expected_value in expected.items():
        if protocol.get(key) != expected_value:
            raise ValueError("same-sample protocol differs")


def _validate_future_output_schema(schema: dict[str, Any]) -> None:
    if not isinstance(schema, dict):
        raise ValueError("future output schema must be a dictionary")
    available = schema.get("available_mode")
    unavailable = schema.get("unavailable_mode")
    if not isinstance(available, dict) or not isinstance(unavailable, dict):
        raise ValueError("future output modes must be dictionaries")
    if available.get("export_record_mode") != (
        "per_sample_records_available_after_targeted_repair"
    ):
        raise ValueError("available mode differs")
    if tuple(available.get("required_fields", ())) != PER_SAMPLE_RECORD_FIELDS:
        raise ValueError("available record fields differ")
    if unavailable.get("export_record_mode") != (
        "per_case_unavailable_records_after_targeted_repair"
    ):
        raise ValueError("unavailable mode differs")
    if tuple(unavailable.get("required_fields", ())) != PER_CASE_UNAVAILABLE_FIELDS:
        raise ValueError("unavailable record fields differ")
    expected = _future_output_schema()
    for key, expected_value in expected.items():
        if schema.get(key) != expected_value:
            raise ValueError("future output schema differs")


def _validate_summary_schema(schema: dict[str, Any]) -> None:
    if not isinstance(schema, dict):
        raise ValueError("future summary schema must be a dictionary")
    expected = _future_summary_schema()
    for key, expected_value in expected.items():
        if schema.get(key) != expected_value:
            raise ValueError("future summary schema differs")


def _validate_table_schema(schema: dict[str, Any]) -> None:
    if not isinstance(schema, dict):
        raise ValueError("future table schema must be a dictionary")
    expected = _future_table_schema()
    for key, expected_value in expected.items():
        if schema.get(key) != expected_value:
            raise ValueError("future table schema differs")


__all__ = [
    "get_post_repair_per_sample_export_retry_approval_metadata",
    "validate_post_repair_per_sample_export_retry_approval_metadata",
]
