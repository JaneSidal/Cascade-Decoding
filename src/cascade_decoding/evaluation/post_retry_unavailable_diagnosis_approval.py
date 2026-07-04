"""B132PSXDI approval gate for post-retry unavailable diagnosis."""

from __future__ import annotations

import copy
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b132psxdi_post_retry_unavailable_diagnosis_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_post_retry_unavailable_diagnosis_approval_only"
)
SELECTED_NEXT_GATE: Final[str] = (
    "controlled_post_retry_unavailable_diagnosis_approval"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b133psxdi_post_retry_unavailable_diagnosis"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_post_retry_unavailable_diagnosis"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_post_retry_unavailable_diagnosis_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"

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
SOURCE_REPAIR_COMMIT: Final[str] = "a0578772dc371465dd86a8c49bd44f0f342377f8"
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
FUTURE_DIAGNOSIS_SCOPE: Final[str] = (
    "controlled_post_retry_unavailable_diagnosis_only"
)
CURRENT_ARTIFACT_INVENTORY: Final[int] = 106
FUTURE_ARTIFACT_INVENTORY_INCREMENT: Final[int] = 3
FUTURE_ARTIFACT_INVENTORY: Final[int] = 109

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
    SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS
    + SOURCE_REPAIR_ARTIFACTS
    + SOURCE_CAPTURE_ARTIFACTS
    + SOURCE_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_ARTIFACTS
)
FUTURE_SOURCE_INSPECTION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_retry_after_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/controlled_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/post_retry_unavailable_diagnosis_approval.py",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_post_retry_unavailable_diagnosis.json",
    "artifacts/tables/post_retry_unavailable_diagnosis_table.csv",
    "artifacts/reports/post_retry_unavailable_diagnosis_report.md",
)
FUTURE_CHECKPOINT_EXISTENCE_ONLY: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
FORBIDDEN_DEBUG_CHECKPOINT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)

LIKELY_BLOCKING_STAGES: Final[tuple[str, ...]] = (
    "target_gt_obs_value_source_missing",
    "input_feature_alignment_incomplete",
    "score_candidate_source_missing",
    "prediction_blocked_by_missing_score",
    "checkpoint_model_binding_unavailable",
    "bridge_value_producer_gap",
    "training_vs_inference_boundary",
    "same_sample_alignment_unverified",
    "unknown_requires_further_diagnosis",
)
RECOMMENDED_NEXT_GATE_VALUES: Final[tuple[str, ...]] = (
    "target_gt_obs_source_binding_repair_approval",
    "score_candidate_source_binding_repair_approval",
    "checkpoint_model_binding_repair_approval",
    "bridge_value_producer_repair_approval",
    "bounded_mlp_head_training_integration_approval",
    "controlled_value_observation_instrumentation_approval",
    "further_post_retry_unavailable_diagnosis_required",
)
DIAGNOSIS_DOMAIN_REQUIRED_FIELDS: Final[tuple[str, ...]] = (
    "domain_id",
    "diagnosis_question",
    "evidence_from_b131",
    "evidence_from_b129",
    "evidence_from_prior_artifacts",
    "likely_blocking_stage",
    "recommended_next_gate",
    "non_goals",
    "claim_boundary",
)
FUTURE_DIAGNOSIS_DOMAINS: Final[tuple[dict[str, Any], ...]] = (
    {
        "domain_id": "target_gt_obs_value_source_diagnosis",
        "diagnosis_question": "whether target gt_obs values are bound to B131 records",
        "evidence_from_b131": "retry-after-repair unavailable target fields",
        "evidence_from_b129": "repair bridge metadata only",
        "evidence_from_prior_artifacts": ["B125", "B123"],
        "likely_blocking_stage": "target_gt_obs_value_source_missing",
        "recommended_next_gate": "target_gt_obs_source_binding_repair_approval",
        "non_goals": ["metric computation", "decoder evaluation"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "input_feature_alignment_diagnosis",
        "diagnosis_question": "whether detector/input features align with gated consumption",
        "evidence_from_b131": "input feature bridge consumption status",
        "evidence_from_b129": "repair input alignment metadata",
        "evidence_from_prior_artifacts": ["B127", "B125"],
        "likely_blocking_stage": "input_feature_alignment_incomplete",
        "recommended_next_gate": "bridge_value_producer_repair_approval",
        "non_goals": ["model training", "threshold selection"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "score_candidate_source_diagnosis",
        "diagnosis_question": "whether score candidates are materially available",
        "evidence_from_b131": "model score availability fields",
        "evidence_from_b129": "score materialization bridge metadata",
        "evidence_from_prior_artifacts": ["B127", "B125", "B123"],
        "likely_blocking_stage": "score_candidate_source_missing",
        "recommended_next_gate": "score_candidate_source_binding_repair_approval",
        "non_goals": ["score quality claim", "accuracy claim"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "prediction_dependency_diagnosis",
        "diagnosis_question": "whether prediction availability is blocked by missing scores",
        "evidence_from_b131": "prediction availability fields",
        "evidence_from_b129": "prediction materialization bridge metadata",
        "evidence_from_prior_artifacts": ["B125", "B123"],
        "likely_blocking_stage": "prediction_blocked_by_missing_score",
        "recommended_next_gate": "score_candidate_source_binding_repair_approval",
        "non_goals": ["production prediction", "LER computation"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "checkpoint_model_binding_gap_diagnosis",
        "diagnosis_question": "whether checkpoint/model binding remains unavailable",
        "evidence_from_b131": "checkpoint context fields only",
        "evidence_from_b129": "repair bridge checkpoint policy",
        "evidence_from_prior_artifacts": ["B125"],
        "likely_blocking_stage": "checkpoint_model_binding_unavailable",
        "recommended_next_gate": "checkpoint_model_binding_repair_approval",
        "non_goals": ["checkpoint loading", "checkpoint performance claim"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "bridge_value_producer_gap_diagnosis",
        "diagnosis_question": "whether bridge consumers exist without value producers",
        "evidence_from_b131": "bridge consumption summary",
        "evidence_from_b129": "bridge repair surface",
        "evidence_from_prior_artifacts": ["B127", "B125"],
        "likely_blocking_stage": "bridge_value_producer_gap",
        "recommended_next_gate": "bridge_value_producer_repair_approval",
        "non_goals": ["running source repair"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "training_vs_inference_boundary_diagnosis",
        "diagnosis_question": "whether missing values require a separate training gate",
        "evidence_from_b131": "unavailable inference-only record mode",
        "evidence_from_b129": "repair gate boundary",
        "evidence_from_prior_artifacts": ["B123"],
        "likely_blocking_stage": "training_vs_inference_boundary",
        "recommended_next_gate": "bounded_mlp_head_training_integration_approval",
        "non_goals": ["training approval", "retraining execution"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "unavailable_fallback_validity_diagnosis",
        "diagnosis_question": "whether fallback unavailable records remain valid evidence",
        "evidence_from_b131": "fallback record mode and eight records",
        "evidence_from_b129": "repair gate fallback allowance",
        "evidence_from_prior_artifacts": ["B125", "B123"],
        "likely_blocking_stage": "unknown_requires_further_diagnosis",
        "recommended_next_gate": "further_post_retry_unavailable_diagnosis_required",
        "non_goals": ["decoder failure claim"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "same_sample_alignment_status_diagnosis",
        "diagnosis_question": "whether same-sample alignment is sufficiently established",
        "evidence_from_b131": "same-sample alignment status fields",
        "evidence_from_b129": "repair alignment metadata",
        "evidence_from_prior_artifacts": ["B127", "B123"],
        "likely_blocking_stage": "same_sample_alignment_unverified",
        "recommended_next_gate": "controlled_value_observation_instrumentation_approval",
        "non_goals": ["paper comparison", "statistical conclusion"],
        "claim_boundary": "descriptive_only_no_claim",
    },
    {
        "domain_id": "next_gate_decision_diagnosis",
        "diagnosis_question": "which separately approved next gate is supported",
        "evidence_from_b131": "aggregate unavailable reasons",
        "evidence_from_b129": "repair boundary metadata",
        "evidence_from_prior_artifacts": ["B125", "B123"],
        "likely_blocking_stage": "unknown_requires_further_diagnosis",
        "recommended_next_gate": "further_post_retry_unavailable_diagnosis_required",
        "non_goals": ["executing the next gate"],
        "claim_boundary": "descriptive_only_no_claim",
    },
)

POST_RETRY_UNAVAILABLE_RECORD_REQUIRED_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "source_export_record_mode",
    "target_available",
    "model_score_available",
    "prediction_available",
    "baseline_context_available",
    "bridge_consumption_status",
    "unavailable_field_reasons",
    "likely_blocking_stage",
    "primary_diagnosis_domain",
    "evidence_from_b131",
    "evidence_from_b129",
    "recommended_next_gate",
    "claim_boundary",
)
FUTURE_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "target_available",
    "model_score_available",
    "prediction_available",
    "bridge_consumption_status",
    "likely_blocking_stage",
    "primary_diagnosis_domain",
    "recommended_next_gate",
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
    "## B131 retry-after-repair input",
    "## B129 repair input",
    "## B127 capture input",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Result mode",
    "## Post-retry unavailable record analysis",
    "## Diagnosis domains",
    "## Bridge blocking stage summary",
    "## Materialization gap summary",
    "## Recommended next gates",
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
)

FUTURE_ALLOWED_OPERATIONS: Final[dict[str, bool]] = {
    "validate_b132_metadata": True,
    "validate_b131_retry_after_repair_artifacts": True,
    "validate_b129_repair_artifacts": True,
    "validate_b127_capture_artifacts": True,
    "validate_b125_diagnosis_artifacts": True,
    "validate_b123_retry_artifacts": True,
    "read_only_approved_artifact_inputs": True,
    "statically_inspect_approved_source_scope": True,
    "analyze_eight_fallback_unavailable_records": True,
    "analyze_bridge_and_materialization_summaries": True,
    "identify_likely_blocking_stages_from_recorded_evidence": True,
    "recommend_separately_approved_next_gate": True,
    "write_only_approved_future_artifacts": True,
    "preserve_descriptive_only_no_claim_boundary": True,
}
FUTURE_FORBIDDEN_OPERATIONS: Final[dict[str, bool]] = {
    "source_repair": False,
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
    "bounded_mlp_head_training": False,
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
    "docs_changes": False,
    "zip_regeneration": False,
}

FUTURE_OUTPUT_SCHEMA: Final[dict[str, Any]] = {
    "schema_version": "controlled_post_retry_unavailable_diagnosis_v0",
    "artifact_policy": FUTURE_EXECUTION_POLICY,
    "source_approval_policy": APPROVAL_POLICY,
    "approval_audit": "Audit-108PSXDI",
    "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
    "source_retry_after_repair_audit": SOURCE_RETRY_AFTER_REPAIR_AUDIT,
    "source_retry_after_repair_commit": SOURCE_RETRY_AFTER_REPAIR_COMMIT,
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
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "paper_outcome_value_usage": "forbidden",
    "approved_retry_after_repair_inputs": list(SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS),
    "approved_repair_inputs": list(SOURCE_REPAIR_ARTIFACTS),
    "approved_capture_inputs": list(SOURCE_CAPTURE_ARTIFACTS),
    "approved_diagnosis_inputs": list(SOURCE_DIAGNOSIS_ARTIFACTS),
    "approved_retry_inputs": list(SOURCE_RETRY_ARTIFACTS),
    "post_retry_unavailable_record_count": 8,
    "post_retry_unavailable_record_required_fields": list(
        POST_RETRY_UNAVAILABLE_RECORD_REQUIRED_FIELDS
    ),
    "diagnosis_domain_required_fields": list(DIAGNOSIS_DOMAIN_REQUIRED_FIELDS),
    "diagnosis_domains": copy.deepcopy(list(FUTURE_DIAGNOSIS_DOMAINS)),
    "likely_blocking_stage_values": list(LIKELY_BLOCKING_STAGES),
    "recommended_next_gate_values": list(RECOMMENDED_NEXT_GATE_VALUES),
    "bridge_blocking_stage_summary": "object",
    "materialization_gap_summary": "object",
    "recommended_next_gates": ["separately_approved_followup_gate_required"],
    "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "required_next_audit": "Audit-109PSXDI",
    "table_path": "artifacts/tables/post_retry_unavailable_diagnosis_table.csv",
    "table_columns": list(FUTURE_TABLE_COLUMNS),
    "rejected_table_columns": list(REJECTED_TABLE_COLUMNS),
    "report_path": "artifacts/reports/post_retry_unavailable_diagnosis_report.md",
    "report_title": "# Controlled post-retry unavailable diagnosis report",
    "report_sections": list(FUTURE_REPORT_SECTIONS),
    "closed_claims": list(CLOSED_CLAIMS),
}

_EXPECTED_METADATA: Final[dict[str, Any]] = {
    "approval_policy": APPROVAL_POLICY,
    "approval_scope": APPROVAL_SCOPE,
    "selected_next_gate": SELECTED_NEXT_GATE,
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
    "source_repair_commit": SOURCE_REPAIR_COMMIT,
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
    "future_docs_or_zip_changes": "forbidden",
    "future_diagnosis_scope": FUTURE_DIAGNOSIS_SCOPE,
    "future_allowed_operations": copy.deepcopy(FUTURE_ALLOWED_OPERATIONS),
    "future_forbidden_operations": copy.deepcopy(FUTURE_FORBIDDEN_OPERATIONS),
    "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
    "future_source_inspection_scope": list(FUTURE_SOURCE_INSPECTION_SCOPE),
    "future_checkpoint_existence_only": FUTURE_CHECKPOINT_EXISTENCE_ONLY,
    "forbidden_debug_checkpoint": FORBIDDEN_DEBUG_CHECKPOINT,
    "future_diagnosis_domains": copy.deepcopy(list(FUTURE_DIAGNOSIS_DOMAINS)),
    "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
    "future_expected_artifact_inventory_increment": FUTURE_ARTIFACT_INVENTORY_INCREMENT,
    "current_artifact_inventory": CURRENT_ARTIFACT_INVENTORY,
    "future_expected_artifact_inventory": FUTURE_ARTIFACT_INVENTORY,
    "future_output_schema": copy.deepcopy(FUTURE_OUTPUT_SCHEMA),
    "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    "recommended_next_gates": ["Audit-108PSXDI", "B133PSXDI"],
}


def get_post_retry_unavailable_diagnosis_approval_metadata() -> dict[str, Any]:
    """Return fixed B132PSXDI approval metadata."""

    return copy.deepcopy(_EXPECTED_METADATA)


def validate_post_retry_unavailable_diagnosis_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Fail closed unless metadata exactly matches the B132PSXDI approval gate."""

    if metadata != _EXPECTED_METADATA:
        raise ValueError("B132PSXDI approval metadata mismatch")
    allowed = metadata["future_allowed_operations"]
    if allowed != FUTURE_ALLOWED_OPERATIONS:
        raise ValueError("B132PSXDI allowed operation boundary mismatch")
    forbidden = metadata["future_forbidden_operations"]
    if forbidden != FUTURE_FORBIDDEN_OPERATIONS:
        raise ValueError("B132PSXDI forbidden operation boundary mismatch")
    if any(value is not False for value in forbidden.values()):
        raise ValueError("B132PSXDI forbidden operation was approved")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise ValueError("B132PSXDI selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise ValueError("B132PSXDI future execution policy mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("B132PSXDI future read-only inputs mismatch")
    if metadata["future_diagnosis_domains"] != list(FUTURE_DIAGNOSIS_DOMAINS):
        raise ValueError("B132PSXDI future diagnosis domains mismatch")
    for domain in metadata["future_diagnosis_domains"]:
        if tuple(domain) != DIAGNOSIS_DOMAIN_REQUIRED_FIELDS:
            raise ValueError("B132PSXDI diagnosis domain field mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("B132PSXDI future generated artifact path mismatch")
    schema = metadata["future_output_schema"]
    if schema != FUTURE_OUTPUT_SCHEMA:
        raise ValueError("B132PSXDI future output schema mismatch")
    if schema["diagnosis_domains"] != list(FUTURE_DIAGNOSIS_DOMAINS):
        raise ValueError("B132PSXDI schema diagnosis domains mismatch")
    if schema["generated_artifact_paths"] != list(FUTURE_GENERATED_ARTIFACT_PATHS):
        raise ValueError("B132PSXDI schema generated paths mismatch")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise ValueError("B132PSXDI current artifact inventory mismatch")
    if (
        metadata["future_expected_artifact_inventory_increment"]
        != FUTURE_ARTIFACT_INVENTORY_INCREMENT
    ):
        raise ValueError("B132PSXDI artifact increment mismatch")
    if metadata["future_expected_artifact_inventory"] != FUTURE_ARTIFACT_INVENTORY:
        raise ValueError("B132PSXDI future artifact inventory mismatch")
    if metadata["closed_claims"] != {claim: True for claim in CLOSED_CLAIMS}:
        raise ValueError("B132PSXDI closed claim boundary mismatch")
