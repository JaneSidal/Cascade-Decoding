"""B118PSXRD approval gate for post-repair unavailable diagnosis."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b118psxrd_post_repair_unavailable_diagnosis_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_post_repair_unavailable_diagnosis_approval_only"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation."
    "controlled_post_repair_per_sample_export_unavailable_diagnosis"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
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
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b115psxri_targeted_interface_repair_implementation"
)
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-092PSXRI"
SOURCE_REPAIR_COMMIT: Final[str] = "d329c191bd63ec0e73d6c79ef5471a031296142d"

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
EARLIER_APPROVED_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_unavailable_diagnosis.json",
    "artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv",
    "artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md",
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json",
    "artifacts/reports/data_interface_recovery_implementation_report.md",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json",
    "artifacts/tables/per_sample_export_retry_availability_table.csv",
    "artifacts/reports/per_sample_export_retry_after_recovery_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    SOURCE_RETRY_ARTIFACTS + SOURCE_REPAIR_ARTIFACTS + EARLIER_APPROVED_ARTIFACT_INPUTS
)
FUTURE_CHECKPOINT_PRESENCE_ONLY_INPUT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
PROHIBITED_FUTURE_CHECKPOINT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
)
FUTURE_STATIC_SOURCE_INPUTS: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/post_repair_per_sample_export_retry_approval.py",
    "src/cascade_decoding/evaluation/post_repair_per_sample_export_unavailable_diagnosis_approval.py",
)
FUTURE_STATIC_SMOKE_INPUTS: Final[tuple[str, ...]] = (
    "scripts/smoke/controlled_post_repair_per_sample_export_retry_smoke.py",
    "scripts/smoke/controlled_targeted_interface_repair_smoke.py",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis.json",
    "artifacts/tables/post_repair_per_sample_export_unavailable_reason_table.csv",
    "artifacts/reports/post_repair_per_sample_export_unavailable_diagnosis_report.md",
)
DIAGNOSIS_DOMAINS: Final[tuple[str, ...]] = (
    "post_repair_record_mode_diagnosis_domain",
    "unavailable_reason_taxonomy_domain",
    "runtime_adapter_connection_diagnosis_domain",
    "target_gt_obs_materialization_diagnosis_domain",
    "model_score_materialization_diagnosis_domain",
    "prediction_materialization_diagnosis_domain",
    "checkpoint_model_binding_diagnosis_domain",
    "same_sample_baseline_context_diagnosis_domain",
    "downstream_readiness_blocker_diagnosis_domain",
    "fallback_preservation_diagnosis_domain",
    "next_repair_recommendation_domain",
)
DIAGNOSIS_DOMAIN_FIELDS: Final[tuple[str, ...]] = (
    "domain_id",
    "diagnosis_goal",
    "approved_artifact_inputs",
    "approved_source_inputs",
    "observed_b117_evidence",
    "possible_blocker_categories",
    "diagnosis_method",
    "non_goals",
    "claim_boundary",
    "recommended_followup",
)
BLOCKER_TAXONOMY: Final[tuple[str, ...]] = (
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
PROHIBITED_BLOCKER_CATEGORIES: Final[tuple[str, ...]] = (
    "decoder_failure",
    "model_accuracy_failure",
    "checkpoint_performance_failure",
    "logical_error_rate_failure",
    "model_worse_than_baseline",
    "model_better_than_baseline",
    "paper_reproduction_failure",
    "production_readiness_failure",
)
DIAGNOSIS_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "export_record_mode",
    "unavailable_reason_count",
    "primary_blocker_category",
    "target_gt_obs_materialization_available",
    "model_score_materialization_available",
    "prediction_materialization_available",
    "baseline_context_available",
    "downstream_threshold_ready",
    "downstream_confusion_ready",
    "downstream_calibration_ready",
    "downstream_paired_ready",
    "unavailable_state_is_not_decoder_failure",
    "recommended_followup",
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
    "future_arbitrary_case_configuration_allowed",
    "future_arbitrary_source_paths_allowed",
    "future_arbitrary_output_paths_allowed",
    "future_arbitrary_checkpoint_paths_allowed",
    "future_arbitrary_artifact_paths_allowed",
)


@dataclass(frozen=True)
class DiagnosisDomainApproval:
    """Approved future unavailable-diagnosis domain."""

    domain_id: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "domain_id": self.domain_id,
            "diagnosis_goal": (
                "classify_post_repair_unavailable_state_without_execution"
            ),
            "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
            "approved_source_inputs": list(FUTURE_STATIC_SOURCE_INPUTS),
            "observed_b117_evidence": SOURCE_RETRY_EXPORT_RECORD_MODE,
            "possible_blocker_categories": list(BLOCKER_TAXONOMY),
            "diagnosis_method": "static_artifact_and_source_contract_inspection_only",
            "non_goals": [
                "rerun_post_repair_retry",
                "materialize_per_sample_records",
                "evaluate_decoder_performance",
                "load_or_deserialize_checkpoints",
            ],
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
            "recommended_followup": (
                "separately_approved_followup_repair_before_next_retry"
            ),
        }


def get_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata() -> (
    dict[str, Any]
):
    """Return fixed B118PSXRD approval metadata without side effects."""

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
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_artifacts": list(SOURCE_RETRY_ARTIFACTS),
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": 8,
        "source_retry_maximum_approved_total_per_sample_records": 8000,
        "source_retry_result_interpretation": SOURCE_RETRY_RESULT_INTERPRETATION,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_artifacts": list(SOURCE_REPAIR_ARTIFACTS),
        "future_docs_or_zip_changes": "forbidden",
        "future_diagnosis_scope": (
            "controlled_post_repair_unavailable_state_diagnosis_only"
        ),
        "future_checkpoint_presence_check_allowed": True,
        "future_checkpoint_presence_only_input": FUTURE_CHECKPOINT_PRESENCE_ONLY_INPUT,
        "prohibited_future_checkpoint_inputs": list(PROHIBITED_FUTURE_CHECKPOINT_INPUTS),
        "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "future_static_source_inputs": list(FUTURE_STATIC_SOURCE_INPUTS),
        "future_static_smoke_inputs": list(FUTURE_STATIC_SMOKE_INPUTS),
        "future_diagnosis_domains": _future_diagnosis_domains(),
        "future_blocker_taxonomy": list(BLOCKER_TAXONOMY),
        "prohibited_blocker_categories": list(PROHIBITED_BLOCKER_CATEGORIES),
        "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "expected_future_artifact_inventory_increment": 3,
        "current_artifact_inventory_count": 84,
        "expected_future_artifact_inventory_count": 87,
        "future_diagnosis_json_schema": _future_diagnosis_json_schema(),
        "future_diagnosis_table_schema": _future_diagnosis_table_schema(),
        "future_diagnosis_report_schema": _future_diagnosis_report_schema(),
        "unavailable_state_is_not_decoder_failure": True,
        "future_unavailable_state_interpretation": (
            "structural_unavailable_state_not_decoder_failure"
        ),
        "closed_claims": list(CLOSED_CLAIMS),
        "recommended_next_audit": "Audit-095PSXRD",
        "future_execution_next_audit": "Audit-096PSXDI",
    }
    for flag in FALSE_POLICY_FLAGS:
        metadata[flag] = False
    return copy.deepcopy(metadata)


def validate_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B118PSXRD metadata, failing closed on drift."""

    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a dictionary")
    expected = get_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata()
    for key, expected_value in expected.items():
        if metadata.get(key) != expected_value:
            raise ValueError(f"{key} differs from approved B118PSXRD policy")
    _validate_closed_execution_boundaries(metadata)
    _validate_diagnosis_domains(metadata["future_diagnosis_domains"])
    _validate_blocker_taxonomy(metadata["future_blocker_taxonomy"])
    _validate_future_diagnosis_json_schema(metadata["future_diagnosis_json_schema"])
    _validate_future_diagnosis_table_schema(metadata["future_diagnosis_table_schema"])
    _validate_future_diagnosis_report_schema(metadata["future_diagnosis_report_schema"])


def _future_diagnosis_domains() -> list[dict[str, Any]]:
    return [DiagnosisDomainApproval(domain_id).as_dict() for domain_id in DIAGNOSIS_DOMAINS]


def _future_diagnosis_json_schema() -> dict[str, Any]:
    return {
        "path": FUTURE_GENERATED_ARTIFACT_PATHS[0],
        "schema_version": "controlled_post_repair_unavailable_diagnosis_v0",
        "artifact_policy": FUTURE_EXECUTION_POLICY,
        "source_approval_policy": APPROVAL_POLICY,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": 8,
        "source_retry_maximum_approved_total_per_sample_records": 8000,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "approved_source_inputs": list(FUTURE_STATIC_SOURCE_INPUTS),
        "diagnosis_domains": list(DIAGNOSIS_DOMAINS),
        "blocker_taxonomy": list(BLOCKER_TAXONOMY),
        "per_case_unavailable_reason_analysis": "list[dict]",
        "aggregate_unavailable_reason_summary": "object",
        "downstream_readiness_diagnosis": "object_with_long_readiness_keys",
        "next_repair_recommendation": "object",
        "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _future_diagnosis_table_schema() -> dict[str, Any]:
    return {
        "path": FUTURE_GENERATED_ARTIFACT_PATHS[1],
        "required_columns": list(DIAGNOSIS_TABLE_COLUMNS),
        "forbidden_columns": [
            "accuracy",
            "precision",
            "recall",
            "f1",
            "failure_fraction",
            "logical_error_rate",
            "speed",
            "latency",
            "throughput",
            "paper_comparison",
            "statistical_confidence",
        ],
        "scope": "unavailable_reason_diagnosis_only_not_performance_metrics",
    }


def _future_diagnosis_report_schema() -> dict[str, Any]:
    return {
        "path": FUTURE_GENERATED_ARTIFACT_PATHS[2],
        "title": "# Controlled post-repair unavailable diagnosis report",
        "required_sections": [
            "## Scope",
            "## Approval boundary",
            "## Source retry result",
            "## Source repair input",
            "## Pipeline-correctness boundary",
            "## Unavailable state interpretation",
            "## Diagnosis domains",
            "## Blocker taxonomy",
            "## Per-case unavailable reason analysis",
            "## Aggregate unavailable reason summary",
            "## Downstream readiness diagnosis",
            "## Recommended follow-up repair",
            "## What remains closed",
            "## Required next audit",
            "## Closed claims",
        ],
        "required_language": [
            "repository-internal descriptive-only/no-claim",
            "B118PSXRD approval is the controlling input",
            "B117PSXRI post-repair retry is the source retry result",
            "B115PSXRI targeted interface repair is the source repair input",
            SOURCE_RETRY_EXPORT_RECORD_MODE,
            "JSONL record count is 8",
            "per-sample materialization did not succeed",
            "unavailable state is not decoder failure",
            "does not establish repository performance",
            "does not establish model accuracy",
            "does not establish checkpoint performance",
            "does not establish model-vs-baseline better/worse",
            "does not establish lower/higher LER",
            "does not establish paper comparison or paper reproduction",
            "threshold sweep, calibration, paired diagnostics, benchmark/evaluation, timing, and d=7 remain closed",
            "separately approved follow-up repair",
            "Audit-096PSXDI is required next audit after B119PSXDI",
        ],
        "claim_boundary": RESULT_LANGUAGE_SCOPE,
    }


def _validate_closed_execution_boundaries(metadata: dict[str, Any]) -> None:
    for flag in FALSE_POLICY_FLAGS:
        if metadata.get(flag) is not False:
            raise ValueError(f"{flag} must remain false")
    if metadata.get("future_checkpoint_presence_check_allowed") is not True:
        raise ValueError("checkpoint presence check must be allowed only as existence check")
    if metadata.get("unavailable_state_is_not_decoder_failure") is not True:
        raise ValueError("unavailable state boundary must remain explicit")
    if metadata.get("future_generated_artifact_paths") != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("future artifact paths differ")
    if metadata.get("future_read_only_artifact_inputs") != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise ValueError("future read-only inputs differ")
    if metadata.get("future_static_source_inputs") != list(FUTURE_STATIC_SOURCE_INPUTS):
        raise ValueError("future static source inputs differ")
    if metadata.get("expected_future_artifact_inventory_increment") != 3:
        raise ValueError("future artifact increment differs")
    if metadata.get("expected_future_artifact_inventory_count") != 87:
        raise ValueError("future artifact count differs")


def _validate_diagnosis_domains(domains: list[dict[str, Any]]) -> None:
    if not isinstance(domains, list) or len(domains) != len(DIAGNOSIS_DOMAINS):
        raise ValueError("diagnosis domains differ")
    observed_ids = tuple(domain.get("domain_id") for domain in domains)
    if observed_ids != DIAGNOSIS_DOMAINS:
        raise ValueError("diagnosis domain ids differ")
    for domain in domains:
        if tuple(domain.keys()) != DIAGNOSIS_DOMAIN_FIELDS:
            raise ValueError("diagnosis domain schema differs")
        if domain["approved_artifact_inputs"] != list(FUTURE_READ_ONLY_ARTIFACT_INPUTS):
            raise ValueError("domain artifact inputs differ")
        if domain["approved_source_inputs"] != list(FUTURE_STATIC_SOURCE_INPUTS):
            raise ValueError("domain source inputs differ")
        if domain["possible_blocker_categories"] != list(BLOCKER_TAXONOMY):
            raise ValueError("domain blocker taxonomy differs")
        if domain["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
            raise ValueError("domain claim boundary differs")


def _validate_blocker_taxonomy(taxonomy: list[str]) -> None:
    if tuple(taxonomy) != BLOCKER_TAXONOMY:
        raise ValueError("blocker taxonomy differs")
    prohibited = set(PROHIBITED_BLOCKER_CATEGORIES)
    if prohibited & set(taxonomy):
        raise ValueError("prohibited blocker category approved")


def _validate_future_diagnosis_json_schema(schema: dict[str, Any]) -> None:
    expected = _future_diagnosis_json_schema()
    if schema != expected:
        raise ValueError("future diagnosis JSON schema differs")
    if schema["downstream_readiness_diagnosis"] != "object_with_long_readiness_keys":
        raise ValueError("downstream readiness schema must use long keys")


def _validate_future_diagnosis_table_schema(schema: dict[str, Any]) -> None:
    expected = _future_diagnosis_table_schema()
    if schema != expected:
        raise ValueError("future diagnosis table schema differs")
    if schema["required_columns"] != list(DIAGNOSIS_TABLE_COLUMNS):
        raise ValueError("future table columns differ")


def _validate_future_diagnosis_report_schema(schema: dict[str, Any]) -> None:
    expected = _future_diagnosis_report_schema()
    if schema != expected:
        raise ValueError("future diagnosis report schema differs")
    if "unavailable state is not decoder failure" not in schema["required_language"]:
        raise ValueError("report schema missing unavailable-state boundary")


__all__ = [
    "get_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata",
    "validate_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata",
]
