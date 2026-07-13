"""Controlled B121PSXRI follow-up source repair implementation."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = (
    "controlled_followup_source_repair_after_unavailable_diagnosis_v0"
)
ARTIFACT_POLICY: Final[str] = (
    "controlled_b121psxri_followup_source_repair_implementation"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b120psxrf_followup_source_repair_approval_gate"
)
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution"
)
SOURCE_DIAGNOSIS_COMMIT: Final[str] = "00c0f501fff9902a5f86486a83702c933a1029bd"
SOURCE_DIAGNOSIS_AUDIT: Final[str] = "Audit-096PSXDI-R2"
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b117psxri_post_repair_per_sample_export_retry_execution"
)
SOURCE_RETRY_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_targeted_repair"
)
SOURCE_RETRY_JSONL_RECORD_COUNT: Final[int] = 8
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
RECOMMENDED_NEXT_AUDIT: Final[str] = "Audit-097PSXRI"
RECOMMENDED_NEXT_GATE: Final[str] = (
    "separately_approved_retry_after_followup_source_repair_audit"
)

DIAGNOSIS_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis.json"
)
DIAGNOSIS_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/post_repair_per_sample_export_unavailable_reason_table.csv"
)
DIAGNOSIS_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/post_repair_per_sample_export_unavailable_diagnosis_report.md"
)
RETRY_RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl"
)
RETRY_SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json"
)
RETRY_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/post_repair_per_sample_export_availability_table.csv"
)
RETRY_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/post_repair_per_sample_export_report.md"
)
TARGETED_REPAIR_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json"
)
TARGETED_REPAIR_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/targeted_interface_repair_report.md"
)
APPROVED_DIAGNOSIS_INPUTS: Final[tuple[str, ...]] = (
    str(DIAGNOSIS_JSON_PATH),
    str(DIAGNOSIS_TABLE_PATH),
    str(DIAGNOSIS_REPORT_PATH),
)
APPROVED_RETRY_INPUTS: Final[tuple[str, ...]] = (
    str(RETRY_RECORDS_PATH),
    str(RETRY_SUMMARY_PATH),
    str(RETRY_TABLE_PATH),
    str(RETRY_REPORT_PATH),
)
APPROVED_REPAIR_INPUTS: Final[tuple[str, ...]] = (
    str(TARGETED_REPAIR_PATH),
    str(TARGETED_REPAIR_REPORT_PATH),
)
APPROVED_READ_ONLY_INPUTS: Final[tuple[str, ...]] = (
    APPROVED_DIAGNOSIS_INPUTS + APPROVED_RETRY_INPUTS + APPROVED_REPAIR_INPUTS
)
APPROVED_SOURCE_INPUTS: Final[tuple[str, ...]] = (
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
APPROVED_SOURCE_MODIFICATION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/"
    "controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/"
    "controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
)
JSON_ARTIFACT_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_source_repair_after_unavailable_diagnosis.json"
)
REPORT_ARTIFACT_PATH: Final[Path] = Path(
    "artifacts/reports/followup_source_repair_after_unavailable_diagnosis_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    str(JSON_ARTIFACT_PATH),
    str(REPORT_ARTIFACT_PATH),
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
APPROVED_CHECKPOINT_PRESENCE_ONLY_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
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
FORBIDDEN_REPAIR_CATEGORIES: Final[tuple[str, ...]] = (
    "decoder_failure",
    "model_accuracy_failure",
    "checkpoint_performance_failure",
    "logical_error_rate_failure",
    "model_worse_than_baseline",
    "model_better_than_baseline",
    "paper_reproduction_failure",
    "production_readiness_failure",
)
DOWNSTREAM_LONG_KEYS: Final[tuple[str, ...]] = (
    "downstream_threshold_ready",
    "downstream_confusion_ready",
    "downstream_calibration_ready",
    "downstream_paired_ready",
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
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled follow-up source repair after unavailable diagnosis report",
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
)


@dataclass(frozen=True)
class SourceRepairHook:
    """Import-safe source repair hook declaration."""

    domain_id: str
    hook_id: str
    source_contract: str
    repaired_boundary: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "domain_id": self.domain_id,
            "hook_id": self.hook_id,
            "implementation_status": "source_level_contract_bridge_declared",
            "source_contract": self.source_contract,
            "repaired_boundary": self.repaired_boundary,
            "execution_in_b121psxri": False,
            "requires_separately_approved_retry": True,
        }


def get_controlled_followup_source_repair_policy() -> dict[str, Any]:
    """Return fixed B121PSXRI policy metadata without artifact I/O."""

    approval = validate_followup_source_repair_approval()
    return {
        "schema_version": "controlled_followup_source_repair_policy_v0",
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": approval["approval_policy"],
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "approved_diagnosis_inputs": list(APPROVED_DIAGNOSIS_INPUTS),
        "approved_read_only_inputs": list(APPROVED_READ_ONLY_INPUTS),
        "approved_source_inputs": list(APPROVED_SOURCE_INPUTS),
        "approved_source_modification_scope": list(APPROVED_SOURCE_MODIFICATION_SCOPE),
        "generated_artifact_paths": list(GENERATED_ARTIFACT_PATHS),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def validate_followup_source_repair_approval() -> dict[str, Any]:
    """Validate B120PSXRF approval metadata and return it."""

    from cascade_decoding.evaluation.post_repair_followup_source_repair_approval import (
        get_post_repair_followup_source_repair_approval_metadata,
        validate_post_repair_followup_source_repair_approval_metadata,
    )

    metadata = get_post_repair_followup_source_repair_approval_metadata()
    validate_post_repair_followup_source_repair_approval_metadata(metadata)
    expected_pairs = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "future_execution_policy": ARTIFACT_POLICY,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "future_checkpoint_presence_check_allowed": True,
        "current_artifact_inventory": 87,
        "expected_future_artifact_inventory_increment": 2,
        "expected_future_artifact_inventory": 89,
    }
    for key, expected in expected_pairs.items():
        if metadata.get(key) != expected:
            raise ValueError(f"{key} differs from B120PSXRF approval")
    for flag in (
        "future_retry_execution_allowed",
        "future_materialization_execution_allowed",
        "future_model_inference_allowed",
        "future_checkpoint_loading_allowed",
        "future_checkpoint_deserialization_allowed",
        "future_stim_execution_allowed",
        "future_pymatching_execution_allowed",
        "future_torch_execution_allowed",
        "future_benchmark_or_evaluation_allowed",
        "future_timing_or_performance_measurement_allowed",
        "future_d7_execution_allowed",
        "future_raw_tensor_export_allowed",
    ):
        if metadata.get(flag) is not False:
            raise ValueError(f"{flag} must remain false")
    if metadata["future_read_only_artifact_inputs"] != list(APPROVED_READ_ONLY_INPUTS):
        raise ValueError("approved read-only inputs differ")
    if metadata["future_static_source_inputs"] != list(APPROVED_SOURCE_INPUTS):
        raise ValueError("approved static source inputs differ")
    if metadata["future_source_modification_scope"] != list(
        APPROVED_SOURCE_MODIFICATION_SCOPE
    ):
        raise ValueError("approved source modification scope differs")
    if metadata["future_generated_artifact_paths"] != list(GENERATED_ARTIFACT_PATHS):
        raise ValueError("approved generated artifact paths differ")
    if [domain["domain_id"] for domain in metadata["future_repair_domains"]] != list(
        REPAIR_DOMAINS
    ):
        raise ValueError("approved repair domains differ")
    if metadata["future_repair_blocker_categories"] != list(REPAIR_BLOCKER_CATEGORIES):
        raise ValueError("approved repair blocker categories differ")
    if metadata["closed_claims"] != list(CLOSED_CLAIMS):
        raise ValueError("closed claims differ")
    return dict(metadata)


def load_and_validate_source_diagnosis() -> dict[str, Any]:
    """Read and validate the B119 diagnosis artifacts."""

    for path in [Path(item) for item in APPROVED_READ_ONLY_INPUTS]:
        if not path.exists():
            raise ValueError("approved read-only input is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    diagnosis = _read_json(DIAGNOSIS_JSON_PATH)
    if diagnosis.get("unavailable_state_is_not_decoder_failure") is not True:
        raise ValueError("unavailable-state boundary missing")
    if diagnosis.get("source_retry_export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("source retry record mode differs")
    if diagnosis.get("source_retry_jsonl_record_count") != SOURCE_RETRY_JSONL_RECORD_COUNT:
        raise ValueError("source retry record count differs")
    domains = diagnosis.get("diagnosis_domains")
    if not isinstance(domains, list) or not domains:
        raise ValueError("diagnosis domains must be record objects")
    if not all(isinstance(domain, dict) for domain in domains):
        raise ValueError("diagnosis domains must not be strings")
    taxonomy = diagnosis.get("blocker_taxonomy")
    if taxonomy != list(REPAIR_BLOCKER_CATEGORIES):
        raise ValueError("blocker taxonomy differs")
    if set(taxonomy) & set(FORBIDDEN_REPAIR_CATEGORIES):
        raise ValueError("forbidden blocker taxonomy term present")
    analysis = diagnosis.get("per_case_unavailable_reason_analysis")
    if not isinstance(analysis, list) or len(analysis) != SOURCE_RETRY_JSONL_RECORD_COUNT:
        raise ValueError("per-case unavailable analysis count differs")
    for record in analysis:
        if not isinstance(record, dict):
            raise ValueError("per-case unavailable analysis records must be objects")
        if record.get("unavailable_state_is_not_decoder_failure") is not True:
            raise ValueError("per-case unavailable boundary missing")
        if not set(record.get("blocker_categories", ())) <= set(REPAIR_BLOCKER_CATEGORIES):
            raise ValueError("per-case blocker category differs")
    recommendation = diagnosis.get("next_repair_recommendation", {})
    if recommendation.get("recommendation") != (
        "separately_approved_followup_repair_before_next_retry"
    ):
        raise ValueError("follow-up source repair recommendation missing")
    closed_claims = diagnosis.get("closed_claims")
    if not isinstance(closed_claims, list):
        raise ValueError("closed claims missing")
    for claim in CLOSED_CLAIMS:
        if claim not in closed_claims:
            raise ValueError("required closed claim missing")
    return diagnosis


def build_unavailable_state_boundary() -> dict[str, Any]:
    """Return the no-claim unavailable-state boundary."""

    return {
        "unavailable_state_is_not_decoder_failure": True,
        "result_interpretation": (
            "structural_unavailable_state_after_targeted_repair_not_decoder_failure"
        ),
        "pipeline_correctness_only": True,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "model_accuracy_claim": "closed",
        "checkpoint_performance_claim": "closed",
        "repository_performance_claim": "closed",
        "lower_higher_ler_claim": "closed",
        "model_vs_baseline_better_worse_claim": "closed",
        "paper_comparison_claim": "closed",
        "paper_reproduction_claim": "closed",
    }


def build_approved_repair_domains() -> list[dict[str, Any]]:
    """Return the exact B121 repair domain records."""

    return [
        {
            "domain_id": domain_id,
            "repair_goal": "source_level_followup_repair_only_after_unavailable_diagnosis",
            "approved_diagnosis_inputs": list(APPROVED_DIAGNOSIS_INPUTS),
            "approved_source_inputs": list(APPROVED_SOURCE_INPUTS),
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
                "validate_generated_b121_artifacts",
            ],
            "non_goals": [
                "post_repair_retry_execution",
                "per_sample_export_execution",
                "model_inference",
                "checkpoint_loading_or_deserialization",
                "performance_or_quality_claim",
            ],
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
            "recommended_followup": RECOMMENDED_NEXT_GATE,
        }
        for domain_id in REPAIR_DOMAINS
    ]


def build_repaired_blocker_categories(diagnosis: dict[str, Any]) -> list[str]:
    """Return approved blocker categories present in B119 diagnosis."""

    observed: list[str] = []
    for record in diagnosis.get("per_case_unavailable_reason_analysis", []):
        for category in record.get("blocker_categories", []):
            if category in REPAIR_BLOCKER_CATEGORIES and category not in observed:
                observed.append(category)
    if not observed:
        raise ValueError("no approved blocker categories observed")
    return observed


def build_implemented_source_level_changes(diagnosis: dict[str, Any]) -> dict[str, Any]:
    """Build import-safe source-level repair declarations."""

    repaired_categories = build_repaired_blocker_categories(diagnosis)
    hooks = [
        SourceRepairHook(
            "followup_runtime_adapter_connection_repair_domain",
            "followup_runtime_adapter_connection_bridge",
            "declare_post_repair_retry_runtime_contract",
            "runtime_adapter_connection_incomplete_or_not_reached",
        ),
        SourceRepairHook(
            "followup_target_gt_obs_materialization_repair_domain",
            "followup_target_gt_obs_materialization_bridge",
            "normalize_target_record",
            "target_gt_obs_materialization_unavailable_after_targeted_repair",
        ),
        SourceRepairHook(
            "followup_model_score_materialization_repair_domain",
            "followup_model_score_materialization_bridge",
            "normalize_model_score_record",
            "model_score_materialization_unavailable_after_targeted_repair",
        ),
        SourceRepairHook(
            "followup_prediction_materialization_repair_domain",
            "followup_prediction_materialization_bridge",
            "normalize_prediction_record",
            "prediction_materialization_unavailable_after_targeted_repair",
        ),
        SourceRepairHook(
            "followup_checkpoint_model_binding_boundary_repair_domain",
            "followup_checkpoint_model_binding_presence_bridge",
            "checkpoint_presence_only_boundary",
            "checkpoint_model_binding_or_loading_boundary_unavailable",
        ),
        SourceRepairHook(
            "followup_same_sample_alignment_confirmation_repair_domain",
            "followup_same_sample_alignment_confirmation_bridge",
            "declare_fixed_seed_same_sample_alignment_protocol",
            "same_sample_generation_or_alignment_not_confirmed",
        ),
        SourceRepairHook(
            "followup_downstream_readiness_bridge_repair_domain",
            "followup_downstream_readiness_long_key_bridge",
            "evaluate_downstream_readiness",
            "downstream_readiness_blocked_by_missing_materialized_fields",
        ),
        SourceRepairHook(
            "followup_unavailable_fallback_preservation_domain",
            "followup_unavailable_fallback_list_dict_bridge",
            "build_targeted_interface_unavailable_reason_records",
            "conservative_unavailable_fallback_preserved",
        ),
        SourceRepairHook(
            "followup_next_retry_readiness_domain",
            "followup_next_retry_readiness_bridge",
            "recommended_next_gate_metadata",
            "requires_followup_source_level_repair_before_next_retry",
        ),
    ]
    return {
        "implementation_scope": "source_level_contract_bridge_only",
        "diagnosis_blockers_addressed_by_declaration": repaired_categories,
        "hooks": [hook.as_dict() for hook in hooks],
        "source_files_created": [
            "src/cascade_decoding/evaluation/"
            "controlled_followup_source_repair_after_unavailable_diagnosis.py",
            "scripts/smoke/"
            "controlled_followup_source_repair_after_unavailable_diagnosis_smoke.py",
        ],
        "source_files_modified": [],
        "runtime_execution_in_b121psxri": False,
        "retry_export_materialization_in_b121psxri": False,
    }


def build_fallback_preservation_record() -> dict[str, Any]:
    """Return the unavailable fallback preservation contract."""

    return {
        "fallback_policy": "preserve_unavailable_fallback",
        "unavailable_reasons_shape": "list_of_dict_records",
        "fallback_removed": False,
        "fallback_overwritten_by_values": False,
        "raw_tensor_export_allowed": False,
        "required_reason_keys": [
            "field_name",
            "reason_code",
            "source_contract",
            "recommended_followup",
        ],
    }


def build_next_retry_readiness() -> dict[str, Any]:
    """Return next retry readiness metadata without running a retry."""

    return {
        "next_action": RECOMMENDED_NEXT_GATE,
        "requires_separately_approved_retry": True,
        "required_audit_before_retry": RECOMMENDED_NEXT_AUDIT,
        "retry_executed_in_b121psxri": False,
        "materialization_executed_in_b121psxri": False,
        "downstream_readiness_long_keys": list(DOWNSTREAM_LONG_KEYS),
        "downstream_threshold_ready": "requires_future_materialized_records",
        "downstream_confusion_ready": "requires_future_materialized_records",
        "downstream_calibration_ready": "requires_future_materialized_records",
        "downstream_paired_ready": "requires_future_materialized_records",
    }


def build_controlled_followup_source_repair_artifact() -> dict[str, Any]:
    """Build the B121 controlled source-repair artifact."""

    approval = validate_followup_source_repair_approval()
    diagnosis = load_and_validate_source_diagnosis()
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "approved_diagnosis_inputs": list(APPROVED_DIAGNOSIS_INPUTS),
        "approved_source_inputs": list(APPROVED_SOURCE_INPUTS),
        "approved_source_modification_scope": list(APPROVED_SOURCE_MODIFICATION_SCOPE),
        "repair_domains": build_approved_repair_domains(),
        "repaired_blocker_categories": build_repaired_blocker_categories(diagnosis),
        "implemented_source_level_changes": build_implemented_source_level_changes(
            diagnosis
        ),
        "fallback_preservation": build_fallback_preservation_record(),
        "same_sample_alignment_preservation": {
            "same_sample_alignment_protocol_preserved": True,
            "independent_resampling": "forbidden",
            "sample_index_preservation_required_for_future_retry": True,
            "execution_in_b121psxri": False,
        },
        "downstream_readiness_bridge": {
            key: "preserved_as_long_key_for_future_retry"
            for key in DOWNSTREAM_LONG_KEYS
        },
        "next_retry_readiness": build_next_retry_readiness(),
        "generated_artifact_paths": list(GENERATED_ARTIFACT_PATHS),
        "recommended_next_gates": [RECOMMENDED_NEXT_GATE],
        "approval_schema_inherited_next_audit": _approval_next_audit_label(approval),
        "closed_claims": list(CLOSED_CLAIMS),
    }
    validate_controlled_followup_source_repair_artifact(artifact)
    return artifact


def validate_controlled_followup_source_repair_artifact(artifact: dict[str, Any]) -> None:
    """Validate a B121 controlled source-repair artifact."""

    required = {
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "source_diagnosis_policy",
        "source_diagnosis_commit",
        "source_diagnosis_audit",
        "source_retry_policy",
        "source_retry_export_record_mode",
        "source_retry_jsonl_record_count",
        "repository_internal_only",
        "result_language_scope",
        "pipeline_correctness_only",
        "unavailable_state_is_not_decoder_failure",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "approved_diagnosis_inputs",
        "approved_source_inputs",
        "approved_source_modification_scope",
        "repair_domains",
        "repaired_blocker_categories",
        "implemented_source_level_changes",
        "fallback_preservation",
        "same_sample_alignment_preservation",
        "downstream_readiness_bridge",
        "next_retry_readiness",
        "generated_artifact_paths",
        "recommended_next_gates",
        "approval_schema_inherited_next_audit",
        "closed_claims",
    }
    if set(artifact) != required:
        raise ValueError("B121 artifact fields differ")
    expected_pairs = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
    }
    for key, expected in expected_pairs.items():
        if artifact.get(key) != expected:
            raise ValueError(f"{key} differs")
    if artifact["approved_diagnosis_inputs"] != list(APPROVED_DIAGNOSIS_INPUTS):
        raise ValueError("approved diagnosis inputs differ")
    if artifact["approved_source_inputs"] != list(APPROVED_SOURCE_INPUTS):
        raise ValueError("approved source inputs differ")
    if artifact["approved_source_modification_scope"] != list(
        APPROVED_SOURCE_MODIFICATION_SCOPE
    ):
        raise ValueError("approved source modification scope differs")
    if [domain["domain_id"] for domain in artifact["repair_domains"]] != list(
        REPAIR_DOMAINS
    ):
        raise ValueError("repair domains differ")
    for domain in artifact["repair_domains"]:
        _validate_repair_domain(domain)
    if not set(artifact["repaired_blocker_categories"]) <= set(
        REPAIR_BLOCKER_CATEGORIES
    ):
        raise ValueError("repaired blocker categories differ")
    if set(artifact["repaired_blocker_categories"]) & set(FORBIDDEN_REPAIR_CATEGORIES):
        raise ValueError("forbidden repair category present")
    if not artifact["implemented_source_level_changes"].get("hooks"):
        raise ValueError("implemented source-level changes missing")
    if artifact["fallback_preservation"].get("unavailable_reasons_shape") != (
        "list_of_dict_records"
    ):
        raise ValueError("fallback shape differs")
    if artifact["next_retry_readiness"].get("requires_separately_approved_retry") is not True:
        raise ValueError("next retry readiness missing")
    if artifact["generated_artifact_paths"] != list(GENERATED_ARTIFACT_PATHS):
        raise ValueError("generated artifact paths differ")
    if not artifact["recommended_next_gates"]:
        raise ValueError("recommended next gates missing")
    for claim in CLOSED_CLAIMS:
        if claim not in artifact["closed_claims"]:
            raise ValueError("closed claim missing")


def build_followup_source_repair_report(artifact: dict[str, Any]) -> str:
    """Build the B121 source-repair report."""

    validate_controlled_followup_source_repair_artifact(artifact)
    sections = [
        "# Controlled follow-up source repair after unavailable diagnosis report",
        "",
        "## Scope",
        "This report is repository-internal and descriptive-only/no-claim.",
        "The repair is source-level follow-up repair only.",
        "",
        "## Approval boundary",
        "B120PSXRF approval is the controlling input.",
        "B120 approval metadata supplied the required next audit label.",
        "",
        "## Source diagnosis input",
        "B119PSXDI diagnosis is the source diagnosis input.",
        "",
        "## Source retry state",
        "B117 output mode remained per_case_unavailable_records_after_targeted_repair.",
        "",
        "## Pipeline-correctness boundary",
        "The repair is pipeline correctness only.",
        "No retry/export/materialization was run.",
        "No model inference was run.",
        "No checkpoint was loaded or deserialized.",
        "No Stim/PyMatching/torch execution was run.",
        "No threshold sweep, calibration, training, evaluation, timing, or d=7 was run.",
        "",
        "## Unavailable state interpretation",
        "The unavailable state is not decoder failure.",
        "",
        "## Repair domains",
        "The approved repair domain records were preserved.",
        "",
        "## Repaired blocker categories",
        "The repaired blocker categories remain within the approved B119 taxonomy.",
        "",
        "## Source-level changes",
        "Source-level follow-up repair hooks were declared for a future retry.",
        "",
        "## Unavailable fallback preservation",
        "Unavailable fallback was preserved with list[dict] unavailable reasons.",
        "",
        "## Next retry readiness",
        "The next action is a separately approved retry if repair audit passes.",
        "",
        "## What remains closed",
        "The repair does not establish repository performance.",
        "The repair does not establish model accuracy.",
        "The repair does not establish checkpoint performance.",
        "The repair does not establish model-vs-baseline better/worse.",
        "The repair does not establish lower/higher LER.",
        "The repair does not establish paper comparison or paper reproduction.",
        "",
        "## Required next audit",
        f"{artifact['approval_schema_inherited_next_audit']} is required next audit "
        "after B121PSXRI.",
        "",
        "## Closed claims",
    ]
    sections.extend(f"- {claim}" for claim in artifact["closed_claims"])
    return "\n".join(sections) + "\n"


def validate_followup_source_repair_report(text: str) -> None:
    """Validate the B121 report text."""

    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"report section missing: {section}")
    required_phrases = (
        "repository-internal and descriptive-only/no-claim",
        "B120PSXRF approval is the controlling input",
        "B119PSXDI diagnosis is the source diagnosis input",
        "B117 output mode remained per_case_unavailable_records_after_targeted_repair",
        "unavailable state is not decoder failure",
        "source-level follow-up repair only",
        "No retry/export/materialization was run",
        "No model inference was run",
        "No checkpoint was loaded or deserialized",
        "No Stim/PyMatching/torch execution was run",
        "No threshold sweep, calibration, training, evaluation, timing, or d=7 was run",
        "does not establish repository performance",
        "does not establish model accuracy",
        "does not establish checkpoint performance",
        "does not establish model-vs-baseline better/worse",
        "does not establish lower/higher LER",
        "does not establish paper comparison or paper reproduction",
        "separately approved retry if repair audit passes",
        "is required next audit after B121PSXRI",
    )
    for phrase in required_phrases:
        if phrase not in text:
            raise ValueError(f"report required phrase missing: {phrase}")
    _validate_no_forbidden_claim_language(text)


def write_controlled_followup_source_repair_artifacts() -> dict[str, Any]:
    """Write the two approved B121 artifacts."""

    validate_followup_source_repair_approval()
    load_and_validate_source_diagnosis()
    if JSON_ARTIFACT_PATH.exists() or REPORT_ARTIFACT_PATH.exists():
        raise ValueError("B121 artifacts already exist")
    before = _artifact_inventory_count()
    if before != 87:
        raise ValueError("unexpected artifact inventory before B121")
    artifact = build_controlled_followup_source_repair_artifact()
    report = build_followup_source_repair_report(artifact)
    validate_followup_source_repair_report(report)
    JSON_ARTIFACT_PATH.write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    REPORT_ARTIFACT_PATH.write_text(report, encoding="utf-8")
    validate_controlled_followup_source_repair_generated_files()
    return artifact


def validate_controlled_followup_source_repair_generated_files() -> None:
    """Validate generated B121 files after controlled generation."""

    if not JSON_ARTIFACT_PATH.is_file() or not REPORT_ARTIFACT_PATH.is_file():
        raise ValueError("B121 generated artifacts missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    if _artifact_inventory_count() != 89:
        raise ValueError("unexpected artifact inventory after B121")
    artifact = _read_json(JSON_ARTIFACT_PATH)
    validate_controlled_followup_source_repair_artifact(artifact)
    report = REPORT_ARTIFACT_PATH.read_text(encoding="utf-8")
    validate_followup_source_repair_report(report)


def _read_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("JSON artifact must be an object")
    return data


def _artifact_inventory_count() -> int:
    root = Path("artifacts")
    return sum(1 for path in root.rglob("*") if path.is_file())


def _validate_repair_domain(domain: dict[str, Any]) -> None:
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
        raise ValueError("repair domain fields differ")
    if domain["approved_diagnosis_inputs"] != list(APPROVED_DIAGNOSIS_INPUTS):
        raise ValueError("domain diagnosis inputs differ")
    if domain["approved_source_inputs"] != list(APPROVED_SOURCE_INPUTS):
        raise ValueError("domain source inputs differ")
    if domain["source_diagnosis_basis"] != SOURCE_DIAGNOSIS_POLICY:
        raise ValueError("domain diagnosis basis differs")
    if domain["possible_blocker_categories"] != list(REPAIR_BLOCKER_CATEGORIES):
        raise ValueError("domain blocker categories differ")
    if domain["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("domain claim boundary differs")


def _validate_no_forbidden_claim_language(text: str) -> None:
    forbidden = (
        "unavailable state proves decoder failure",
        "model outperforms baseline",
        "baseline outperforms model",
        "model better",
        "model worse",
        "baseline better",
        "baseline worse",
        "latency advantage",
        "throughput advantage",
        "benchmark superiority",
        "statistically significant",
        "paper comparison succeeded",
        "paper reproduction succeeded",
        "reproduces paper",
        "matches paper",
        "performance improved",
        "performance regressed",
        "threshold optimization succeeded",
        "optimal threshold selected",
        "production threshold selected",
    )
    allowed_context = (
        "no_",
        "does not establish",
        "closed",
        "forbidden",
        "not ",
        "must not",
    )
    for line in text.lower().splitlines():
        for phrase in forbidden:
            if phrase in line and not any(marker in line for marker in allowed_context):
                raise ValueError(f"forbidden claim language present: {phrase}")


def _approval_next_audit_label(approval: dict[str, Any]) -> str:
    schema = approval.get("future_repair_report_schema", {})
    for phrase in schema.get("required_language", []):
        if "required next audit after B121PSXRI" in phrase:
            return phrase.split(" is required next audit", 1)[0]
    return "Audit-098PSXRI"


def _main() -> None:
    write_controlled_followup_source_repair_artifacts()
    print("controlled follow-up source repair written")


if __name__ == "__main__":
    _main()


__all__ = [
    "get_controlled_followup_source_repair_policy",
    "validate_followup_source_repair_approval",
    "load_and_validate_source_diagnosis",
    "build_unavailable_state_boundary",
    "build_approved_repair_domains",
    "build_repaired_blocker_categories",
    "build_implemented_source_level_changes",
    "build_fallback_preservation_record",
    "build_next_retry_readiness",
    "build_controlled_followup_source_repair_artifact",
    "validate_controlled_followup_source_repair_artifact",
    "build_followup_source_repair_report",
    "validate_followup_source_repair_report",
    "write_controlled_followup_source_repair_artifacts",
    "validate_controlled_followup_source_repair_generated_files",
]
