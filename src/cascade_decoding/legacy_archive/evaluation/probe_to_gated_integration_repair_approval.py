"""B128PSXIR approval gate for probe-to-gated integration repair."""

from __future__ import annotations

import copy
from typing import Final


_CAPTURE_ARTIFACTS: Final[list[str]] = [
    "artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json",
    "artifacts/tables/probe_reference_capture_for_gated_integration_table.csv",
    "artifacts/reports/probe_reference_capture_for_gated_integration_report.md",
]
_DIAGNOSIS_ARTIFACTS: Final[list[str]] = [
    "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
    "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
    "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
]
_RETRY_ARTIFACTS: Final[list[str]] = [
    "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json",
    "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
    "artifacts/reports/followup_retry_after_source_repair_report.md",
]
_SOURCE_INSPECTION_SCOPE: Final[list[str]] = [
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_probe_reference_capture_for_gated_integration.py",
    "src/cascade_decoding/evaluation/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.py",
    "src/cascade_decoding/evaluation/controlled_followup_source_repair_after_unavailable_diagnosis.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
    "src/cascade_decoding/evaluation/probe_to_gated_integration_repair_approval.py",
]
_SMOKE_INSPECTION_SCOPE: Final[list[str]] = [
    "scripts/smoke/controlled_followup_retry_after_source_repair_smoke.py",
    "scripts/smoke/controlled_probe_reference_capture_for_gated_integration_smoke.py",
    "scripts/smoke/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison_smoke.py",
    "scripts/smoke/controlled_followup_source_repair_after_unavailable_diagnosis_smoke.py",
    "scripts/smoke/controlled_post_repair_per_sample_export_retry_smoke.py",
]
_SOURCE_MODIFICATION_SCOPE: Final[list[str]] = [
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
]
_FUTURE_CREATED_FILES: Final[list[str]] = [
    "src/cascade_decoding/evaluation/controlled_probe_to_gated_integration_repair.py",
    "scripts/smoke/controlled_probe_to_gated_integration_repair_smoke.py",
]
_FUTURE_ARTIFACTS: Final[list[str]] = [
    "artifacts/per_sample_diagnostics/controlled_probe_to_gated_integration_repair.json",
    "artifacts/tables/probe_to_gated_integration_repair_table.csv",
    "artifacts/reports/probe_to_gated_integration_repair_report.md",
]
_REPAIR_DOMAINS: Final[list[dict]] = [
    {
        "domain_id": "target_gt_obs_extraction_bridge_domain",
        "repair_goal": "expose_target_gt_obs_extraction_for_future_retry",
        "source_capture_basis": "target_label_construction_path",
        "source_diagnosis_basis": "H001 target_gt_obs_extraction",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["target_gt_obs_extraction_hook"],
        "validation_requirements": ["schema_only_no_execution", "unavailable_fallback_preserved"],
        "non_goals": ["run_retry", "run_model_inference", "claim_decoder_quality"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
    {
        "domain_id": "input_feature_construction_alignment_domain",
        "repair_goal": "align_input_feature_construction_for_future_retry",
        "source_capture_basis": "input_feature_construction_path",
        "source_diagnosis_basis": "H001 target_gt_obs_extraction",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["input_feature_alignment_hook"],
        "validation_requirements": ["schema_only_no_execution", "same_sample_alignment_preserved"],
        "non_goals": ["run_probe", "train_model", "compute_metrics"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
    {
        "domain_id": "score_logit_probability_materialization_bridge_domain",
        "repair_goal": "expose_score_logit_probability_materialization_for_future_retry",
        "source_capture_basis": "score_logit_probability_path",
        "source_diagnosis_basis": "H002 model_score_materialization",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["score_logit_probability_materialization_hook"],
        "validation_requirements": ["schema_only_no_execution", "no_invented_scores"],
        "non_goals": ["compute_scores", "run_model_inference", "threshold_optimization"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
    {
        "domain_id": "prediction_materialization_bridge_domain",
        "repair_goal": "expose_prediction_materialization_for_future_retry",
        "source_capture_basis": "threshold_prediction_path",
        "source_diagnosis_basis": "H002 model_score_materialization",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["prediction_materialization_hook"],
        "validation_requirements": ["schema_only_no_execution", "no_production_threshold_selection"],
        "non_goals": ["select_threshold", "compute_predictions", "claim_accuracy"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
    {
        "domain_id": "record_writer_schema_bridge_domain",
        "repair_goal": "preserve_record_writer_schema_for_future_retry",
        "source_capture_basis": "artifact_writer_path",
        "source_diagnosis_basis": "H003 branch_or_lineage_reconciliation",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["record_writer_schema_bridge"],
        "validation_requirements": ["schema_only_no_execution", "downstream_readiness_keys_preserved"],
        "non_goals": ["write_retry_records", "create_raw_tensor_artifacts", "create_checkpoint_artifacts"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
    {
        "domain_id": "unavailable_fallback_preservation_domain",
        "repair_goal": "preserve_unavailable_fallback_reasons_for_future_retry",
        "source_capture_basis": "branch_lineage_availability_status",
        "source_diagnosis_basis": "H003 branch_or_lineage_reconciliation",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["unavailable_fallback_preservation"],
        "validation_requirements": ["schema_only_no_execution", "unavailable_state_not_decoder_failure"],
        "non_goals": ["claim_decoder_failure", "claim_b123_success", "drop_unavailable_reasons"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
    {
        "domain_id": "same_sample_alignment_preservation_domain",
        "repair_goal": "preserve_fixed_seed_same_sample_alignment_for_future_retry",
        "source_capture_basis": "input_feature_construction_path",
        "source_diagnosis_basis": "H004 training_vs_inference_boundary",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["same_sample_alignment_preservation"],
        "validation_requirements": ["schema_only_no_execution", "fixed_seed_alignment_preserved"],
        "non_goals": ["run_d7", "run_benchmark", "measure_timing"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
    {
        "domain_id": "branch_lineage_reference_preservation_domain",
        "repair_goal": "preserve_probe_reference_lineage_without_probe_execution",
        "source_capture_basis": "branch_lineage_availability_status",
        "source_diagnosis_basis": "H003 branch_or_lineage_reconciliation",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["branch_lineage_reference_preservation"],
        "validation_requirements": ["schema_only_no_execution", "probe_context_remains_reference_only"],
        "non_goals": ["inspect_scripts_probe_directly", "copy_probe_artifacts", "claim_probe_success_as_gated_success"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
    {
        "domain_id": "next_retry_readiness_domain",
        "repair_goal": "prepare_future_retry_readiness_without_running_retry",
        "source_capture_basis": "captured_probe_path_summary",
        "source_diagnosis_basis": "H004 training_vs_inference_boundary",
        "approved_source_inputs": list(_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
        "allowed_code_changes": ["next_retry_readiness_schema_bridge"],
        "validation_requirements": ["schema_only_no_execution", "future_retry_requires_separate_approval"],
        "non_goals": ["run_b123", "run_retry_export_materialization", "approve_training"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "separately_approved_retry_after_repair_audit",
    },
]
_FUTURE_JSON_SCHEMA: Final[dict] = {
    "schema_version": "controlled_probe_to_gated_integration_repair_v0",
    "artifact_policy": "controlled_b129psxir_probe_to_gated_inference_only_integration_repair",
    "source_approval_policy": "controlled_b128psxir_probe_to_gated_integration_repair_approval_gate",
    "required_keys": [
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "selected_next_gate",
        "deferred_next_gate",
        "source_capture_policy",
        "source_capture_audit",
        "source_capture_commit",
        "source_diagnosis_policy",
        "source_diagnosis_audit",
        "source_retry_policy",
        "source_retry_export_record_mode",
        "source_retry_jsonl_record_count",
        "probe_context_policy",
        "probe_context_interpretation",
        "repository_internal_only",
        "result_language_scope",
        "pipeline_correctness_only",
        "weak_checkpoint_context",
        "unavailable_state_is_not_decoder_failure",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "paper_outcome_value_usage",
        "approved_capture_inputs",
        "approved_diagnosis_inputs",
        "approved_retry_inputs",
        "approved_source_inputs",
        "approved_source_modification_scope",
        "repair_domains",
        "implemented_integration_changes",
        "unavailable_fallback_preservation",
        "same_sample_alignment_preservation",
        "next_retry_readiness",
        "generated_artifact_paths",
        "recommended_next_gates",
        "closed_claims",
    ],
}
_FUTURE_TABLE_COLUMNS: Final[list[str]] = [
    "repair_domain",
    "affected_gated_path",
    "source_capture_basis",
    "source_diagnosis_basis",
    "implemented_change_type",
    "future_retry_relevance",
    "pipeline_correctness_only",
    "no_claim_boundary",
]
_FUTURE_REPORT_SECTIONS: Final[list[str]] = [
    "## Scope",
    "## Approval boundary",
    "## B127 capture input",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Probe reference boundary",
    "## Integration repair domains",
    "## Source-level changes",
    "## Unavailable fallback preservation",
    "## Same-sample alignment preservation",
    "## Next retry readiness",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
]
_APPROVAL_METADATA: Final[dict] = {
    "approval_policy": "controlled_b128psxir_probe_to_gated_integration_repair_approval_gate",
    "approval_scope": "repository_internal_probe_to_gated_integration_repair_approval_only",
    "selected_next_gate": "probe_to_gated_inference_only_integration_repair_approval",
    "deferred_next_gate": "bounded_mlp_head_training_integration_approval",
    "selection_basis": "audited_b127_probe_reference_capture_supports_inference_only_integration_repair_before_training_integration",
    "future_execution_policy": "controlled_b129psxir_probe_to_gated_inference_only_integration_repair",
    "future_execution_module": "cascade_decoding.evaluation.controlled_probe_to_gated_integration_repair",
    "future_execution_smoke": "scripts/smoke/controlled_probe_to_gated_integration_repair_smoke.py",
    "result_language_scope": "descriptive_only_no_claim",
    "repository_internal_only": True,
    "pipeline_correctness_only": True,
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "paper_outcome_value_usage": "forbidden",
    "source_capture_policy": "controlled_b127psxpc_probe_reference_capture_for_gated_integration",
    "source_capture_audit": "Audit-103PSXPC",
    "source_capture_commit": "13a67fe72bac256e39003628510ecae3659ac193",
    "source_capture_artifacts": list(_CAPTURE_ARTIFACTS),
    "source_diagnosis_policy": "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
    "source_diagnosis_audit": "Audit-101PSXDI-R1",
    "source_diagnosis_commit": "273d3d710cfa400cfbb7ccf7d8c7382ad330e1aa",
    "source_diagnosis_artifacts": list(_DIAGNOSIS_ARTIFACTS),
    "source_retry_policy": "controlled_b123psxri_followup_retry_after_source_repair_execution",
    "source_retry_audit": "Audit-100PSXRI",
    "source_retry_commit": "67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3",
    "source_retry_export_record_mode": "per_case_unavailable_records_after_followup_source_repair",
    "source_retry_jsonl_record_count": 8,
    "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
    "probe_context_commit": "2694b35f1c35bbba4150b1bdc1e60f8e57aaca2e",
    "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
    "future_docs_or_zip_changes": "forbidden",
    "future_repair_scope": "controlled_probe_to_gated_inference_only_integration_repair",
    "future_read_only_artifact_inputs": list(_CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS),
    "future_checkpoint_existence_check_only": "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
    "future_forbidden_debug_checkpoint": "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
    "future_static_source_inspection_scope": list(_SOURCE_INSPECTION_SCOPE),
    "future_static_smoke_inspection_scope": list(_SMOKE_INSPECTION_SCOPE),
    "future_created_files": list(_FUTURE_CREATED_FILES),
    "future_source_modification_scope": list(_SOURCE_MODIFICATION_SCOPE),
    "future_source_modification_purposes": [
        "target_gt_obs_extraction_hook",
        "input_feature_alignment_hook",
        "score_logit_probability_materialization_hook",
        "prediction_materialization_hook",
        "unavailable_fallback_preservation",
        "same_sample_alignment_preservation",
        "record_writer_schema_preservation",
        "downstream_readiness_schema_preservation",
        "no_claim_boundary_preservation",
    ],
    "future_repair_domains": copy.deepcopy(_REPAIR_DOMAINS),
    "future_generated_artifact_paths": list(_FUTURE_ARTIFACTS),
    "future_artifact_inventory_increment": 3,
    "current_artifact_inventory": 99,
    "expected_future_artifact_inventory": 102,
    "future_repair_json_schema": copy.deepcopy(_FUTURE_JSON_SCHEMA),
    "future_repair_table_columns": list(_FUTURE_TABLE_COLUMNS),
    "future_repair_report_title": "# Controlled probe-to-gated integration repair report",
    "future_repair_report_sections": list(_FUTURE_REPORT_SECTIONS),
    "approved_future_operations": {
        "validate_b128_metadata": True,
        "validate_b127_capture_artifacts": True,
        "validate_b125_diagnosis_artifacts": True,
        "validate_b123_retry_artifacts": True,
        "read_approved_b127_b125_b123_artifacts": True,
        "statically_inspect_approved_gated_source_modules": True,
        "implement_source_level_integration_repair_hooks": True,
        "create_approved_b129_repair_artifacts": True,
        "recommend_separately_approved_retry_after_repair_audit": True,
        "probe_execution": False,
        "b123_rerun": False,
        "retry_export_materialization": False,
        "per_sample_export": False,
        "model_inference": False,
        "checkpoint_loading": False,
        "checkpoint_deserialization": False,
        "stim_execution": False,
        "pymatching_execution": False,
        "torch_execution": False,
        "training": False,
        "retraining": False,
        "bounded_mlp_head_training_execution": False,
        "threshold_sweep": False,
        "calibration": False,
        "benchmark_evaluation": False,
        "timing_performance_measurement": False,
        "d7_cases": False,
        "checkpoint_artifact_creation": False,
        "raw_tensor_export": False,
        "performance_metric_computation": False,
        "threshold_tuning": False,
        "threshold_selection": False,
        "performance_interpretation": False,
        "paper_comparison": False,
        "paper_outcome_value_usage": False,
        "production_threshold_selection": False,
    },
    "closed_claims": {
        "no_repository_performance_claim": True,
        "no_model_vs_baseline_better_worse_claim": True,
        "no_model_accuracy_claim": True,
        "no_checkpoint_performance_claim": True,
        "no_statistical_significance_claim": True,
        "no_paper_comparison_claim": True,
        "no_paper_reproduction_claim": True,
        "no_speedup_latency_throughput_claim": True,
        "no_lower_higher_ler_claim": True,
        "no_threshold_optimization_success_claim": True,
        "no_production_threshold_selection_claim": True,
        "no_raw_tensor_export_claim": True,
        "no_decoder_failure_claim_from_unavailable_state": True,
    },
}

_REQUIRED_POLICY_VALUES: Final[dict] = {
    "approval_policy": "controlled_b128psxir_probe_to_gated_integration_repair_approval_gate",
    "approval_scope": "repository_internal_probe_to_gated_integration_repair_approval_only",
    "selected_next_gate": "probe_to_gated_inference_only_integration_repair_approval",
    "deferred_next_gate": "bounded_mlp_head_training_integration_approval",
    "selection_basis": "audited_b127_probe_reference_capture_supports_inference_only_integration_repair_before_training_integration",
    "future_execution_policy": "controlled_b129psxir_probe_to_gated_inference_only_integration_repair",
    "future_execution_module": "cascade_decoding.evaluation.controlled_probe_to_gated_integration_repair",
    "future_execution_smoke": "scripts/smoke/controlled_probe_to_gated_integration_repair_smoke.py",
    "result_language_scope": "descriptive_only_no_claim",
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "paper_outcome_value_usage": "forbidden",
    "source_capture_policy": "controlled_b127psxpc_probe_reference_capture_for_gated_integration",
    "source_capture_audit": "Audit-103PSXPC",
    "source_capture_commit": "13a67fe72bac256e39003628510ecae3659ac193",
    "source_diagnosis_policy": "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
    "source_diagnosis_audit": "Audit-101PSXDI-R1",
    "source_diagnosis_commit": "273d3d710cfa400cfbb7ccf7d8c7382ad330e1aa",
    "source_retry_policy": "controlled_b123psxri_followup_retry_after_source_repair_execution",
    "source_retry_audit": "Audit-100PSXRI",
    "source_retry_commit": "67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3",
    "source_retry_export_record_mode": "per_case_unavailable_records_after_followup_source_repair",
    "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
    "probe_context_commit": "2694b35f1c35bbba4150b1bdc1e60f8e57aaca2e",
    "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
    "future_docs_or_zip_changes": "forbidden",
    "future_repair_scope": "controlled_probe_to_gated_inference_only_integration_repair",
}

_FALSE_OPERATION_KEYS: Final[tuple[str, ...]] = (
    "probe_execution",
    "b123_rerun",
    "retry_export_materialization",
    "per_sample_export",
    "model_inference",
    "checkpoint_loading",
    "checkpoint_deserialization",
    "stim_execution",
    "pymatching_execution",
    "torch_execution",
    "training",
    "retraining",
    "bounded_mlp_head_training_execution",
    "threshold_sweep",
    "calibration",
    "benchmark_evaluation",
    "timing_performance_measurement",
    "d7_cases",
    "checkpoint_artifact_creation",
    "raw_tensor_export",
    "performance_metric_computation",
    "threshold_tuning",
    "threshold_selection",
    "performance_interpretation",
    "paper_comparison",
    "paper_outcome_value_usage",
    "production_threshold_selection",
)

_TRUE_CLAIM_GUARDS: Final[tuple[str, ...]] = (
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


def get_probe_to_gated_integration_repair_approval_metadata() -> dict:
    """Return fixed B128PSXIR approval metadata."""

    return copy.deepcopy(_APPROVAL_METADATA)


def validate_probe_to_gated_integration_repair_approval_metadata(metadata: dict) -> None:
    """Validate B128PSXIR approval metadata."""

    if not isinstance(metadata, dict):
        raise ValueError("approval metadata must be a dict")
    if set(metadata) != set(_APPROVAL_METADATA):
        raise ValueError("approval metadata keys differ from fixed B128PSXIR schema")
    for key, expected in _REQUIRED_POLICY_VALUES.items():
        if metadata.get(key) != expected:
            raise ValueError(f"B128PSXIR approval metadata mismatch: {key}")
    for key in ("repository_internal_only", "pipeline_correctness_only"):
        if metadata.get(key) is not True:
            raise ValueError(f"B128PSXIR approval boolean mismatch: {key}")
    if metadata.get("source_capture_artifacts") != _CAPTURE_ARTIFACTS:
        raise ValueError("B127 capture artifact approval mismatch")
    if metadata.get("source_diagnosis_artifacts") != _DIAGNOSIS_ARTIFACTS:
        raise ValueError("B125 diagnosis artifact approval mismatch")
    if metadata.get("source_retry_jsonl_record_count") != 8:
        raise ValueError("B123 retry JSONL count mismatch")
    if metadata.get("future_read_only_artifact_inputs") != _CAPTURE_ARTIFACTS + _DIAGNOSIS_ARTIFACTS + _RETRY_ARTIFACTS:
        raise ValueError("future read-only artifact input scope mismatch")
    if metadata.get("future_static_source_inspection_scope") != _SOURCE_INSPECTION_SCOPE:
        raise ValueError("future static source inspection scope mismatch")
    if metadata.get("future_static_smoke_inspection_scope") != _SMOKE_INSPECTION_SCOPE:
        raise ValueError("future static smoke inspection scope mismatch")
    if metadata.get("future_created_files") != _FUTURE_CREATED_FILES:
        raise ValueError("future created file scope mismatch")
    if metadata.get("future_source_modification_scope") != _SOURCE_MODIFICATION_SCOPE:
        raise ValueError("future source modification scope mismatch")
    if metadata.get("future_generated_artifact_paths") != _FUTURE_ARTIFACTS:
        raise ValueError("future generated artifact paths mismatch")
    if metadata.get("future_artifact_inventory_increment") != 3:
        raise ValueError("future artifact inventory increment mismatch")
    if metadata.get("current_artifact_inventory") != 99:
        raise ValueError("current artifact inventory mismatch")
    if metadata.get("expected_future_artifact_inventory") != 102:
        raise ValueError("expected future artifact inventory mismatch")
    domains = metadata.get("future_repair_domains")
    if not isinstance(domains, list) or domains != _REPAIR_DOMAINS:
        raise ValueError("future repair domains mismatch")
    required_domain_keys = {
        "domain_id",
        "repair_goal",
        "source_capture_basis",
        "source_diagnosis_basis",
        "approved_source_inputs",
        "approved_artifact_inputs",
        "allowed_code_changes",
        "validation_requirements",
        "non_goals",
        "claim_boundary",
        "recommended_followup",
    }
    for domain in domains:
        if set(domain) != required_domain_keys:
            raise ValueError("future repair domain schema mismatch")
        if domain["claim_boundary"] != "descriptive_only_no_claim":
            raise ValueError("future repair domain claim boundary mismatch")
    schema = metadata.get("future_repair_json_schema")
    if schema != _FUTURE_JSON_SCHEMA:
        raise ValueError("future repair JSON schema mismatch")
    if metadata.get("future_repair_table_columns") != _FUTURE_TABLE_COLUMNS:
        raise ValueError("future repair table columns mismatch")
    if metadata.get("future_repair_report_title") != "# Controlled probe-to-gated integration repair report":
        raise ValueError("future repair report title mismatch")
    if metadata.get("future_repair_report_sections") != _FUTURE_REPORT_SECTIONS:
        raise ValueError("future repair report sections mismatch")
    operations = metadata.get("approved_future_operations")
    if not isinstance(operations, dict):
        raise ValueError("approved future operations must be a dict")
    for key in _FALSE_OPERATION_KEYS:
        if operations.get(key) is not False:
            raise ValueError(f"forbidden future operation approved: {key}")
    for key in (
        "validate_b128_metadata",
        "validate_b127_capture_artifacts",
        "validate_b125_diagnosis_artifacts",
        "validate_b123_retry_artifacts",
        "read_approved_b127_b125_b123_artifacts",
        "statically_inspect_approved_gated_source_modules",
        "implement_source_level_integration_repair_hooks",
        "create_approved_b129_repair_artifacts",
        "recommend_separately_approved_retry_after_repair_audit",
    ):
        if operations.get(key) is not True:
            raise ValueError(f"required future operation missing: {key}")
    claims = metadata.get("closed_claims")
    if not isinstance(claims, dict):
        raise ValueError("closed claims must be a dict")
    for key in _TRUE_CLAIM_GUARDS:
        if claims.get(key) is not True:
            raise ValueError(f"closed claim guard missing: {key}")
