"""B120PSXRF approval gate for follow-up source-level repair."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b120psxrf_followup_source_repair_approval_gate"
)
APPROVAL_SCOPE: Final[str] = "repository_internal_followup_source_repair_approval_only"
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b121psxri_followup_source_repair_implementation"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation."
    "controlled_followup_source_repair_after_unavailable_diagnosis"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/"
    "controlled_followup_source_repair_after_unavailable_diagnosis_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution"
)
SOURCE_DIAGNOSIS_AUDIT: Final[str] = "Audit-096PSXDI-R2"
SOURCE_DIAGNOSIS_COMMIT: Final[str] = "00c0f501fff9902a5f86486a83702c933a1029bd"
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b117psxri_post_repair_per_sample_export_retry_execution"
)
SOURCE_RETRY_AUDIT: Final[str] = "Audit-094PSXRI-R2"
SOURCE_RETRY_COMMIT: Final[str] = "318e8c98f37a89ebba9168a15025982a6a70a957"
SOURCE_RETRY_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_targeted_repair"
)
SOURCE_RETRY_RESULT_INTERPRETATION: Final[str] = (
    "structural_unavailable_state_after_targeted_repair_not_decoder_failure"
)

SOURCE_DIAGNOSIS_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis.json",
    "artifacts/tables/post_repair_per_sample_export_unavailable_reason_table.csv",
    "artifacts/reports/post_repair_per_sample_export_unavailable_diagnosis_report.md",
)
SOURCE_RETRY_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json",
    "artifacts/tables/post_repair_per_sample_export_availability_table.csv",
    "artifacts/reports/post_repair_per_sample_export_report.md",
)
SOURCE_REPAIR_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json",
    "artifacts/reports/targeted_interface_repair_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    SOURCE_DIAGNOSIS_ARTIFACTS + SOURCE_RETRY_ARTIFACTS + SOURCE_REPAIR_ARTIFACTS
)
FUTURE_CHECKPOINT_PRESENCE_ONLY_INPUT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
PROHIBITED_FUTURE_CHECKPOINT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
)
FUTURE_STATIC_SOURCE_INPUTS: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
    "src/cascade_decoding/evaluation/"
    "controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/"
    "controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/post_repair_followup_source_repair_approval.py",
)
FUTURE_STATIC_SMOKE_INPUTS: Final[tuple[str, ...]] = (
    "scripts/smoke/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis_smoke.py",
    "scripts/smoke/controlled_post_repair_per_sample_export_retry_smoke.py",
    "scripts/smoke/controlled_targeted_interface_repair_smoke.py",
)
FUTURE_SOURCE_MODIFICATION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/"
    "controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/"
    "controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
)
FUTURE_NEW_TRACKED_FILES: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/"
    "controlled_followup_source_repair_after_unavailable_diagnosis.py",
    "scripts/smoke/"
    "controlled_followup_source_repair_after_unavailable_diagnosis_smoke.py",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_source_repair_after_unavailable_diagnosis.json",
    "artifacts/reports/followup_source_repair_after_unavailable_diagnosis_report.md",
)
REPAIR_DOMAINS: Final[tuple[str, ...]] = (
    "followup_runtime_adapter_connection_repair_domain",
    "followup_target_gt_obs_materialization_repair_domain",
    "followup_model_score_materialization_repair_domain",
    "followup_prediction_materialization_repair_domain",
    "followup_checkpoint_model_binding_boundary_repair_domain",
    "followup_same_sample_alignment_confirmation_repair_domain",
    "followup_downstream_readiness_bridge_repair_domain",
    "followup_unavailable_fallback_preservation_domain",
    "followup_next_retry_readiness_domain",
)
REPAIR_BLOCKER_CATEGORIES: Final[tuple[str, ...]] = (
    "post_repair_unavailable_mode_persisted",
    "target_gt_obs_materialization_unavailable_after_targeted_repair",
    "model_score_materialization_unavailable_after_targeted_repair",
    "prediction_materialization_unavailable_after_targeted_repair",
    "same_sample_baseline_context_unavailable_after_targeted_repair",
    "checkpoint_model_binding_or_loading_boundary_unavailable",
    "runtime_adapter_connection_incomplete_or_not_reached",
    "same_sample_generation_or_alignment_not_confirmed",
    "downstream_readiness_blocked_by_missing_materialized_fields",
    "conservative_unavailable_fallback_preserved",
    "requires_followup_source_level_repair_before_next_retry",
)
PROHIBITED_REPAIR_CATEGORIES: Final[tuple[str, ...]] = (
    "decoder_failure",
    "model_accuracy_failure",
    "checkpoint_performance_failure",
    "logical_error_rate_failure",
    "model_worse_than_baseline",
    "model_better_than_baseline",
    "paper_reproduction_failure",
    "production_readiness_failure",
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
FALSE_POLICY_FLAGS: Final[tuple[str, ...]] = (
    "future_heavy_execution_allowed",
    "future_checkpoint_loading_allowed",
    "future_checkpoint_deserialization_allowed",
    "future_model_inference_allowed",
    "future_per_sample_export_allowed",
    "future_stim_execution_allowed",
    "future_pymatching_execution_allowed",
    "future_torch_execution_allowed",
    "future_threshold_sweep_execution_allowed",
    "future_calibration_execution_allowed",
    "future_training_or_retraining_allowed",
    "future_benchmark_or_evaluation_allowed",
    "future_timing_or_performance_measurement_allowed",
    "future_d7_execution_allowed",
    "future_paper_comparison_allowed",
    "future_metric_claim_allowed",
    "future_repository_performance_claim_allowed",
    "future_model_vs_baseline_better_worse_claim_allowed",
    "future_model_accuracy_claim_allowed",
    "future_checkpoint_performance_claim_allowed",
    "future_statistical_significance_claim_allowed",
    "future_speedup_latency_throughput_claim_allowed",
    "future_lower_higher_ler_claim_allowed",
    "future_threshold_optimization_success_claim_allowed",
    "future_production_threshold_selection_claim_allowed",
    "future_raw_tensor_export_allowed",
    "future_unavailable_state_as_decoder_failure_claim_allowed",
    "future_docs_or_zip_changes_allowed",
    "future_retry_execution_allowed",
    "future_materialization_execution_allowed",
)


@dataclass(frozen=True)
class FollowupRepairDomainApproval:
    """Approved future source-level repair domain."""

    domain_id: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "domain_id": self.domain_id,
            "repair_goal": "source_level_followup_repair_only_after_unavailable_diagnosis",
            "approved_diagnosis_inputs": list(SOURCE_DIAGNOSIS_ARTIFACTS),
            "approved_source_inputs": list(FUTURE_STATIC_SOURCE_INPUTS),
            "source_diagnosis_basis": SOURCE_DIAGNOSIS_POLICY,
            "possible_blocker_categories": list(REPAIR_BLOCKER_CATEGORIES),
            "allowed_code_changes": [
                "source_level_adapter_or_declaration_repair_only",
                "preserve_unavailable_fallback_behavior",
                "preserve_downstream_readiness_long_key_schema",
            ],
            "validation_requirements": [
                "validate_b120_approval_metadata",
                "validate_b119_diagnosis_artifacts",
                "no_heavy_execution",
            ],
            "non_goals": [
                "post_repair_retry_execution",
                "per_sample_export_execution",
                "model_inference",
                "checkpoint_loading_or_deserialization",
                "performance_or_quality_claim",
            ],
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
            "recommended_followup": "separately_approved_retry_after_repair_audit",
        }


def _repair_domains() -> list[dict[str, Any]]:
    return [FollowupRepairDomainApproval(domain).as_dict() for domain in REPAIR_DOMAINS]


def get_post_repair_followup_source_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B120PSXRF approval metadata without side effects."""

    metadata: dict[str, Any] = {
        "approval_policy": APPROVAL_POLICY,
        "approval_scope": APPROVAL_SCOPE,
        "future_execution_policy": FUTURE_EXECUTION_POLICY,
        "future_execution_module": FUTURE_EXECUTION_MODULE,
        "future_execution_smoke": FUTURE_EXECUTION_SMOKE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_artifacts": list(SOURCE_DIAGNOSIS_ARTIFACTS),
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": 8,
        "source_retry_result_interpretation": SOURCE_RETRY_RESULT_INTERPRETATION,
        "future_docs_or_zip_changes": "forbidden",
        "future_repair_scope": "source_level_followup_repair_only_after_unavailable_diagnosis",
        "future_checkpoint_presence_check_allowed": True,
        "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "future_checkpoint_presence_only_input": FUTURE_CHECKPOINT_PRESENCE_ONLY_INPUT,
        "prohibited_future_checkpoint_inputs": list(PROHIBITED_FUTURE_CHECKPOINT_INPUTS),
        "future_static_source_inputs": list(FUTURE_STATIC_SOURCE_INPUTS),
        "future_static_smoke_inputs": list(FUTURE_STATIC_SMOKE_INPUTS),
        "future_source_modification_scope": list(FUTURE_SOURCE_MODIFICATION_SCOPE),
        "future_new_tracked_files": list(FUTURE_NEW_TRACKED_FILES),
        "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "current_artifact_inventory": 87,
        "expected_future_artifact_inventory_increment": 2,
        "expected_future_artifact_inventory": 89,
        "future_repair_domains": _repair_domains(),
        "future_repair_blocker_categories": list(REPAIR_BLOCKER_CATEGORIES),
        "prohibited_repair_categories": list(PROHIBITED_REPAIR_CATEGORIES),
        "future_repair_json_schema": _future_repair_json_schema(),
        "future_repair_report_schema": _future_repair_report_schema(),
        "unavailable_state_is_not_decoder_failure": True,
        "closed_claims": list(CLOSED_CLAIMS),
    }
    for flag in FALSE_POLICY_FLAGS:
        metadata[flag] = False
    return copy.deepcopy(metadata)


def validate_post_repair_followup_source_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B120PSXRF approval metadata, failing closed on drift."""

    expected = get_post_repair_followup_source_repair_approval_metadata()
    if metadata != expected:
        raise ValueError("B120PSXRF approval metadata differs from fixed contract")
    if metadata["future_checkpoint_presence_check_allowed"] is not True:
        raise ValueError("checkpoint presence-only policy must be allowed")
    for flag in FALSE_POLICY_FLAGS:
        if metadata.get(flag) is not False:
            raise ValueError(f"{flag} must remain false")
    if metadata["future_read_only_artifact_inputs"] != list(FUTURE_READ_ONLY_ARTIFACT_INPUTS):
        raise ValueError("future read-only artifact inputs differ")
    if metadata["future_static_source_inputs"] != list(FUTURE_STATIC_SOURCE_INPUTS):
        raise ValueError("future static source inputs differ")
    if metadata["future_source_modification_scope"] != list(
        FUTURE_SOURCE_MODIFICATION_SCOPE
    ):
        raise ValueError("future source modification scope differs")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("future generated artifact paths differ")
    if [
        domain["domain_id"] for domain in metadata["future_repair_domains"]
    ] != list(REPAIR_DOMAINS):
        raise ValueError("future repair domains differ")
    for domain in metadata["future_repair_domains"]:
        _validate_domain(domain)
    if metadata["future_repair_blocker_categories"] != list(REPAIR_BLOCKER_CATEGORIES):
        raise ValueError("future repair blocker taxonomy differs")
    if set(metadata["future_repair_blocker_categories"]) & set(
        PROHIBITED_REPAIR_CATEGORIES
    ):
        raise ValueError("prohibited repair category approved")
    if metadata["closed_claims"] != list(CLOSED_CLAIMS):
        raise ValueError("closed claims differ")
    if metadata["unavailable_state_is_not_decoder_failure"] is not True:
        raise ValueError("unavailable-state boundary missing")
    if metadata["current_artifact_inventory"] != 87:
        raise ValueError("current artifact inventory differs")
    if metadata["expected_future_artifact_inventory_increment"] != 2:
        raise ValueError("future artifact increment differs")
    if metadata["expected_future_artifact_inventory"] != 89:
        raise ValueError("future artifact inventory differs")


def _validate_domain(domain: dict[str, Any]) -> None:
    required = {
        "domain_id",
        "repair_goal",
        "approved_diagnosis_inputs",
        "approved_source_inputs",
        "source_diagnosis_basis",
        "possible_blocker_categories",
        "allowed_code_changes",
        "validation_requirements",
        "non_goals",
        "claim_boundary",
        "recommended_followup",
    }
    if set(domain) != required:
        raise ValueError("future repair domain fields differ")
    if domain["approved_diagnosis_inputs"] != list(SOURCE_DIAGNOSIS_ARTIFACTS):
        raise ValueError("domain diagnosis inputs differ")
    if domain["approved_source_inputs"] != list(FUTURE_STATIC_SOURCE_INPUTS):
        raise ValueError("domain source inputs differ")
    if not set(domain["possible_blocker_categories"]) <= set(REPAIR_BLOCKER_CATEGORIES):
        raise ValueError("domain blocker categories differ")
    if domain["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("domain claim boundary differs")


def _future_repair_json_schema() -> dict[str, Any]:
    return {
        "schema_version": "controlled_followup_source_repair_after_unavailable_diagnosis_v0",
        "artifact_policy": FUTURE_EXECUTION_POLICY,
        "source_approval_policy": APPROVAL_POLICY,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": 8,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "approved_diagnosis_inputs": list(SOURCE_DIAGNOSIS_ARTIFACTS),
        "approved_source_inputs": list(FUTURE_STATIC_SOURCE_INPUTS),
        "approved_source_modification_scope": list(FUTURE_SOURCE_MODIFICATION_SCOPE),
        "repair_domains": _repair_domains(),
        "repaired_blocker_categories": list(REPAIR_BLOCKER_CATEGORIES),
        "implemented_source_level_changes": {},
        "fallback_preservation": {},
        "next_retry_readiness": {},
        "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "recommended_next_gates": [
            "separately_approved_retry_after_followup_source_repair_audit"
        ],
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _future_repair_report_schema() -> dict[str, Any]:
    return {
        "title": "# Controlled follow-up source repair after unavailable diagnosis report",
        "sections": [
            "## Scope",
            "## Approval boundary",
            "## Source diagnosis input",
            "## Source retry state",
            "## Pipeline-correctness boundary",
            "## Unavailable state interpretation",
            "## Repair domains",
            "## Repaired blocker categories",
            "## Source-level changes",
            "## Unavailable fallback preservation",
            "## Next retry readiness",
            "## What remains closed",
            "## Required next audit",
            "## Closed claims",
        ],
        "required_language": [
            "repository-internal descriptive-only/no-claim scope",
            "B120PSXRF approval is the controlling input",
            "B119PSXDI diagnosis is the source diagnosis input",
            "B117 output mode remained per_case_unavailable_records_after_targeted_repair",
            "unavailable state is not decoder failure",
            "source-level follow-up repair only",
            "no retry/export/materialization was run",
            "no model inference was run",
            "no checkpoint was loaded or deserialized",
            "no Stim/PyMatching/torch execution was run",
            "no threshold sweep, calibration, training, evaluation, timing, or d=7 was run",
            "does not establish repository performance",
            "does not establish model accuracy",
            "does not establish checkpoint performance",
            "does not establish model-vs-baseline better/worse",
            "does not establish lower/higher LER",
            "does not establish paper comparison or paper reproduction",
            "separately approved retry if repair audit passes",
            "Audit-097PSXRI is required next audit after B121PSXRI",
        ],
    }


__all__ = [
    "get_post_repair_followup_source_repair_approval_metadata",
    "validate_post_repair_followup_source_repair_approval_metadata",
]
