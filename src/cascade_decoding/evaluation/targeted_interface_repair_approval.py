"""B114PSXR approval gate for targeted interface repair."""

import copy
from dataclasses import dataclass
from typing import Any, Final


APPROVAL_POLICY: Final[str] = (
    "controlled_b114psxr_targeted_interface_repair_approval_gate"
)
APPROVAL_SCOPE: Final[str] = (
    "repository_internal_targeted_interface_repair_approval_only"
)
FUTURE_EXECUTION_POLICY: Final[str] = (
    "controlled_b115psxri_targeted_interface_repair_implementation"
)
FUTURE_EXECUTION_MODULE: Final[str] = (
    "cascade_decoding.evaluation.controlled_targeted_interface_repair"
)
FUTURE_EXECUTION_SMOKE: Final[str] = (
    "scripts/smoke/controlled_targeted_interface_repair_smoke.py"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b113psxdi_per_sample_export_retry_unavailable_state_diagnosis_execution"
)
SOURCE_DIAGNOSIS_AUDIT: Final[str] = "Audit-090PSXDI-R1"
SOURCE_DIAGNOSIS_COMMIT: Final[str] = "0f948179381d791c06af06e97f61a1a9ad92d4b7"
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b111psxi_per_sample_export_retry_after_data_interface_recovery_execution"
)
SOURCE_RETRY_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_recovery"
)
SOURCE_DIAGNOSIS_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_unavailable_diagnosis.json",
    "artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv",
    "artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md",
)
FUTURE_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[str, ...]] = SOURCE_DIAGNOSIS_ARTIFACTS + (
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json",
    "artifacts/reports/data_interface_recovery_implementation_report.md",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json",
    "artifacts/tables/per_sample_export_retry_availability_table.csv",
    "artifacts/reports/per_sample_export_retry_after_recovery_report.md",
)
FUTURE_CHECKPOINT_EXISTENCE_ONLY_INPUT: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
PROHIBITED_FUTURE_CHECKPOINT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
)
FUTURE_SOURCE_FILES_CREATED: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
    "scripts/smoke/controlled_targeted_interface_repair_smoke.py",
)
FUTURE_SOURCE_FILES_MODIFIABLE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_score_target_export_execution.py",
)
FUTURE_SOURCE_MODIFICATION_SCOPE: Final[tuple[str, ...]] = (
    FUTURE_SOURCE_FILES_CREATED + FUTURE_SOURCE_FILES_MODIFIABLE
)
REPAIR_DOMAIN_IDS: Final[tuple[str, ...]] = (
    "export_runtime_contract_connection_repair_domain",
    "model_output_accessor_repair_domain",
    "target_gt_obs_accessor_repair_domain",
    "prediction_materialization_adapter_repair_domain",
    "same_sample_baseline_context_adapter_repair_domain",
    "unavailable_fallback_preservation_domain",
    "downstream_readiness_bridge_repair_domain",
    "post_repair_retry_readiness_domain",
)
REPAIR_DOMAIN_KEYS: Final[tuple[str, ...]] = (
    "domain_id",
    "repair_goal",
    "approved_source_files",
    "source_diagnosis_basis",
    "targeted_blocker_categories",
    "allowed_code_changes",
    "validation_requirements",
    "non_goals",
    "claim_boundary",
    "recommended_followup",
)
TARGETED_BLOCKER_CATEGORIES: Final[tuple[str, ...]] = (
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
IMPLEMENTATION_ORDER_IDS: Final[tuple[str, ...]] = (
    "fixed_seed_same_sample_generation_protocol",
    "target_gt_obs_accessor",
    "model_score_logit_probability_accessor",
    "prediction_materialization_adapter",
    "export_runtime_contract_connection",
    "unavailable_fallback_preservation",
    "same_sample_pymatching_baseline_adapter",
    "downstream_readiness_bridge",
    "post_repair_retry_readiness",
)
FUTURE_GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json",
    "artifacts/reports/targeted_interface_repair_report.md",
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
    "no_checkpoint_performance_claim",
    "no_model_accuracy_claim",
)
RECOMMENDED_NEXT_GATES: Final[tuple[str, ...]] = (
    "B116PSXRR_post_repair_per_sample_export_retry_approval",
    "B117PSXRI_post_repair_per_sample_export_retry_execution",
)


@dataclass(frozen=True)
class RepairDomainApproval:
    """Approved future targeted repair domain."""

    domain_id: str
    repair_goal: str
    approved_source_files: tuple[str, ...]
    source_diagnosis_basis: tuple[str, ...]
    targeted_blocker_categories: tuple[str, ...]
    allowed_code_changes: tuple[str, ...]
    validation_requirements: tuple[str, ...]
    non_goals: tuple[str, ...]
    recommended_followup: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "domain_id": self.domain_id,
            "repair_goal": self.repair_goal,
            "approved_source_files": list(self.approved_source_files),
            "source_diagnosis_basis": list(self.source_diagnosis_basis),
            "targeted_blocker_categories": list(self.targeted_blocker_categories),
            "allowed_code_changes": list(self.allowed_code_changes),
            "validation_requirements": list(self.validation_requirements),
            "non_goals": list(self.non_goals),
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
            "recommended_followup": self.recommended_followup,
        }


@dataclass(frozen=True)
class ImplementationStepApproval:
    """Approved ordered future implementation step."""

    step_id: str
    goal: str
    expected_source_targets: tuple[str, ...]
    success_condition: str
    still_closed: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "step_id": self.step_id,
            "goal": self.goal,
            "expected_source_targets": list(self.expected_source_targets),
            "success_condition": self.success_condition,
            "still_closed": list(self.still_closed),
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        }


def get_targeted_interface_repair_approval_metadata() -> dict[str, Any]:
    """Return fixed B114PSXR approval metadata without side effects."""

    metadata = {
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
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "future_docs_or_zip_changes": "forbidden",
        "future_repair_scope": "source_only_import_safe_targeted_interface_adapter_repair",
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
        "future_d7_execution_allowed": False,
        "future_paper_comparison_allowed": False,
        "future_metric_claim_allowed": False,
        "future_repository_performance_claim_allowed": False,
        "future_model_vs_baseline_better_worse_claim_allowed": False,
        "future_statistical_significance_claim_allowed": False,
        "future_speedup_latency_throughput_claim_allowed": False,
        "future_lower_higher_ler_claim_allowed": False,
        "future_threshold_optimization_success_claim_allowed": False,
        "future_production_threshold_selection_claim_allowed": False,
        "future_raw_tensor_export_allowed": False,
        "future_paper_outcome_value_usage_allowed": False,
        "future_decoder_failure_claim_from_unavailable_state_allowed": False,
        "future_checkpoint_performance_claim_allowed": False,
        "future_model_accuracy_claim_allowed": False,
        "future_arbitrary_case_configuration_allowed": False,
        "future_arbitrary_source_paths_allowed": False,
        "future_arbitrary_output_paths_allowed": False,
        "future_arbitrary_checkpoint_paths_allowed": False,
        "future_arbitrary_artifact_paths_allowed": False,
        "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "future_checkpoint_existence_only_input": FUTURE_CHECKPOINT_EXISTENCE_ONLY_INPUT,
        "prohibited_future_checkpoint_inputs": list(PROHIBITED_FUTURE_CHECKPOINT_INPUTS),
        "future_source_files_created": list(FUTURE_SOURCE_FILES_CREATED),
        "future_source_files_modifiable": list(FUTURE_SOURCE_FILES_MODIFIABLE),
        "future_source_modification_scope": list(FUTURE_SOURCE_MODIFICATION_SCOPE),
        "future_repair_domains": [
            domain.as_dict() for domain in _future_repair_domains()
        ],
        "targeted_blocker_taxonomy": list(TARGETED_BLOCKER_CATEGORIES),
        "implementation_order_requirements": [
            step.as_dict() for step in _implementation_order_requirements()
        ],
        "pipeline_correctness_boundary": _pipeline_correctness_boundary(),
        "same_sample_alignment_protocol": _same_sample_alignment_protocol(),
        "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "expected_future_artifact_inventory_increment": 2,
        "current_artifact_inventory_count": 78,
        "expected_future_artifact_inventory_count": 80,
        "future_output_schema": _future_output_schema(),
        "future_report_sections": list(_future_report_sections()),
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "closed_claims": list(CLOSED_CLAIMS),
    }
    return copy.deepcopy(metadata)


def validate_targeted_interface_repair_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B114PSXR approval metadata, failing closed on drift."""

    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a dictionary")
    expected = get_targeted_interface_repair_approval_metadata()
    for key, expected_value in expected.items():
        if metadata.get(key) != expected_value:
            raise ValueError(f"{key} differs from B114PSXR approval")
    _validate_closed_boundaries(metadata)
    _validate_repair_domains(metadata["future_repair_domains"])
    _validate_implementation_order(metadata["implementation_order_requirements"])
    _validate_pipeline_correctness_boundary(metadata["pipeline_correctness_boundary"])
    _validate_same_sample_alignment_protocol(metadata["same_sample_alignment_protocol"])
    _validate_future_output_schema(metadata["future_output_schema"])


def _future_repair_domains() -> tuple[RepairDomainApproval, ...]:
    shared_non_goals = (
        "per_sample_export_execution",
        "model_inference_execution",
        "checkpoint_loading",
        "performance_interpretation",
        "paper_comparison",
    )
    retry_runtime = (
        "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    )
    recovery = (
        "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    )
    score_target = (
        "src/cascade_decoding/evaluation/controlled_per_sample_score_target_export_execution.py",
    )
    return (
        RepairDomainApproval(
            "export_runtime_contract_connection_repair_domain",
            "connect B109DII recovery contracts to retry runtime adapters",
            retry_runtime,
            SOURCE_DIAGNOSIS_ARTIFACTS,
            (
                "recovery_contract_not_connected_to_export_runtime",
                "source_export_module_still_uses_unavailable_fallback",
            ),
            (
                "attempt approved adapters before unavailable fallback",
                "preserve per_case_unavailable_records_after_recovery fallback",
            ),
            (
                "direct import remains safe",
                "fallback reasons remain list[dict]",
            ),
            shared_non_goals,
            "B115PSXRI_controlled_targeted_interface_repair",
        ),
        RepairDomainApproval(
            "model_output_accessor_repair_domain",
            "define import-safe hooks for score, logit, and probability fields",
            recovery + retry_runtime,
            SOURCE_DIAGNOSIS_ARTIFACTS,
            (
                "model_output_accessor_unavailable",
                "checkpoint_model_binding_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            (
                "declare model output adapter contract",
                "record unavailable reason when materialization is unsafe",
            ),
            (
                "no torch import at module import",
                "no checkpoint loading in B115PSXRI",
            ),
            shared_non_goals,
            "post_repair_per_sample_export_retry_approval",
        ),
        RepairDomainApproval(
            "target_gt_obs_accessor_repair_domain",
            "define same-sample gt_obs target extraction contract",
            recovery + retry_runtime,
            SOURCE_DIAGNOSIS_ARTIFACTS,
            (
                "target_gt_obs_accessor_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            (
                "declare dets_and_obs split contract",
                "record unavailable reason when target shape is unsafe",
            ),
            (
                "gt_obs is not invented",
                "target fields remain unavailable on unsafe input",
            ),
            shared_non_goals,
            "post_repair_per_sample_export_retry_approval",
        ),
        RepairDomainApproval(
            "prediction_materialization_adapter_repair_domain",
            "define diagnostic prediction materialization from future score and target",
            recovery + retry_runtime,
            SOURCE_DIAGNOSIS_ARTIFACTS,
            (
                "prediction_materialization_accessor_unavailable",
                "downstream_readiness_blocked_by_missing_score_target_prediction",
            ),
            (
                "use diagnostic reference_threshold 0.5",
                "compute match flags only when prediction and target are present",
            ),
            (
                "no threshold optimization",
                "no production threshold selection",
            ),
            shared_non_goals,
            "post_repair_per_sample_export_retry_approval",
        ),
        RepairDomainApproval(
            "same_sample_baseline_context_adapter_repair_domain",
            "define same-sample baseline context hook without executing PyMatching",
            retry_runtime,
            SOURCE_DIAGNOSIS_ARTIFACTS,
            (
                "same_sample_baseline_accessor_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            (
                "require same dets[i], gt_obs[i], case_id, and sample_index",
                "preserve baseline_context_available false when alignment is unsafe",
            ),
            (
                "no PyMatching execution in B115PSXRI",
                "no model-vs-baseline better/worse claim",
            ),
            shared_non_goals,
            "post_repair_per_sample_export_retry_approval",
        ),
        RepairDomainApproval(
            "unavailable_fallback_preservation_domain",
            "preserve safe unavailable fallback and explicit reason schema",
            recovery + retry_runtime + score_target,
            SOURCE_DIAGNOSIS_ARTIFACTS,
            (
                "source_export_module_still_uses_unavailable_fallback",
                "requires_targeted_repair_before_retry",
            ),
            (
                "keep unavailable_field_reasons as list[dict]",
                "avoid fake values for score, target, prediction, and baseline",
            ),
            (
                "unsafe materialization remains unavailable",
                "direct import remains side-effect free",
            ),
            shared_non_goals,
            "post_repair_per_sample_export_retry_approval",
        ),
        RepairDomainApproval(
            "downstream_readiness_bridge_repair_domain",
            "bridge structural readiness flags for future downstream diagnostics",
            recovery + retry_runtime,
            SOURCE_DIAGNOSIS_ARTIFACTS,
            (
                "downstream_readiness_blocked_by_missing_score_target_prediction",
                "requires_targeted_repair_before_retry",
            ),
            (
                "set readiness true only when required fields exist",
                "keep threshold, calibration, and paired diagnostics unexecuted",
            ),
            (
                "no threshold sweep",
                "no calibration diagnostics",
            ),
            shared_non_goals,
            "post_repair_per_sample_export_retry_approval",
        ),
        RepairDomainApproval(
            "post_repair_retry_readiness_domain",
            "end B115PSXRI by recommending a separate retry approval",
            FUTURE_SOURCE_FILES_CREATED + FUTURE_SOURCE_FILES_MODIFIABLE,
            SOURCE_DIAGNOSIS_ARTIFACTS,
            ("requires_targeted_repair_before_retry",),
            (
                "write targeted repair artifact and report only",
                "recommend B116PSXRR and B117PSXRI gates",
            ),
            (
                "no retry execution in B115PSXRI",
                "future artifacts remain descriptive-only/no-claim",
            ),
            shared_non_goals,
            "B116PSXRR_post_repair_per_sample_export_retry_approval",
        ),
    )


def _implementation_order_requirements() -> tuple[ImplementationStepApproval, ...]:
    closed = (
        "no_per_sample_export_retry",
        "no_model_inference",
        "no_checkpoint_loading",
        "no_performance_claim",
    )
    retry_runtime = (
        "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    )
    recovery = (
        "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    )
    return (
        ImplementationStepApproval(
            "fixed_seed_same_sample_generation_protocol",
            "define one generated dets_and_obs source per approved case and preserve sample_index",
            retry_runtime,
            "single sample source per case can preserve sample_index identity",
            closed + ("no_stim_execution_in_b115psxri",),
        ),
        ImplementationStepApproval(
            "target_gt_obs_accessor",
            "define gt_obs extraction from the same dets_and_obs source",
            recovery + retry_runtime,
            "target availability can be materialized or explicitly unavailable",
            closed + ("no_ler_calculation",),
        ),
        ImplementationStepApproval(
            "model_score_logit_probability_accessor",
            "define import-safe model output adapter contract",
            recovery + retry_runtime,
            "future retry runtime has a path to score, logit, and probability fields",
            closed + ("no_torch_execution_in_b115psxri",),
        ),
        ImplementationStepApproval(
            "prediction_materialization_adapter",
            "define diagnostic prediction materialization at reference_threshold 0.5",
            recovery + retry_runtime,
            "future retry can materialize prediction fields when score and target exist",
            closed + ("no_threshold_optimization",),
        ),
        ImplementationStepApproval(
            "export_runtime_contract_connection",
            "connect retry runtime to approved adapters while preserving fallback",
            retry_runtime,
            "retry runtime attempts approved adapters before unavailable fallback",
            closed,
        ),
        ImplementationStepApproval(
            "unavailable_fallback_preservation",
            "keep safe unavailable mode when materialization fails",
            recovery + retry_runtime,
            "unsafe materialization fails diagnostically instead of silently",
            closed,
        ),
        ImplementationStepApproval(
            "same_sample_pymatching_baseline_adapter",
            "define same-sample baseline adapter hook without execution",
            retry_runtime,
            "future paired diagnostics can rely on same-sample alignment",
            closed + ("no_pymatching_execution_in_b115psxri",),
        ),
        ImplementationStepApproval(
            "downstream_readiness_bridge",
            "define readiness flags for future downstream diagnostics",
            recovery + retry_runtime,
            "future retry artifacts can state structural readiness cleanly",
            closed + ("no_threshold_sweep", "no_calibration"),
        ),
        ImplementationStepApproval(
            "post_repair_retry_readiness",
            "recommend a new approved retry after source-level repair",
            FUTURE_SOURCE_FILES_CREATED,
            "B115PSXRI ends with source repair complete and no execution performed",
            closed,
        ),
    )


def _pipeline_correctness_boundary() -> dict[str, Any]:
    return {
        "boundary_policy": "pipeline_correctness_only",
        "checkpoint_context": "weakly_trained_debug_checkpoint_context",
        "current_checkpoint_role": "pipeline_debug_checkpoint_not_performance_checkpoint",
        "immediate_goal": "sample_level_data_interface_correctness_and_record_materialization",
        "future_materialized_records_interpretation": (
            "structural_pipeline_validation_artifacts_only"
        ),
        "closed_interpretations": [
            "decoder_performance",
            "model_accuracy",
            "logical_error_rate_quality",
            "model_vs_baseline_superiority_or_inferiority",
            "paper_reproduction",
            "production_readiness",
        ],
        "claim_boundary": RESULT_LANGUAGE_SCOPE,
    }


def _same_sample_alignment_protocol() -> dict[str, Any]:
    return {
        "protocol_policy": "fixed_seed_same_sample_alignment_required",
        "generate_once_per_case": True,
        "source_array": "dets_and_obs",
        "split_rule": {
            "dets": "detector_syndrome_portion",
            "gt_obs": "logical_observable_target_portion",
        },
        "preserve_sample_index_across": [
            "dets[i]",
            "gt_obs[i]",
            "model_score[i]",
            "model_prediction[i]",
            "pymatching_prediction[i]_if_available",
        ],
        "forbid_independent_resampling": True,
        "forbid_cross_array_model_baseline_comparison": True,
        "fallback_if_alignment_not_guaranteed": "baseline_context_available_false_with_reason",
        "baseline_available_condition": (
            "same_dets_i_same_gt_obs_i_same_case_id_same_sample_index"
        ),
        "claim_boundary": RESULT_LANGUAGE_SCOPE,
    }


def _future_output_schema() -> dict[str, Any]:
    return {
        "schema_version": "controlled_targeted_interface_repair_v0",
        "artifact_policy": FUTURE_EXECUTION_POLICY,
        "source_approval_policy": APPROVAL_POLICY,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "approved_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "approved_source_modification_scope": list(FUTURE_SOURCE_MODIFICATION_SCOPE),
        "repair_domains": list(REPAIR_DOMAIN_IDS),
        "required_objects": [
            "implemented_repair_hooks",
            "repaired_blocker_categories",
            "fallback_preservation",
            "post_repair_retry_readiness",
            "pipeline_correctness_boundary",
            "same_sample_alignment_protocol",
        ],
        "generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _future_report_sections() -> tuple[str, ...]:
    return (
        "# Controlled targeted interface repair report",
        "## Scope",
        "## Approval boundary",
        "## Diagnosis basis",
        "## Pipeline-correctness boundary",
        "## Same-sample alignment protocol",
        "## Source modification scope",
        "## Repair domains",
        "## Implementation order",
        "## Export runtime contract connection",
        "## Model output accessor repair",
        "## Target and gt_obs accessor repair",
        "## Prediction materialization adapter repair",
        "## Same-sample baseline context adapter repair",
        "## Unavailable fallback preservation",
        "## Post-repair retry readiness",
        "## What remains closed",
        "## Required next audit",
        "## Closed claims",
    )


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
        "future_d7_execution_allowed",
        "future_paper_comparison_allowed",
        "future_metric_claim_allowed",
        "future_repository_performance_claim_allowed",
        "future_model_vs_baseline_better_worse_claim_allowed",
        "future_statistical_significance_claim_allowed",
        "future_speedup_latency_throughput_claim_allowed",
        "future_lower_higher_ler_claim_allowed",
        "future_threshold_optimization_success_claim_allowed",
        "future_production_threshold_selection_claim_allowed",
        "future_raw_tensor_export_allowed",
        "future_paper_outcome_value_usage_allowed",
        "future_decoder_failure_claim_from_unavailable_state_allowed",
        "future_checkpoint_performance_claim_allowed",
        "future_model_accuracy_claim_allowed",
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
        raise ValueError("checkpoint presence check must be the only checkpoint allowance")
    if metadata.get("future_repair_scope") != "source_only_import_safe_targeted_interface_adapter_repair":
        raise ValueError("unexpected future repair scope")


def _validate_repair_domains(domains: list[dict[str, Any]]) -> None:
    if not isinstance(domains, list):
        raise ValueError("future repair domains must be a list")
    if tuple(domain.get("domain_id") for domain in domains) != REPAIR_DOMAIN_IDS:
        raise ValueError("future repair domain IDs differ")
    for domain in domains:
        if tuple(domain.keys()) != REPAIR_DOMAIN_KEYS:
            raise ValueError("unexpected future repair domain schema")
        if domain["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
            raise ValueError("future repair domain claim boundary must be no-claim")
        for category in domain["targeted_blocker_categories"]:
            if category not in TARGETED_BLOCKER_CATEGORIES:
                raise ValueError("unexpected targeted blocker category")


def _validate_implementation_order(steps: list[dict[str, Any]]) -> None:
    if not isinstance(steps, list):
        raise ValueError("implementation order requirements must be a list")
    if tuple(step.get("step_id") for step in steps) != IMPLEMENTATION_ORDER_IDS:
        raise ValueError("implementation order differs")
    for step in steps:
        if step["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
            raise ValueError("implementation step claim boundary must be no-claim")


def _validate_pipeline_correctness_boundary(boundary: dict[str, Any]) -> None:
    required = {
        "boundary_policy",
        "checkpoint_context",
        "current_checkpoint_role",
        "immediate_goal",
        "future_materialized_records_interpretation",
        "closed_interpretations",
        "claim_boundary",
    }
    if set(boundary) != required:
        raise ValueError("unexpected pipeline correctness boundary schema")
    if boundary["boundary_policy"] != "pipeline_correctness_only":
        raise ValueError("pipeline correctness boundary missing")
    if boundary["current_checkpoint_role"] != "pipeline_debug_checkpoint_not_performance_checkpoint":
        raise ValueError("weak-checkpoint boundary missing")
    if boundary["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("pipeline boundary must be no-claim")


def _validate_same_sample_alignment_protocol(protocol: dict[str, Any]) -> None:
    required = {
        "protocol_policy",
        "generate_once_per_case",
        "source_array",
        "split_rule",
        "preserve_sample_index_across",
        "forbid_independent_resampling",
        "forbid_cross_array_model_baseline_comparison",
        "fallback_if_alignment_not_guaranteed",
        "baseline_available_condition",
        "claim_boundary",
    }
    if set(protocol) != required:
        raise ValueError("unexpected same-sample alignment protocol schema")
    if protocol["protocol_policy"] != "fixed_seed_same_sample_alignment_required":
        raise ValueError("same-sample alignment protocol missing")
    if protocol["generate_once_per_case"] is not True:
        raise ValueError("same-sample generation must happen once per case")
    if protocol["forbid_independent_resampling"] is not True:
        raise ValueError("independent resampling must remain forbidden")
    if protocol["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("same-sample protocol must be no-claim")


def _validate_future_output_schema(schema: dict[str, Any]) -> None:
    if not isinstance(schema, dict):
        raise ValueError("future output schema must be a dictionary")
    expected = _future_output_schema()
    for key, expected_value in expected.items():
        if schema.get(key) != expected_value:
            raise ValueError(f"future output schema differs: {key}")


__all__ = [
    "get_targeted_interface_repair_approval_metadata",
    "validate_targeted_interface_repair_approval_metadata",
]
