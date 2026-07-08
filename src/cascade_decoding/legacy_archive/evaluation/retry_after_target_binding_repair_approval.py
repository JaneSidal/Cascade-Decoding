"""B136PSXTA approval gate for retry after target binding repair."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b136psxta_retry_after_target_binding_repair_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_retry_after_target_binding_repair_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = "retry_after_target_binding_repair_approval"
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b137psxte_retry_after_target_binding_repair_execution"
)
FUTURE_EXECUTION_GATE_NAME: Final[str] = (
    "retry-after-target-binding-repair execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_retry_after_target_binding_repair"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_retry_after_target_binding_repair_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"

SOURCE_TARGET_BINDING_REPAIR_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
SOURCE_TARGET_BINDING_REPAIR_AUDIT: Final[str] = "Audit-111PSXTR"
SOURCE_TARGET_BINDING_REPAIR_COMMIT: Final[str] = (
    "0b4b81db352a61c2bc2d5c51ea8d03ad339cf28f"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b134psxtr_target_gt_obs_source_binding_repair_approval_gate"
)
SOURCE_APPROVAL_AUDIT: Final[str] = "Audit-110PSXTR"
SOURCE_POST_RETRY_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b133psxdi_post_retry_unavailable_diagnosis"
)
SOURCE_POST_RETRY_DIAGNOSIS_AUDIT: Final[str] = "Audit-109PSXDI"
SOURCE_POST_RETRY_DIAGNOSIS_COMMIT: Final[str] = (
    "dbbffa97e05e9b630e2879cf121dcfb51e037315"
)
SOURCE_RETRY_AFTER_REPAIR_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
SOURCE_RETRY_AFTER_REPAIR_AUDIT: Final[str] = "Audit-107PSXRE"
SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_probe_to_gated_integration_repair"
)
SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT: Final[int] = 8
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b129psxir_probe_to_gated_inference_only_integration_repair"
)
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-105PSXIR"
SOURCE_CAPTURE_POLICY: Final[str] = (
    "controlled_b127psxpc_probe_reference_capture_for_gated_integration"
)
SOURCE_CAPTURE_AUDIT: Final[str] = "Audit-103PSXPC"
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
BOUNDED_MLP_HEAD_TRAINING_POLICY: Final[str] = "deferred_not_approved"
SCORE_PREDICTION_REPAIR_POLICY: Final[str] = "deferred_not_approved"
CURRENT_ARTIFACT_INVENTORY: Final[int] = 112
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 4
FUTURE_ARTIFACT_INVENTORY: Final[int] = 116

SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json",
    "artifacts/tables/target_gt_obs_source_binding_repair_table.csv",
    "artifacts/reports/target_gt_obs_source_binding_repair_report.md",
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
SOURCE_APPROVAL_ARTIFACTS: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS
    + SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS
    + SOURCE_REPAIR_ARTIFACTS
    + SOURCE_CAPTURE_ARTIFACTS
    + SOURCE_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_ARTIFACTS
)
FUTURE_STATIC_METADATA_INPUTS: Final[tuple[str, ...]] = SOURCE_APPROVAL_ARTIFACTS
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_summary.json",
    "artifacts/tables/retry_after_target_binding_repair_availability_table.csv",
    "artifacts/reports/retry_after_target_binding_repair_report.md",
)
FUTURE_ALLOWED_OPERATIONS: Final[dict[str, bool]] = {
    "validate_b136_metadata": True,
    "validate_b135_target_binding_repair_artifacts": True,
    "validate_b134_approval_metadata": True,
    "validate_b133_post_retry_diagnosis_artifacts": True,
    "validate_b131_retry_after_repair_artifacts": True,
    "validate_b129_repair_artifacts": True,
    "validate_b127_capture_artifacts": True,
    "validate_b125_diagnosis_artifacts": True,
    "validate_b123_retry_artifacts": True,
    "read_only_approved_artifact_inputs": True,
    "use_repaired_target_gt_obs_source_binding_contract": True,
    "run_bounded_retry_after_target_binding_repair": True,
    "write_only_approved_future_artifacts": True,
    "preserve_descriptive_only_no_claim_boundary": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "additional_source_repair": False,
    "score_prediction_repair": False,
    "checkpoint_model_binding_repair": False,
    "broad_experiment_rerun": False,
    "optional_debug_checkpoint_usage": False,
    "raw_tensor_export": False,
    "model_inference_outside_bounded_retry": False,
    "checkpoint_loading": False,
    "checkpoint_deserialization": False,
    "stim_execution": False,
    "pymatching_execution": False,
    "torch_execution_outside_future_retry_contract": False,
    "training": False,
    "retraining": False,
    "benchmark_evaluation": False,
    "timing_performance_measurement": False,
    "d7_cases": False,
    "metric_computation": False,
    "ler_computation": False,
    "accuracy_computation": False,
    "confusion_metric_computation": False,
    "statistical_significance": False,
    "threshold_sweep": False,
    "calibration": False,
    "paper_comparison": False,
    "paper_reproduction": False,
    "performance_claim": False,
    "model_accuracy_claim": False,
    "model_vs_baseline_better_worse_claim": False,
    "lower_higher_ler_claim": False,
    "speedup_latency_throughput_claim": False,
    "threshold_optimization_success_claim": False,
    "production_threshold_selection": False,
    "target_repair_success_guarantee": False,
    "docs_changes": False,
    "zip_regeneration": False,
}
FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "controlled_retry_after_target_binding_repair_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "approval_audit": "Audit-112PSXTA",
    "source_target_binding_repair_policy": SOURCE_TARGET_BINDING_REPAIR_POLICY,
    "source_target_binding_repair_audit": SOURCE_TARGET_BINDING_REPAIR_AUDIT,
    "source_target_binding_repair_commit": SOURCE_TARGET_BINDING_REPAIR_COMMIT,
    "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
    "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
    "source_retry_after_repair_export_record_mode": (
        SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    ),
    "source_retry_after_repair_jsonl_record_count": (
        SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
    ),
    "repository_internal_only": True,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "pipeline_correctness_only": True,
    "unavailable_state_is_not_decoder_failure": True,
    "retry_execution_status": "object",
    "target_gt_obs_binding_validation_status": "object",
    "unavailable_state_if_any": "object",
    "observed_structural_consistency": "object",
    "claim_boundaries": "object",
    "execution_boundary_metadata": "object",
    "read_only_input_references": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "generated_artifact_inventory_delta": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "required_next_audit": "Audit-113PSXTE",
    "recommended_next_gates": [
        "post_retry_after_target_binding_repair_audit_or_diagnosis"
    ],
}
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_retry_success_as_model_correctness_claim",
    "no_target_repair_success_guarantee_claim",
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
    "future_execution_gate_name": FUTURE_EXECUTION_GATE_NAME,
    "future_execution_policy": FUTURE_EXECUTION_POLICY,
    "future_execution_module": FUTURE_EXECUTION_MODULE,
    "future_execution_smoke": FUTURE_EXECUTION_SMOKE,
    "future_execution_boundary": (
        "controlled_retry_after_b135_target_gt_obs_source_binding_repair_only"
    ),
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "repository_internal_only": True,
    "pipeline_correctness_only": True,
    "unavailable_state_is_not_decoder_failure": True,
    "source_target_binding_repair_policy": SOURCE_TARGET_BINDING_REPAIR_POLICY,
    "source_target_binding_repair_audit": SOURCE_TARGET_BINDING_REPAIR_AUDIT,
    "source_target_binding_repair_commit": SOURCE_TARGET_BINDING_REPAIR_COMMIT,
    "source_target_binding_repair_artifacts": list(
        SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS
    ),
    "source_approval_policy": SOURCE_APPROVAL_POLICY,
    "source_approval_audit": SOURCE_APPROVAL_AUDIT,
    "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
    "source_post_retry_diagnosis_audit": SOURCE_POST_RETRY_DIAGNOSIS_AUDIT,
    "source_post_retry_diagnosis_commit": SOURCE_POST_RETRY_DIAGNOSIS_COMMIT,
    "source_post_retry_diagnosis_artifacts": list(
        SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS
    ),
    "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
    "source_retry_after_repair_audit": SOURCE_RETRY_AFTER_REPAIR_AUDIT,
    "source_retry_after_repair_export_record_mode": (
        SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    ),
    "source_retry_after_repair_jsonl_record_count": (
        SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
    ),
    "source_retry_after_repair_artifacts": list(
        SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS
    ),
    "source_repair_policy": SOURCE_REPAIR_POLICY,
    "source_repair_audit": SOURCE_REPAIR_AUDIT,
    "source_repair_artifacts": list(SOURCE_REPAIR_ARTIFACTS),
    "source_capture_policy": SOURCE_CAPTURE_POLICY,
    "source_capture_audit": SOURCE_CAPTURE_AUDIT,
    "source_capture_artifacts": list(SOURCE_CAPTURE_ARTIFACTS),
    "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
    "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
    "source_diagnosis_artifacts": list(SOURCE_DIAGNOSIS_ARTIFACTS),
    "source_retry_policy": SOURCE_RETRY_POLICY,
    "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
    "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
    "source_retry_artifacts": list(SOURCE_RETRY_ARTIFACTS),
    "bounded_mlp_head_training_policy": BOUNDED_MLP_HEAD_TRAINING_POLICY,
    "score_prediction_repair_policy": SCORE_PREDICTION_REPAIR_POLICY,
    "current_artifact_inventory": CURRENT_ARTIFACT_INVENTORY,
    "future_expected_artifact_inventory_increment": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_static_metadata_inputs": list(FUTURE_STATIC_METADATA_INPUTS),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_allowed_operations": copy.deepcopy(FUTURE_ALLOWED_OPERATIONS),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "recommended_next_audit": "Audit-112PSXTA",
    "recommended_next_task": "controlled_retry_after_target_binding_repair_execution",
}


def get_retry_after_target_binding_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B136PSXTA approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_retry_after_target_binding_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B136 approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B136PSXTA approval metadata mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B136PSXTA selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("B136PSXTA future execution policy mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B136PSXTA read-only inputs mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B136PSXTA future generated paths mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B136PSXTA future schema mismatch")
    forbidden = metadata["future_forbidden_operations"]
    if forbidden != FUTURE_FORBIDDEN_OPERATIONS:
        raise ValueError("B136PSXTA forbidden operation boundary mismatch")
    if any(value is not False for value in forbidden.values()):
        raise ValueError("B136PSXTA forbidden operation was approved")
    if (
        metadata["source_target_binding_repair_policy"]
        != SOURCE_TARGET_BINDING_REPAIR_POLICY
    ):
        raise ValueError("B136PSXTA source target binding policy mismatch")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B136PSXTA current artifact inventory mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B136PSXTA future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B136PSXTA closed claim boundary mismatch")
