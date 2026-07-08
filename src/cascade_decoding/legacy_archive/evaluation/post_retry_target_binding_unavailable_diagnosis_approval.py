"""B138PSXDI approval gate for post-retry target-binding diagnosis."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b138psxdi_post_retry_target_binding_unavailable_diagnosis_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_post_retry_target_binding_unavailable_diagnosis_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = (
    "post_retry_target_binding_unavailable_diagnosis_approval"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b139psxdi_post_retry_target_binding_unavailable_diagnosis"
)
FUTURE_EXECUTION_GATE_NAME: Final[str] = (
    "post-retry target-binding unavailable diagnosis execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_post_retry_target_binding_unavailable_diagnosis"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_post_retry_target_binding_unavailable_diagnosis_smoke.py"
)
FUTURE_EXECUTION_BOUNDARY: Final[str] = (
    "controlled_static_artifact_diagnosis_after_b135_target_binding_repair_and_b137_retry_only"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CURRENT_ARTIFACT_INVENTORY: Final[int] = 116
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 3
FUTURE_ARTIFACT_INVENTORY: Final[int] = 119

SOURCE_RETRY_AFTER_TARGET_BINDING_REPAIR_POLICY: Final[str] = (
    "controlled_b137psxte_retry_after_target_binding_repair_execution"
)
SOURCE_RETRY_AFTER_TARGET_BINDING_REPAIR_AUDIT: Final[str] = "Audit-113PSXRE"
SOURCE_RETRY_AFTER_TARGET_BINDING_REPAIR_COMMIT: Final[str] = (
    "796b927130dcc2938174e96bf5c7e4d74e191464"
)
SOURCE_RETRY_AFTER_TARGET_BINDING_APPROVAL_POLICY: Final[str] = (
    "controlled_b136psxta_retry_after_target_binding_repair_approval_gate"
)
SOURCE_RETRY_AFTER_TARGET_BINDING_APPROVAL_AUDIT: Final[str] = "Audit-112PSXTA"
SOURCE_TARGET_BINDING_REPAIR_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
SOURCE_TARGET_BINDING_REPAIR_AUDIT: Final[str] = "Audit-111PSXTR"
SOURCE_TARGET_BINDING_REPAIR_COMMIT: Final[str] = (
    "0b4b81db352a61c2bc2d5c51ea8d03ad339cf28f"
)
SOURCE_TARGET_BINDING_APPROVAL_POLICY: Final[str] = (
    "controlled_b134psxtr_target_gt_obs_source_binding_repair_approval_gate"
)
SOURCE_POST_RETRY_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b133psxdi_post_retry_unavailable_diagnosis"
)
SOURCE_RETRY_AFTER_REPAIR_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b129psxir_probe_to_gated_inference_only_integration_repair"
)
SOURCE_CAPTURE_POLICY: Final[str] = (
    "controlled_b127psxpc_probe_reference_capture_for_gated_integration"
)
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison"
)
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b123psxri_followup_retry_after_source_repair_execution"
)

SOURCE_RETRY_AFTER_TARGET_BINDING_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_summary.json",
    "artifacts/tables/retry_after_target_binding_repair_availability_table.csv",
    "artifacts/reports/retry_after_target_binding_repair_report.md",
)
SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json",
    "artifacts/tables/target_gt_obs_source_binding_repair_table.csv",
    "artifacts/reports/target_gt_obs_source_binding_repair_report.md",
)
SOURCE_RETRY_AFTER_TARGET_BINDING_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py",
)
SOURCE_TARGET_BINDING_APPROVAL_SOURCES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
)
SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_post_retry_unavailable_diagnosis.json",
    "artifacts/tables/post_retry_unavailable_diagnosis_table.csv",
    "artifacts/reports/post_retry_unavailable_diagnosis_report.md",
)
SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_retry_after_probe_to_gated_integration_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_retry_after_probe_to_gated_integration_repair_summary.json",
    "artifacts/tables/retry_after_probe_to_gated_integration_repair_availability_table.csv",
    "artifacts/reports/retry_after_probe_to_gated_integration_repair_report.md",
)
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
    SOURCE_RETRY_AFTER_TARGET_BINDING_ARTIFACTS
    + SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS
    + SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS
    + SOURCE_REPAIR_ARTIFACTS
    + SOURCE_CAPTURE_ARTIFACTS
    + SOURCE_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_ARTIFACTS
)
FUTURE_STATIC_SOURCE_INPUTS: Final[tuple[str, ...]] = (
    SOURCE_RETRY_AFTER_TARGET_BINDING_APPROVAL_SOURCES
    + SOURCE_TARGET_BINDING_APPROVAL_SOURCES
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/post_retry_target_binding_unavailable_diagnosis.json",
    "artifacts/tables/post_retry_target_binding_unavailable_diagnosis_table.csv",
    "artifacts/reports/post_retry_target_binding_unavailable_diagnosis_report.md",
)
FUTURE_DIAGNOSIS_ALLOWED_SCOPE: Final[dict[str, bool]] = {
    "static_artifact_level_diagnosis": True,
    "inspect_b137_summary_records_table_report": True,
    "inspect_b135_target_binding_repair_artifacts": True,
    "inspect_prior_diagnosis_repair_retry_artifacts": True,
    "inspect_relevant_source_paths_for_target_availability_flow": True,
    "inspect_target_gt_obs_availability_schema_fields": True,
    "inspect_unavailable_reason_and_structural_consistency_fields": True,
    "preserve_descriptive_only_no_claim_boundary": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "diagnosis_execution_during_b138": False,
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
    "schema_version": "post_retry_target_binding_unavailable_diagnosis_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "task_id": "B139PSXDI",
    "source_head_used": "string",
    "approval_head_used": "string",
    "read_only_input_references": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "static_source_input_references": list(FUTURE_STATIC_SOURCE_INPUTS),
    "diagnosis_execution_status": "object",
    "target_value_state": "object",
    "gt_obs_value_state": "object",
    "target_gt_obs_binding_validation_status_from_b137": "object",
    "unavailable_reason_candidates": "list",
    "evidence_references": "list",
    "ruled_in_causes": "list",
    "ruled_out_causes": "list",
    "remaining_unknowns": "list",
    "recommended_next_gate": "object",
    "claim_boundaries": "object",
    "execution_boundary_metadata": "object",
    "generated_artifact_inventory_delta": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "required_next_audit": "Audit-115PSXDI",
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
    "source_retry_after_target_binding_repair_policy": (
        SOURCE_RETRY_AFTER_TARGET_BINDING_REPAIR_POLICY
    ),
    "source_retry_after_target_binding_repair_audit": (
        SOURCE_RETRY_AFTER_TARGET_BINDING_REPAIR_AUDIT
    ),
    "source_retry_after_target_binding_repair_commit": (
        SOURCE_RETRY_AFTER_TARGET_BINDING_REPAIR_COMMIT
    ),
    "source_retry_after_target_binding_repair_artifacts": list(
        SOURCE_RETRY_AFTER_TARGET_BINDING_ARTIFACTS
    ),
    "source_retry_after_target_binding_approval_policy": (
        SOURCE_RETRY_AFTER_TARGET_BINDING_APPROVAL_POLICY
    ),
    "source_retry_after_target_binding_approval_audit": (
        SOURCE_RETRY_AFTER_TARGET_BINDING_APPROVAL_AUDIT
    ),
    "source_retry_after_target_binding_approval_sources": list(
        SOURCE_RETRY_AFTER_TARGET_BINDING_APPROVAL_SOURCES
    ),
    "source_target_binding_repair_policy": SOURCE_TARGET_BINDING_REPAIR_POLICY,
    "source_target_binding_repair_audit": SOURCE_TARGET_BINDING_REPAIR_AUDIT,
    "source_target_binding_repair_commit": SOURCE_TARGET_BINDING_REPAIR_COMMIT,
    "source_target_binding_repair_artifacts": list(
        SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS
    ),
    "source_target_binding_approval_policy": SOURCE_TARGET_BINDING_APPROVAL_POLICY,
    "source_target_binding_approval_sources": list(
        SOURCE_TARGET_BINDING_APPROVAL_SOURCES
    ),
    "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
    "source_post_retry_diagnosis_artifacts": list(
        SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS
    ),
    "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
    "source_retry_after_repair_artifacts": list(SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS),
    "source_repair_policy": SOURCE_REPAIR_POLICY,
    "source_repair_artifacts": list(SOURCE_REPAIR_ARTIFACTS),
    "source_capture_policy": SOURCE_CAPTURE_POLICY,
    "source_capture_artifacts": list(SOURCE_CAPTURE_ARTIFACTS),
    "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
    "source_diagnosis_artifacts": list(SOURCE_DIAGNOSIS_ARTIFACTS),
    "source_retry_policy": SOURCE_RETRY_POLICY,
    "source_retry_artifacts": list(SOURCE_RETRY_ARTIFACTS),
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
    "recommended_next_audit": "Audit-114PSXDI",
    "recommended_next_task": (
        "controlled_post_retry_target_binding_unavailable_diagnosis"
    ),
}


def get_post_retry_target_binding_unavailable_diagnosis_approval_metadata() -> dict[str, Any]:
    """Return fixed B138PSXDI approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_post_retry_target_binding_unavailable_diagnosis_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B138 approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B138PSXDI approval metadata mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B138PSXDI selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("B138PSXDI future execution policy mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B138PSXDI read-only inputs mismatch")
    if metadata["future_static_source_inputs"] != list(FUTURE_STATIC_SOURCE_INPUTS):
        raise ValueError("B138PSXDI static source inputs mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B138PSXDI future generated paths mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B138PSXDI future schema mismatch")
    forbidden = metadata["future_forbidden_operations"]
    if forbidden != FUTURE_FORBIDDEN_OPERATIONS:
        raise ValueError("B138PSXDI forbidden operation boundary mismatch")
    if any(value is not False for value in forbidden.values()):
        raise ValueError("B138PSXDI forbidden operation was approved")
    allowed = metadata["future_diagnosis_allowed_scope"]
    if allowed != FUTURE_DIAGNOSIS_ALLOWED_SCOPE:
        raise ValueError("B138PSXDI allowed scope mismatch")
    if any(value is not True for value in allowed.values()):
        raise ValueError("B138PSXDI required allowed scope was closed")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B138PSXDI current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B138PSXDI future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B138PSXDI closed claim boundary mismatch")
