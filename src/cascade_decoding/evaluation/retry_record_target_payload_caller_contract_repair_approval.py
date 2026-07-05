"""B151PSXTA approval gate for retry-record target payload caller repair."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b151psxta_retry_record_target_payload_caller_contract_repair_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_retry_record_target_payload_caller_contract_repair_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = (
    "retry_record_target_payload_caller_contract_repair_approval"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b152psxtr_retry_record_target_payload_caller_contract_repair_execution"
)
FUTURE_EXECUTION_GATE_NAME: Final[str] = (
    "retry-record target payload caller contract repair execution"
)
FUTURE_BOUNDARY: Final[str] = (
    "bounded_source_data_interface_repair_that_updates_the_controlled_retry_"
    "caller_path_to_supply_supervised_batch_same_sample_target_payloads_to_the_"
    "retry_record_builder_input_contract_repaired_in_b146"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CURRENT_ARTIFACT_INVENTORY: Final[int] = 135
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 3
FUTURE_ARTIFACT_INVENTORY: Final[int] = 138

B150_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/supervised_batch_target_payload_capture.json",
    "artifacts/tables/supervised_batch_target_payload_capture_table.csv",
    "artifacts/reports/supervised_batch_target_payload_capture_report.md",
)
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
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    B150_ARTIFACTS + B148_ARTIFACTS + B146_ARTIFACTS + B144_ARTIFACTS + B142_ARTIFACTS
)
FUTURE_STATIC_METADATA_INPUTS: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture_approval.py",
    "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair_approval.py",
    "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair_approval.py",
    "src/cascade_decoding/evaluation/same_sample_target_source_path_approval.py",
    "src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py",
)
FUTURE_SOURCE_INSPECTION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py",
    "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py",
    "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py",
    "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py",
    "src/cascade_decoding/adapters/stim_supervised.py",
    "src/cascade_decoding/adapters/stim_batch.py",
    "src/cascade_decoding/data/decode_batch.py",
)
FUTURE_SOURCE_MODIFICATION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py",
    "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py",
    "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py",
    "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py",
    "src/cascade_decoding/evaluation/retry_record_target_payload_caller_contract_repair.py",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/retry_record_target_payload_caller_contract_repair.json",
    "artifacts/tables/retry_record_target_payload_caller_contract_repair_table.csv",
    "artifacts/reports/retry_record_target_payload_caller_contract_repair_report.md",
)
FUTURE_ALLOWED_REPAIR_SCOPE: Final[dict[str, bool]] = {
    "inspect_controlled_retry_caller_path": True,
    "identify_retry_record_builder_call_sites": True,
    "identify_supervised_batch_target_payload_capture_entrypoint": True,
    "add_bounded_caller_argument_payload_path": True,
    "pass_json_safe_target_payloads_to_b146_repaired_input_contract": True,
    "preserve_same_sample_identity_metadata": True,
    "preserve_target_source_provenance_metadata": True,
    "preserve_structured_unavailable_reasons": True,
    "update_validation_and_smoke_checks_for_caller_to_record_payload_routing": True,
    "generate_only_approved_future_artifacts": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "execution_during_b151": False,
    "caller_contract_repair_during_b151": False,
    "capture_during_b151": False,
    "retry_execution": False,
    "export_materialization": False,
    "invent_target_values": False,
    "derive_target_from_prediction": False,
    "derive_target_from_model_scores": False,
    "independent_target_resampling": False,
    "break_same_sample_identity": False,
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
    "docs_changes": False,
    "zip_regeneration": False,
}
FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "retry_record_target_payload_caller_contract_repair_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "task_id": "B152PSXTR",
    "source_head_used": "string",
    "approval_head_used": "string",
    "read_only_input_references": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "repair_execution_status": "object",
    "inspected_source_paths": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "modified_source_paths": "list",
    "caller_contract_status_before": "object",
    "caller_contract_status_after": "object",
    "retry_record_builder_call_site_status": "object",
    "supervised_batch_payload_capture_compatibility": "object",
    "target_payload_route_status": "object",
    "same_sample_identity_route_status": "object",
    "target_source_provenance_route_status": "object",
    "retry_record_input_contract_compatibility": "object",
    "validation_policy_before": "object",
    "validation_policy_after": "object",
    "unavailable_reason_policy": "object",
    "forbidden_actions_preserved": "object",
    "claim_boundaries": "object",
    "execution_boundary_metadata": "object",
    "generated_artifact_inventory_delta": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "recommended_next_gate": "retry_after_target_payload_caller_contract_repair_approval",
}
REQUIRED_FUTURE_VALIDATION_POLICY: Final[dict[str, bool]] = {
    "validate_caller_payload_same_sample_not_independently_resampled": True,
    "validate_payload_sourced_from_supervised_batch_gt_obs_or_logical_observable_or_dets_and_obs_slice": True,
    "validate_payload_not_prediction_derived": True,
    "validate_payload_not_score_derived": True,
    "validate_payload_values_json_safe_when_present": True,
    "validate_same_sample_identity_metadata_propagated_when_payload_present": True,
    "validate_source_provenance_metadata_propagated_when_payload_present": True,
    "validate_retry_record_builder_receives_payload_through_repaired_input_contract": True,
    "validate_unavailable_state_has_structured_reasons": True,
    "validate_no_metric_fields_computed": True,
    "validate_no_prediction_score_fields_repaired": True,
}
FUTURE_POST_REPAIR_INTERPRETATION: Final[dict[str, Any]] = {
    "if_caller_route_repaired_allowed_claims": (
        "caller contract can supply supervised-batch target payload to retry record input",
        "same-sample provenance route is structurally present",
        "payload route is ready for bounded retry",
    ),
    "forbidden_claims_without_future_bounded_retry_or_capture_artifact": (
        "actual target values are materialized",
        "model correctness",
        "decoder correctness",
        "LER",
        "accuracy",
        "performance improvement",
        "paper reproduction",
    ),
}
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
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
    "future_expected_artifact_inventory_increment": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_static_metadata_inputs": list(FUTURE_STATIC_METADATA_INPUTS),
    "future_source_inspection_scope": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "future_source_modification_scope": list(FUTURE_SOURCE_MODIFICATION_SCOPE),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_allowed_repair_scope": copy.deepcopy(FUTURE_ALLOWED_REPAIR_SCOPE),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "required_future_validation_policy": copy.deepcopy(
        REQUIRED_FUTURE_VALIDATION_POLICY
    ),
    "future_post_repair_interpretation": copy.deepcopy(
        FUTURE_POST_REPAIR_INTERPRETATION
    ),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "retry_record_target_payload_caller_contract_repair_approved_for_future_gate": True,
    "model_inference_still_forbidden": True,
    "metric_computation_still_forbidden": True,
    "score_prediction_repair_still_forbidden": True,
    "recommended_next_audit": "Audit-127PSXTA",
    "recommended_next_task": "retry_record_target_payload_caller_contract_repair_approval_audit",
}


def get_retry_record_target_payload_caller_contract_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B151PSXTA approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_retry_record_target_payload_caller_contract_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B151 approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B151PSXTA approval metadata mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B151PSXTA selected next gate mismatch")
    if metadata["future_execution_gate_name"] != FUTURE_EXECUTION_GATE_NAME:
        raise ValueError("B151PSXTA future execution gate mismatch")
    if metadata["future_boundary"] != FUTURE_BOUNDARY:
        raise ValueError("B151PSXTA future boundary mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B151PSXTA read-only input mismatch")
    if metadata["future_static_metadata_inputs"] != list(
        FUTURE_STATIC_METADATA_INPUTS
    ):
        raise ValueError("B151PSXTA static metadata input mismatch")
    if metadata["future_source_inspection_scope"] != list(
        FUTURE_SOURCE_INSPECTION_SCOPE
    ):
        raise ValueError("B151PSXTA source inspection scope mismatch")
    if metadata["future_source_modification_scope"] != list(
        FUTURE_SOURCE_MODIFICATION_SCOPE
    ):
        raise ValueError("B151PSXTA source modification scope mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B151PSXTA future artifact path mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B151PSXTA output schema mismatch")
    if any(value is not True for value in metadata["future_allowed_repair_scope"].values()):
        raise ValueError("B151PSXTA allowed repair scope missing")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B151PSXTA forbidden operation was approved")
    if any(
        value is not True
        for value in metadata["required_future_validation_policy"].values()
    ):
        raise ValueError("B151PSXTA validation policy missing")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B151PSXTA current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B151PSXTA future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B151PSXTA claim boundary mismatch")


__all__ = [
    "APPROVAL_POLICY",
    "SELECTED_NEXT_GATE",
    "FUTURE_EXECUTION_POLICY",
    "FUTURE_GENERATED_ARTIFACT_PATHS",
    "FUTURE_OUTPUT_SCHEMA",
    "get_retry_record_target_payload_caller_contract_repair_approval_metadata",
    "validate_retry_record_target_payload_caller_contract_repair_approval_metadata",
]
