"""B112PSXD approval gate for unavailable-state diagnosis after retry."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b112psxd_per_sample_export_retry_unavailable_diagnosis_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_per_sample_export_retry_unavailable_state_diagnosis_approval_only"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b113psxdi_per_sample_export_retry_unavailable_state_diagnosis_execution"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_per_sample_export_retry_unavailable_diagnosis"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_per_sample_export_retry_unavailable_diagnosis_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b111psxi_per_sample_export_retry_after_data_interface_recovery_execution"
)
SOURCE_RETRY_AUDIT: Final[str] = "Audit-088PSXI"
SOURCE_RETRY_COMMIT: Final[str] = "a7d673674507894825df44830c02b005c3892c6f"
SOURCE_RETRY_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_recovery"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b110psx_per_sample_export_retry_after_data_interface_recovery_approval_gate"
)
SOURCE_RECOVERY_POLICY: Final[str] = (
    "controlled_b109dii_data_interface_recovery_implementation"
)
FUTURE_DIAGNOSIS_SCOPE: Final[str] = (
    "static_artifact_and_source_contract_diagnosis_only"
)
SOURCE_RETRY_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json",
    "artifacts/tables/per_sample_export_retry_availability_table.csv",
    "artifacts/reports/per_sample_export_retry_after_recovery_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = SOURCE_RETRY_ARTIFACTS + (
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json",
    "artifacts/reports/data_interface_recovery_implementation_report.md",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_result_interpretation.json",
    "artifacts/reports/per_sample_export_data_interface_recovery_plan.md",
    "artifacts/data_interface/controlled_data_interface_inspection.json",
    "artifacts/reports/data_interface_recovery_inspection_report.md",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json",
)
FUTURE_CHECKPOINT_EXISTENCE_ONLY_INPUT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
PROHIBITED_FUTURE_CHECKPOINT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
)
FUTURE_SOURCE_INSPECTION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_score_target_export_execution.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_inspection.py",
    "src/cascade_decoding/evaluation/per_sample_export_retry_after_data_interface_recovery_approval.py",
    "src/cascade_decoding/evaluation/per_sample_export_retry_unavailable_diagnosis_approval.py",
)
DIAGNOSIS_DOMAIN_IDS: Final[tuple[str, ...]] = (
    "unavailable_reason_taxonomy_domain",
    "retry_record_mode_consistency_domain",
    "model_score_probability_blocker_domain",
    "target_gt_obs_blocker_domain",
    "prediction_materialization_blocker_domain",
    "same_sample_baseline_context_blocker_domain",
    "downstream_readiness_blocker_domain",
    "targeted_repair_recommendation_domain",
)
LIKELY_BLOCKER_CATEGORIES: Final[tuple[str, ...]] = (
    "recovery_contract_not_connected_to_export_runtime",
    "model_output_accessor_unavailable",
    "checkpoint_model_binding_unavailable",
    "target_gt_obs_accessor_unavailable",
    "prediction_materialization_accessor_unavailable",
    "same_sample_baseline_accessor_unavailable",
    "source_export_module_still_uses_unavailable_fallback",
    "downstream_readiness_blocked_by_missing_score_target_prediction",
    "insufficient_runtime_adapter_for_materialization",
    "requires_targeted_repair_before_retry",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_unavailable_diagnosis.json",
    "artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv",
    "artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md",
)
FUTURE_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "blocker_category",
    "affected_field_group",
    "affected_case_count",
    "evidence_kind",
    "recommended_followup",
    "claim_boundary",
)
FUTURE_REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled per-sample export retry unavailable-state diagnosis report",
    "## Scope",
    "## Source retry result",
    "## Diagnosis inputs",
    "## Diagnosis domains",
    "## Unavailable reason taxonomy",
    "## Model score/probability blocker diagnosis",
    "## Target and gt_obs blocker diagnosis",
    "## Prediction materialization blocker diagnosis",
    "## Same-sample baseline blocker diagnosis",
    "## Downstream readiness blocker diagnosis",
    "## Targeted repair recommendations",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
    "no_decoder_failure_claim_from_unavailable_state",
    "no_raw_tensor_export_claim",
)


@dataclass(frozen=True)
class DiagnosisDomainApproval:
    """Approved future unavailable-state diagnosis domain."""

    domain_id: str
    diagnosis_goal: str
    approved_inputs: tuple[str, ...]
    observed_unavailable_fields: tuple[str, ...]
    likely_blocker_categories: tuple[str, ...]
    evidence_kind: str
    non_goals: tuple[str, ...]
    claim_boundary: str
    recommended_followup: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "domain_id": self.domain_id,
            "diagnosis_goal": self.diagnosis_goal,
            "approved_inputs": list(self.approved_inputs),
            "observed_unavailable_fields": list(self.observed_unavailable_fields),
            "likely_blocker_categories": list(self.likely_blocker_categories),
            "evidence_kind": self.evidence_kind,
            "non_goals": list(self.non_goals),
            "claim_boundary": self.claim_boundary,
            "recommended_followup": self.recommended_followup,
        }


def get_per_sample_export_retry_unavailable_diagnosis_approval_metadata() -> dict[str, Any]:
    """Return fixed B112PSXD approval metadata without side effects."""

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
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_artifacts": list(SOURCE_RETRY_ARTIFACTS),
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_recovery_policy": SOURCE_RECOVERY_POLICY,
        "future_docs_or_zip_changes": "forbidden",
        "future_diagnosis_scope": FUTURE_DIAGNOSIS_SCOPE,
        "future_heavy_execution_allowed": False,
        "future_checkpoint_presence_check_allowed": True,
        "future_checkpoint_loading_allowed": False,
        "future_checkpoint_deserialization_allowed": False,
        "future_model_inference_allowed": False,
        "future_per_sample_export_allowed": False,
        "future_stim_execution_allowed": False,
        "future_pymatching_execution_allowed": False,
        "future_torch_execution_allowed": False,
        "future_threshold_sweep_execution_allowed": False,
        "future_calibration_execution_allowed": False,
        "future_training_or_retraining_allowed": False,
        "future_benchmark_or_evaluation_allowed": False,
        "future_timing_or_performance_measurement_allowed": False,
        "future_paper_comparison_allowed": False,
        "future_metric_claim_allowed": False,
        "future_repository_performance_claim_allowed": False,
        "future_model_vs_baseline_better_worse_claim_allowed": False,
        "future_statistical_significance_claim_allowed": False,
        "future_speedup_latency_throughput_claim_allowed": False,
        "future_lower_higher_ler_claim_allowed": False,
        "future_threshold_optimization_success_claim_allowed": False,
        "future_production_threshold_selection_claim_allowed": False,
        "future_d7_execution_allowed": False,
        "future_raw_tensor_export_allowed": False,
        "future_full_raw_syndrome_tensor_export_allowed": False,
        "future_paper_outcome_value_usage_allowed": False,
        "future_decoder_failure_claim_from_unavailable_state_allowed": False,
        "future_arbitrary_case_configuration_allowed": False,
        "future_arbitrary_source_paths_allowed": False,
        "future_arbitrary_output_paths_allowed": False,
        "future_arbitrary_checkpoint_paths_allowed": False,
        "future_arbitrary_artifact_paths_allowed": False,
        "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "future_checkpoint_existence_only_input": FUTURE_CHECKPOINT_EXISTENCE_ONLY_INPUT,
        "prohibited_future_checkpoint_inputs": list(PROHIBITED_FUTURE_CHECKPOINT_INPUTS),
        "future_source_inspection_scope": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "future_diagnosis_domains": [
            domain.as_dict() for domain in _future_diagnosis_domains()
        ],
        "likely_blocker_taxonomy": list(LIKELY_BLOCKER_CATEGORIES),
        "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "expected_future_artifact_inventory_increment": 3,
        "current_artifact_inventory_count": 75,
        "expected_future_artifact_inventory_count": 78,
        "future_output_schema": _future_output_schema(),
    }
    return copy.deepcopy(metadata)


def validate_per_sample_export_retry_unavailable_diagnosis_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B112PSXD metadata, failing closed on drift."""

    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a dictionary")
    expected = get_per_sample_export_retry_unavailable_diagnosis_approval_metadata()
    for key, expected_value in expected.items():
        if metadata.get(key) != expected_value:
            raise ValueError(f"{key} differs from B112PSXD approval")
    _validate_closed_boundaries(metadata)
    _validate_diagnosis_domains(metadata["future_diagnosis_domains"])
    _validate_output_schema(metadata["future_output_schema"])


def _future_diagnosis_domains() -> tuple[DiagnosisDomainApproval, ...]:
    shared_non_goals = (
        "performance_conclusion",
        "decoder_failure_conclusion",
        "paper_comparison",
        "per_sample_materialization_retry",
    )
    return (
        DiagnosisDomainApproval(
            "unavailable_reason_taxonomy_domain",
            "classify unavailable-field reasons into a bounded taxonomy",
            SOURCE_RETRY_ARTIFACTS,
            (
                "model_score",
                "target_gt_obs",
                "prediction_materialization",
                "same_sample_baseline_context",
            ),
            (
                "recovery_contract_not_connected_to_export_runtime",
                "source_export_module_still_uses_unavailable_fallback",
            ),
            "static_artifact_schema_and_reason_records",
            shared_non_goals,
            RESULT_LANGUAGE_SCOPE,
            "targeted_repair_approval_gate",
        ),
        DiagnosisDomainApproval(
            "retry_record_mode_consistency_domain",
            "confirm retry artifacts consistently remained in unavailable-record mode",
            SOURCE_RETRY_ARTIFACTS,
            ("export_record_mode",),
            ("requires_targeted_repair_before_retry",),
            "static_retry_artifact_schema",
            shared_non_goals,
            RESULT_LANGUAGE_SCOPE,
            "retry_only_after_materialization_interface_repair",
        ),
        DiagnosisDomainApproval(
            "model_score_probability_blocker_domain",
            "identify static blocker category for score/logit/probability materialization",
            FUTURE_SOURCE_INSPECTION_SCOPE,
            ("model_score", "model_logit", "model_probability"),
            (
                "model_output_accessor_unavailable",
                "checkpoint_model_binding_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            "bounded_source_contract_observation",
            shared_non_goals,
            RESULT_LANGUAGE_SCOPE,
            "approve_narrow_model_output_accessor_repair",
        ),
        DiagnosisDomainApproval(
            "target_gt_obs_blocker_domain",
            "identify static blocker category for target and gt_obs materialization",
            FUTURE_SOURCE_INSPECTION_SCOPE,
            ("target", "gt_obs"),
            (
                "target_gt_obs_accessor_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            "bounded_source_contract_observation",
            shared_non_goals,
            RESULT_LANGUAGE_SCOPE,
            "approve_narrow_gt_obs_accessor_repair",
        ),
        DiagnosisDomainApproval(
            "prediction_materialization_blocker_domain",
            "identify static blocker category for prediction materialization",
            FUTURE_SOURCE_INSPECTION_SCOPE,
            ("model_prediction", "reference_threshold_prediction"),
            (
                "prediction_materialization_accessor_unavailable",
                "downstream_readiness_blocked_by_missing_score_target_prediction",
            ),
            "bounded_source_contract_observation",
            shared_non_goals,
            RESULT_LANGUAGE_SCOPE,
            "approve_narrow_prediction_materialization_repair",
        ),
        DiagnosisDomainApproval(
            "same_sample_baseline_context_blocker_domain",
            "identify static blocker category for same-sample baseline context",
            FUTURE_SOURCE_INSPECTION_SCOPE,
            ("baseline_prediction", "same_sample_alignment"),
            (
                "same_sample_baseline_accessor_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            "bounded_source_contract_observation",
            shared_non_goals,
            RESULT_LANGUAGE_SCOPE,
            "approve_same_sample_baseline_context_repair",
        ),
        DiagnosisDomainApproval(
            "downstream_readiness_blocker_domain",
            "map missing score, target, prediction, and baseline fields to blocked diagnostics",
            SOURCE_RETRY_ARTIFACTS,
            (
                "threshold_readiness",
                "confusion_readiness",
                "calibration_readiness",
                "paired_readiness",
            ),
            (
                "downstream_readiness_blocked_by_missing_score_target_prediction",
                "requires_targeted_repair_before_retry",
            ),
            "static_downstream_readiness_flags",
            shared_non_goals,
            RESULT_LANGUAGE_SCOPE,
            "rerun_downstream_diagnostics_only_after_records_available",
        ),
        DiagnosisDomainApproval(
            "targeted_repair_recommendation_domain",
            "recommend the next narrow repair approval gate without executing it",
            SOURCE_RETRY_ARTIFACTS + FUTURE_SOURCE_INSPECTION_SCOPE,
            ("recommended_next_gate",),
            ("requires_targeted_repair_before_retry",),
            "bounded_static_diagnosis_summary",
            shared_non_goals,
            RESULT_LANGUAGE_SCOPE,
            "B114PSXR_targeted_materialization_repair_approval_gate",
        ),
    )


def _future_output_schema() -> dict[str, Any]:
    return {
        "schema_version": "controlled_per_sample_export_retry_unavailable_diagnosis_v0",
        "artifact_policy": FUTURE_EXECUTION_POLICY,
        "source_approval_policy": APPROVAL_POLICY,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "approved_source_inspection_scope": list(FUTURE_SOURCE_INSPECTION_SCOPE),
        "diagnosis_domains": list(DIAGNOSIS_DOMAIN_IDS),
        "required_objects": [
            "unavailable_reason_taxonomy",
            "observed_unavailable_state",
            "per_case_diagnosis_summary",
            "blocker_classification",
            "downstream_readiness_diagnosis",
        ],
        "required_non_empty_lists": [
            "targeted_repair_recommendations",
            "recommended_next_gates",
        ],
        "future_table_columns": list(FUTURE_TABLE_COLUMNS),
        "future_report_sections": list(FUTURE_REPORT_SECTIONS),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _validate_closed_boundaries(metadata: dict[str, Any]) -> None:
    false_fields = (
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
        "future_paper_comparison_allowed",
        "future_metric_claim_allowed",
        "future_repository_performance_claim_allowed",
        "future_model_vs_baseline_better_worse_claim_allowed",
        "future_statistical_significance_claim_allowed",
        "future_speedup_latency_throughput_claim_allowed",
        "future_lower_higher_ler_claim_allowed",
        "future_threshold_optimization_success_claim_allowed",
        "future_production_threshold_selection_claim_allowed",
        "future_d7_execution_allowed",
        "future_raw_tensor_export_allowed",
        "future_full_raw_syndrome_tensor_export_allowed",
        "future_paper_outcome_value_usage_allowed",
        "future_decoder_failure_claim_from_unavailable_state_allowed",
        "future_arbitrary_case_configuration_allowed",
        "future_arbitrary_source_paths_allowed",
        "future_arbitrary_output_paths_allowed",
        "future_arbitrary_checkpoint_paths_allowed",
        "future_arbitrary_artifact_paths_allowed",
    )
    for field in false_fields:
        if metadata.get(field) is not False:
            raise ValueError(f"{field} must remain false")
    if metadata.get("future_checkpoint_presence_check_allowed") is not True:
        raise ValueError("checkpoint presence check must remain the only checkpoint allowance")
    if metadata.get("paper_comparison_scope") != "closed":
        raise ValueError("paper comparison must remain closed")
    if metadata.get("paper_reproduction_scope") != "closed":
        raise ValueError("paper reproduction must remain closed")
    if metadata.get("paper_outcome_value_usage") != "forbidden":
        raise ValueError("paper outcome value usage must remain forbidden")


def _validate_diagnosis_domains(domains: list[dict[str, Any]]) -> None:
    if not isinstance(domains, list):
        raise ValueError("diagnosis domains must be a list")
    if tuple(domain.get("domain_id") for domain in domains) != DIAGNOSIS_DOMAIN_IDS:
        raise ValueError("diagnosis domain IDs differ from approval")
    required = {
        "domain_id",
        "diagnosis_goal",
        "approved_inputs",
        "observed_unavailable_fields",
        "likely_blocker_categories",
        "evidence_kind",
        "non_goals",
        "claim_boundary",
        "recommended_followup",
    }
    for domain in domains:
        if set(domain) != required:
            raise ValueError("diagnosis domain schema differs from approval")
        if domain["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
            raise ValueError("diagnosis domain claim boundary must be no-claim")
        for category in domain["likely_blocker_categories"]:
            if category not in LIKELY_BLOCKER_CATEGORIES:
                raise ValueError("unexpected likely blocker category")


def _validate_output_schema(schema: dict[str, Any]) -> None:
    if not isinstance(schema, dict):
        raise ValueError("future output schema must be a dictionary")
    expected = _future_output_schema()
    for key, expected_value in expected.items():
        if schema.get(key) != expected_value:
            raise ValueError(f"future output schema field differs: {key}")


__all__ = [
    "get_per_sample_export_retry_unavailable_diagnosis_approval_metadata",
    "validate_per_sample_export_retry_unavailable_diagnosis_approval_metadata",
]
