"""B140PSXDI approval gate for target-materialization-contract diagnosis."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b140psxdi_target_materialization_contract_diagnosis_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_target_materialization_contract_diagnosis_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = (
    "target_materialization_contract_diagnosis_approval"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b141psxdi_target_materialization_contract_diagnosis"
)
FUTURE_EXECUTION_GATE_NAME: Final[str] = (
    "target-materialization-contract diagnosis execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.target_materialization_contract_diagnosis"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/target_materialization_contract_diagnosis_smoke.py"
)
FUTURE_EXECUTION_BOUNDARY: Final[str] = (
    "controlled_static_artifact_diagnosis_of_target_materialization_contract_"
    "and_same_sample_retry_record_path_after_b139"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CURRENT_ARTIFACT_INVENTORY: Final[int] = 119
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 3
FUTURE_ARTIFACT_INVENTORY: Final[int] = 122

SOURCE_B139_POLICY: Final[str] = (
    "controlled_b139psxdi_post_retry_target_binding_unavailable_diagnosis"
)
SOURCE_B139_AUDIT: Final[str] = "Audit-115PSXDI"
SOURCE_B139_COMMIT: Final[str] = "13b1f1cd2c5bfe5ec1b18670a024f381a9e1bb92"
SOURCE_B138_POLICY: Final[str] = (
    "controlled_b138psxdi_post_retry_target_binding_unavailable_diagnosis_"
    "approval_gate"
)
SOURCE_B137_POLICY: Final[str] = (
    "controlled_b137psxte_retry_after_target_binding_repair_execution"
)
SOURCE_B135_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
SOURCE_B136_POLICY: Final[str] = (
    "controlled_b136psxta_retry_after_target_binding_repair_approval_gate"
)
SOURCE_B134_POLICY: Final[str] = (
    "controlled_b134psxtr_target_gt_obs_source_binding_repair_approval_gate"
)
SOURCE_B133_POLICY: Final[str] = (
    "controlled_b133psxdi_post_retry_unavailable_diagnosis"
)
SOURCE_B131_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
SOURCE_B129_POLICY: Final[str] = (
    "controlled_b129psxir_probe_to_gated_inference_only_integration_repair"
)
SOURCE_B127_POLICY: Final[str] = (
    "controlled_b127psxpc_probe_reference_capture_for_gated_integration"
)
SOURCE_B125_POLICY: Final[str] = (
    "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_"
    "comparison"
)
SOURCE_B123_POLICY: Final[str] = (
    "controlled_b123psxri_followup_retry_after_source_repair_execution"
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
B133_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_post_retry_unavailable_diagnosis.json",
    "artifacts/tables/post_retry_unavailable_diagnosis_table.csv",
    "artifacts/reports/post_retry_unavailable_diagnosis_report.md",
)
B131_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_retry_after_probe_to_gated_integration_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/"
    "controlled_retry_after_probe_to_gated_integration_repair_summary.json",
    "artifacts/tables/"
    "retry_after_probe_to_gated_integration_repair_availability_table.csv",
    "artifacts/reports/retry_after_probe_to_gated_integration_repair_report.md",
)
B129_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_probe_to_gated_integration_repair.json",
    "artifacts/tables/probe_to_gated_integration_repair_table.csv",
    "artifacts/reports/probe_to_gated_integration_repair_report.md",
)
B127_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "probe_reference_capture_for_gated_integration.json",
    "artifacts/tables/probe_reference_capture_for_gated_integration_table.csv",
    "artifacts/reports/probe_reference_capture_for_gated_integration_report.md",
)
B125_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
    "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
    "artifacts/reports/"
    "followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
)
B123_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_retry_after_source_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_retry_after_source_repair_summary.json",
    "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
    "artifacts/reports/followup_retry_after_source_repair_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    B139_ARTIFACTS
    + B137_ARTIFACTS
    + B135_ARTIFACTS
    + B133_ARTIFACTS
    + B131_ARTIFACTS
    + B129_ARTIFACTS
    + B127_ARTIFACTS
    + B125_ARTIFACTS
    + B123_ARTIFACTS
)
FUTURE_STATIC_SOURCE_INPUTS: Final[tuple[str, ...]] = (
    B138_APPROVAL_SOURCES + B136_APPROVAL_SOURCES + B134_APPROVAL_SOURCES
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/target_materialization_contract_diagnosis.json",
    "artifacts/tables/target_materialization_contract_diagnosis_table.csv",
    "artifacts/reports/target_materialization_contract_diagnosis_report.md",
)
FUTURE_DIAGNOSIS_ALLOWED_SCOPE: Final[dict[str, bool]] = {
    "static_artifact_level_diagnosis": True,
    "inspect_b139_diagnosis_artifacts_and_evidence_references": True,
    "inspect_b137_retry_records_summary_report_table": True,
    "inspect_b135_target_gt_obs_binding_repair_artifacts": True,
    "inspect_prior_diagnosis_repair_retry_artifacts": True,
    "inspect_target_materialization_contract": True,
    "inspect_same_sample_target_materialization_path": True,
    "inspect_target_candidate_value_production": True,
    "inspect_target_availability_fields": True,
    "inspect_gt_obs_availability_fields": True,
    "inspect_retry_record_schema": True,
    "inspect_retry_output_schema": True,
    "inspect_target_gt_obs_source_binding_flow": True,
    "inspect_unavailable_reason_propagation": True,
    "preserve_descriptive_only_no_claim_boundary": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "diagnosis_execution_during_b140": False,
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
    "source_repair": False,
    "score_prediction_repair": False,
    "raw_tensor_export": False,
    "optional_debug_checkpoint_usage": False,
    "docs_changes": False,
    "zip_regeneration": False,
}
FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "target_materialization_contract_diagnosis_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "task_id": "B141PSXDI",
    "source_head_used": "string",
    "approval_head_used": "string",
    "read_only_input_references": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "static_source_input_references": list(FUTURE_STATIC_SOURCE_INPUTS),
    "diagnosis_execution_status": "object",
    "target_value_state_from_b139": "object",
    "gt_obs_value_state_from_b139": "object",
    "b139_ruled_in_causes": "list",
    "b139_ruled_out_causes": "list",
    "b139_remaining_unknowns": "list",
    "target_materialization_contract_status": "object",
    "same_sample_target_materialization_path_status": "object",
    "target_candidate_value_production_status": "object",
    "retry_record_target_value_field_status": "object",
    "retry_output_schema_binding_status": "object",
    "unavailable_reason_propagation_status": "object",
    "evidence_references": "list",
    "ruled_in_causes": "list",
    "ruled_out_causes": "list",
    "remaining_unknowns": "list",
    "recommended_next_gate": "object",
    "claim_boundaries": "object",
    "execution_boundary_metadata": "object",
    "generated_artifact_inventory_delta": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "required_next_audit": "Audit-117PSXDI",
}
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_retry_success_as_model_correctness_claim",
    "no_target_repair_success_guarantee_claim",
    "no_diagnosis_completeness_guarantee_claim",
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
    "future_execution_boundary": FUTURE_EXECUTION_BOUNDARY,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "repository_internal_only": True,
    "pipeline_correctness_only": True,
    "source_b139_policy": SOURCE_B139_POLICY,
    "source_b139_audit": SOURCE_B139_AUDIT,
    "source_b139_commit": SOURCE_B139_COMMIT,
    "source_b139_artifacts": list(B139_ARTIFACTS),
    "source_b138_policy": SOURCE_B138_POLICY,
    "source_b138_approval_sources": list(B138_APPROVAL_SOURCES),
    "source_b137_policy": SOURCE_B137_POLICY,
    "source_b137_artifacts": list(B137_ARTIFACTS),
    "source_b135_policy": SOURCE_B135_POLICY,
    "source_b135_artifacts": list(B135_ARTIFACTS),
    "source_b136_policy": SOURCE_B136_POLICY,
    "source_b136_approval_sources": list(B136_APPROVAL_SOURCES),
    "source_b134_policy": SOURCE_B134_POLICY,
    "source_b134_approval_sources": list(B134_APPROVAL_SOURCES),
    "source_b133_policy": SOURCE_B133_POLICY,
    "source_b133_artifacts": list(B133_ARTIFACTS),
    "source_b131_policy": SOURCE_B131_POLICY,
    "source_b131_artifacts": list(B131_ARTIFACTS),
    "source_b129_policy": SOURCE_B129_POLICY,
    "source_b129_artifacts": list(B129_ARTIFACTS),
    "source_b127_policy": SOURCE_B127_POLICY,
    "source_b127_artifacts": list(B127_ARTIFACTS),
    "source_b125_policy": SOURCE_B125_POLICY,
    "source_b125_artifacts": list(B125_ARTIFACTS),
    "source_b123_policy": SOURCE_B123_POLICY,
    "source_b123_artifacts": list(B123_ARTIFACTS),
    "current_artifact_inventory": CURRENT_ARTIFACT_INVENTORY,
    "future_expected_artifact_inventory_increment": (
        FUTURE_ARTIFACT_INVENTORY_INCREMENT
    ),
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_static_source_inputs": list(FUTURE_STATIC_SOURCE_INPUTS),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_diagnosis_allowed_scope": copy.deepcopy(FUTURE_DIAGNOSIS_ALLOWED_SCOPE),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "recommended_next_audit": "Audit-116PSXDI",
    "recommended_next_task": "target_materialization_contract_diagnosis",
}


def get_target_materialization_contract_diagnosis_approval_metadata() -> dict[str, Any]:
    """Return fixed B140PSXDI approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_target_materialization_contract_diagnosis_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B140 approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B140PSXDI approval metadata mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B140PSXDI selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("B140PSXDI future execution policy mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B140PSXDI read-only inputs mismatch")
    if metadata["future_static_source_inputs"] != list(FUTURE_STATIC_SOURCE_INPUTS):
        raise ValueError("B140PSXDI static source inputs mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B140PSXDI future generated paths mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B140PSXDI future schema mismatch")
    forbidden = metadata["future_forbidden_operations"]
    if forbidden != FUTURE_FORBIDDEN_OPERATIONS:
        raise ValueError("B140PSXDI forbidden operation boundary mismatch")
    if any(value is not False for value in forbidden.values()):
        raise ValueError("B140PSXDI forbidden operation was approved")
    allowed = metadata["future_diagnosis_allowed_scope"]
    if allowed != FUTURE_DIAGNOSIS_ALLOWED_SCOPE:
        raise ValueError("B140PSXDI allowed scope mismatch")
    if any(value is not True for value in allowed.values()):
        raise ValueError("B140PSXDI required allowed scope was closed")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B140PSXDI current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B140PSXDI future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B140PSXDI closed claim boundary mismatch")
