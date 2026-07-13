"""B130PSXRA approval gate for retry after probe-to-gated repair."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b130psxra_retry_after_probe_to_gated_integration_repair_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_retry_after_integration_repair_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = (
    "controlled_retry_after_probe_to_gated_integration_repair_approval"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_retry_after_probe_to_gated_integration_repair"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_retry_after_probe_to_gated_integration_repair_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b129psxir_probe_to_gated_inference_only_integration_repair"
)
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-105PSXIR"
SOURCE_REPAIR_COMMIT: Final[str] = "a0578772dc371465dd86a8c49bd44f0f342377f8"
SOURCE_CAPTURE_POLICY: Final[str] = (
    "controlled_b127psxpc_probe_reference_capture_for_gated_integration"
)
SOURCE_CAPTURE_AUDIT: Final[str] = "Audit-103PSXPC"
SOURCE_CAPTURE_COMMIT: Final[str] = "13a67fe72bac256e39003628510ecae3659ac193"
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison"
)
SOURCE_DIAGNOSIS_AUDIT: Final[str] = "Audit-101PSXDI-R1"
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b123psxri_followup_retry_after_source_repair_execution"
)
SOURCE_RETRY_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_followup_source_repair"
)
SOURCE_RETRY_JSONL_RECORD_COUNT: Final[int] = 8
PROBE_CONTEXT_POLICY: Final[str] = "weighted_bce_mlp_head_8case_probe_reference_only"
PROBE_CONTEXT_INTERPRETATION: Final[str] = (
    "separate_probe_track_reference_only_not_gated_pipeline_success"
)
BOUNDED_MLP_HEAD_TRAINING_POLICY: Final[str] = "deferred_not_approved"
FUTURE_RETRY_SCOPE: Final[str] = (
    "controlled_retry_after_probe_to_gated_integration_repair_only"
)
SUCCESS_EXPORT_MODE: Final[str] = (
    "per_sample_records_available_after_probe_to_gated_integration_repair"
)
FALLBACK_EXPORT_MODE: Final[str] = (
    "per_case_unavailable_records_after_probe_to_gated_integration_repair"
)
CURRENT_ARTIFACT_INVENTORY: Final[int] = 102
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 4
FUTURE_ARTIFACT_INVENTORY: Final[int] = 106

SOURCE_REPAIR_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_probe_to_gated_integration_repair.json",
    "artifacts/tables/probe_to_gated_integration_repair_table.csv",
    "artifacts/reports/probe_to_gated_integration_repair_report.md",
)
SOURCE_CAPTURE_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json",
    "artifacts/tables/probe_reference_capture_for_gated_integration_table.csv",
    "artifacts/reports/probe_reference_capture_for_gated_integration_report.md",
)
SOURCE_DIAGNOSIS_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
    "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
    "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
)
SOURCE_RETRY_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json",
    "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
    "artifacts/reports/followup_retry_after_source_repair_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    SOURCE_REPAIR_ARTIFACTS
    + SOURCE_CAPTURE_ARTIFACTS
    + SOURCE_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_ARTIFACTS
)
FUTURE_SOURCE_INSPECTION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/retry_after_probe_to_gated_integration_repair_approval.py",
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_retry_after_probe_to_gated_integration_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_retry_after_probe_to_gated_integration_repair_summary.json",
    "artifacts/tables/retry_after_probe_to_gated_integration_repair_availability_table.csv",
    "artifacts/reports/retry_after_probe_to_gated_integration_repair_report.md",
)
FUTURE_CHECKPOINT_EXISTENCE_ONLY: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
FORBIDDEN_DEBUG_CHECKPOINT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
BOUNDED_CASE_SCOPE: Final[dict[str, Any]] = {
    "distances": [3, 5],
    "physical_error_probabilities": [0.001, 0.003],
    "seeds": [0, 1],
    "shots_per_case": 1000,
    "total_cases": 8,
    "maximum_per_sample_records_if_available": 8000,
}
FUTURE_ALLOWED_OPERATIONS: Final[dict[str, bool]] = {
    "validate_b130_metadata": True,
    "validate_b129_repair_artifacts": True,
    "validate_b127_capture_artifacts": True,
    "validate_b125_diagnosis_artifacts": True,
    "validate_b123_retry_artifacts": True,
    "import_b129_bridge_helpers": True,
    "execute_one_bounded_retry_after_repair_attempt": True,
    "attempt_target_gt_obs_bridge_consumption": True,
    "attempt_input_feature_alignment_bridge_consumption": True,
    "attempt_score_logit_probability_candidate_materialization": True,
    "attempt_prediction_candidate_materialization": True,
    "preserve_unavailable_fallback_reasons": True,
    "preserve_same_sample_alignment_checks": True,
    "write_only_approved_future_artifacts": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "training": False,
    "retraining": False,
    "bounded_mlp_head_training": False,
    "threshold_sweep": False,
    "calibration": False,
    "benchmark_evaluation": False,
    "timing_performance_measurement": False,
    "d7_cases": False,
    "checkpoint_artifact_creation": False,
    "checkpoint_loading": False,
    "checkpoint_deserialization": False,
    "debug_checkpoint_usage": False,
    "raw_tensor_export": False,
    "paper_comparison": False,
    "paper_outcome_value_usage": False,
    "performance_interpretation": False,
    "model_accuracy_claim": False,
    "checkpoint_performance_claim": False,
    "model_vs_baseline_better_worse_claim": False,
    "lower_higher_ler_claim": False,
    "statistical_significance_claim": False,
    "production_threshold_selection": False,
    "stim_execution": False,
    "pymatching_execution": False,
    "torch_execution": False,
    "generic_model_inference": False,
    "probe_execution": False,
    "b123_rerun": False,
    "docs_changes": False,
    "zip_regeneration": False,
}
FUTURE_JSONL_SUCCESS_REQUIRED_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "sample_index",
    "distance",
    "physical_error_rate",
    "seed",
    "shot_count_for_case",
    "export_record_mode",
    "target_available",
    "model_score_available",
    "prediction_available",
    "baseline_context_available",
    "target_gt_obs_bridge",
    "score_materialization_bridge",
    "prediction_materialization_bridge",
    "unavailable_reasons",
    "claim_boundary",
)
FUTURE_JSONL_FALLBACK_REQUIRED_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "shot_count_for_case",
    "export_record_mode",
    "target_available",
    "model_score_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_field_reasons",
    "bridge_consumption_summary",
    "likely_blocking_stage",
    "next_debug_recommendation",
    "claim_boundary",
)
FUTURE_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "shot_count_for_case",
    "export_record_mode",
    "target_available",
    "model_score_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_reason_count",
    "bridge_consumption_status",
    "likely_blocking_stage",
    "proposed_next_gate",
    "pipeline_correctness_only",
    "no_claim_boundary",
)
FUTURE_REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Approval boundary",
    "## B129 repair input",
    "## B127 capture input",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Bounded retry scope",
    "## Bridge consumption summary",
    "## Target and score materialization status",
    "## Prediction materialization status",
    "## Unavailable fallback status",
    "## Same-sample alignment status",
    "## Result mode",
    "## Recommended next gates",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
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
FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "summary_schema_version": "controlled_retry_after_probe_to_gated_integration_repair_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "approval_audit": "Audit-106PSXRA",
    "required_next_audit": "Audit-107PSXRE",
    "allowed_export_record_modes": [SUCCESS_EXPORT_MODE, FALLBACK_EXPORT_MODE],
    "success_jsonl_record_count": 8000,
    "fallback_jsonl_record_count": 8,
    "required_summary_objects": [
        "bridge_consumption_summary",
        "target_gt_obs_materialization_summary",
        "input_feature_alignment_summary",
        "score_logit_probability_materialization_summary",
        "prediction_materialization_summary",
        "unavailable_fallback_summary",
        "same_sample_alignment_summary",
    ],
    "jsonl_success_required_fields": list(FUTURE_JSONL_SUCCESS_REQUIRED_FIELDS),
    "jsonl_fallback_required_fields": list(FUTURE_JSONL_FALLBACK_REQUIRED_FIELDS),
    "table_columns": list(FUTURE_TABLE_COLUMNS),
    "report_title": "# Controlled retry after probe-to-gated integration repair report",
    "report_sections": list(FUTURE_REPORT_SECTIONS),
}

_EXPECTED_METADATA: Final[dict[str, Any]] = {
    "approval_policy": APPROVAL_POLICY,
    "approval_scope": APPROVAL_SCOPE,
    "selected_next_gate": SELECTED_NEXT_GATE,
    "future_execution_policy": FUTURE_EXECUTION_POLICY,
    "future_execution_module": FUTURE_EXECUTION_MODULE,
    "future_execution_smoke": FUTURE_EXECUTION_SMOKE,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "repository_internal_only": True,
    "pipeline_correctness_only": True,
    "weak_checkpoint_context": True,
    "unavailable_state_is_not_decoder_failure": True,
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "paper_outcome_value_usage": "forbidden",
    "source_repair_policy": SOURCE_REPAIR_POLICY,
    "source_repair_audit": SOURCE_REPAIR_AUDIT,
    "source_repair_commit": SOURCE_REPAIR_COMMIT,
    "source_repair_artifacts": list(SOURCE_REPAIR_ARTIFACTS),
    "source_capture_policy": SOURCE_CAPTURE_POLICY,
    "source_capture_audit": SOURCE_CAPTURE_AUDIT,
    "source_capture_commit": SOURCE_CAPTURE_COMMIT,
    "source_capture_artifacts": list(SOURCE_CAPTURE_ARTIFACTS),
    "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
    "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
    "source_diagnosis_artifacts": list(SOURCE_DIAGNOSIS_ARTIFACTS),
    "source_retry_policy": SOURCE_RETRY_POLICY,
    "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
    "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
    "source_retry_artifacts": list(SOURCE_RETRY_ARTIFACTS),
    "probe_context_policy": PROBE_CONTEXT_POLICY,
    "probe_context_interpretation": PROBE_CONTEXT_INTERPRETATION,
    "bounded_mlp_head_training_policy": BOUNDED_MLP_HEAD_TRAINING_POLICY,
    "future_docs_or_zip_changes": "forbidden",
    "future_retry_scope": FUTURE_RETRY_SCOPE,
    "future_allowed_operations": copy.deepcopy(FUTURE_ALLOWED_OPERATIONS),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "bounded_case_scope": copy.deepcopy(BOUNDED_CASE_SCOPE),
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_source_inspection_scope": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_checkpoint_existence_only": FUTURE_CHECKPOINT_EXISTENCE_ONLY,
    "forbidden_debug_checkpoint": FORBIDDEN_DEBUG_CHECKPOINT,
    "future_expected_artifact_inventory_increment": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "current_artifact_inventory": CURRENT_ARTIFACT_INVENTORY,
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "recommended_next_gates": ["Audit-106PSXRA", "B131PSXRE"],
}


def get_retry_after_probe_to_gated_integration_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B130PSXRA approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_retry_after_probe_to_gated_integration_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B130PSXRA approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B130PSXRA approval metadata mismatch")
    allowed = metadata["future_allowed_operations"]
    if allowed != FUTURE_ALLOWED_OPERATIONS:
        raise ValueError("B130PSXRA allowed operation boundary mismatch")
    forbidden = metadata["future_forbidden_operations"]
    if forbidden != FUTURE_FORBIDDEN_OPERATIONS:
        raise ValueError("B130PSXRA forbidden operation boundary mismatch")
    if any(value is not False for value in forbidden.values()):
        raise ValueError("B130PSXRA forbidden operation was approved")
    if metadata["future_generated_artifact_paths"] != list(FUTURE_GENERATED_ARTIFACT_PATHS):
        raise ValueError("B130PSXRA future artifact path mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(FUTURE_READ_ONLY_ARTIFACT_INPUTS):
        raise ValueError("B130PSXRA future read-only inputs mismatch")
    if metadata["bounded_case_scope"] != BOUNDED_CASE_SCOPE:
        raise ValueError("B130PSXRA bounded case scope mismatch")
    schema = metadata["future_output_schema"]
    if schema != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B130PSXRA future output schema mismatch")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B130PSXRA current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory_increment"] != FUTURE_ARTIFACT_INVENTORY_INCREMENT:
        raise ValueError("B130PSXRA artifact increment mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B130PSXRA future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B130PSXRA closed claim boundary mismatch")
