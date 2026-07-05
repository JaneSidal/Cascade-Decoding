"""B141PSXTR approval gate for target materialization contract repair."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b141psxtr_target_materialization_contract_repair_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_target_materialization_contract_repair_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = "target_materialization_contract_repair_approval"
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b142psxtr_target_materialization_contract_repair"
)
FUTURE_EXECUTION_GATE_NAME: Final[str] = (
    "target-materialization-contract repair execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.target_materialization_contract_repair"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/target_materialization_contract_repair_smoke.py"
)
FUTURE_REPAIR_BOUNDARY: Final[str] = (
    "bounded_source_schema_repair_enabling_same_sample_target_gt_obs_value_"
    "materialization_in_controlled_retry_evaluation_records"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CURRENT_ARTIFACT_INVENTORY: Final[int] = 119
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 3
FUTURE_ARTIFACT_INVENTORY: Final[int] = 122

SOURCE_B140_POLICY: Final[str] = (
    "controlled_b140psxdi_target_materialization_contract_diagnosis_approval_gate"
)
SOURCE_B140_AUDIT: Final[str] = "Audit-116PSXDI"
SOURCE_B140_COMMIT: Final[str] = "bf09a89b418fa1a146caeec47e8a10f19cb687eb"
SOURCE_B139_POLICY: Final[str] = (
    "controlled_b139psxdi_post_retry_target_binding_unavailable_diagnosis"
)
SOURCE_B137_POLICY: Final[str] = (
    "controlled_b137psxte_retry_after_target_binding_repair_execution"
)
SOURCE_B135_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
SOURCE_B138_POLICY: Final[str] = (
    "controlled_b138psxdi_post_retry_target_binding_unavailable_diagnosis_"
    "approval_gate"
)
SOURCE_B136_POLICY: Final[str] = (
    "controlled_b136psxta_retry_after_target_binding_repair_approval_gate"
)
SOURCE_B134_POLICY: Final[str] = (
    "controlled_b134psxtr_target_gt_obs_source_binding_repair_approval_gate"
)

B139_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "post_retry_target_binding_unavailable_diagnosis.json",
    "artifacts/tables/post_retry_target_binding_unavailable_diagnosis_table.csv",
    "artifacts/reports/post_retry_target_binding_unavailable_diagnosis_report.md",
)
B137_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_retry_after_target_binding_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/"
    "controlled_retry_after_target_binding_repair_summary.json",
    "artifacts/tables/retry_after_target_binding_repair_availability_table.csv",
    "artifacts/reports/retry_after_target_binding_repair_report.md",
)
B135_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_target_gt_obs_source_binding_repair.json",
    "artifacts/tables/target_gt_obs_source_binding_repair_table.csv",
    "artifacts/reports/target_gt_obs_source_binding_repair_report.md",
)
B140_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/"
    "target_materialization_contract_diagnosis_approval.py",
)
B138_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/"
    "post_retry_target_binding_unavailable_diagnosis_approval.py",
)
B136_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py",
)
B134_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    B139_ARTIFACTS + B137_ARTIFACTS + B135_ARTIFACTS
)
FUTURE_STATIC_SOURCE_INPUTS: Final[tuple[str, ...]] = (
    B140_APPROVAL_SOURCES
    + B138_APPROVAL_SOURCES
    + B136_APPROVAL_SOURCES
    + B134_APPROVAL_SOURCES
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/target_materialization_contract_repair.json",
    "artifacts/tables/target_materialization_contract_repair_table.csv",
    "artifacts/reports/target_materialization_contract_repair_report.md",
)
FUTURE_ALLOWED_REPAIR_SCOPE: Final[dict[str, bool]] = {
    "locate_approved_same_sample_target_gt_obs_source": True,
    "pass_target_value_into_controlled_retry_evaluation_record_builders": True,
    "store_json_safe_target_value_if_available": True,
    "store_json_safe_gt_obs_if_available": True,
    "optionally_store_logical_observable_target_alias": True,
    "set_target_available_true_only_when_same_sample_value_present": True,
    "set_selected_target_field_to_materialized_source_field": True,
    "preserve_structured_unavailable_reasons_when_value_absent": True,
    "accept_and_require_approved_target_materialization_when_available": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "repair_execution_during_b141": False,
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
    "reject_target_available_true_with_null_target_value": True,
    "reject_target_available_false_with_non_null_target_value": True,
    "reject_gt_obs_available_true_with_null_gt_obs": True,
    "reject_selected_target_field_whose_value_is_null": True,
    "reject_target_value_derived_from_prediction": True,
    "reject_target_value_derived_from_score": True,
    "reject_invented_target_without_same_sample_evidence": True,
}
ALLOWED_TARGET_SOURCE_FIELDS: Final[tuple[str, ...]] = (
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
    "dets_and_obs_observable_slice_if_available",
)
FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "target_materialization_contract_repair_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "task_id": "B142PSXTR",
    "source_head_used": "string",
    "approval_head_used": "string",
    "read_only_input_references": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "static_source_input_references": list(FUTURE_STATIC_SOURCE_INPUTS),
    "repair_execution_status": "object",
    "modified_source_paths": "list",
    "target_materialization_contract_status_before": "object",
    "target_materialization_contract_status_after": "object",
    "same_sample_target_source_policy": "object",
    "allowed_target_source_fields": list(ALLOWED_TARGET_SOURCE_FIELDS),
    "target_value_materialization_policy": "object",
    "gt_obs_value_materialization_policy": "object",
    "validation_policy_before": "object",
    "validation_policy_after": "object",
    "unavailable_reason_policy": "object",
    "claim_boundaries": "object",
    "execution_boundary_metadata": "object",
    "generated_artifact_inventory_delta": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "required_next_audit": "Audit-118PSXTR",
}
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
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
    "future_repair_boundary": FUTURE_REPAIR_BOUNDARY,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "repository_internal_only": True,
    "pipeline_correctness_only": True,
    "target_value_materialization_restriction_lifted_for_future_repair": True,
    "model_inference_still_forbidden": True,
    "metric_computation_still_forbidden": True,
    "score_prediction_repair_still_forbidden": True,
    "source_b140_policy": SOURCE_B140_POLICY,
    "source_b140_audit": SOURCE_B140_AUDIT,
    "source_b140_commit": SOURCE_B140_COMMIT,
    "source_b140_approval_sources": list(B140_APPROVAL_SOURCES),
    "source_b139_policy": SOURCE_B139_POLICY,
    "source_b139_artifacts": list(B139_ARTIFACTS),
    "source_b137_policy": SOURCE_B137_POLICY,
    "source_b137_artifacts": list(B137_ARTIFACTS),
    "source_b135_policy": SOURCE_B135_POLICY,
    "source_b135_artifacts": list(B135_ARTIFACTS),
    "source_b138_policy": SOURCE_B138_POLICY,
    "source_b138_approval_sources": list(B138_APPROVAL_SOURCES),
    "source_b136_policy": SOURCE_B136_POLICY,
    "source_b136_approval_sources": list(B136_APPROVAL_SOURCES),
    "source_b134_policy": SOURCE_B134_POLICY,
    "source_b134_approval_sources": list(B134_APPROVAL_SOURCES),
    "current_artifact_inventory": CURRENT_ARTIFACT_INVENTORY,
    "future_expected_artifact_inventory_increment": (
        FUTURE_ARTIFACT_INVENTORY_INCREMENT
    ),
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_static_source_inputs": list(FUTURE_STATIC_SOURCE_INPUTS),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_allowed_repair_scope": copy.deepcopy(FUTURE_ALLOWED_REPAIR_SCOPE),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "required_future_validation_policy": copy.deepcopy(
        REQUIRED_FUTURE_VALIDATION_POLICY
    ),
    "allowed_target_source_fields": list(ALLOWED_TARGET_SOURCE_FIELDS),
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "recommended_next_audit": "Audit-117PSXTR",
    "recommended_next_task": "target_materialization_contract_repair_execution",
}


def get_target_materialization_contract_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B141PSXTR approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_target_materialization_contract_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B141 approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B141PSXTR approval metadata mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B141PSXTR selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("B141PSXTR future execution policy mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B141PSXTR read-only input mismatch")
    if metadata["future_static_source_inputs"] != list(FUTURE_STATIC_SOURCE_INPUTS):
        raise ValueError("B141PSXTR static source input mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B141PSXTR generated artifact path mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B141PSXTR output schema mismatch")
    if metadata["future_allowed_repair_scope"] != FUTURE_ALLOWED_REPAIR_SCOPE:
        raise ValueError("B141PSXTR allowed repair scope mismatch")
    if any(value is not True for value in metadata["future_allowed_repair_scope"].values()):
        raise ValueError("B141PSXTR required repair scope was not approved")
    forbidden = metadata["future_forbidden_operations"]
    if forbidden != FUTURE_FORBIDDEN_OPERATIONS:
        raise ValueError("B141PSXTR forbidden operation boundary mismatch")
    if any(value is not False for value in forbidden.values()):
        raise ValueError("B141PSXTR forbidden operation was approved")
    if metadata["required_future_validation_policy"] != REQUIRED_FUTURE_VALIDATION_POLICY:
        raise ValueError("B141PSXTR validation policy mismatch")
    if any(
        value is not True
        for value in metadata["required_future_validation_policy"].values()
    ):
        raise ValueError("B141PSXTR required validation policy was not approved")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B141PSXTR current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B141PSXTR future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B141PSXTR closed claim boundary mismatch")
