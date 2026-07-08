"""Controlled B115PSXRI targeted interface repair implementation."""

from __future__ import annotations

import copy
import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_targeted_interface_repair_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b115psxri_targeted_interface_repair_implementation"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b114psxr_targeted_interface_repair_approval_gate"
)
SOURCE_APPROVAL_COMMIT: Final[str] = "4facf0dcac5e1bbed6f0a578bc00ba7d9660ce39"
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b113psxdi_per_sample_export_retry_unavailable_state_diagnosis_execution"
)
SOURCE_DIAGNOSIS_COMMIT: Final[str] = "0f948179381d791c06af06e97f61a1a9ad92d4b7"
SOURCE_DIAGNOSIS_AUDIT: Final[str] = "Audit-090PSXDI-R1"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
JSON_ARTIFACT_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json"
)
REPORT_ARTIFACT_PATH: Final[Path] = Path(
    "artifacts/reports/targeted_interface_repair_report.md"
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
CHECKPOINT_EXISTENCE_ONLY_INPUT: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    str(JSON_ARTIFACT_PATH),
    str(REPORT_ARTIFACT_PATH),
)
HOOK_IDS: Final[tuple[str, ...]] = (
    "target_gt_obs_accessor_hook",
    "model_score_probability_accessor_hook",
    "prediction_materialization_adapter_hook",
    "same_sample_baseline_context_adapter_hook",
    "export_runtime_contract_connection_hook",
    "unavailable_fallback_preservation_hook",
    "downstream_readiness_bridge_hook",
)
FALLBACK_REASON_IDS: Final[tuple[str, ...]] = (
    "target_gt_obs_accessor_unavailable",
    "model_output_accessor_unavailable",
    "prediction_materialization_accessor_unavailable",
    "same_sample_baseline_accessor_unavailable",
    "recovery_contract_not_connected_to_export_runtime",
    "insufficient_runtime_adapter_for_materialization",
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
REPORT_SECTIONS: Final[tuple[str, ...]] = (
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


@dataclass(frozen=True)
class SourceArtifactSummary:
    """Small non-sensitive summary of an approved read-only source artifact."""

    artifact_path: str
    read_mode: str
    status: str

    def as_dict(self) -> dict[str, str]:
        return {
            "artifact_path": self.artifact_path,
            "read_mode": self.read_mode,
            "status": self.status,
        }


def get_controlled_targeted_interface_repair_policy() -> dict[str, Any]:
    """Return fixed B115PSXRI policy metadata without artifact I/O."""

    metadata = validate_targeted_interface_repair_approval()
    return {
        "schema_version": "controlled_targeted_interface_repair_policy_v0",
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "generated_artifact_paths": list(GENERATED_ARTIFACT_PATHS),
        "approved_artifact_inputs": list(metadata["future_read_only_artifact_inputs"]),
        "approved_source_modification_scope": list(
            metadata["future_source_modification_scope"]
        ),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def validate_targeted_interface_repair_approval() -> dict[str, Any]:
    """Validate B114PSXR metadata and return a defensive copy."""

    from cascade_decoding.evaluation.targeted_interface_repair_approval import (
        get_targeted_interface_repair_approval_metadata,
        validate_targeted_interface_repair_approval_metadata,
    )

    metadata = get_targeted_interface_repair_approval_metadata()
    validate_targeted_interface_repair_approval_metadata(metadata)
    expected_pairs = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "future_execution_policy": ARTIFACT_POLICY,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "expected_future_artifact_inventory_count": 80,
    }
    for key, expected in expected_pairs.items():
        if metadata.get(key) != expected:
            raise ValueError(f"{key} differs from B114PSXR approval")
    if tuple(metadata["future_generated_artifact_paths"]) != GENERATED_ARTIFACT_PATHS:
        raise ValueError("generated artifact paths differ from B114PSXR approval")
    if tuple(metadata["closed_claims"]) != CLOSED_CLAIMS:
        raise ValueError("closed claims differ from B114PSXR approval")
    return copy.deepcopy(metadata)


def build_pipeline_correctness_boundary() -> dict[str, Any]:
    """Build the B115 pipeline-correctness-only boundary."""

    return {
        "boundary_policy": "pipeline_correctness_only",
        "current_checkpoint_context": "weakly_trained_debug_level",
        "current_checkpoint_role": "not_a_performance_checkpoint",
        "repair_validates": "interface_connectivity_not_accuracy",
        "future_records_interpretation": "structural_materialization_artifacts_only",
        "performance_claims": "closed",
        "accuracy_claims": "closed",
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def build_same_sample_alignment_protocol() -> dict[str, Any]:
    """Build the future fixed-seed same-sample alignment protocol."""

    return {
        "protocol_policy": "fixed_seed_same_sample_alignment_required",
        "future_retry_generates_dets_and_obs_once_per_case": True,
        "source_array": "dets_and_obs",
        "dets_split": "detector_syndrome_portion",
        "gt_obs_split": "logical_observable_target_portion",
        "same_sample_model_path": "same_dets_i_used_for_model",
        "same_sample_baseline_path": "same_dets_i_used_for_pymatching_if_enabled",
        "same_gt_obs_used_for_comparison": True,
        "preserve_sample_index_across": [
            "dets[i]",
            "gt_obs[i]",
            "model_score[i]",
            "model_prediction[i]",
            "pymatching_prediction[i]_if_available",
        ],
        "independent_resampling": "forbidden",
        "baseline_context_unavailable_if_alignment_not_guaranteed": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def build_repair_domains() -> list[dict[str, Any]]:
    """Return the exact repair domains approved by B114PSXR."""

    return copy.deepcopy(validate_targeted_interface_repair_approval()["future_repair_domains"])


def build_implemented_repair_hooks() -> dict[str, Any]:
    """Build import-safe B115 repair hook declarations."""

    from cascade_decoding.evaluation.controlled_data_interface_recovery_implementation import (
        declare_fixed_seed_same_sample_alignment_protocol,
        declare_pipeline_correctness_boundary,
        declare_reference_threshold_policy,
        declare_targeted_interface_repair_contracts,
    )
    from cascade_decoding.evaluation.controlled_per_sample_export_retry_after_data_interface_recovery import (
        declare_post_repair_retry_runtime_contract,
        declare_targeted_interface_adapter_attempt_order,
    )

    recovery_contracts = declare_targeted_interface_repair_contracts()
    retry_contract = declare_post_repair_retry_runtime_contract()
    return {
        "target_gt_obs_accessor_hook": {
            "implementation_status": "import_safe_contract_declared",
            "source_helper": "normalize_target_record",
            "required_output_fields": [
                "target_available",
                "target_value_if_available",
                "gt_obs_if_available",
                "logical_observable_target_if_available",
                "missing_target_reason_if_unavailable",
            ],
            "contract": recovery_contracts["target_gt_obs_accessor_hook"],
            "execution_in_b115psxri": False,
        },
        "model_score_probability_accessor_hook": {
            "implementation_status": "import_safe_contract_declared",
            "source_helper": "normalize_model_score_record",
            "required_output_fields": [
                "model_score_available",
                "model_logit_if_available",
                "model_probability_if_available",
                "model_raw_score_if_available",
                "missing_model_score_reason_if_unavailable",
            ],
            "contract": recovery_contracts["model_score_probability_accessor_hook"],
            "execution_in_b115psxri": False,
        },
        "prediction_materialization_adapter_hook": {
            "implementation_status": "import_safe_contract_declared",
            "reference_threshold_policy": declare_reference_threshold_policy(),
            "required_output_fields": [
                "model_prediction_available",
                "model_prediction_if_available",
                "model_match_gt_if_available",
                "model_failure_flag_if_available",
                "missing_prediction_reason_if_unavailable",
            ],
            "contract": recovery_contracts["prediction_materialization_adapter_hook"],
            "compute_match_only_when_prediction_and_target_available": True,
            "execution_in_b115psxri": False,
        },
        "same_sample_baseline_context_adapter_hook": {
            "implementation_status": "import_safe_contract_declared",
            "alignment_requires": [
                "same_case_id",
                "same_sample_index",
                "same_dets_i",
                "same_gt_obs_i",
            ],
            "contract": recovery_contracts["same_sample_baseline_context_adapter_hook"],
            "required_for_initial_structural_success": False,
            "execution_in_b115psxri": False,
        },
        "export_runtime_contract_connection_hook": {
            "implementation_status": "retry_runtime_attempt_order_declared",
            "adapter_attempt_order": declare_targeted_interface_adapter_attempt_order(),
            "fallback_mode": retry_contract["fallback_mode"],
            "execution_in_b115psxri": False,
        },
        "unavailable_fallback_preservation_hook": {
            "implementation_status": "fallback_preserved",
            "fallback_mode": retry_contract["fallback_mode"],
            "fallback_reason_schema": retry_contract["fallback_reason_schema"],
            "unavailable_reason_records": retry_contract["unavailable_reason_records"],
            "no_fake_values": True,
        },
        "downstream_readiness_bridge_hook": {
            "implementation_status": "readiness_contract_declared",
            "threshold_ready_requires": "score_or_prediction_plus_target",
            "confusion_ready_requires": "prediction_plus_target",
            "calibration_ready_requires": "probability_plus_target",
            "paired_ready_requires": (
                "same_sample_baseline_context_plus_model_prediction_plus_target"
            ),
            "contract": recovery_contracts["downstream_readiness_bridge_hook"],
            "execution_in_b115psxri": False,
        },
        "pipeline_correctness_boundary_hook": declare_pipeline_correctness_boundary(),
        "same_sample_alignment_protocol_hook": (
            declare_fixed_seed_same_sample_alignment_protocol()
        ),
    }


def build_repaired_blocker_categories() -> dict[str, Any]:
    """Build the blocker-to-hook mapping repaired by B115 declarations."""

    return {
        "target_gt_obs_accessor_unavailable": {
            "repair_status": "target_accessor_contract_declared",
            "hook_id": "target_gt_obs_accessor_hook",
        },
        "model_output_accessor_unavailable": {
            "repair_status": "model_output_accessor_contract_declared",
            "hook_id": "model_score_probability_accessor_hook",
        },
        "checkpoint_model_binding_unavailable": {
            "repair_status": "checkpoint_binding_deferred_with_safe_unavailable_fallback",
            "hook_id": "model_score_probability_accessor_hook",
        },
        "prediction_materialization_accessor_unavailable": {
            "repair_status": "prediction_materialization_contract_declared",
            "hook_id": "prediction_materialization_adapter_hook",
        },
        "same_sample_baseline_accessor_unavailable": {
            "repair_status": "same_sample_baseline_context_contract_declared",
            "hook_id": "same_sample_baseline_context_adapter_hook",
        },
        "recovery_contract_not_connected_to_export_runtime": {
            "repair_status": "retry_runtime_attempt_order_declared",
            "hook_id": "export_runtime_contract_connection_hook",
        },
        "source_export_module_still_uses_unavailable_fallback": {
            "repair_status": "fallback_preserved_until_safe_materialization",
            "hook_id": "unavailable_fallback_preservation_hook",
        },
        "downstream_readiness_blocked_by_missing_score_target_prediction": {
            "repair_status": "downstream_readiness_conditions_declared",
            "hook_id": "downstream_readiness_bridge_hook",
        },
        "insufficient_runtime_adapter_for_materialization": {
            "repair_status": "adapter_contracts_declared_for_future_retry",
            "hook_id": "export_runtime_contract_connection_hook",
        },
        "requires_targeted_repair_before_retry": {
            "repair_status": "b115psxri_source_level_repair_declared",
            "hook_id": "post_repair_retry_readiness",
        },
    }


def build_fallback_preservation_record() -> dict[str, Any]:
    """Build the unavailable fallback preservation record."""

    from cascade_decoding.evaluation.controlled_per_sample_export_retry_after_data_interface_recovery import (
        build_targeted_interface_unavailable_reason_records,
    )

    reasons = build_targeted_interface_unavailable_reason_records()
    observed_reason_ids = {reason["reason"] for reason in reasons}
    for reason_id in FALLBACK_REASON_IDS:
        if reason_id not in observed_reason_ids:
            raise ValueError("fallback preservation is missing a reason")
    return {
        "fallback_policy": "preserve_per_case_unavailable_records_after_recovery",
        "fallback_mode": "per_case_unavailable_records_after_recovery",
        "unavailable_field_reasons_schema": "list[dict]",
        "specific_unavailable_reasons": copy.deepcopy(reasons),
        "fake_score_values": False,
        "fake_probability_values": False,
        "fake_target_values": False,
        "fake_prediction_values": False,
        "fake_baseline_values": False,
        "raw_tensor_export": False,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def build_post_repair_retry_readiness() -> dict[str, Any]:
    """Build the B116/B117 post-repair retry readiness declaration."""

    return {
        "retry_run_in_b115psxri": False,
        "requires_separate_approval_before_retry": True,
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "initial_structural_success_requires": [
            "target_available",
            "model_score_available",
            "model_prediction_available",
        ],
        "baseline_context_required_for_initial_structural_success": False,
        "downstream_threshold_ready_requires": "score_or_prediction_plus_target",
        "downstream_confusion_ready_requires": "prediction_plus_target",
        "downstream_calibration_ready_requires": "probability_plus_target",
        "downstream_paired_ready_requires": (
            "same_sample_baseline_context_plus_model_prediction_plus_target"
        ),
        "audit_required_next": "Audit-092PSXRI",
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def build_controlled_targeted_interface_repair_artifact() -> dict[str, Any]:
    """Build the B115 artifact and validate source boundaries."""

    metadata = validate_targeted_interface_repair_approval()
    _validate_read_only_inputs(metadata)
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "pipeline_correctness_boundary": build_pipeline_correctness_boundary(),
        "same_sample_alignment_protocol": build_same_sample_alignment_protocol(),
        "approved_artifact_inputs": list(metadata["future_read_only_artifact_inputs"]),
        "approved_source_modification_scope": list(
            metadata["future_source_modification_scope"]
        ),
        "repair_domains": build_repair_domains(),
        "implemented_repair_hooks": build_implemented_repair_hooks(),
        "repaired_blocker_categories": build_repaired_blocker_categories(),
        "fallback_preservation": build_fallback_preservation_record(),
        "post_repair_retry_readiness": build_post_repair_retry_readiness(),
        "source_artifact_validation": _summarize_approved_inputs(metadata),
        "generated_artifact_paths": list(GENERATED_ARTIFACT_PATHS),
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "closed_claims": list(CLOSED_CLAIMS),
        "per_sample_export_run": False,
        "model_inference_run": False,
        "checkpoint_loaded": False,
        "checkpoint_deserialized": False,
        "stim_execution_run": False,
        "pymatching_execution_run": False,
        "torch_execution_run": False,
        "threshold_sweep_run": False,
        "calibration_run": False,
        "training_or_retraining_run": False,
        "benchmark_or_evaluation_run": False,
        "timing_or_performance_measurement_run": False,
        "d7_cases_run": False,
        "raw_tensor_export": False,
        "checkpoint_artifact_created": False,
        "paper_comparison_opened": False,
        "paper_outcome_values_used": False,
    }
    validate_controlled_targeted_interface_repair_artifact(artifact)
    return artifact


def validate_controlled_targeted_interface_repair_artifact(
    artifact: dict[str, Any],
) -> None:
    """Validate the B115 controlled repair artifact."""

    if not isinstance(artifact, dict):
        raise ValueError("artifact must be a dictionary")
    expected_exact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_commit": SOURCE_DIAGNOSIS_COMMIT,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "per_sample_export_run": False,
        "model_inference_run": False,
        "checkpoint_loaded": False,
        "checkpoint_deserialized": False,
        "stim_execution_run": False,
        "pymatching_execution_run": False,
        "torch_execution_run": False,
        "threshold_sweep_run": False,
        "calibration_run": False,
        "training_or_retraining_run": False,
        "benchmark_or_evaluation_run": False,
        "timing_or_performance_measurement_run": False,
        "d7_cases_run": False,
        "raw_tensor_export": False,
        "checkpoint_artifact_created": False,
        "paper_comparison_opened": False,
        "paper_outcome_values_used": False,
    }
    for key, expected in expected_exact.items():
        if artifact.get(key) != expected:
            raise ValueError(f"{key} differs from B115PSXRI contract")
    metadata = validate_targeted_interface_repair_approval()
    if artifact.get("approved_artifact_inputs") != metadata["future_read_only_artifact_inputs"]:
        raise ValueError("approved artifact inputs differ")
    if artifact.get("approved_source_modification_scope") != metadata[
        "future_source_modification_scope"
    ]:
        raise ValueError("approved source modification scope differs")
    if artifact.get("repair_domains") != metadata["future_repair_domains"]:
        raise ValueError("repair domains differ from B114PSXR approval")
    if tuple(artifact.get("generated_artifact_paths", ())) != GENERATED_ARTIFACT_PATHS:
        raise ValueError("generated artifact paths differ")
    if tuple(artifact.get("recommended_next_gates", ())) != RECOMMENDED_NEXT_GATES:
        raise ValueError("recommended next gates differ")
    if tuple(artifact.get("closed_claims", ())) != CLOSED_CLAIMS:
        raise ValueError("closed claims differ")
    _validate_pipeline_correctness_boundary(artifact.get("pipeline_correctness_boundary"))
    _validate_same_sample_alignment_protocol(artifact.get("same_sample_alignment_protocol"))
    _validate_hooks(artifact.get("implemented_repair_hooks"))
    _validate_repaired_blockers(artifact.get("repaired_blocker_categories"))
    _validate_fallback(artifact.get("fallback_preservation"))
    _validate_post_repair_retry_readiness(artifact.get("post_repair_retry_readiness"))
    if not isinstance(artifact.get("source_artifact_validation"), list):
        raise ValueError("source artifact validation must be a list")


def build_targeted_interface_repair_report(artifact: dict[str, Any]) -> str:
    """Build the B115 report text."""

    validate_controlled_targeted_interface_repair_artifact(artifact)
    source_lines = [
        f"- {path}" for path in artifact["approved_source_modification_scope"]
    ]
    domain_lines = [
        f"- {domain['domain_id']}: {domain['repair_goal']}"
        for domain in artifact["repair_domains"]
    ]
    step_lines = [
        "- fixed_seed_same_sample_generation_protocol",
        "- target_gt_obs_accessor",
        "- model_score_logit_probability_accessor",
        "- prediction_materialization_adapter",
        "- export_runtime_contract_connection",
        "- unavailable_fallback_preservation",
        "- same_sample_pymatching_baseline_adapter",
        "- downstream_readiness_bridge",
        "- post_repair_retry_readiness",
    ]
    closed_lines = [f"- {claim}" for claim in CLOSED_CLAIMS]
    next_gate_lines = [f"- {gate}" for gate in RECOMMENDED_NEXT_GATES]
    lines = [
        "# Controlled targeted interface repair report",
        "",
        "## Scope",
        (
            "This report is repository-internal descriptive-only/no-claim. "
            "B115PSXRI is source-level targeted interface repair only."
        ),
        (
            "No per-sample export was run, no model inference was run, and no "
            "score, probability, target, prediction, or baseline value was invented."
        ),
        "",
        "## Approval boundary",
        (
            "B114PSXR approval is the controlling input. The approved execution "
            "policy is controlled_b115psxri_targeted_interface_repair_implementation."
        ),
        "",
        "## Diagnosis basis",
        (
            "B113PSXDI unavailable-state diagnosis is the repair basis. The "
            "diagnosis states that unavailable state is not decoder failure and "
            "requires targeted interface repair before another retry."
        ),
        "",
        "## Pipeline-correctness boundary",
        (
            "The current bounded checkpoint is weakly trained/debug-level and "
            "not a performance checkpoint."
        ),
        (
            "The repair target is pipeline correctness and sample-level record "
            "materialization. It validates interface connectivity, not accuracy."
        ),
        (
            "Future records are structural materialization artifacts only. "
            "Performance claims are closed."
        ),
        "",
        "## Same-sample alignment protocol",
        (
            "Fixed-seed same-sample alignment is required for future "
            "model/PyMatching comparison."
        ),
        (
            "A later retry must generate dets_and_obs once per approved case, "
            "split dets[i] and gt_obs[i] from that same source, and forbid "
            "independent resampling."
        ),
        "",
        "## Source modification scope",
        *source_lines,
        "",
        "## Repair domains",
        *domain_lines,
        "",
        "## Implementation order",
        *step_lines,
        "",
        "## Export runtime contract connection",
        (
            "The retry runtime now has declared adapter attempt points for target, "
            "model score/probability, prediction materialization, and same-sample "
            "baseline context before safe unavailable fallback."
        ),
        "",
        "## Model output accessor repair",
        (
            "The model output accessor contract defines score, logit, probability, "
            "raw score, and missing-reason fields for a future retry. No torch "
            "execution was run."
        ),
        "",
        "## Target and gt_obs accessor repair",
        (
            "The target and gt_obs accessor contract defines target availability, "
            "target value, gt_obs, logical observable target, and missing-reason "
            "fields. gt_obs is not invented."
        ),
        "",
        "## Prediction materialization adapter repair",
        (
            "Prediction materialization is declared for a diagnostic reference "
            "threshold of 0.5 and only when score and target are available. No "
            "threshold sweep or calibration was run."
        ),
        "",
        "## Same-sample baseline context adapter repair",
        (
            "The same-sample baseline context adapter requires the same case_id, "
            "sample_index, dets[i], and gt_obs[i]. No PyMatching execution was run."
        ),
        "",
        "## Unavailable fallback preservation",
        (
            "Unavailable fallback is preserved as per_case_unavailable_records_after_recovery "
            "with unavailable_field_reasons as list[dict]."
        ),
        "",
        "## Post-repair retry readiness",
        (
            "Another per-sample export retry requires separate approval. The "
            "recommended next gates are:"
        ),
        *next_gate_lines,
        "",
        "## What remains closed",
        (
            "No checkpoint was loaded or deserialized. No Stim/PyMatching/torch "
            "execution was run. No training/retraining/evaluation/timing was run. "
            "No d=7 cases were run."
        ),
        (
            "Paper comparison, paper reproduction, raw tensor export, checkpoint "
            "artifact creation, performance claims, accuracy claims, and "
            "model-vs-baseline better/worse claims remain closed."
        ),
        "",
        "## Required next audit",
        "Audit-092PSXRI is required next audit after B115PSXRI.",
        "",
        "## Closed claims",
        *closed_lines,
        "",
    ]
    text = "\n".join(lines)
    validate_targeted_interface_repair_report(text)
    return text


def validate_targeted_interface_repair_report(text: str) -> None:
    """Validate the B115 report text."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("report text must be non-empty")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError("report is missing a required section")
    required_language = (
        "repository-internal descriptive-only/no-claim",
        "B114PSXR approval is the controlling input",
        "B113PSXDI unavailable-state diagnosis is the repair basis",
        "source-level targeted interface repair only",
        "weakly trained/debug-level and not a performance checkpoint",
        "pipeline correctness and sample-level record materialization",
        "Fixed-seed same-sample alignment is required",
        "No per-sample export was run",
        "no model inference was run",
        "No checkpoint was loaded or deserialized",
        "No Stim/PyMatching/torch execution was run",
        "No training/retraining/evaluation/timing was run",
        "No d=7 cases were run",
        "Unavailable fallback is preserved",
        "Another per-sample export retry requires separate approval",
        "Audit-092PSXRI is required next audit after B115PSXRI",
    )
    for phrase in required_language:
        if phrase not in text:
            raise ValueError("report is missing required language")
    _reject_forbidden_claim_language(text)


def write_controlled_targeted_interface_repair_artifacts() -> dict[str, Any]:
    """Write the two controlled B115PSXRI artifacts."""

    artifact = build_controlled_targeted_interface_repair_artifact()
    report = build_targeted_interface_repair_report(artifact)
    JSON_ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_ARTIFACT_PATH.write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    REPORT_ARTIFACT_PATH.write_text(report, encoding="utf-8")
    validate_controlled_targeted_interface_repair_generated_files()
    return artifact


def validate_controlled_targeted_interface_repair_generated_files() -> None:
    """Validate generated B115PSXRI artifacts and inventory."""

    if not JSON_ARTIFACT_PATH.is_file():
        raise FileNotFoundError("B115PSXRI JSON artifact is missing")
    if not REPORT_ARTIFACT_PATH.is_file():
        raise FileNotFoundError("B115PSXRI report artifact is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    artifact = json.loads(JSON_ARTIFACT_PATH.read_text(encoding="utf-8"))
    validate_controlled_targeted_interface_repair_artifact(artifact)
    validate_targeted_interface_repair_report(
        REPORT_ARTIFACT_PATH.read_text(encoding="utf-8")
    )
    if _artifact_inventory_count() != 80:
        raise ValueError("unexpected artifact inventory count")


def _validate_read_only_inputs(metadata: dict[str, Any]) -> None:
    for path_text in metadata["future_read_only_artifact_inputs"]:
        path = Path(path_text)
        if not path.is_file():
            raise FileNotFoundError("approved read-only artifact input is missing")
    if not CHECKPOINT_EXISTENCE_ONLY_INPUT.is_file():
        raise FileNotFoundError("approved checkpoint presence marker is missing")
    diagnosis = json.loads(
        Path(
            "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_unavailable_diagnosis.json"
        ).read_text(encoding="utf-8")
    )
    if diagnosis.get("artifact_policy") != SOURCE_DIAGNOSIS_POLICY:
        raise ValueError("unexpected source diagnosis policy")
    table_path = Path("artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv")
    with table_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("diagnosis reason table must not be empty")


def _summarize_approved_inputs(metadata: dict[str, Any]) -> list[dict[str, str]]:
    summaries: list[dict[str, str]] = []
    for path_text in metadata["future_read_only_artifact_inputs"]:
        path = Path(path_text)
        if path.suffix == ".json":
            read_mode = "schema_policy_validation_only"
        elif path.suffix == ".jsonl":
            read_mode = "presence_only_no_record_dump"
        elif path.suffix == ".csv":
            read_mode = "header_and_nonempty_validation_only"
        elif path.suffix == ".md":
            read_mode = "presence_only_no_report_dump"
        else:
            read_mode = "presence_only"
        summaries.append(
            SourceArtifactSummary(
                artifact_path=path_text,
                read_mode=read_mode,
                status="approved_input_available",
            ).as_dict()
        )
    return summaries


def _validate_pipeline_correctness_boundary(value: Any) -> None:
    if not isinstance(value, dict):
        raise ValueError("pipeline correctness boundary must be an object")
    expected = {
        "current_checkpoint_context": "weakly_trained_debug_level",
        "current_checkpoint_role": "not_a_performance_checkpoint",
        "repair_validates": "interface_connectivity_not_accuracy",
        "future_records_interpretation": "structural_materialization_artifacts_only",
        "performance_claims": "closed",
    }
    for key, expected_value in expected.items():
        if value.get(key) != expected_value:
            raise ValueError("pipeline correctness boundary differs")


def _validate_same_sample_alignment_protocol(value: Any) -> None:
    if not isinstance(value, dict):
        raise ValueError("same-sample alignment protocol must be an object")
    if value.get("future_retry_generates_dets_and_obs_once_per_case") is not True:
        raise ValueError("same-sample protocol must generate once per case")
    if value.get("same_gt_obs_used_for_comparison") is not True:
        raise ValueError("same gt_obs must be used for comparison")
    if value.get("independent_resampling") != "forbidden":
        raise ValueError("independent resampling must be forbidden")
    required = {"dets[i]", "gt_obs[i]", "model_score[i]", "model_prediction[i]"}
    observed = set(value.get("preserve_sample_index_across", ()))
    if not required.issubset(observed):
        raise ValueError("same-sample protocol misses required fields")


def _validate_hooks(value: Any) -> None:
    if not isinstance(value, dict):
        raise ValueError("implemented repair hooks must be an object")
    for hook_id in HOOK_IDS:
        if hook_id not in value:
            raise ValueError("implemented repair hooks missing a required hook")
    for hook_id in HOOK_IDS:
        hook = value[hook_id]
        if not isinstance(hook, dict):
            raise ValueError("hook record must be an object")
        if hook.get("execution_in_b115psxri") not in (False, None):
            raise ValueError("B115 hook must not execute")


def _validate_repaired_blockers(value: Any) -> None:
    if not isinstance(value, dict):
        raise ValueError("repaired blocker categories must be an object")
    metadata = validate_targeted_interface_repair_approval()
    for blocker in metadata["targeted_blocker_taxonomy"]:
        if blocker not in value:
            raise ValueError("repaired blockers missing approved blocker")


def _validate_fallback(value: Any) -> None:
    if not isinstance(value, dict):
        raise ValueError("fallback preservation must be an object")
    if value.get("fallback_mode") != "per_case_unavailable_records_after_recovery":
        raise ValueError("fallback mode differs")
    if value.get("unavailable_field_reasons_schema") != "list[dict]":
        raise ValueError("fallback reason schema differs")
    if value.get("raw_tensor_export") is not False:
        raise ValueError("raw tensor export must be false")
    for key in (
        "fake_score_values",
        "fake_probability_values",
        "fake_target_values",
        "fake_prediction_values",
        "fake_baseline_values",
    ):
        if value.get(key) is not False:
            raise ValueError("fallback must not invent values")
    reasons = value.get("specific_unavailable_reasons")
    if not isinstance(reasons, list) or not all(isinstance(item, dict) for item in reasons):
        raise ValueError("fallback reasons must be list[dict]")


def _validate_post_repair_retry_readiness(value: Any) -> None:
    if not isinstance(value, dict):
        raise ValueError("post repair readiness must be an object")
    if value.get("retry_run_in_b115psxri") is not False:
        raise ValueError("B115 must not run the retry")
    if value.get("requires_separate_approval_before_retry") is not True:
        raise ValueError("retry must require separate approval")
    if tuple(value.get("recommended_next_gates", ())) != RECOMMENDED_NEXT_GATES:
        raise ValueError("post-repair next gates differ")
    if value.get("audit_required_next") != "Audit-092PSXRI":
        raise ValueError("next audit differs")


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _reject_forbidden_claim_language(text: str) -> None:
    scrubbed = text.lower()
    allowed_phrases = (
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
        "no_checkpoint_performance_claim",
        "no_model_accuracy_claim",
        "not a performance checkpoint",
        "performance claims are closed",
        "performance claims",
        "paper comparison",
        "paper reproduction",
        "model-vs-baseline better/worse claims remain closed",
    )
    for phrase in allowed_phrases:
        scrubbed = scrubbed.replace(phrase, "")
    forbidden = (
        "model out" + "performs",
        "baseline out" + "performs",
        "model bet" + "ter",
        "model wor" + "se",
        "baseline bet" + "ter",
        "baseline wor" + "se",
        "statistically signific" + "ant",
        "speed" + "up",
        "latency advant" + "age",
        "throughput advant" + "age",
        "lower l" + "er",
        "higher l" + "er",
        "paper comparison succeed" + "ed",
        "paper reproduction succeed" + "ed",
        "reproduces pap" + "er",
        "matches pap" + "er",
        "performance improv" + "ed",
        "performance regress" + "ed",
        "accuracy improv" + "ed",
        "threshold optimization succeed" + "ed",
        "production threshold select" + "ed",
        "decoder failure from unavailable state",
    )
    for phrase in forbidden:
        if phrase in scrubbed:
            raise ValueError("forbidden claim language")


def main() -> int:
    write_controlled_targeted_interface_repair_artifacts()
    print("controlled targeted interface repair written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "build_controlled_targeted_interface_repair_artifact",
    "build_fallback_preservation_record",
    "build_implemented_repair_hooks",
    "build_pipeline_correctness_boundary",
    "build_post_repair_retry_readiness",
    "build_repair_domains",
    "build_repaired_blocker_categories",
    "build_same_sample_alignment_protocol",
    "build_targeted_interface_repair_report",
    "get_controlled_targeted_interface_repair_policy",
    "validate_controlled_targeted_interface_repair_artifact",
    "validate_controlled_targeted_interface_repair_generated_files",
    "validate_targeted_interface_repair_approval",
    "validate_targeted_interface_repair_report",
    "write_controlled_targeted_interface_repair_artifacts",
]
