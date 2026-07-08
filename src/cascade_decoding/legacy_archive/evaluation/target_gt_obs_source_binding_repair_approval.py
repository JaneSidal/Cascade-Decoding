"""B134PSXTR approval gate for target/gt_obs source binding repair."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b134psxtr_target_gt_obs_source_binding_repair_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_target_gt_obs_source_binding_repair_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = "target_gt_obs_source_binding_repair_approval"
SELECTION_BASIS: Final[str] = (
    "audited_b133_post_retry_unavailable_diagnosis_identified_target_gt_obs_source_binding_as_primary_next_gate"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_target_gt_obs_source_binding_repair"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_target_gt_obs_source_binding_repair_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"

SOURCE_POST_RETRY_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b133psxdi_post_retry_unavailable_diagnosis"
)
SOURCE_POST_RETRY_DIAGNOSIS_AUDIT: Final[str] = "Audit-109PSXDI"
SOURCE_POST_RETRY_DIAGNOSIS_COMMIT: Final[str] = (
    "dbbffa97e05e9b630e2879cf121dcfb51e037315"
)
SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE: Final[str] = (
    "target_gt_obs_source_binding_repair_approval"
)
SOURCE_RETRY_AFTER_REPAIR_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
SOURCE_RETRY_AFTER_REPAIR_AUDIT: Final[str] = "Audit-107PSXRE"
SOURCE_RETRY_AFTER_REPAIR_COMMIT: Final[str] = (
    "bad5ba39f9a3ea2fe67e727335b5b6128674fd22"
)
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
FUTURE_REPAIR_SCOPE: Final[str] = (
    "controlled_target_gt_obs_source_binding_repair_only"
)
CURRENT_ARTIFACT_INVENTORY: Final[int] = 109
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 3
FUTURE_ARTIFACT_INVENTORY: Final[int] = 112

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
    SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS
    + SOURCE_REPAIR_ARTIFACTS
    + SOURCE_CAPTURE_ARTIFACTS
    + SOURCE_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_ARTIFACTS
)
FUTURE_SOURCE_INSPECTION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_post_retry_unavailable_diagnosis.py",
    "src/cascade_decoding/evaluation/controlled_retry_after_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/controlled_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/post_retry_unavailable_diagnosis_approval.py",
    "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
)
FUTURE_SOURCE_MODIFICATION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/controlled_retry_after_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json",
    "artifacts/tables/target_gt_obs_source_binding_repair_table.csv",
    "artifacts/reports/target_gt_obs_source_binding_repair_report.md",
)
FUTURE_CHECKPOINT_EXISTENCE_ONLY: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
FORBIDDEN_DEBUG_CHECKPOINT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)

REPAIR_DOMAIN_FIELDS: Final[tuple[str, ...]] = (
    "domain_id",
    "repair_question",
    "evidence_from_b133",
    "evidence_from_b131",
    "evidence_from_b129",
    "approved_source_inputs",
    "approved_artifact_inputs",
    "implemented_change",
    "validation_requirements",
    "non_goals",
    "claim_boundary",
    "recommended_followup",
)
FUTURE_REPAIR_DOMAINS: Final[tuple[dict[str, Any], ...]] = (
    {
        "domain_id": "target_gt_obs_value_source_inventory_domain",
        "repair_question": "which target or gt_obs source candidates future retry may inspect",
        "evidence_from_b133": "primary next gate selected target_gt_obs_source_binding_repair_approval",
        "evidence_from_b131": "target_available remained false in fallback records",
        "evidence_from_b129": "bridge surface exists but target value producer remains unbound",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future inventory definition only",
        "validation_requirements": ["candidate list is fixed", "no target values are invented"],
        "non_goals": ["score repair", "model inference"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
    {
        "domain_id": "logical_observable_alias_mapping_domain",
        "repair_question": "which logical observable and gt_obs aliases are accepted",
        "evidence_from_b133": "target source binding was the primary diagnosis",
        "evidence_from_b131": "per-case unavailable target field persisted",
        "evidence_from_b129": "target bridge needs explicit alias contract",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future alias map definition only",
        "validation_requirements": ["alias keys are fixed", "same-sample target boundary is preserved"],
        "non_goals": ["paper comparison", "threshold selection"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
    {
        "domain_id": "target_source_candidate_priority_domain",
        "repair_question": "which candidate target source order future retry should use",
        "evidence_from_b133": "target source binding is the first approved repair direction",
        "evidence_from_b131": "target source was unavailable across fallback records",
        "evidence_from_b129": "bridge requires deterministic target candidate priority",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future priority order definition only",
        "validation_requirements": ["priority order is stable", "absence reasons remain structured"],
        "non_goals": ["score priority", "prediction priority"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
    {
        "domain_id": "target_bridge_binding_contract_domain",
        "repair_question": "how future retry consumes target source binding metadata",
        "evidence_from_b133": "bridge blocking summary supports target binding as next gate",
        "evidence_from_b131": "bridge consumption ended in unavailable fallback",
        "evidence_from_b129": "repair bridge surface is present",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future bridge binding contract only",
        "validation_requirements": ["contract has no execution side effect"],
        "non_goals": ["retry execution", "materialization execution"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
    {
        "domain_id": "target_unavailable_reason_preservation_domain",
        "repair_question": "which unavailable reasons are preserved when target source remains absent",
        "evidence_from_b133": "unavailable mode is not decoder failure",
        "evidence_from_b131": "fallback records carried unavailable reasons",
        "evidence_from_b129": "repair should preserve structured fallback reasons",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future unavailable reason preservation only",
        "validation_requirements": ["reasons remain list of dictionaries"],
        "non_goals": ["decoder failure claim"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
    {
        "domain_id": "same_sample_target_alignment_domain",
        "repair_question": "how future retry preserves same-sample target alignment",
        "evidence_from_b133": "same-sample alignment remains a diagnosis domain",
        "evidence_from_b131": "fixed-seed case scope was preserved",
        "evidence_from_b129": "alignment bridge exists as source context",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future target alignment metadata only",
        "validation_requirements": ["no independent resampling is introduced"],
        "non_goals": ["new sampling", "Stim execution"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
    {
        "domain_id": "record_writer_target_field_schema_domain",
        "repair_question": "which target fields future records may expose",
        "evidence_from_b133": "future retry needs target field schema before score diagnosis",
        "evidence_from_b131": "target_available false blocked sample-level output",
        "evidence_from_b129": "record writer needs target bridge metadata",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future target field schema only",
        "validation_requirements": ["schema remains stable", "raw tensors are not exported"],
        "non_goals": ["raw target dump", "score dump"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
    {
        "domain_id": "future_retry_target_binding_readiness_domain",
        "repair_question": "what readiness marker future retry should consume",
        "evidence_from_b133": "next step requires target binding before retry",
        "evidence_from_b131": "retry did not reach per-sample records",
        "evidence_from_b129": "bridge readiness must be explicit",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future readiness marker only",
        "validation_requirements": ["retry still requires separate approval"],
        "non_goals": ["retry rerun", "success guarantee"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
    {
        "domain_id": "score_prediction_non_goal_boundary_domain",
        "repair_question": "which score and prediction repairs remain closed",
        "evidence_from_b133": "target binding is primary before score or prediction repair",
        "evidence_from_b131": "score and prediction remain unavailable but secondary",
        "evidence_from_b129": "score and prediction bridges remain outside this approval",
        "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "implemented_change": "future non-goal boundary only",
        "validation_requirements": ["score and prediction repair remain deferred"],
        "non_goals": ["score repair", "prediction repair", "checkpoint repair"],
        "claim_boundary": "descriptive_only_no_claim",
        "recommended_followup": "retry_after_target_binding_repair_approval",
    },
)

FUTURE_ALLOWED_OPERATIONS: Final[dict[str, bool]] = {
    "validate_b134_metadata": True,
    "validate_b133_post_retry_diagnosis_artifacts": True,
    "validate_b131_retry_after_repair_artifacts": True,
    "validate_b129_repair_artifacts": True,
    "validate_b127_capture_artifacts": True,
    "validate_b125_diagnosis_artifacts": True,
    "validate_b123_retry_artifacts": True,
    "read_only_approved_artifact_inputs": True,
    "statically_inspect_approved_source_scope": True,
    "implement_target_gt_obs_source_binding_hooks": True,
    "define_target_gt_obs_candidate_source_inventory": True,
    "define_logical_observable_gt_obs_alias_mapping": True,
    "define_target_source_binding_priority_order": True,
    "define_structured_unavailable_reasons": True,
    "preserve_same_sample_target_alignment": True,
    "preserve_record_writer_target_field_schema": True,
    "write_only_approved_future_artifacts": True,
    "recommend_separately_approved_retry_after_target_binding_repair": True,
    "preserve_descriptive_only_no_claim_boundary": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "score_prediction_repair": False,
    "checkpoint_model_binding_repair": False,
    "bounded_mlp_head_training": False,
    "retry_after_repair_rerun": False,
    "b123_rerun": False,
    "probe_execution": False,
    "retry_export_materialization_execution": False,
    "per_sample_export_execution": False,
    "model_inference": False,
    "checkpoint_loading": False,
    "checkpoint_deserialization": False,
    "stim_execution": False,
    "pymatching_execution": False,
    "torch_execution": False,
    "training": False,
    "retraining": False,
    "threshold_sweep": False,
    "calibration": False,
    "benchmark_evaluation": False,
    "timing_performance_measurement": False,
    "d7_cases": False,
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
    "target_repair_success_guarantee": False,
    "docs_changes": False,
    "zip_regeneration": False,
}

FUTURE_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "repair_domain",
    "affected_target_path",
    "evidence_from_b133",
    "evidence_from_b131",
    "implemented_change_type",
    "future_retry_relevance",
    "pipeline_correctness_only",
    "no_claim_boundary",
)
REJECTED_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "accuracy",
    "precision",
    "recall",
    "f1",
    "failure_fraction",
    "logical_error_rate",
    "ler",
    "speed",
    "latency",
    "throughput",
    "paper comparison fields",
    "best_threshold_as_production",
    "model_better_than_baseline",
    "model_worse_than_baseline",
)
FUTURE_REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Approval boundary",
    "## B133 diagnosis input",
    "## B131 retry-after-repair input",
    "## B129 repair input",
    "## B127 capture input",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Target/gt_obs source binding repair domains",
    "## Source-level changes",
    "## Target candidate source inventory",
    "## Logical observable alias mapping",
    "## Same-sample target alignment",
    "## Future retry readiness",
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
    "no_target_repair_success_guarantee_claim",
)

FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "controlled_target_gt_obs_source_binding_repair_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "approval_audit": "Audit-110PSXTR",
    "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
    "source_post_retry_diagnosis_audit": SOURCE_POST_RETRY_DIAGNOSIS_AUDIT,
    "source_post_retry_diagnosis_commit": SOURCE_POST_RETRY_DIAGNOSIS_COMMIT,
    "source_post_retry_diagnosis_primary_next_gate": (
        SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE
    ),
    "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
    "source_retry_after_repair_export_record_mode": (
        SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    ),
    "source_retry_after_repair_jsonl_record_count": (
        SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
    ),
    "source_repair_policy": SOURCE_REPAIR_POLICY,
    "source_repair_audit": SOURCE_REPAIR_AUDIT,
    "source_capture_policy": SOURCE_CAPTURE_POLICY,
    "source_capture_audit": SOURCE_CAPTURE_AUDIT,
    "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
    "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
    "source_retry_policy": SOURCE_RETRY_POLICY,
    "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
    "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
    "repository_internal_only": True,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "pipeline_correctness_only": True,
    "weak_checkpoint_context": True,
    "unavailable_state_is_not_decoder_failure": True,
    "bounded_mlp_head_training_policy": BOUNDED_MLP_HEAD_TRAINING_POLICY,
    "score_prediction_repair_policy": SCORE_PREDICTION_REPAIR_POLICY,
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "paper_outcome_value_usage": "forbidden",
    "approved_post_retry_diagnosis_inputs": list(SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS),
    "approved_retry_after_repair_inputs": list(SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS),
    "approved_repair_inputs": list(SOURCE_REPAIR_ARTIFACTS),
    "approved_capture_inputs": list(SOURCE_CAPTURE_ARTIFACTS),
    "approved_diagnosis_inputs": list(SOURCE_DIAGNOSIS_ARTIFACTS),
    "approved_retry_inputs": list(SOURCE_RETRY_ARTIFACTS),
    "approved_source_inputs": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "approved_source_modification_scope": list(FUTURE_SOURCE_MODIFICATION_SCOPE),
    "target_gt_obs_source_binding_domains": copy.deepcopy(
        list(FUTURE_REPAIR_DOMAINS)
    ),
    "implemented_target_gt_obs_source_binding_changes": "object",
    "target_candidate_source_inventory": "object",
    "logical_observable_alias_mapping": "object",
    "target_source_candidate_priority": "object",
    "target_unavailable_reason_preservation": "object",
    "same_sample_target_alignment": "object",
    "future_retry_target_binding_readiness": "object",
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "required_next_audit": "Audit-111PSXTR",
    "recommended_next_gates": ["retry_after_target_binding_repair_approval"],
    "table_path": "artifacts/tables/target_gt_obs_source_binding_repair_table.csv",
    "table_columns": list(FUTURE_TABLE_COLUMNS),
    "rejected_table_columns": list(REJECTED_TABLE_COLUMNS),
    "report_path": "artifacts/reports/target_gt_obs_source_binding_repair_report.md",
    "report_title": "# Controlled target/gt_obs source binding repair report",
    "report_sections": list(FUTURE_REPORT_SECTIONS),
    "closed_claims": list(CLOSED_CLAIMS),
}

_EXPECTED_METADATA: Final[dict[str, Any]] = {
    "approval_policy": APPROVAL_POLICY,
    "approval_scope": APPROVAL_SCOPE,
    "selected_next_gate": SELECTED_NEXT_GATE,
    "selection_basis": SELECTION_BASIS,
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
    "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
    "source_post_retry_diagnosis_audit": SOURCE_POST_RETRY_DIAGNOSIS_AUDIT,
    "source_post_retry_diagnosis_commit": SOURCE_POST_RETRY_DIAGNOSIS_COMMIT,
    "source_post_retry_diagnosis_primary_next_gate": (
        SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE
    ),
    "source_post_retry_diagnosis_artifacts": list(
        SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS
    ),
    "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
    "source_retry_after_repair_audit": SOURCE_RETRY_AFTER_REPAIR_AUDIT,
    "source_retry_after_repair_commit": SOURCE_RETRY_AFTER_REPAIR_COMMIT,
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
    "future_docs_or_zip_changes": "forbidden",
    "future_repair_scope": FUTURE_REPAIR_SCOPE,
    "future_allowed_operations": copy.deepcopy(FUTURE_ALLOWED_OPERATIONS),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_static_source_inspection_scope": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "future_source_modification_scope": list(FUTURE_SOURCE_MODIFICATION_SCOPE),
    "future_checkpoint_existence_only": FUTURE_CHECKPOINT_EXISTENCE_ONLY,
    "forbidden_debug_checkpoint": FORBIDDEN_DEBUG_CHECKPOINT,
    "future_repair_domains": copy.deepcopy(list(FUTURE_REPAIR_DOMAINS)),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_expected_artifact_inventory_increment": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "current_artifact_inventory": CURRENT_ARTIFACT_INVENTORY,
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "recommended_next_gates": ["Audit-110PSXTR", "B135PSXTR"],
}


def get_target_gt_obs_source_binding_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B134PSXTR approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_target_gt_obs_source_binding_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B134PSXTR approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B134PSXTR approval metadata mismatch")
    allowed = metadata["future_allowed_operations"]
    if allowed != FUTURE_ALLOWED_OPERATIONS:
        raise ValueError("B134PSXTR allowed operation boundary mismatch")
    forbidden = metadata["future_forbidden_operations"]
    if forbidden != FUTURE_FORBIDDEN_OPERATIONS:
        raise ValueError("B134PSXTR forbidden operation boundary mismatch")
    if any(value is not False for value in forbidden.values()):
        raise ValueError("B134PSXTR forbidden operation was approved")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B134PSXTR selected next gate mismatch")
    if (
        metadata["source_post_retry_diagnosis_primary_next_gate"]
        != SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE
    ):
        raise ValueError("B134PSXTR source primary next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("B134PSXTR future execution policy mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B134PSXTR future read-only inputs mismatch")
    if metadata["future_static_source_inspection_scope"] != list(
        FUTURE_SOURCE_INSPECTION_SCOPE
    ):
        raise ValueError("B134PSXTR future source inspection scope mismatch")
    if metadata["future_source_modification_scope"] != list(
        FUTURE_SOURCE_MODIFICATION_SCOPE
    ):
        raise ValueError("B134PSXTR future source modification scope mismatch")
    if metadata["future_repair_domains"] != list(FUTURE_REPAIR_DOMAINS):
        raise ValueError("B134PSXTR future repair domains mismatch")
    for domain in metadata["future_repair_domains"]:
        if tuple(domain) != REPAIR_DOMAIN_FIELDS:
            raise ValueError("B134PSXTR repair domain field mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B134PSXTR future generated artifact path mismatch")
    schema = metadata["future_output_schema"]
    if schema != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B134PSXTR future output schema mismatch")
    if schema["target_gt_obs_source_binding_domains"] != list(
        FUTURE_REPAIR_DOMAINS
    ):
        raise ValueError("B134PSXTR schema repair domain mismatch")
    if schema["generated_artifact_paths"] != list(FUTURE_GENERATED_ARTIFACT_PATHS):
        raise ValueError("B134PSXTR schema generated paths mismatch")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B134PSXTR current artifact inventory mismatch")
    if (
        metadata["future_expected_artifact_inventory_increment"]
        != FUTURE_ARTIFACT_INVENTORY_INCREMENT
    ):
        raise ValueError("B134PSXTR artifact increment mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B134PSXTR future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B134PSXTR closed claim boundary mismatch")
