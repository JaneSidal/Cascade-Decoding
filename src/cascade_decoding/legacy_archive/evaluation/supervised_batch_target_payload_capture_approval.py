"""B149PSXTA approval gate for supervised-batch target payload capture."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b149psxta_supervised_batch_target_payload_capture_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_supervised_batch_target_payload_capture_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = "supervised_batch_target_payload_capture_approval"
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b150psxta_supervised_batch_target_payload_capture_execution"
)
FUTURE_EXECUTION_GATE_NAME: Final[str] = (
    "supervised-batch target payload capture execution"
)
FUTURE_BOUNDARY: Final[str] = (
    "bounded_source_data_interface_capture_gate_for_same_sample_target_gt_obs_"
    "logical_observable_payloads_from_supervised_batch_or_data_generation_path"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CURRENT_ARTIFACT_INVENTORY: Final[int] = 132
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 3
FUTURE_ARTIFACT_INVENTORY: Final[int] = 135

B148_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_summary.json",
    "artifacts/tables/retry_after_target_source_input_contract_repair_availability_table.csv",
    "artifacts/reports/retry_after_target_source_input_contract_repair_report.md",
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
B147_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair_approval.py",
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
    B148_ARTIFACTS
    + B146_ARTIFACTS
    + B144_ARTIFACTS
    + B142_ARTIFACTS
    + B139_ARTIFACTS
    + B137_ARTIFACTS
    + B135_ARTIFACTS
)
FUTURE_STATIC_METADATA_INPUTS: Final[tuple[str, ...]] = (
    B147_APPROVAL_SOURCES
    + B145_APPROVAL_SOURCES
    + B143_APPROVAL_SOURCES
    + B141_APPROVAL_SOURCES
    + B140_APPROVAL_SOURCES
    + B138_APPROVAL_SOURCES
    + B136_APPROVAL_SOURCES
    + B134_APPROVAL_SOURCES
)
FUTURE_SOURCE_INSPECTION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/data/stim_generator.py",
    "src/cascade_decoding/adapters/stim_batch.py",
    "src/cascade_decoding/adapters/stim_supervised.py",
    "src/cascade_decoding/data/decode_batch.py",
    "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py",
    "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py",
    "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py",
    "src/cascade_decoding/evaluation/same_sample_target_source_path.py",
)
FUTURE_SOURCE_MODIFICATION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py",
    "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py",
    "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py",
    "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py",
    "src/cascade_decoding/data/stim_generator.py",
    "src/cascade_decoding/adapters/stim_batch.py",
    "src/cascade_decoding/adapters/stim_supervised.py",
    "src/cascade_decoding/data/decode_batch.py",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/supervised_batch_target_payload_capture.json",
    "artifacts/tables/supervised_batch_target_payload_capture_table.csv",
    "artifacts/reports/supervised_batch_target_payload_capture_report.md",
)
FUTURE_ALLOWED_SCOPE: Final[dict[str, bool]] = {
    "statically_inspect_supervised_batch_data_generation_code": True,
    "locate_dets_and_obs_production": True,
    "locate_num_obs_source": True,
    "locate_gt_obs_slice_from_existing_batch_data": True,
    "locate_logical_observable_target_aliases": True,
    "define_json_safe_same_sample_target_payload_schema": True,
    "capture_values_only_from_existing_same_sample_supervised_batch_data": True,
    "attach_same_sample_identity_metadata": True,
    "route_payload_to_b146_repaired_retry_record_input_contract": True,
    "preserve_structured_unavailable_reasons": True,
    "add_bounded_validation_and_smoke_checks": True,
    "generate_only_approved_future_artifacts": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "execution_during_b149": False,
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
    "performance_claim": False,
    "score_prediction_repair": False,
    "raw_tensor_export": False,
    "optional_debug_checkpoint_usage": False,
    "broad_experiment_rerun": False,
    "independent_target_resampling": False,
    "break_same_sample_identity": False,
    "docs_changes": False,
    "zip_regeneration": False,
}
FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "supervised_batch_target_payload_capture_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "task_id": "B150PSXTA",
    "source_head_used": "string",
    "approval_head_used": "string",
    "read_only_input_references": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "capture_execution_status": "object",
    "inspected_source_paths": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "modified_source_paths": "list",
    "supervised_batch_target_source_status": "object",
    "dets_and_obs_payload_status": "object",
    "num_obs_payload_status": "object",
    "gt_obs_slice_payload_status": "object",
    "logical_observable_target_payload_status": "object",
    "target_payload_schema_status": "object",
    "same_sample_identity_policy": "object",
    "source_to_retry_record_payload_route_status": "object",
    "retry_record_input_contract_compatibility": "object",
    "payload_capture_readiness": "object",
    "payload_capture_result": "object",
    "target_value_fabrication_check": "object",
    "unavailable_reason_policy": "object",
    "forbidden_actions_preserved": "object",
    "claim_boundaries": "object",
    "execution_boundary_metadata": "object",
    "generated_artifact_inventory_delta": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "recommended_next_gate": "retry_after_supervised_batch_target_payload_capture_approval",
}
REQUIRED_FUTURE_VALIDATION_POLICY: Final[dict[str, bool]] = {
    "validate_captured_payload_same_sample_not_independently_resampled": True,
    "validate_payload_sourced_from_gt_obs_or_logical_observable_or_dets_and_obs_slice": True,
    "validate_payload_not_prediction_derived": True,
    "validate_payload_not_score_derived": True,
    "validate_target_values_json_safe_when_present": True,
    "validate_same_sample_identity_metadata_when_payload_present": True,
    "validate_source_provenance_metadata_when_payload_present": True,
    "validate_unavailable_state_has_structured_reasons": True,
    "validate_no_metric_fields_computed": True,
    "validate_no_prediction_score_fields_repaired": True,
}
FUTURE_POST_CAPTURE_INTERPRETATION: Final[dict[str, Any]] = {
    "if_payload_available_allowed_claims": (
        "same-sample target payload was captured from an approved supervised/data source",
        "target payload is JSON-safe",
        "same-sample provenance validation passed",
        "payload can be routed into the repaired retry record input contract",
    ),
    "if_payload_available_forbidden_claims": (
        "model correctness",
        "decoder correctness",
        "LER",
        "accuracy",
        "performance improvement",
        "paper reproduction",
    ),
    "if_payload_unavailable_required_action": (
        "preserve structured unavailable reasons and recommend a more specific "
        "capture/source repair gate"
    ),
}
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_target_source_availability_as_model_correctness_claim",
    "no_target_payload_capture_as_model_correctness_claim",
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
    "future_boundary": FUTURE_BOUNDARY,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "repository_internal_only": True,
    "pipeline_correctness_only": True,
    "current_artifact_inventory": CURRENT_ARTIFACT_INVENTORY,
    "future_expected_artifact_inventory_increment": (
        FUTURE_ARTIFACT_INVENTORY_INCREMENT
    ),
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_static_metadata_inputs": list(FUTURE_STATIC_METADATA_INPUTS),
    "future_source_inspection_scope": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "future_source_modification_scope": list(FUTURE_SOURCE_MODIFICATION_SCOPE),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_allowed_scope": copy.deepcopy(FUTURE_ALLOWED_SCOPE),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "required_future_validation_policy": copy.deepcopy(
        REQUIRED_FUTURE_VALIDATION_POLICY
    ),
    "future_post_capture_interpretation": copy.deepcopy(
        FUTURE_POST_CAPTURE_INTERPRETATION
    ),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "supervised_batch_target_payload_capture_approved_for_future_gate": True,
    "model_inference_still_forbidden": True,
    "metric_computation_still_forbidden": True,
    "score_prediction_repair_still_forbidden": True,
    "recommended_next_audit": "Audit-125PSXTA",
    "recommended_next_task": "supervised_batch_target_payload_capture_approval_audit",
}


def get_supervised_batch_target_payload_capture_approval_metadata() -> dict[str, Any]:
    """Return fixed B149PSXTA approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_supervised_batch_target_payload_capture_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B149 approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B149PSXTA approval metadata mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B149PSXTA selected next gate mismatch")
    if metadata["future_execution_gate_name"] != FUTURE_EXECUTION_GATE_NAME:
        raise ValueError("B149PSXTA future execution gate mismatch")
    if metadata["future_boundary"] != FUTURE_BOUNDARY:
        raise ValueError("B149PSXTA future boundary mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B149PSXTA read-only input mismatch")
    if metadata["future_source_inspection_scope"] != list(
        FUTURE_SOURCE_INSPECTION_SCOPE
    ):
        raise ValueError("B149PSXTA source inspection scope mismatch")
    if metadata["future_source_modification_scope"] != list(
        FUTURE_SOURCE_MODIFICATION_SCOPE
    ):
        raise ValueError("B149PSXTA source modification scope mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B149PSXTA future artifact path mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B149PSXTA output schema mismatch")
    if any(value is not True for value in metadata["future_allowed_scope"].values()):
        raise ValueError("B149PSXTA allowed scope missing")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B149PSXTA forbidden operation was approved")
    if any(
        value is not True
        for value in metadata["required_future_validation_policy"].values()
    ):
        raise ValueError("B149PSXTA validation policy missing")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B149PSXTA current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B149PSXTA future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B149PSXTA claim boundary mismatch")


__all__ = [
    "APPROVAL_POLICY",
    "SELECTED_NEXT_GATE",
    "FUTURE_EXECUTION_POLICY",
    "FUTURE_GENERATED_ARTIFACT_PATHS",
    "FUTURE_OUTPUT_SCHEMA",
    "get_supervised_batch_target_payload_capture_approval_metadata",
    "validate_supervised_batch_target_payload_capture_approval_metadata",
]
