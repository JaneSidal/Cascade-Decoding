"""Controlled approval metadata for future data-interface recovery implementation."""

from __future__ import annotations

import copy
from typing import Any


APPROVAL_POLICY = "controlled_b108dif_data_interface_recovery_implementation_approval_gate"
APPROVAL_SCOPE = (
    "repository_internal_data_interface_recovery_implementation_approval_only"
)
IMPLEMENTATION_SCOPE = (
    "static_helper_implementation_for_score_target_prediction_baseline_materialization"
)
RESULT_LANGUAGE_SCOPE = "descriptive_only_no_claim"
FUTURE_EXECUTION_POLICY = "controlled_b109dii_data_interface_recovery_implementation"
FUTURE_EXECUTION_MODULE = (
    "cascade_decoding.evaluation.controlled_data_interface_recovery_implementation"
)
FUTURE_EXECUTION_SMOKE = (
    "scripts/smoke/controlled_data_interface_recovery_implementation_smoke.py"
)
TARGET_ENVIRONMENT = "base_python_static_recovery_implementation"

FUTURE_GENERATED_ARTIFACT_PATHS = (
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json",
    "artifacts/reports/data_interface_recovery_implementation_report.md",
)

FUTURE_READ_ONLY_ARTIFACT_INPUTS = (
    "artifacts/data_interface/controlled_data_interface_inspection.json",
    "artifacts/reports/data_interface_recovery_inspection_report.md",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_result_interpretation.json",
    "artifacts/reports/per_sample_export_data_interface_recovery_plan.md",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json",
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_interpretation.json",
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json",
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json",
)

FUTURE_CHECKPOINT_EXISTENCE_ONLY_INPUTS = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
)

PROHIBITED_FUTURE_ARTIFACT_INPUTS = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
)

FUTURE_NEW_TRACKED_FILES = (
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "scripts/smoke/controlled_data_interface_recovery_implementation_smoke.py",
)

FUTURE_OPTIONAL_MODIFIED_TRACKED_FILES = (
    "src/cascade_decoding/evaluation/controlled_per_sample_score_target_export_execution.py",
)

FUTURE_PROHIBITED_MODIFICATION_TARGETS = (
    "src/cascade_decoding/evaluation/__init__.py",
    "docs/",
    "tests/",
    "configs/",
    "checkpoint files",
    "artifact files except the two approved B109DII artifacts",
)

APPROVED_DOMAIN_IDS = (
    "score_probability_contract_domain",
    "target_gt_obs_contract_domain",
    "prediction_materialization_contract_domain",
    "same_sample_baseline_contract_domain",
    "downstream_retry_contract_domain",
)

DOMAIN_FIELDS = (
    "domain_id",
    "implementation_goal",
    "approved_source_files",
    "source_evidence_from_b107dii",
    "helper_functions_to_add",
    "recovered_contract_fields",
    "non_goals",
    "validation_requirements",
    "downstream_retry_dependency",
    "claim_boundary",
)

DOMAIN_HELPERS = {
    "score_probability_contract_domain": (
        "normalize_model_score_record",
        "validate_model_score_record_contract",
        "build_unavailable_model_score_reason_records",
        "declare_model_score_artifact_fields",
    ),
    "target_gt_obs_contract_domain": (
        "normalize_target_record",
        "validate_target_record_contract",
        "build_unavailable_target_reason_records",
        "declare_target_artifact_fields",
    ),
    "prediction_materialization_contract_domain": (
        "normalize_prediction_record",
        "validate_prediction_record_contract",
        "declare_reference_threshold_policy",
        "build_unavailable_prediction_reason_records",
    ),
    "same_sample_baseline_contract_domain": (
        "normalize_same_sample_baseline_record",
        "validate_same_sample_baseline_contract",
        "build_unavailable_baseline_reason_records",
        "declare_same_sample_alignment_fields",
    ),
    "downstream_retry_contract_domain": (
        "build_downstream_readiness_record",
        "validate_downstream_readiness_contract",
        "declare_per_sample_retry_requirements",
        "declare_threshold_calibration_paired_retry_requirements",
    ),
}

DOMAIN_GOALS = {
    "score_probability_contract_domain": (
        "Define an import-safe contract for where model score, logit, and "
        "probability fields should be materialized later, without running model "
        "inference in B109DII."
    ),
    "target_gt_obs_contract_domain": (
        "Define an import-safe contract for gt_obs and logical target extraction "
        "metadata, without executing Stim sampling or reading raw tensors in B109DII."
    ),
    "prediction_materialization_contract_domain": (
        "Define an import-safe contract for prediction and pred_obs materialization "
        "from score, probability, or reference threshold, without computing new "
        "predictions in B109DII."
    ),
    "same_sample_baseline_contract_domain": (
        "Define an import-safe contract for same-sample baseline alignment metadata, "
        "without running PyMatching in B109DII."
    ),
    "downstream_retry_contract_domain": (
        "Define what B110PSX must require before retrying per-sample export and "
        "later threshold, calibration, and paired diagnostics."
    ),
}

DOMAIN_CONTRACT_FIELDS = {
    "score_probability_contract_domain": (
        "model_logit_if_available",
        "model_probability_if_available",
        "model_raw_score_if_available",
        "score_available",
        "missing_model_score_reason_if_unavailable",
    ),
    "target_gt_obs_contract_domain": (
        "target_value_if_available",
        "gt_obs_if_available",
        "logical_observable_target_if_available",
        "target_available",
        "missing_target_reason_if_unavailable",
    ),
    "prediction_materialization_contract_domain": (
        "model_prediction_if_available",
        "model_prediction_at_reference_threshold_if_available",
        "model_prediction_available",
        "missing_prediction_reason_if_unavailable",
    ),
    "same_sample_baseline_contract_domain": (
        "baseline_prediction_if_available",
        "baseline_context_available",
        "model_baseline_agree_if_available",
        "model_baseline_disagree_if_available",
        "missing_baseline_context_reason_if_unavailable",
    ),
    "downstream_retry_contract_domain": (
        "record_complete_for_threshold_sweep",
        "record_complete_for_confusion_metrics",
        "record_complete_for_paired_outcome",
        "downstream_retry_readiness",
    ),
}

CLAIM_BOUNDARY = (
    "repository-internal descriptive-only/no-claim implementation approval; "
    "no inference, export, training, evaluation, checkpoint loading, performance, "
    "paper, model-vs-baseline, statistical, timing, LER, threshold-optimization, "
    "or production-readiness conclusion"
)

REQUIRED_POLICY_FIELDS = {
    "approval_policy": APPROVAL_POLICY,
    "approval_scope": APPROVAL_SCOPE,
    "implementation_scope": IMPLEMENTATION_SCOPE,
    "result_language_scope": RESULT_LANGUAGE_SCOPE,
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "repository_internal_only": True,
    "future_execution_policy": FUTURE_EXECUTION_POLICY,
    "future_execution_module": FUTURE_EXECUTION_MODULE,
    "future_execution_smoke": FUTURE_EXECUTION_SMOKE,
    "target_environment": TARGET_ENVIRONMENT,
    "future_docs_or_zip_changes": "forbidden",
    "future_paper_outcome_value_usage": "forbidden",
    "future_paper_comparison_policy": "closed_no_paper_result_comparison",
    "future_claim_language_policy": RESULT_LANGUAGE_SCOPE,
    "future_data_interface_recovery_implementation_allowed": "true_only_in_b109dii",
    "future_source_static_inspection_allowed": "true_only_in_b109dii",
    "future_artifact_schema_inspection_allowed": "true_only_in_b109dii",
    "future_checkpoint_presence_check_allowed": "true_only_in_b109dii",
    "future_checkpoint_loading_allowed": False,
    "future_checkpoint_deserialization_allowed": False,
    "future_model_inference_allowed": False,
    "future_per_sample_export_allowed": False,
    "future_threshold_sweep_execution_allowed": False,
    "future_calibration_execution_allowed": False,
    "future_training_or_retraining_allowed": False,
    "future_benchmark_or_evaluation_allowed": False,
    "future_d7_execution_allowed": False,
    "future_optional_debug_checkpoint_usage_allowed": False,
    "future_raw_input_tensor_export_allowed": False,
    "future_full_raw_syndrome_tensor_export_allowed": False,
    "future_pymatching_execution_allowed": False,
    "future_stim_execution_allowed": False,
    "future_torch_execution_allowed": False,
    "future_timing_or_performance_measurement_allowed": False,
    "future_model_behavior_change_allowed": False,
    "future_checkpoint_file_modification_allowed": False,
    "future_arbitrary_case_configuration_allowed": False,
    "future_arbitrary_source_paths_allowed": False,
    "future_arbitrary_artifact_paths_allowed": False,
    "future_arbitrary_output_paths_allowed": False,
    "future_arbitrary_checkpoint_paths_allowed": False,
    "expected_future_artifact_inventory_increment": 2,
    "expected_future_artifact_inventory_count": 71,
}


def _implementation_domain(domain_id: str) -> dict[str, Any]:
    return {
        "domain_id": domain_id,
        "implementation_goal": DOMAIN_GOALS[domain_id],
        "approved_source_files": list(FUTURE_NEW_TRACKED_FILES)
        + list(FUTURE_OPTIONAL_MODIFIED_TRACKED_FILES),
        "source_evidence_from_b107dii": (
            "controlled_data_interface_inspection_artifact_only"
        ),
        "helper_functions_to_add": list(DOMAIN_HELPERS[domain_id]),
        "recovered_contract_fields": list(DOMAIN_CONTRACT_FIELDS[domain_id]),
        "non_goals": [
            "run model inference",
            "run per-sample export",
            "load checkpoints",
            "deserialize checkpoints",
            "run PyMatching, Stim, or torch",
            "change model behavior",
            "create performance claims",
        ],
        "validation_requirements": [
            "base-Python import safety",
            "schema validation for recovered contract fields",
            "current unavailable-mode artifacts remain valid",
            "B103PSI/B103PSI-F1 audit compatibility preserved",
        ],
        "downstream_retry_dependency": (
            "B110PSX retry remains blocked until B109DII recovery artifacts and "
            "contract helpers pass audit"
        ),
        "claim_boundary": CLAIM_BOUNDARY,
    }


def get_data_interface_recovery_implementation_approval_metadata() -> dict[str, Any]:
    """Return fixed B108DIF approval metadata for the future B109DII gate."""

    metadata = dict(REQUIRED_POLICY_FIELDS)
    metadata.update(
        {
            "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
            "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
            "future_checkpoint_existence_only_inputs": list(
                FUTURE_CHECKPOINT_EXISTENCE_ONLY_INPUTS
            ),
            "prohibited_future_artifact_inputs": list(PROHIBITED_FUTURE_ARTIFACT_INPUTS),
            "future_new_tracked_files": list(FUTURE_NEW_TRACKED_FILES),
            "future_optional_modified_tracked_files": list(
                FUTURE_OPTIONAL_MODIFIED_TRACKED_FILES
            ),
            "future_prohibited_modification_targets": list(
                FUTURE_PROHIBITED_MODIFICATION_TARGETS
            ),
            "approved_recovery_implementation_domains": [
                _implementation_domain(domain_id) for domain_id in APPROVED_DOMAIN_IDS
            ],
            "future_execution_boundary": {
                "allowed_actions": [
                    "validate B108DIF approval metadata",
                    "read approved inspection and diagnostic artifacts",
                    "create import-safe data-interface recovery helper module",
                    "optionally update controlled per-sample export contract helpers only",
                    "create exactly two approved implementation artifacts",
                    "document recovered interface contracts and remaining unavailable state",
                    "recommend B110PSX retry per-sample export after recovery",
                ],
                "prohibited_actions": [
                    "run per-sample export",
                    "run model inference",
                    "load checkpoints",
                    "deserialize checkpoints",
                    "run threshold sweep",
                    "run calibration diagnostics",
                    "run training",
                    "run retraining",
                    "run evaluation or benchmark",
                    "execute PyMatching, Stim, or torch",
                    "modify model behavior",
                    "modify checkpoint files",
                    "create checkpoints",
                    "export raw tensors",
                    "parse PDFs",
                    "fetch papers",
                    "use paper outcome values",
                    "open paper comparison",
                    "claim repository performance",
                    "modify docs",
                    "regenerate docs zip",
                ],
            },
        }
    )
    return copy.deepcopy(metadata)


def _require_exact_sequence(
    metadata: dict[str, Any],
    key: str,
    expected: tuple[str, ...],
) -> None:
    value = metadata.get(key)
    if not isinstance(value, list) or tuple(value) != expected:
        raise ValueError(f"{key} differs from approved policy")


def _require_false(metadata: dict[str, Any], key: str) -> None:
    if metadata.get(key) is not False:
        raise ValueError(f"{key} must be false")


def _validate_domain(domain: dict[str, Any]) -> None:
    missing = [field for field in DOMAIN_FIELDS if field not in domain]
    if missing:
        raise ValueError("implementation domain is missing required fields")
    domain_id = domain.get("domain_id")
    if domain_id not in APPROVED_DOMAIN_IDS:
        raise ValueError("unknown implementation domain")
    approved_files = tuple(domain.get("approved_source_files", ()))
    expected_files = FUTURE_NEW_TRACKED_FILES + FUTURE_OPTIONAL_MODIFIED_TRACKED_FILES
    if approved_files != expected_files:
        raise ValueError("domain source files differ from approved policy")
    if tuple(domain.get("helper_functions_to_add", ())) != DOMAIN_HELPERS[domain_id]:
        raise ValueError("domain helper concepts differ from approved policy")
    if tuple(domain.get("recovered_contract_fields", ())) != DOMAIN_CONTRACT_FIELDS[domain_id]:
        raise ValueError("domain recovered fields differ from approved policy")
    if not isinstance(domain.get("non_goals"), list) or not domain["non_goals"]:
        raise ValueError("domain non-goals must be non-empty")
    if not isinstance(domain.get("validation_requirements"), list) or not domain[
        "validation_requirements"
    ]:
        raise ValueError("domain validation requirements must be non-empty")
    if domain.get("claim_boundary") != CLAIM_BOUNDARY:
        raise ValueError("domain claim boundary differs from approved policy")


def _validate_domains(metadata: dict[str, Any]) -> None:
    domains = metadata.get("approved_recovery_implementation_domains")
    if not isinstance(domains, list):
        raise ValueError("approved domains must be a list")
    domain_by_id = {
        domain.get("domain_id"): domain
        for domain in domains
        if isinstance(domain, dict) and isinstance(domain.get("domain_id"), str)
    }
    if tuple(domain_by_id) != APPROVED_DOMAIN_IDS:
        raise ValueError("approved domains differ from approved policy")
    for domain_id in APPROVED_DOMAIN_IDS:
        _validate_domain(domain_by_id[domain_id])


def _validate_boundary(metadata: dict[str, Any]) -> None:
    boundary = metadata.get("future_execution_boundary")
    if not isinstance(boundary, dict):
        raise ValueError("future execution boundary must be an object")
    allowed = boundary.get("allowed_actions")
    prohibited = boundary.get("prohibited_actions")
    if not isinstance(allowed, list) or len(allowed) != 7:
        raise ValueError("future allowed actions differ from approved policy")
    if not isinstance(prohibited, list) or not prohibited:
        raise ValueError("future prohibited actions must be non-empty")
    joined = " ".join(prohibited).lower()
    for phrase in (
        "run per-sample export",
        "run model inference",
        "load checkpoints",
        "deserialize checkpoints",
        "run threshold sweep",
        "run calibration diagnostics",
        "run training",
        "run retraining",
        "run evaluation or benchmark",
        "execute pymatching, stim, or torch",
        "modify model behavior",
        "modify checkpoint files",
        "create checkpoints",
        "export raw tensors",
        "use paper outcome values",
        "open paper comparison",
        "claim repository performance",
        "modify docs",
        "regenerate docs zip",
    ):
        if phrase not in joined:
            raise ValueError("future prohibited action differs from approved policy")


def validate_data_interface_recovery_implementation_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B108DIF approval metadata, failing closed on any drift."""

    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a dictionary")

    for key, expected in REQUIRED_POLICY_FIELDS.items():
        if metadata.get(key) != expected:
            raise ValueError(f"{key} differs from approved policy")

    for key in (
        "future_checkpoint_loading_allowed",
        "future_checkpoint_deserialization_allowed",
        "future_model_inference_allowed",
        "future_per_sample_export_allowed",
        "future_threshold_sweep_execution_allowed",
        "future_calibration_execution_allowed",
        "future_training_or_retraining_allowed",
        "future_benchmark_or_evaluation_allowed",
        "future_d7_execution_allowed",
        "future_optional_debug_checkpoint_usage_allowed",
        "future_raw_input_tensor_export_allowed",
        "future_full_raw_syndrome_tensor_export_allowed",
        "future_pymatching_execution_allowed",
        "future_stim_execution_allowed",
        "future_torch_execution_allowed",
        "future_timing_or_performance_measurement_allowed",
        "future_model_behavior_change_allowed",
        "future_checkpoint_file_modification_allowed",
        "future_arbitrary_case_configuration_allowed",
        "future_arbitrary_source_paths_allowed",
        "future_arbitrary_artifact_paths_allowed",
        "future_arbitrary_output_paths_allowed",
        "future_arbitrary_checkpoint_paths_allowed",
    ):
        _require_false(metadata, key)

    if metadata.get("paper_comparison_scope") != "closed":
        raise ValueError("paper comparison must remain closed")
    if metadata.get("paper_reproduction_scope") != "closed":
        raise ValueError("paper reproduction must remain closed")
    if metadata.get("future_paper_outcome_value_usage") != "forbidden":
        raise ValueError("paper outcome value usage must remain forbidden")
    if metadata.get("future_docs_or_zip_changes") != "forbidden":
        raise ValueError("docs or zip changes must remain forbidden")

    _require_exact_sequence(
        metadata,
        "future_generated_artifact_paths",
        FUTURE_GENERATED_ARTIFACT_PATHS,
    )
    _require_exact_sequence(
        metadata,
        "future_read_only_artifact_inputs",
        FUTURE_READ_ONLY_ARTIFACT_INPUTS,
    )
    _require_exact_sequence(
        metadata,
        "future_checkpoint_existence_only_inputs",
        FUTURE_CHECKPOINT_EXISTENCE_ONLY_INPUTS,
    )
    _require_exact_sequence(
        metadata,
        "prohibited_future_artifact_inputs",
        PROHIBITED_FUTURE_ARTIFACT_INPUTS,
    )
    _require_exact_sequence(metadata, "future_new_tracked_files", FUTURE_NEW_TRACKED_FILES)
    _require_exact_sequence(
        metadata,
        "future_optional_modified_tracked_files",
        FUTURE_OPTIONAL_MODIFIED_TRACKED_FILES,
    )

    prohibited = metadata.get("future_prohibited_modification_targets")
    if not isinstance(prohibited, list) or tuple(prohibited) != FUTURE_PROHIBITED_MODIFICATION_TARGETS:
        raise ValueError("future prohibited modification targets differ")
    if len(metadata.get("future_generated_artifact_paths", ())) != 2:
        raise ValueError("unknown artifact creation path appears")

    _validate_domains(metadata)
    _validate_boundary(metadata)


__all__ = [
    "get_data_interface_recovery_implementation_approval_metadata",
    "validate_data_interface_recovery_implementation_approval_metadata",
]
