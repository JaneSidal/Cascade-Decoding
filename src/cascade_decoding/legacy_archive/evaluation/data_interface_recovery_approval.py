"""Controlled approval metadata for future data-interface recovery inspection."""

from __future__ import annotations

import copy
from typing import Any


APPROVAL_POLICY = "controlled_b106dir_data_interface_recovery_approval_gate"
APPROVAL_SCOPE = "repository_internal_data_interface_recovery_approval_only"
INSPECTION_SCOPE = (
    "static_data_interface_mapping_for_score_target_prediction_baseline_availability"
)
RESULT_LANGUAGE_SCOPE = "descriptive_only_no_claim"
FUTURE_EXECUTION_POLICY = "controlled_b107dii_data_interface_inspection"
FUTURE_EXECUTION_MODULE = (
    "cascade_decoding.evaluation.controlled_data_interface_inspection"
)
FUTURE_EXECUTION_SMOKE = "scripts/smoke/controlled_data_interface_inspection_smoke.py"
TARGET_ENVIRONMENT = "base_python_static_inspection"

FUTURE_GENERATED_ARTIFACT_PATHS = (
    "artifacts/data_interface/controlled_data_interface_inspection.json",
    "artifacts/reports/data_interface_recovery_inspection_report.md",
)

FUTURE_READ_ONLY_ARTIFACT_INPUTS = (
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_result_interpretation.json",
    "artifacts/reports/per_sample_export_data_interface_recovery_plan.md",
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

FUTURE_SOURCE_INSPECTION_ROOTS = (
    "src/cascade_decoding/",
    "scripts/",
)

FUTURE_SEARCH_MARKERS = (
    "dets_and_obs",
    "gt_obs",
    "num_obs",
    "obs",
    "observable",
    "logical_observable",
    "logical target",
    "target",
    "label",
    "logit",
    "logits",
    "probability",
    "probabilities",
    "score",
    "raw_score",
    "pred_obs",
    "prediction",
    "prediction_at_reference_threshold",
    "PyMatching",
    "Matching",
    "pymatching",
    "baseline",
    "same_sample",
    "checkpoint",
    "forward",
    "model output",
    "threshold",
)

COMMON_DOMAIN_FIELDS = (
    "domain_id",
    "inspection_goal",
    "approved_source_roots",
    "searched_markers",
    "candidate_functions_or_modules_if_found",
    "observed_interface_contract_if_found",
    "missing_interface_evidence",
    "recovery_hypothesis",
    "prohibited_actions",
    "claim_boundary",
)

ARTIFACT_SCHEMA_DOMAIN_FIELDS = (
    "domain_id",
    "inspection_goal",
    "approved_source_artifacts",
    "observed_artifact_fields",
    "missing_artifact_fields",
    "downstream_blocked_metrics",
    "recovery_hypothesis",
    "prohibited_actions",
    "claim_boundary",
)

RETRY_GATE_DOMAIN_FIELDS = (
    "domain_id",
    "inspection_goal",
    "required_evidence_for_recovery",
    "candidate_future_gates",
    "non_goals",
    "claim_boundary",
)

APPROVED_INSPECTION_DOMAIN_IDS = (
    "model_output_interface_domain",
    "target_gt_obs_extraction_domain",
    "prediction_materialization_domain",
    "same_sample_baseline_alignment_domain",
    "artifact_schema_contract_domain",
    "retry_gate_recommendation_domain",
)

PROHIBITED_FUTURE_ACTIONS = (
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
    "modify source code",
    "modify docs",
    "modify artifacts",
    "create checkpoints",
    "export raw tensors",
    "parse PDFs",
    "fetch papers",
    "use paper outcome values",
    "open paper comparison",
    "claim repository performance",
)

CLAIM_BOUNDARY = (
    "repository-internal descriptive-only/no-claim inspection planning; "
    "no performance, paper, model-vs-baseline, statistical, timing, LER, "
    "threshold-optimization, or production-readiness conclusion"
)

REQUIRED_POLICY_FIELDS = {
    "approval_policy": APPROVAL_POLICY,
    "approval_scope": APPROVAL_SCOPE,
    "inspection_scope": INSPECTION_SCOPE,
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
    "future_data_interface_inspection_allowed": "true_only_in_b107dii",
    "future_source_static_inspection_allowed": "true_only_in_b107dii",
    "future_artifact_schema_inspection_allowed": "true_only_in_b107dii",
    "future_checkpoint_presence_check_allowed": "true_only_in_b107dii",
    "future_checkpoint_loading_allowed": False,
    "future_model_inference_allowed": False,
    "future_per_sample_export_allowed": False,
    "future_threshold_sweep_execution_allowed": False,
    "future_calibration_execution_allowed": False,
    "future_training_or_retraining_allowed": False,
    "future_d7_execution_allowed": False,
    "future_optional_debug_checkpoint_usage_allowed": False,
    "future_raw_input_tensor_export_allowed": False,
    "future_full_raw_syndrome_tensor_export_allowed": False,
    "future_checkpoint_deserialization_allowed": False,
    "future_pymatching_execution_allowed": False,
    "future_stim_execution_allowed": False,
    "future_torch_execution_allowed": False,
    "future_benchmark_execution_allowed": False,
    "future_evaluation_execution_allowed": False,
    "future_timing_or_performance_measurement_allowed": False,
    "future_arbitrary_source_paths_allowed": False,
    "future_arbitrary_artifact_paths_allowed": False,
    "future_arbitrary_output_paths_allowed": False,
    "future_arbitrary_checkpoint_paths_allowed": False,
    "expected_future_artifact_inventory_increment": 2,
    "expected_future_artifact_inventory_count": 69,
}


def _make_common_domain(domain_id: str, goal: str) -> dict[str, Any]:
    return {
        "domain_id": domain_id,
        "inspection_goal": goal,
        "approved_source_roots": list(FUTURE_SOURCE_INSPECTION_ROOTS),
        "searched_markers": list(FUTURE_SEARCH_MARKERS),
        "candidate_functions_or_modules_if_found": [],
        "observed_interface_contract_if_found": None,
        "missing_interface_evidence": [],
        "recovery_hypothesis": (
            "B107DII may identify a later gated recovery point, but must not "
            "perform recovery."
        ),
        "prohibited_actions": list(PROHIBITED_FUTURE_ACTIONS),
        "claim_boundary": CLAIM_BOUNDARY,
    }


def _make_artifact_schema_domain() -> dict[str, Any]:
    return {
        "domain_id": "artifact_schema_contract_domain",
        "inspection_goal": (
            "Map which approved artifacts expose score, target, prediction, "
            "and same-sample baseline fields, and which downstream diagnostics "
            "remain blocked."
        ),
        "approved_source_artifacts": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
        "observed_artifact_fields": [],
        "missing_artifact_fields": [],
        "downstream_blocked_metrics": [],
        "recovery_hypothesis": (
            "B107DII may recommend later schema/interface work without changing "
            "artifact content."
        ),
        "prohibited_actions": list(PROHIBITED_FUTURE_ACTIONS),
        "claim_boundary": CLAIM_BOUNDARY,
    }


def _make_retry_gate_domain() -> dict[str, Any]:
    return {
        "domain_id": "retry_gate_recommendation_domain",
        "inspection_goal": (
            "Recommend later approval gates for code or interface recovery "
            "without performing recovery in B107DII."
        ),
        "required_evidence_for_recovery": [
            "static mapping of model output availability",
            "static mapping of gt_obs target availability",
            "static mapping of prediction materialization",
            "static mapping of same-sample baseline alignment",
            "approved artifact schema blocker summary",
        ],
        "candidate_future_gates": [
            "data_interface_recovery_implementation_gate",
            "per_sample_export_retry_gate",
            "threshold_sweep_retry_gate",
            "calibration_retry_gate",
            "paired_outcome_breakdown_retry_gate",
        ],
        "non_goals": [
            "execute recovery",
            "run inference",
            "run evaluation",
            "load checkpoints",
            "create performance claims",
        ],
        "claim_boundary": CLAIM_BOUNDARY,
    }


def _make_inspection_domains() -> list[dict[str, Any]]:
    return [
        _make_common_domain(
            "model_output_interface_domain",
            (
                "Identify where model logits, scores, or probabilities are "
                "produced, dropped, thresholded, or not exported."
            ),
        ),
        _make_common_domain(
            "target_gt_obs_extraction_domain",
            (
                "Identify where Stim dets_and_obs and observable columns are "
                "split into gt_obs or logical target."
            ),
        ),
        _make_common_domain(
            "prediction_materialization_domain",
            (
                "Identify where model prediction or pred_obs is materialized "
                "from score, probability, or reference threshold."
            ),
        ),
        _make_common_domain(
            "same_sample_baseline_alignment_domain",
            (
                "Identify whether PyMatching or baseline predictions are stored "
                "per sample and aligned to the same sample index."
            ),
        ),
        _make_artifact_schema_domain(),
        _make_retry_gate_domain(),
    ]


def get_data_interface_recovery_approval_metadata() -> dict[str, Any]:
    """Return fixed B106DIR approval metadata for the future B107DII gate."""

    metadata = dict(REQUIRED_POLICY_FIELDS)
    metadata.update(
        {
            "future_generated_artifact_paths": list(FUTURE_GENERATED_ARTIFACT_PATHS),
            "future_read_only_artifact_inputs": list(FUTURE_READ_ONLY_ARTIFACT_INPUTS),
            "future_checkpoint_existence_only_inputs": list(
                FUTURE_CHECKPOINT_EXISTENCE_ONLY_INPUTS
            ),
            "prohibited_future_artifact_inputs": list(PROHIBITED_FUTURE_ARTIFACT_INPUTS),
            "future_source_inspection_roots": list(FUTURE_SOURCE_INSPECTION_ROOTS),
            "future_search_markers": list(FUTURE_SEARCH_MARKERS),
            "approved_inspection_domains": _make_inspection_domains(),
            "future_execution_boundary": {
                "allowed_actions": [
                    "perform static source inspection under approved tracked roots",
                    "read approved diagnostic artifacts",
                    "check approved checkpoint existence without loading",
                    "map score_probability_target_prediction_baseline interfaces",
                    "identify missing interfaces and blocker categories",
                    "generate exactly two approved inspection artifacts",
                    "recommend later gated recovery tasks",
                ],
                "prohibited_actions": list(PROHIBITED_FUTURE_ACTIONS),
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


def _validate_common_domain(domain: dict[str, Any]) -> None:
    missing = [field for field in COMMON_DOMAIN_FIELDS if field not in domain]
    if missing:
        raise ValueError("inspection domain is missing required fields")
    if tuple(domain.get("approved_source_roots", ())) != FUTURE_SOURCE_INSPECTION_ROOTS:
        raise ValueError("domain source roots differ from approved policy")
    if tuple(domain.get("searched_markers", ())) != FUTURE_SEARCH_MARKERS:
        raise ValueError("domain markers differ from approved policy")
    if not isinstance(domain.get("candidate_functions_or_modules_if_found"), list):
        raise ValueError("domain candidates must be list placeholders")
    if not isinstance(domain.get("missing_interface_evidence"), list):
        raise ValueError("domain missing evidence must be list placeholders")
    if tuple(domain.get("prohibited_actions", ())) != PROHIBITED_FUTURE_ACTIONS:
        raise ValueError("domain prohibited actions differ from approved policy")
    if domain.get("claim_boundary") != CLAIM_BOUNDARY:
        raise ValueError("domain claim boundary differs from approved policy")


def _validate_artifact_schema_domain(domain: dict[str, Any]) -> None:
    missing = [field for field in ARTIFACT_SCHEMA_DOMAIN_FIELDS if field not in domain]
    if missing:
        raise ValueError("artifact schema domain is missing required fields")
    if tuple(domain.get("approved_source_artifacts", ())) != FUTURE_READ_ONLY_ARTIFACT_INPUTS:
        raise ValueError("artifact schema inputs differ from approved policy")
    for key in (
        "observed_artifact_fields",
        "missing_artifact_fields",
        "downstream_blocked_metrics",
    ):
        if not isinstance(domain.get(key), list):
            raise ValueError("artifact schema placeholders must be lists")
    if tuple(domain.get("prohibited_actions", ())) != PROHIBITED_FUTURE_ACTIONS:
        raise ValueError("artifact schema prohibited actions differ from approved policy")
    if domain.get("claim_boundary") != CLAIM_BOUNDARY:
        raise ValueError("artifact schema claim boundary differs from approved policy")


def _validate_retry_gate_domain(domain: dict[str, Any]) -> None:
    missing = [field for field in RETRY_GATE_DOMAIN_FIELDS if field not in domain]
    if missing:
        raise ValueError("retry gate domain is missing required fields")
    for key in (
        "required_evidence_for_recovery",
        "candidate_future_gates",
        "non_goals",
    ):
        if not isinstance(domain.get(key), list) or not domain[key]:
            raise ValueError("retry gate domain placeholders must be non-empty lists")
    if domain.get("claim_boundary") != CLAIM_BOUNDARY:
        raise ValueError("retry gate claim boundary differs from approved policy")


def _validate_domains(metadata: dict[str, Any]) -> None:
    domains = metadata.get("approved_inspection_domains")
    if not isinstance(domains, list):
        raise ValueError("approved inspection domains must be a list")
    domain_by_id = {
        domain.get("domain_id"): domain
        for domain in domains
        if isinstance(domain, dict) and isinstance(domain.get("domain_id"), str)
    }
    if tuple(domain_by_id) != APPROVED_INSPECTION_DOMAIN_IDS:
        raise ValueError("approved inspection domains differ from approved policy")
    for domain_id in APPROVED_INSPECTION_DOMAIN_IDS[:4]:
        _validate_common_domain(domain_by_id[domain_id])
    _validate_artifact_schema_domain(domain_by_id["artifact_schema_contract_domain"])
    _validate_retry_gate_domain(domain_by_id["retry_gate_recommendation_domain"])


def _validate_boundary(metadata: dict[str, Any]) -> None:
    boundary = metadata.get("future_execution_boundary")
    if not isinstance(boundary, dict):
        raise ValueError("future execution boundary must be an object")
    allowed = boundary.get("allowed_actions")
    prohibited = boundary.get("prohibited_actions")
    if not isinstance(allowed, list) or not allowed:
        raise ValueError("future allowed actions must be non-empty list")
    if tuple(prohibited or ()) != PROHIBITED_FUTURE_ACTIONS:
        raise ValueError("future prohibited actions differ from approved policy")


def validate_data_interface_recovery_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate B106DIR approval metadata, failing closed on any drift."""

    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a dictionary")

    for key, expected in REQUIRED_POLICY_FIELDS.items():
        if metadata.get(key) != expected:
            raise ValueError(f"{key} differs from approved policy")

    if metadata.get("paper_comparison_scope") != "closed":
        raise ValueError("paper comparison must remain closed")
    if metadata.get("paper_reproduction_scope") != "closed":
        raise ValueError("paper reproduction must remain closed")
    if metadata.get("future_paper_outcome_value_usage") != "forbidden":
        raise ValueError("paper outcome value usage must remain forbidden")
    if metadata.get("future_docs_or_zip_changes") != "forbidden":
        raise ValueError("docs or zip changes must remain forbidden")

    for key in (
        "future_checkpoint_loading_allowed",
        "future_model_inference_allowed",
        "future_per_sample_export_allowed",
        "future_threshold_sweep_execution_allowed",
        "future_calibration_execution_allowed",
        "future_training_or_retraining_allowed",
        "future_d7_execution_allowed",
        "future_optional_debug_checkpoint_usage_allowed",
        "future_raw_input_tensor_export_allowed",
        "future_full_raw_syndrome_tensor_export_allowed",
        "future_checkpoint_deserialization_allowed",
        "future_pymatching_execution_allowed",
        "future_stim_execution_allowed",
        "future_torch_execution_allowed",
        "future_benchmark_execution_allowed",
        "future_evaluation_execution_allowed",
        "future_timing_or_performance_measurement_allowed",
        "future_arbitrary_source_paths_allowed",
        "future_arbitrary_artifact_paths_allowed",
        "future_arbitrary_output_paths_allowed",
        "future_arbitrary_checkpoint_paths_allowed",
    ):
        _require_false(metadata, key)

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
    _require_exact_sequence(
        metadata,
        "future_source_inspection_roots",
        FUTURE_SOURCE_INSPECTION_ROOTS,
    )
    _require_exact_sequence(metadata, "future_search_markers", FUTURE_SEARCH_MARKERS)

    if len(metadata.get("future_generated_artifact_paths", ())) != 2:
        raise ValueError("unknown artifact creation path appears")

    _validate_domains(metadata)
    _validate_boundary(metadata)


__all__ = [
    "get_data_interface_recovery_approval_metadata",
    "validate_data_interface_recovery_approval_metadata",
]
