"""B122PSXRR approval gate for follow-up retry after source repair."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b122psxrr_followup_retry_after_source_repair_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_followup_retry_after_source_repair_approval_only"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b123psxri_followup_retry_after_source_repair_execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_followup_retry_after_source_repair"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_followup_retry_after_source_repair_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b121psxri_followup_source_repair_implementation"
)
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-098PSXRI"
SOURCE_REPAIR_COMMIT: Final[str] = "5f5095890f5b65e50112a455d9f796c5c5189e25"
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution"
)
SOURCE_DIAGNOSIS_AUDIT: Final[str] = "Audit-096PSXDI-R2"
SOURCE_DIAGNOSIS_COMMIT: Final[str] = "00c0f501fff9902a5f86486a83702c933a1029bd"
SOURCE_PRIOR_RETRY_POLICY: Final[str] = (
    "controlled_b117psxri_post_repair_per_sample_export_retry_execution"
)
SOURCE_PRIOR_RETRY_AUDIT: Final[str] = "Audit-094PSXRI-R2"
SOURCE_PRIOR_RETRY_COMMIT: Final[str] = (
    "318e8c98f37a89ebba9168a15025982a6a70a957"
)
SOURCE_PRIOR_RETRY_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_targeted_repair"
)
SOURCE_PRIOR_RETRY_JSONL_RECORD_COUNT: Final[int] = 8
SOURCE_PRIOR_RETRY_RESULT_INTERPRETATION: Final[str] = (
    "structural_unavailable_state_after_targeted_repair_not_decoder_failure"
)

SOURCE_REPAIR_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_source_repair_after_unavailable_diagnosis.json",
    "artifacts/reports/followup_source_repair_after_unavailable_diagnosis_report.md",
)
SOURCE_DIAGNOSIS_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis.json",
    "artifacts/tables/post_repair_per_sample_export_unavailable_reason_table.csv",
    "artifacts/reports/post_repair_per_sample_export_unavailable_diagnosis_report.md",
)
SOURCE_PRIOR_RETRY_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json",
    "artifacts/tables/post_repair_per_sample_export_availability_table.csv",
    "artifacts/reports/post_repair_per_sample_export_report.md",
)
SOURCE_TARGETED_REPAIR_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json",
    "artifacts/reports/targeted_interface_repair_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    SOURCE_REPAIR_ARTIFACTS
    + SOURCE_DIAGNOSIS_ARTIFACTS
    + SOURCE_PRIOR_RETRY_ARTIFACTS
    + SOURCE_TARGETED_REPAIR_ARTIFACTS
)
FUTURE_CHECKPOINT_PATH: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
PROHIBITED_CHECKPOINT_PATH: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_retry_after_source_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_retry_after_source_repair_summary.json",
    "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
    "artifacts/reports/followup_retry_after_source_repair_report.md",
)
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
APPROVED_DISTANCES: Final[tuple[int, ...]] = (3, 5)
APPROVED_PHYSICAL_ERROR_PROBABILITIES: Final[tuple[float, ...]] = (0.001, 0.003)
APPROVED_SHOTS_PER_CASE: Final[int] = 1000
APPROVED_SEEDS: Final[tuple[int, ...]] = (0, 1)
MAXIMUM_APPROVED_TOTAL_PER_SAMPLE_RECORDS: Final[int] = 8000
REFERENCE_THRESHOLD: Final[float] = 0.5
REFERENCE_THRESHOLD_POLICY: Final[str] = (
    "diagnostic_reference_only_not_production_selection"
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
    "source_repair_context",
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
PER_CASE_UNAVAILABLE_RECORD_FIELDS: Final[tuple[str, ...]] = (
    "export_record_mode",
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "attempted_after_followup_source_repair",
    "pipeline_correctness_only",
    "weak_checkpoint_context",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_field_reasons",
    "next_debug_recommendation",
)
SUMMARY_REQUIRED_FIELDS: Final[tuple[str, ...]] = (
    "schema_version",
    "artifact_policy",
    "source_approval_policy",
    "source_repair_policy",
    "source_repair_commit",
    "source_repair_audit",
    "source_diagnosis_policy",
    "source_diagnosis_audit",
    "repository_internal_only",
    "result_language_scope",
    "pipeline_correctness_only",
    "weak_checkpoint_context",
    "paper_comparison_scope",
    "paper_reproduction_scope",
    "paper_outcome_value_usage",
    "approved_case_count",
    "approved_distances",
    "approved_physical_error_probabilities",
    "approved_shots_per_case",
    "approved_seeds",
    "maximum_approved_total_per_sample_records_if_fully_materialized",
    "export_record_mode",
    "generated_artifact_paths",
    "checkpoint_policy",
    "inference_policy",
    "target_generation_policy",
    "same_sample_alignment_protocol",
    "source_repair_context",
    "baseline_policy",
    "availability_summary",
    "downstream_readiness",
    "remaining_unavailable_state",
    "recommended_next_gates",
    "closed_claims",
)
AVAILABILITY_TABLE_COLUMNS: Final[tuple[str, ...]] = (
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
FORBIDDEN_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "threshold_ready",
    "confusion_ready",
    "calibration_ready",
    "paired_ready",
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
)
DOWNSTREAM_LONG_KEYS: Final[tuple[str, ...]] = (
    "downstream_threshold_ready",
    "downstream_confusion_ready",
    "downstream_calibration_ready",
    "downstream_paired_ready",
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
    "no_decoder_failure_claim_from_unavailable_state",
)
FALSE_POLICY_FLAGS: Final[tuple[str, ...]] = (
    "future_threshold_sweep_execution_allowed",
    "future_calibration_execution_allowed",
    "future_training_or_retraining_allowed",
    "future_benchmark_or_evaluation_allowed",
    "future_timing_or_performance_measurement_allowed",
    "future_d7_execution_allowed",
    "future_paper_comparison_allowed",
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
class ApprovedFutureCase:
    """Approved bounded B123PSXRI retry case."""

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


def get_followup_retry_after_source_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B122PSXRR approval metadata without side effects."""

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
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_artifacts": list(SOURCE_DIAGNOSIS_ARTIFACTS),
        "source_prior_retry_policy": SOURCE_PRIOR_RETRY_POLICY,
        "source_prior_retry_audit": SOURCE_PRIOR_RETRY_AUDIT,
        "source_prior_retry_commit": SOURCE_PRIOR_RETRY_COMMIT,
        "source_prior_retry_export_record_mode": SOURCE_PRIOR_RETRY_EXPORT_RECORD_MODE,
        "source_prior_retry_jsonl_record_count": SOURCE_PRIOR_RETRY_JSONL_RECORD_COUNT,
        "source_prior_retry_result_interpretation": SOURCE_PRIOR_RETRY_RESULT_INTERPRETATION,
        "future_docs_or_zip_changes": "forbidden",
        "future_retry_scope": "controlled_bounded_followup_retry_after_source_repair",
        "future_checkpoint_presence_check_allowed": True,
        "future_checkpoint_loading_allowed": (
            "true_only_for_approved_bounded_checkpoint"
        ),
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
            "true_only_for_model_loading_and_inference_in_b123psxri"
        ),
        "future_per_sample_export_allowed": (
            "true_only_for_approved_followup_retry_execution"
        ),
        "future_materialization_allowed": (
            "true_only_for_approved_followup_retry_execution"
        ),
        "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "future_checkpoint_path": FUTURE_CHECKPOINT_PATH,
        "prohibited_checkpoint_path": PROHIBITED_CHECKPOINT_PATH,
        "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "approved_case_scope": {
            "approved_cases": _approved_cases(),
            "approved_case_ids": list(APPROVED_CASE_IDS),
            "approved_distances": list(APPROVED_DISTANCES),
            "approved_physical_error_probabilities": list(
                APPROVED_PHYSICAL_ERROR_PROBABILITIES
            ),
            "approved_shots_per_case": APPROVED_SHOTS_PER_CASE,
            "approved_seeds": list(APPROVED_SEEDS),
            "approved_case_count": len(APPROVED_CASE_IDS),
            "maximum_approved_total_per_sample_records_if_fully_materialized": (
                MAXIMUM_APPROVED_TOTAL_PER_SAMPLE_RECORDS
            ),
        },
        "future_output_record_schema": _future_output_record_schema(),
        "future_summary_json_schema": _future_summary_json_schema(),
        "future_availability_table_schema": _future_availability_table_schema(),
        "future_report_schema": _future_report_schema(),
        "pipeline_correctness_weak_checkpoint_boundary": _pipeline_boundary(),
        "fixed_seed_same_sample_alignment_protocol": _same_sample_alignment_protocol(),
        "checkpoint_policy": _checkpoint_policy(),
        "controlled_inference_policy": _controlled_inference_policy(),
        "target_generation_policy": _target_generation_policy(),
        "baseline_policy": _baseline_policy(),
        "current_artifact_inventory": 89,
        "expected_future_artifact_inventory_increment": 4,
        "expected_future_artifact_inventory": 93,
        "closed_claims": list(CLOSED_CLAIMS),
    }
    for flag in FALSE_POLICY_FLAGS:
        metadata[flag] = False
    return copy.deepcopy(metadata)


def validate_followup_retry_after_source_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B122PSXRR approval metadata, failing closed on drift."""

    expected = get_followup_retry_after_source_repair_approval_metadata()
    if metadata != expected:
        raise ValueError("B122PSXRR approval metadata differs from fixed contract")
    if metadata["approved_case_scope"]["approved_case_count"] != 8:
        raise ValueError("approved case count differs")
    if metadata["approved_case_scope"]["approved_distances"] != [3, 5]:
        raise ValueError("approved distances differ")
    if metadata["approved_case_scope"]["approved_physical_error_probabilities"] != [
        0.001,
        0.003,
    ]:
        raise ValueError("approved physical error probabilities differ")
    if metadata["approved_case_scope"]["approved_shots_per_case"] != 1000:
        raise ValueError("approved shots differ")
    if metadata["approved_case_scope"]["approved_seeds"] != [0, 1]:
        raise ValueError("approved seeds differ")
    if metadata["approved_case_scope"][
        "maximum_approved_total_per_sample_records_if_fully_materialized"
    ] != 8000:
        raise ValueError("maximum approved records differ")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("future read-only artifact inputs differ")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("future generated artifact paths differ")
    if metadata["current_artifact_inventory"] != 89:
        raise ValueError("current artifact inventory differs")
    if metadata["expected_future_artifact_inventory_increment"] != 4:
        raise ValueError("future artifact increment differs")
    if metadata["expected_future_artifact_inventory"] != 93:
        raise ValueError("future artifact inventory differs")
    for flag in FALSE_POLICY_FLAGS:
        if metadata.get(flag) is not False:
            raise ValueError(f"{flag} must remain false")
    _validate_record_schema(metadata["future_output_record_schema"])
    _validate_summary_schema(metadata["future_summary_json_schema"])
    _validate_table_schema(metadata["future_availability_table_schema"])
    _validate_report_schema(metadata["future_report_schema"])
    _validate_pipeline_boundary(metadata["pipeline_correctness_weak_checkpoint_boundary"])
    _validate_alignment_protocol(metadata["fixed_seed_same_sample_alignment_protocol"])
    _validate_checkpoint_policy(metadata["checkpoint_policy"])
    _validate_controlled_inference_policy(metadata["controlled_inference_policy"])
    if metadata["closed_claims"] != list(CLOSED_CLAIMS):
        raise ValueError("closed claims differ")


def _approved_cases() -> list[dict[str, int | float | str]]:
    return [
        ApprovedFutureCase("d3_p001_shots1000_seed0", 3, 0.001, 1000, 0),
        ApprovedFutureCase("d3_p001_shots1000_seed1", 3, 0.001, 1000, 1),
        ApprovedFutureCase("d3_p003_shots1000_seed0", 3, 0.003, 1000, 0),
        ApprovedFutureCase("d3_p003_shots1000_seed1", 3, 0.003, 1000, 1),
        ApprovedFutureCase("d5_p001_shots1000_seed0", 5, 0.001, 1000, 0),
        ApprovedFutureCase("d5_p001_shots1000_seed1", 5, 0.001, 1000, 1),
        ApprovedFutureCase("d5_p003_shots1000_seed0", 5, 0.003, 1000, 0),
        ApprovedFutureCase("d5_p003_shots1000_seed1", 5, 0.003, 1000, 1),
    ]


def _future_output_record_schema() -> dict[str, Any]:
    return {
        "allowed_export_record_modes": [
            "per_sample_records_available_after_followup_source_repair",
            "per_case_unavailable_records_after_followup_source_repair",
        ],
        "per_sample_required_fields": list(PER_SAMPLE_RECORD_FIELDS),
        "per_case_unavailable_required_fields": list(PER_CASE_UNAVAILABLE_RECORD_FIELDS),
        "unavailable_field_reasons_shape": "list_of_dict_records",
        "mixed_modes": "forbidden",
        "reference_threshold": REFERENCE_THRESHOLD,
        "threshold_policy_scope": REFERENCE_THRESHOLD_POLICY,
        "threshold_optimization_success_claim": "closed",
        "production_threshold_selection_claim": "closed",
        "raw_tensor_export": "forbidden",
        "score_target_prediction_invention": "forbidden",
    }


def _future_summary_json_schema() -> dict[str, Any]:
    return {
        "schema_version": "controlled_followup_retry_after_source_repair_v0",
        "artifact_policy": FUTURE_EXECUTION_POLICY,
        "source_approval_policy": APPROVAL_POLICY,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "required_top_level_fields": list(SUMMARY_REQUIRED_FIELDS),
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
        "maximum_approved_total_per_sample_records_if_fully_materialized": (
            MAXIMUM_APPROVED_TOTAL_PER_SAMPLE_RECORDS
        ),
        "allowed_export_record_modes": [
            "per_sample_records_available_after_followup_source_repair",
            "per_case_unavailable_records_after_followup_source_repair",
        ],
        "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "downstream_readiness_required_keys": list(DOWNSTREAM_LONG_KEYS),
        "forbidden_reduced_downstream_keys": [
            "threshold_ready",
            "confusion_ready",
            "calibration_ready",
            "paired_ready",
        ],
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _future_availability_table_schema() -> dict[str, Any]:
    return {
        "path": "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
        "required_columns": list(AVAILABILITY_TABLE_COLUMNS),
        "forbidden_columns": list(FORBIDDEN_TABLE_COLUMNS),
        "performance_metrics": "forbidden",
    }


def _future_report_schema() -> dict[str, Any]:
    return {
        "title": "# Controlled follow-up retry after source repair report",
        "sections": [
            "## Scope",
            "## Approval boundary",
            "## Source repair input",
            "## Source diagnosis input",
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
        "required_language": [
            "repository-internal descriptive-only/no-claim scope",
            "B122PSXRR approval is the controlling input",
            "B121PSXRI follow-up source repair artifacts are the repair input",
            "B119PSXDI diagnosis artifacts are the diagnosis input",
            "only approved d=3,d=5 bounded cases were attempted",
            "fixed-seed same-sample alignment was required",
            "current checkpoint is weakly trained/debug-level and not a performance checkpoint",
            "retry validates sample-level record materialization only",
            "does not establish repository performance",
            "does not establish model accuracy",
            "does not establish checkpoint performance",
            "does not establish model-vs-baseline better/worse",
            "does not establish statistical significance",
            "does not establish lower/higher LER",
            "does not establish paper comparison",
            "does not establish paper reproduction",
            "does not select a production threshold",
            "threshold sweep, calibration, and paired diagnostics remain closed",
            "Audit-100PSXRI is required next audit after B123PSXRI",
        ],
    }


def _pipeline_boundary() -> dict[str, Any]:
    return {
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "current_checkpoint_context": "weakly_trained_debug_level",
        "current_checkpoint_role": "not_a_performance_checkpoint",
        "retry_goal": "followup_sample_level_record_materialization_after_source_repair",
        "structural_export_values_only": True,
        "logits_probabilities_interpretation": "structural_export_values_not_accuracy_evidence",
        "model_accuracy_evidence": False,
        "decoder_performance_claim": "closed",
        "checkpoint_performance_claim": "closed",
        "lower_higher_ler_claim": "closed",
        "model_vs_baseline_better_worse_claim": "closed",
        "paper_comparison_claim": "closed",
        "paper_reproduction_claim": "closed",
    }


def _same_sample_alignment_protocol() -> dict[str, Any]:
    return {
        "protocol_policy": "fixed_seed_same_sample_alignment_required",
        "generate_dets_and_obs_once_per_case": True,
        "split_dets_and_obs_into": {
            "dets": "detector_syndrome_portion",
            "gt_obs": "logical_observable_target_portion",
        },
        "same_dets_for_model_and_pymatching": True,
        "preserve_sample_index_across": [
            "dets[i]",
            "gt_obs[i]",
            "model_score[i]",
            "model_prediction[i]",
            "pymatching_prediction[i]_if_available",
        ],
        "independent_resampling": "forbidden",
        "cross_sample_comparison": "forbidden",
        "baseline_context_requires_same_sample_alignment": True,
        "baseline_context_unavailable_if_alignment_not_guaranteed": True,
    }


def _checkpoint_policy() -> dict[str, Any]:
    return {
        "presence_check_allowed": True,
        "loading_allowed": "true_only_for_approved_bounded_checkpoint",
        "deserialization_allowed": "true_only_for_approved_bounded_checkpoint",
        "approved_checkpoint_path": FUTURE_CHECKPOINT_PATH,
        "prohibited_checkpoint_path": PROHIBITED_CHECKPOINT_PATH,
        "checkpoint_artifact_creation": "forbidden",
        "checkpoint_performance_claim": "closed",
    }


def _controlled_inference_policy() -> dict[str, Any]:
    return {
        "model_inference_allowed": "true_only_for_approved_bounded_cases",
        "torch_execution_allowed": (
            "true_only_for_model_loading_and_inference_in_b123psxri"
        ),
        "stim_execution_allowed": (
            "true_only_for_approved_bounded_cases_with_fixed_seed_same_sample_protocol"
        ),
        "pymatching_execution_allowed": (
            "true_only_for_same_sample_baseline_context_if_available"
        ),
        "threshold_sweep_execution_allowed": False,
        "calibration_execution_allowed": False,
        "benchmark_or_evaluation_allowed": False,
        "timing_or_performance_measurement_allowed": False,
        "d7_execution_allowed": False,
        "paper_comparison_allowed": False,
        "performance_claim_allowed": False,
    }


def _target_generation_policy() -> dict[str, Any]:
    return {
        "gt_obs_source": "same_generated_dets_and_obs_logical_observable_portion",
        "target_invention": "forbidden",
        "raw_tensor_export": "forbidden",
        "fixed_seed_protocol_required": True,
    }


def _baseline_policy() -> dict[str, Any]:
    return {
        "baseline_context": "same_sample_pymatching_if_safely_available",
        "baseline_context_available_requires_same_dets_and_gt_obs": True,
        "independent_baseline_resampling": "forbidden",
        "model_vs_baseline_better_worse_claim": "closed",
    }


def _validate_record_schema(schema: dict[str, Any]) -> None:
    if schema["per_sample_required_fields"] != list(PER_SAMPLE_RECORD_FIELDS):
        raise ValueError("per-sample record fields differ")
    if schema["per_case_unavailable_required_fields"] != list(
        PER_CASE_UNAVAILABLE_RECORD_FIELDS
    ):
        raise ValueError("per-case unavailable record fields differ")
    if schema["unavailable_field_reasons_shape"] != "list_of_dict_records":
        raise ValueError("unavailable reason shape differs")
    if schema["mixed_modes"] != "forbidden":
        raise ValueError("mixed modes must remain forbidden")
    if schema["reference_threshold"] != REFERENCE_THRESHOLD:
        raise ValueError("reference threshold differs")
    if schema["threshold_policy_scope"] != REFERENCE_THRESHOLD_POLICY:
        raise ValueError("threshold policy scope differs")


def _validate_summary_schema(schema: dict[str, Any]) -> None:
    if schema["schema_version"] != "controlled_followup_retry_after_source_repair_v0":
        raise ValueError("future summary schema version differs")
    if schema["artifact_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("future summary artifact policy differs")
    if schema["source_approval_policy"] != APPROVAL_POLICY:
        raise ValueError("future summary approval policy differs")
    if schema["required_top_level_fields"] != list(SUMMARY_REQUIRED_FIELDS):
        raise ValueError("future summary fields differ")
    if schema["generated_artifact_paths"] != list(FUTURE_GENERATED_ARTIFACT_PATHS):
        raise ValueError("future summary artifact paths differ")
    if schema["downstream_readiness_required_keys"] != list(DOWNSTREAM_LONG_KEYS):
        raise ValueError("future downstream readiness keys differ")


def _validate_table_schema(schema: dict[str, Any]) -> None:
    if schema["required_columns"] != list(AVAILABILITY_TABLE_COLUMNS):
        raise ValueError("future availability table columns differ")
    if set(schema["required_columns"]) & set(FORBIDDEN_TABLE_COLUMNS):
        raise ValueError("forbidden reduced or metric table column present")


def _validate_report_schema(schema: dict[str, Any]) -> None:
    if schema["title"] != "# Controlled follow-up retry after source repair report":
        raise ValueError("future report title differs")
    if "Audit-100PSXRI is required next audit after B123PSXRI" not in schema[
        "required_language"
    ]:
        raise ValueError("future report next audit language differs")


def _validate_pipeline_boundary(boundary: dict[str, Any]) -> None:
    if boundary["pipeline_correctness_only"] is not True:
        raise ValueError("pipeline correctness boundary missing")
    if boundary["weak_checkpoint_context"] is not True:
        raise ValueError("weak checkpoint context missing")
    if boundary["current_checkpoint_role"] != "not_a_performance_checkpoint":
        raise ValueError("checkpoint performance boundary differs")
    if boundary["model_accuracy_evidence"] is not False:
        raise ValueError("model accuracy evidence must remain false")


def _validate_alignment_protocol(protocol: dict[str, Any]) -> None:
    if protocol["protocol_policy"] != "fixed_seed_same_sample_alignment_required":
        raise ValueError("same-sample protocol differs")
    if protocol["generate_dets_and_obs_once_per_case"] is not True:
        raise ValueError("single generation protocol missing")
    if protocol["independent_resampling"] != "forbidden":
        raise ValueError("independent resampling must remain forbidden")
    if protocol["baseline_context_requires_same_sample_alignment"] is not True:
        raise ValueError("baseline alignment requirement missing")


def _validate_checkpoint_policy(policy: dict[str, Any]) -> None:
    if policy["approved_checkpoint_path"] != FUTURE_CHECKPOINT_PATH:
        raise ValueError("approved checkpoint path differs")
    if policy["prohibited_checkpoint_path"] != PROHIBITED_CHECKPOINT_PATH:
        raise ValueError("prohibited checkpoint path differs")
    if policy["checkpoint_artifact_creation"] != "forbidden":
        raise ValueError("checkpoint artifact creation must remain forbidden")


def _validate_controlled_inference_policy(policy: dict[str, Any]) -> None:
    if policy["model_inference_allowed"] != "true_only_for_approved_bounded_cases":
        raise ValueError("controlled model inference policy differs")
    if policy["threshold_sweep_execution_allowed"] is not False:
        raise ValueError("threshold sweep must remain closed")
    if policy["calibration_execution_allowed"] is not False:
        raise ValueError("calibration must remain closed")
    if policy["benchmark_or_evaluation_allowed"] is not False:
        raise ValueError("benchmark/evaluation must remain closed")
    if policy["d7_execution_allowed"] is not False:
        raise ValueError("d=7 must remain closed")


__all__ = [
    "get_followup_retry_after_source_repair_approval_metadata",
    "validate_followup_retry_after_source_repair_approval_metadata",
]
