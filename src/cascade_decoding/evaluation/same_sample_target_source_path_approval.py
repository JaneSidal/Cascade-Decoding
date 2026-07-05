"""B143PSXTA approval gate for same-sample target source path repair."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b143psxta_same_sample_target_source_path_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_same_sample_target_source_path_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = "same_sample_target_source_path_approval"
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b144psxta_same_sample_target_source_path_repair_execution"
)
FUTURE_EXECUTION_GATE_NAME: Final[str] = (
    "same-sample target source path repair/execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.same_sample_target_source_path"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/same_sample_target_source_path_smoke.py"
)
FUTURE_BOUNDARY: Final[str] = (
    "bounded_source_data_interface_repair_making_actual_same_sample_target_"
    "gt_obs_logical_observable_values_available_to_controlled_retry_records"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CURRENT_ARTIFACT_INVENTORY: Final[int] = 122
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 3
FUTURE_ARTIFACT_INVENTORY: Final[int] = 125

SOURCE_B142_POLICY: Final[str] = (
    "controlled_b142psxtr_target_materialization_contract_repair"
)
SOURCE_B142_AUDIT: Final[str] = "Audit-118PSXTR"
SOURCE_B142_COMMIT: Final[str] = "301ef2ba4cae18d9e210a7508f2598dceb9edcf7"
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
    B142_ARTIFACTS + B139_ARTIFACTS + B137_ARTIFACTS + B135_ARTIFACTS
)
FUTURE_STATIC_METADATA_INPUTS: Final[tuple[str, ...]] = (
    B141_APPROVAL_SOURCES
    + B140_APPROVAL_SOURCES
    + B138_APPROVAL_SOURCES
    + B136_APPROVAL_SOURCES
    + B134_APPROVAL_SOURCES
)
FUTURE_SOURCE_INSPECTION_SCOPE: Final[tuple[str, ...]] = (
    "data pipeline / supervised batch generation code",
    "code that creates dets_and_obs",
    "code that slices gt_obs or logical observables",
    "record builder or artifact writer with case/sample identity",
    "controlled retry/evaluation record builders",
    "target materialization contract repair code",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/same_sample_target_source_path.json",
    "artifacts/tables/same_sample_target_source_path_table.csv",
    "artifacts/reports/same_sample_target_source_path_report.md",
)
FUTURE_ALLOWED_SCOPE: Final[dict[str, bool]] = {
    "statically_identify_canonical_same_sample_target_source": True,
    "locate_dets_and_obs_gt_obs_logical_target_num_obs_production": True,
    "add_bounded_source_path_into_controlled_retry_records": True,
    "pass_json_safe_same_sample_target_values_into_record_builders": True,
    "populate_target_value_if_available_when_actual_value_available": True,
    "populate_gt_obs_if_available_when_actual_value_available": True,
    "populate_logical_observable_target_if_available_when_actual_value_available": True,
    "preserve_target_available_gt_obs_available_consistency": True,
    "preserve_unavailable_reasons_when_no_same_sample_source": True,
    "add_bounded_validation_for_target_source_provenance": True,
    "add_bounded_validation_for_same_sample_identity": True,
    "create_only_approved_future_artifacts": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "execution_during_b143": False,
    "invent_target_values": False,
    "derive_target_from_prediction": False,
    "derive_target_from_model_scores": False,
    "retry_execution": False,
    "export_materialization": False,
    "per_sample_export": False,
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
    "validate_target_source_same_sample_not_independently_resampled": True,
    "validate_target_source_not_prediction_derived": True,
    "validate_target_source_not_score_derived": True,
    "validate_target_values_json_safe_when_present": True,
    "validate_target_available_matches_target_value": True,
    "validate_gt_obs_available_matches_gt_obs_value": True,
    "validate_selected_target_field_non_null_when_target_available": True,
    "validate_unavailable_state_has_structured_reasons": True,
}
FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "same_sample_target_source_path_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "task_id": "B144PSXTA",
    "source_head_used": "string",
    "approval_head_used": "string",
    "read_only_input_references": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "static_metadata_input_references": list(FUTURE_STATIC_METADATA_INPUTS),
    "execution_status": "object",
    "inspected_source_paths": "list",
    "canonical_target_source_status": "object",
    "dets_and_obs_source_status": "object",
    "num_obs_source_status": "object",
    "gt_obs_slice_status": "object",
    "logical_observable_target_source_status": "object",
    "same_sample_identity_policy": "object",
    "source_to_record_path_status": "object",
    "record_builder_input_contract_status": "object",
    "target_value_materialization_readiness": "object",
    "unavailable_reason_policy": "object",
    "evidence_references": "list",
    "modified_source_paths_if_any": "list",
    "claim_boundaries": "object",
    "execution_boundary_metadata": "object",
    "generated_artifact_inventory_delta": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "recommended_next_gate": (
        "retry_after_same_sample_target_source_path_repair_approval"
    ),
}
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_target_source_availability_as_model_correctness_claim",
    "no_target_materialization_as_model_correctness_claim",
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
    "source_b142_policy": SOURCE_B142_POLICY,
    "source_b142_audit": SOURCE_B142_AUDIT,
    "source_b142_commit": SOURCE_B142_COMMIT,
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
    "future_source_inspection_scope": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_allowed_scope": copy.deepcopy(FUTURE_ALLOWED_SCOPE),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "required_future_validation_policy": copy.deepcopy(
        REQUIRED_FUTURE_VALIDATION_POLICY
    ),
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "same_sample_target_source_path_opening_approved_for_future_gate": True,
    "model_inference_still_forbidden": True,
    "metric_computation_still_forbidden": True,
    "score_prediction_repair_still_forbidden": True,
    "recommended_next_audit": "Audit-119PSXTA",
    "recommended_next_task": "same_sample_target_source_path_approval_audit",
}


def get_same_sample_target_source_path_approval_metadata() -> dict[str, Any]:
    """Return fixed B143PSXTA approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_same_sample_target_source_path_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B143 approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B143PSXTA approval metadata mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B143PSXTA selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("B143PSXTA future execution policy mismatch")
    if metadata["future_boundary"] != FUTURE_BOUNDARY:
        raise ValueError("B143PSXTA future boundary mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B143PSXTA read-only input mismatch")
    if metadata["future_static_metadata_inputs"] != list(
        FUTURE_STATIC_METADATA_INPUTS
    ):
        raise ValueError("B143PSXTA static metadata input mismatch")
    if metadata["future_source_inspection_scope"] != list(
        FUTURE_SOURCE_INSPECTION_SCOPE
    ):
        raise ValueError("B143PSXTA source inspection scope mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B143PSXTA future artifact path mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B143PSXTA output schema mismatch")
    if any(value is not True for value in metadata["future_allowed_scope"].values()):
        raise ValueError("B143PSXTA allowed scope missing")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B143PSXTA forbidden operation was approved")
    if any(
        value is not True
        for value in metadata["required_future_validation_policy"].values()
    ):
        raise ValueError("B143PSXTA validation policy missing")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B143PSXTA current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B143PSXTA future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B143PSXTA claim boundary mismatch")
