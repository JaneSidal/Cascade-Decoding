"""B147PSXTA approval gate for retry after input-contract repair."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b147psxta_retry_after_target_source_input_contract_repair_"
    "approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_retry_after_target_source_input_contract_repair_"
    "approval_only"
)
SELECTED_NEXT_GATE: Final[str] = (
    "retry_after_target_source_input_contract_repair_approval"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b148psxtr_retry_after_target_source_input_contract_repair_execution"
)
FUTURE_EXECUTION_GATE_NAME: Final[str] = (
    "retry-after-target-source-input-contract-repair execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.retry_after_target_source_input_contract_repair"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/retry_after_target_source_input_contract_repair_smoke.py"
)
FUTURE_BOUNDARY: Final[str] = (
    "bounded_retry_of_controlled_retry_evaluation_record_path_after_b146_"
    "repaired_retry_record_target_source_input_contract"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CURRENT_ARTIFACT_INVENTORY: Final[int] = 128
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 4
FUTURE_ARTIFACT_INVENTORY: Final[int] = 132

SOURCE_B146_POLICY: Final[str] = (
    "controlled_b146psxta_retry_record_target_source_input_contract_repair_execution"
)
SOURCE_B146_AUDIT: Final[str] = "Audit-122PSXTR"
SOURCE_B146_COMMIT: Final[str] = "b73d0461a6cdabc9c256eeb85e8ed6cb9c9d2bbd"
SOURCE_B145_POLICY: Final[str] = (
    "controlled_b145psxta_retry_record_target_source_input_contract_repair_"
    "approval_gate"
)
SOURCE_B144_POLICY: Final[str] = (
    "controlled_b144psxta_same_sample_target_source_path_repair_execution"
)
SOURCE_B143_POLICY: Final[str] = (
    "controlled_b143psxta_same_sample_target_source_path_approval_gate"
)
SOURCE_B142_POLICY: Final[str] = (
    "controlled_b142psxtr_target_materialization_contract_repair"
)
SOURCE_B141_POLICY: Final[str] = (
    "controlled_b141psxtr_target_materialization_contract_repair_approval_gate"
)
SOURCE_B140_POLICY: Final[str] = (
    "controlled_b140psxdi_target_materialization_contract_diagnosis_approval_gate"
)
SOURCE_B139_POLICY: Final[str] = (
    "controlled_b139psxdi_post_retry_target_binding_unavailable_diagnosis"
)
SOURCE_B138_POLICY: Final[str] = (
    "controlled_b138psxdi_post_retry_target_binding_unavailable_diagnosis_"
    "approval_gate"
)
SOURCE_B137_POLICY: Final[str] = (
    "controlled_b137psxte_retry_after_target_binding_repair_execution"
)
SOURCE_B136_POLICY: Final[str] = (
    "controlled_b136psxta_retry_after_target_binding_repair_approval_gate"
)
SOURCE_B135_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
SOURCE_B134_POLICY: Final[str] = (
    "controlled_b134psxtr_target_gt_obs_source_binding_repair_approval_gate"
)

B146_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/retry_record_target_source_input_contract_repair.json",
    "artifacts/tables/retry_record_target_source_input_contract_repair_table.csv",
    "artifacts/reports/retry_record_target_source_input_contract_repair_report.md",
)
B144_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/same_sample_target_source_path.json",
    "artifacts/tables/same_sample_target_source_path_table.csv",
    "artifacts/reports/same_sample_target_source_path_report.md",
)
B142_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/target_materialization_contract_repair.json",
    "artifacts/tables/target_materialization_contract_repair_table.csv",
    "artifacts/reports/target_materialization_contract_repair_report.md",
)
B139_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/post_retry_target_binding_unavailable_diagnosis.json",
    "artifacts/tables/post_retry_target_binding_unavailable_diagnosis_table.csv",
    "artifacts/reports/post_retry_target_binding_unavailable_diagnosis_report.md",
)
B137_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_summary.json",
    "artifacts/tables/retry_after_target_binding_repair_availability_table.csv",
    "artifacts/reports/retry_after_target_binding_repair_report.md",
)
B135_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json",
    "artifacts/tables/target_gt_obs_source_binding_repair_table.csv",
    "artifacts/reports/target_gt_obs_source_binding_repair_report.md",
)
B145_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair_approval.py",
)
B143_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/same_sample_target_source_path_approval.py",
)
B141_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py",
)
B140_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/target_materialization_contract_diagnosis_approval.py",
)
B138_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py",
)
B136_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py",
)
B134_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    B146_ARTIFACTS
    + B144_ARTIFACTS
    + B142_ARTIFACTS
    + B139_ARTIFACTS
    + B137_ARTIFACTS
    + B135_ARTIFACTS
)
FUTURE_STATIC_METADATA_INPUTS: Final[tuple[str, ...]] = (
    B145_APPROVAL_SOURCES
    + B143_APPROVAL_SOURCES
    + B141_APPROVAL_SOURCES
    + B140_APPROVAL_SOURCES
    + B138_APPROVAL_SOURCES
    + B136_APPROVAL_SOURCES
    + B134_APPROVAL_SOURCES
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_summary.json",
    "artifacts/tables/retry_after_target_source_input_contract_repair_availability_table.csv",
    "artifacts/reports/retry_after_target_source_input_contract_repair_report.md",
)
FUTURE_ALLOWED_SCOPE: Final[dict[str, bool]] = {
    "use_b146_repaired_input_contract": True,
    "use_b144_static_same_sample_target_source_path": True,
    "attempt_to_propagate_approved_same_sample_target_payloads": True,
    "populate_target_value_if_available_when_actual_value_available": True,
    "populate_gt_obs_if_available_when_actual_value_available": True,
    "populate_logical_observable_target_if_available_when_actual_value_available": True,
    "set_target_available_consistently_with_actual_values": True,
    "set_gt_obs_available_consistently_with_actual_values": True,
    "record_selected_target_field_only_when_non_null": True,
    "preserve_structured_unavailable_reasons_when_payload_absent": True,
    "validate_provenance_and_same_sample_identity": True,
    "create_only_approved_future_retry_artifacts": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "execution_during_b147": False,
    "invent_target_values": False,
    "derive_target_from_prediction": False,
    "derive_target_from_model_scores": False,
    "model_inference": False,
    "checkpoint_loading": False,
    "checkpoint_deserialization": False,
    "torch_execution": False,
    "stim_execution": False,
    "pymatching_execution": False,
    "training": False,
    "retraining": False,
    "benchmark_timing_d7": False,
    "metric_computation": False,
    "ler_computation": False,
    "accuracy_computation": False,
    "confusion_metric_computation": False,
    "statistical_significance": False,
    "paper_comparison": False,
    "paper_reproduction": False,
    "performance_claim": False,
    "score_prediction_repair": False,
    "raw_tensor_export": False,
    "optional_debug_checkpoint_usage": False,
    "broad_experiment_rerun": False,
    "docs_changes": False,
    "zip_regeneration": False,
}
REQUIRED_FUTURE_VALIDATION_POLICY: Final[dict[str, bool]] = {
    "validate_target_source_payload_same_sample_not_independently_resampled": True,
    "validate_target_source_payload_not_prediction_derived": True,
    "validate_target_source_payload_not_score_derived": True,
    "validate_target_values_json_safe_when_present": True,
    "validate_target_available_matches_target_value": True,
    "validate_gt_obs_available_matches_gt_obs_value": True,
    "validate_selected_target_field_non_null_when_target_available": True,
    "validate_selected_target_field_null_when_target_available_false": True,
    "validate_source_provenance_recorded_when_target_value_provided": True,
    "validate_unavailable_state_has_structured_reasons": True,
    "validate_no_metric_fields_computed": True,
    "validate_no_prediction_score_fields_repaired": True,
}
FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "retry_after_target_source_input_contract_repair_summary_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "task_id": "B148PSXTR",
    "source_head_used": "string",
    "approval_head_used": "string",
    "read_only_input_references": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "retry_execution_status": "object",
    "input_contract_status": "object",
    "same_sample_target_source_policy": "object",
    "target_source_payload_status": "object",
    "target_source_provenance_status": "object",
    "same_sample_identity_status": "object",
    "record_count": "integer",
    "target_available_count": "integer",
    "gt_obs_available_count": "integer",
    "target_unavailable_count": "integer",
    "gt_obs_unavailable_count": "integer",
    "selected_target_field_counts": "object",
    "unavailable_reason_counts": "object",
    "actual_target_values_materialized": "boolean",
    "target_value_fabrication_check": "object",
    "forbidden_actions_preserved": "object",
    "claim_boundaries": "object",
    "execution_boundary_metadata": "object",
    "generated_artifact_inventory_delta": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "recommended_next_gate": "post_retry_target_payload_availability_audit_or_capture_gate",
}
FUTURE_RETRY_RECORD_SCHEMA: Final[dict[str, str]] = {
    "case_id": "value",
    "distance": "integer",
    "physical_error_rate": "float",
    "seed": "integer",
    "shot_count_for_case": "integer",
    "export_record_mode": "string",
    "target_binding_validation_status": "string",
    "target_available": "boolean",
    "gt_obs_available": "boolean",
    "target_value_if_available": "json_value_or_null",
    "gt_obs_if_available": "json_value_or_null",
    "logical_observable_target_if_available": "json_value_or_null",
    "selected_target_field_if_available": "string_or_null",
    "target_source_provenance": "object_or_null",
    "same_sample_identity": "object_or_null",
    "unavailable_field_reasons": "list",
    "observed_structural_consistency": "object",
    "repository_internal_only": "boolean",
    "result_language_scope": "string",
    "pipeline_correctness_only": "boolean",
    "unavailable_state_is_not_decoder_failure": "boolean",
    "claim_boundary": "string",
}
FUTURE_POST_RETRY_INTERPRETATION: Final[dict[str, Any]] = {
    "if_target_values_available_allowed_claims": (
        "target/gt_obs values were materialized in bounded retry records",
        "same-sample provenance validation passed",
        "target availability changed in this bounded artifact path",
    ),
    "if_target_values_available_forbidden_claims": (
        "model correctness",
        "decoder correctness",
        "LER",
        "accuracy",
        "performance improvement",
        "paper reproduction",
    ),
    "if_target_values_unavailable_required_action": (
        "preserve structured unavailable reasons and recommend a more specific "
        "source/capture gate"
    ),
}
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_target_source_availability_as_model_correctness_claim",
    "no_target_materialization_as_model_correctness_claim",
    "no_retry_success_as_model_correctness_claim",
    "no_repair_success_guarantee_beyond_bounded_validation_claim",
    "no_model_accuracy_claim",
    "no_checkpoint_performance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
)

_EXPECTED_METADATA: Final[dict[str, Any]] = {
    "approval_policy": APPROVAL_POLICY,
    "approval_scope": APPROVAL_SCOPE,
    "selected_next_gate": SELECTED_NEXT_GATE,
    "future_execution_policy": FUTURE_EXECUTION_POLICY,
    "future_execution_gate_name": FUTURE_EXECUTION_GATE_NAME,
    "future_execution_module": FUTURE_EXECUTION_MODULE,
    "future_execution_smoke": FUTURE_EXECUTION_SMOKE,
    "future_boundary": FUTURE_BOUNDARY,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "repository_internal_only": True,
    "pipeline_correctness_only": True,
    "source_b146_policy": SOURCE_B146_POLICY,
    "source_b146_audit": SOURCE_B146_AUDIT,
    "source_b146_commit": SOURCE_B146_COMMIT,
    "source_b146_artifacts": list(B146_ARTIFACTS),
    "source_b145_policy": SOURCE_B145_POLICY,
    "source_b145_approval_sources": list(B145_APPROVAL_SOURCES),
    "source_b144_policy": SOURCE_B144_POLICY,
    "source_b144_artifacts": list(B144_ARTIFACTS),
    "source_b143_policy": SOURCE_B143_POLICY,
    "source_b143_approval_sources": list(B143_APPROVAL_SOURCES),
    "source_b142_policy": SOURCE_B142_POLICY,
    "source_b142_artifacts": list(B142_ARTIFACTS),
    "source_b141_policy": SOURCE_B141_POLICY,
    "source_b141_approval_sources": list(B141_APPROVAL_SOURCES),
    "source_b140_policy": SOURCE_B140_POLICY,
    "source_b140_approval_sources": list(B140_APPROVAL_SOURCES),
    "source_b139_policy": SOURCE_B139_POLICY,
    "source_b139_artifacts": list(B139_ARTIFACTS),
    "source_b138_policy": SOURCE_B138_POLICY,
    "source_b138_approval_sources": list(B138_APPROVAL_SOURCES),
    "source_b137_policy": SOURCE_B137_POLICY,
    "source_b137_artifacts": list(B137_ARTIFACTS),
    "source_b136_policy": SOURCE_B136_POLICY,
    "source_b136_approval_sources": list(B136_APPROVAL_SOURCES),
    "source_b135_policy": SOURCE_B135_POLICY,
    "source_b135_artifacts": list(B135_ARTIFACTS),
    "source_b134_policy": SOURCE_B134_POLICY,
    "source_b134_approval_sources": list(B134_APPROVAL_SOURCES),
    "current_artifact_inventory": CURRENT_ARTIFACT_INVENTORY,
    "future_expected_artifact_inventory_increment": (
        FUTURE_ARTIFACT_INVENTORY_INCREMENT
    ),
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_static_metadata_inputs": list(FUTURE_STATIC_METADATA_INPUTS),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_allowed_scope": copy.deepcopy(FUTURE_ALLOWED_SCOPE),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "required_future_validation_policy": copy.deepcopy(
        REQUIRED_FUTURE_VALIDATION_POLICY
    ),
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "future_retry_record_schema": copy.deepcopy(FUTURE_RETRY_RECORD_SCHEMA),
    "future_post_retry_interpretation": copy.deepcopy(
        FUTURE_POST_RETRY_INTERPRETATION
    ),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "retry_after_target_source_input_contract_repair_approved_for_future_gate": True,
    "model_inference_still_forbidden": True,
    "metric_computation_still_forbidden": True,
    "score_prediction_repair_still_forbidden": True,
    "recommended_next_audit": "Audit-123PSXTA",
    "recommended_next_task": (
        "retry_after_target_source_input_contract_repair_approval_audit"
    ),
}


def get_retry_after_target_source_input_contract_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B147PSXTA approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_retry_after_target_source_input_contract_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B147 approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B147PSXTA approval metadata mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B147PSXTA selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("B147PSXTA future execution policy mismatch")
    if metadata["future_execution_gate_name"] != FUTURE_EXECUTION_GATE_NAME:
        raise ValueError("B147PSXTA future execution gate mismatch")
    if metadata["future_boundary"] != FUTURE_BOUNDARY:
        raise ValueError("B147PSXTA future boundary mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B147PSXTA read-only input mismatch")
    if metadata["future_static_metadata_inputs"] != list(
        FUTURE_STATIC_METADATA_INPUTS
    ):
        raise ValueError("B147PSXTA static metadata input mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B147PSXTA future artifact path mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B147PSXTA output schema mismatch")
    if metadata["future_retry_record_schema"] != FUTURE_RETRY_RECORD_SCHEMA:
        raise ValueError("B147PSXTA retry record schema mismatch")
    if any(value is not True for value in metadata["future_allowed_scope"].values()):
        raise ValueError("B147PSXTA allowed scope missing")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B147PSXTA forbidden operation was approved")
    if any(
        value is not True
        for value in metadata["required_future_validation_policy"].values()
    ):
        raise ValueError("B147PSXTA validation policy missing")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B147PSXTA current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B147PSXTA future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B147PSXTA claim boundary mismatch")


__all__ = [
    "APPROVAL_POLICY",
    "SELECTED_NEXT_GATE",
    "FUTURE_EXECUTION_POLICY",
    "FUTURE_GENERATED_ARTIFACT_PATHS",
    "FUTURE_OUTPUT_SCHEMA",
    "FUTURE_RETRY_RECORD_SCHEMA",
    "get_retry_after_target_source_input_contract_repair_approval_metadata",
    "validate_retry_after_target_source_input_contract_repair_approval_metadata",
]
