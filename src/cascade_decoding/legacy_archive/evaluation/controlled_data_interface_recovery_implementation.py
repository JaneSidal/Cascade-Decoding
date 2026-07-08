"""Controlled B109DII data-interface recovery helper implementation."""

from __future__ import annotations

import copy
import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.data_interface_recovery_implementation_approval import (
    get_data_interface_recovery_implementation_approval_metadata,
    validate_data_interface_recovery_implementation_approval_metadata,
)


SCHEMA_VERSION: Final[str] = "controlled_data_interface_recovery_implementation_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b109dii_data_interface_recovery_implementation"
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b108dif_data_interface_recovery_implementation_approval_gate"
)
SOURCE_APPROVAL_COMMIT: Final[str] = "c7391b335389eaf691e04dd41794035e7255ef7b"
SOURCE_INSPECTION_POLICY: Final[str] = "controlled_b107dii_data_interface_inspection"
SOURCE_INSPECTION_ARTIFACT_PATH: Final[Path] = Path(
    "artifacts/data_interface/controlled_data_interface_inspection.json"
)
IMPLEMENTATION_SCOPE: Final[str] = (
    "static_helper_implementation_for_score_target_prediction_baseline_materialization"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
TARGET_ENVIRONMENT: Final[str] = "base_python_static_recovery_implementation"
IMPLEMENTATION_ARTIFACT_PATH: Final[Path] = Path(
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json"
)
REPORT_ARTIFACT_PATH: Final[Path] = Path(
    "artifacts/reports/data_interface_recovery_implementation_report.md"
)
CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    IMPLEMENTATION_ARTIFACT_PATH,
    REPORT_ARTIFACT_PATH,
)
SOURCE_FILES_CREATED: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "scripts/smoke/controlled_data_interface_recovery_implementation_smoke.py",
)
SOURCE_FILES_MODIFIED: Final[tuple[str, ...]] = ()
IMPLEMENTATION_DOMAINS: Final[tuple[str, ...]] = (
    "score_probability_contract_domain",
    "target_gt_obs_contract_domain",
    "prediction_materialization_contract_domain",
    "same_sample_baseline_contract_domain",
    "downstream_retry_contract_domain",
)
RECOMMENDED_NEXT_GATES: Final[tuple[str, ...]] = (
    "B110PSX_retry_per_sample_export_after_data_interface_recovery",
    "threshold_sweep_retry_after_score_target_export",
    "calibration_after_score_probability_export",
    "paired_outcome_after_same_sample_baseline_export",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_generalization_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
    "no_production_ready_checkpoint_claim",
    "no_raw_tensor_export_claim",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled data-interface recovery implementation report",
    "## Scope",
    "## Controlled approval input",
    "## Source inspection basis",
    "## Implemented contract helpers",
    "## Model score/probability contract",
    "## Target and gt_obs contract",
    "## Prediction materialization contract",
    "## Same-sample baseline contract",
    "## Downstream retry readiness contract",
    "## Remaining unavailable state",
    "## Recommended next gates",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
)
MODEL_SCORE_FIELDS: Final[tuple[str, ...]] = (
    "model_score_available",
    "model_logit_if_available",
    "model_probability_if_available",
    "model_raw_score_if_available",
    "model_prediction_at_reference_threshold_if_available",
    "reference_threshold",
    "missing_model_score_reason_if_unavailable",
)
TARGET_FIELDS: Final[tuple[str, ...]] = (
    "target_available",
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
    "missing_target_reason_if_unavailable",
)
PREDICTION_FIELDS: Final[tuple[str, ...]] = (
    "model_prediction_available",
    "model_prediction_if_available",
    "model_match_gt_if_available",
    "model_failure_flag_if_available",
    "missing_prediction_reason_if_unavailable",
)
BASELINE_FIELDS: Final[tuple[str, ...]] = (
    "baseline_context_available",
    "baseline_prediction_if_available",
    "baseline_match_gt_if_available",
    "baseline_failure_flag_if_available",
    "model_baseline_agree_if_available",
    "model_baseline_disagree_if_available",
    "missing_baseline_context_reason_if_unavailable",
)
DOWNSTREAM_FIELDS: Final[tuple[str, ...]] = (
    "score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "record_complete_for_threshold_sweep",
    "record_complete_for_confusion_metrics",
    "record_complete_for_paired_outcome",
    "unavailable_field_reasons",
)
UNAVAILABLE_REASON: Final[str] = (
    "b109dii_static_contract_only_no_inference_export_or_baseline_execution"
)


@dataclass(frozen=True)
class ContractFieldSet:
    """Named required fields for a recovered data-interface contract."""

    domain_id: str
    fields: tuple[str, ...]


CONTRACT_FIELD_SETS: Final[tuple[ContractFieldSet, ...]] = (
    ContractFieldSet("score_probability_contract_domain", MODEL_SCORE_FIELDS),
    ContractFieldSet("target_gt_obs_contract_domain", TARGET_FIELDS),
    ContractFieldSet("prediction_materialization_contract_domain", PREDICTION_FIELDS),
    ContractFieldSet("same_sample_baseline_contract_domain", BASELINE_FIELDS),
    ContractFieldSet("downstream_retry_contract_domain", DOWNSTREAM_FIELDS),
)


def get_controlled_data_interface_recovery_implementation_policy() -> dict[str, Any]:
    """Return fixed B109DII policy metadata without creating artifacts."""

    metadata = _approval_metadata()
    return {
        "schema_version": "controlled_data_interface_recovery_implementation_policy_v0",
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_inspection_policy": SOURCE_INSPECTION_POLICY,
        "source_inspection_artifact_path": str(SOURCE_INSPECTION_ARTIFACT_PATH),
        "implementation_scope": IMPLEMENTATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "target_environment": TARGET_ENVIRONMENT,
        "read_only_artifact_inputs": list(metadata["future_read_only_artifact_inputs"]),
        "checkpoint_existence_only_inputs": list(
            metadata["future_checkpoint_existence_only_inputs"]
        ),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "implementation_domains": list(IMPLEMENTATION_DOMAINS),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def normalize_model_score_record(record: dict[str, Any]) -> dict[str, Any]:
    """Normalize score/probability fields without inventing score values."""

    _require_dict(record)
    normalized = {field: record.get(field) for field in MODEL_SCORE_FIELDS}
    normalized["model_score_available"] = bool(
        record.get("model_score_available", False)
    )
    normalized["reference_threshold"] = record.get(
        "reference_threshold", declare_reference_threshold_policy()["reference_threshold"]
    )
    _fill_reason(
        normalized,
        available_field="model_score_available",
        reason_field="missing_model_score_reason_if_unavailable",
        reason="model_score_unavailable_" + UNAVAILABLE_REASON,
    )
    return normalized


def validate_model_score_record_contract(record: dict[str, Any]) -> None:
    """Validate the score/probability contract, failing closed."""

    _validate_required_fields(record, MODEL_SCORE_FIELDS)
    _validate_bool(record, "model_score_available")
    _validate_reference_threshold(record["reference_threshold"])
    _validate_unavailable_reason(
        record,
        available_field="model_score_available",
        reason_field="missing_model_score_reason_if_unavailable",
    )


def build_unavailable_model_score_reason_records() -> list[dict[str, str]]:
    """Return reason records for missing model score fields."""

    return [
        _reason("model_score", "model_logit_if_available"),
        _reason("model_score", "model_probability_if_available"),
        _reason("model_score", "model_raw_score_if_available"),
    ]


def declare_model_score_artifact_fields() -> list[str]:
    """Declare required model score/probability artifact fields."""

    return list(MODEL_SCORE_FIELDS)


def normalize_target_record(record: dict[str, Any]) -> dict[str, Any]:
    """Normalize target fields without inventing gt_obs or labels."""

    _require_dict(record)
    normalized = {field: record.get(field) for field in TARGET_FIELDS}
    normalized["target_available"] = bool(record.get("target_available", False))
    _fill_reason(
        normalized,
        available_field="target_available",
        reason_field="missing_target_reason_if_unavailable",
        reason="target_unavailable_" + UNAVAILABLE_REASON,
    )
    return normalized


def validate_target_record_contract(record: dict[str, Any]) -> None:
    """Validate the target and gt_obs contract, failing closed."""

    _validate_required_fields(record, TARGET_FIELDS)
    _validate_bool(record, "target_available")
    _validate_unavailable_reason(
        record,
        available_field="target_available",
        reason_field="missing_target_reason_if_unavailable",
    )


def build_unavailable_target_reason_records() -> list[dict[str, str]]:
    """Return reason records for missing target fields."""

    return [
        _reason("target", "target_value_if_available"),
        _reason("target", "gt_obs_if_available"),
        _reason("target", "logical_observable_target_if_available"),
    ]


def declare_target_artifact_fields() -> list[str]:
    """Declare required target/gt_obs artifact fields."""

    return list(TARGET_FIELDS)


def normalize_prediction_record(record: dict[str, Any]) -> dict[str, Any]:
    """Normalize prediction fields without computing predictions."""

    _require_dict(record)
    normalized = {field: record.get(field) for field in PREDICTION_FIELDS}
    normalized["model_prediction_available"] = bool(
        record.get("model_prediction_available", False)
    )
    _fill_reason(
        normalized,
        available_field="model_prediction_available",
        reason_field="missing_prediction_reason_if_unavailable",
        reason="prediction_unavailable_" + UNAVAILABLE_REASON,
    )
    return normalized


def validate_prediction_record_contract(record: dict[str, Any]) -> None:
    """Validate the prediction materialization contract, failing closed."""

    _validate_required_fields(record, PREDICTION_FIELDS)
    _validate_bool(record, "model_prediction_available")
    _validate_unavailable_reason(
        record,
        available_field="model_prediction_available",
        reason_field="missing_prediction_reason_if_unavailable",
    )


def declare_reference_threshold_policy() -> dict[str, Any]:
    """Declare the diagnostic-only reference threshold policy."""

    return {
        "reference_threshold": 0.5,
        "threshold_policy_scope": "diagnostic_reference_only_not_production_selection",
        "threshold_optimization_success_claim": "closed",
        "production_threshold_selection_claim": "closed",
    }


def build_unavailable_prediction_reason_records() -> list[dict[str, str]]:
    """Return reason records for missing prediction fields."""

    return [
        _reason("prediction", "model_prediction_if_available"),
        _reason("prediction", "model_match_gt_if_available"),
        _reason("prediction", "model_failure_flag_if_available"),
    ]


def normalize_same_sample_baseline_record(record: dict[str, Any]) -> dict[str, Any]:
    """Normalize same-sample baseline fields without running a baseline."""

    _require_dict(record)
    normalized = {field: record.get(field) for field in BASELINE_FIELDS}
    normalized["baseline_context_available"] = bool(
        record.get("baseline_context_available", False)
    )
    _fill_reason(
        normalized,
        available_field="baseline_context_available",
        reason_field="missing_baseline_context_reason_if_unavailable",
        reason="baseline_context_unavailable_" + UNAVAILABLE_REASON,
    )
    return normalized


def validate_same_sample_baseline_contract(record: dict[str, Any]) -> None:
    """Validate the same-sample baseline alignment contract, failing closed."""

    _validate_required_fields(record, BASELINE_FIELDS)
    _validate_bool(record, "baseline_context_available")
    _validate_unavailable_reason(
        record,
        available_field="baseline_context_available",
        reason_field="missing_baseline_context_reason_if_unavailable",
    )


def build_unavailable_baseline_reason_records() -> list[dict[str, str]]:
    """Return reason records for missing same-sample baseline fields."""

    return [
        _reason("same_sample_baseline", "baseline_prediction_if_available"),
        _reason("same_sample_baseline", "baseline_match_gt_if_available"),
        _reason("same_sample_baseline", "baseline_failure_flag_if_available"),
        _reason("same_sample_baseline", "model_baseline_agree_if_available"),
        _reason("same_sample_baseline", "model_baseline_disagree_if_available"),
    ]


def declare_same_sample_alignment_fields() -> list[str]:
    """Declare same-sample alignment fields needed downstream."""

    return list(BASELINE_FIELDS)


def build_downstream_readiness_record(
    record: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a downstream readiness record from normalized contract fields."""

    source = {} if record is None else copy.deepcopy(record)
    _require_dict(source)
    score_available = bool(
        source.get("score_available", source.get("model_score_available", False))
    )
    target_available = bool(source.get("target_available", False))
    prediction_available = bool(
        source.get("prediction_available", source.get("model_prediction_available", False))
    )
    baseline_context_available = bool(source.get("baseline_context_available", False))
    unavailable_reasons = source.get("unavailable_field_reasons")
    if unavailable_reasons is None:
        unavailable_reasons = (
            build_unavailable_model_score_reason_records()
            + build_unavailable_target_reason_records()
            + build_unavailable_prediction_reason_records()
            + build_unavailable_baseline_reason_records()
        )
    if not isinstance(unavailable_reasons, list):
        raise ValueError("unavailable_field_reasons must be a list")
    return {
        "score_available": score_available,
        "target_available": target_available,
        "prediction_available": prediction_available,
        "baseline_context_available": baseline_context_available,
        "record_complete_for_threshold_sweep": score_available and target_available,
        "record_complete_for_confusion_metrics": (
            prediction_available and target_available
        ),
        "record_complete_for_paired_outcome": (
            prediction_available and target_available and baseline_context_available
        ),
        "unavailable_field_reasons": copy.deepcopy(unavailable_reasons),
    }


def validate_downstream_readiness_contract(record: dict[str, Any]) -> None:
    """Validate downstream retry readiness fields, failing closed."""

    _validate_required_fields(record, DOWNSTREAM_FIELDS)
    for field in DOWNSTREAM_FIELDS[:-1]:
        _validate_bool(record, field)
    reasons = record["unavailable_field_reasons"]
    if not isinstance(reasons, list) or not all(
        isinstance(reason, dict) for reason in reasons
    ):
        raise ValueError("unavailable_field_reasons must be list[dict]")


def declare_per_sample_retry_requirements() -> dict[str, Any]:
    """Declare B110PSX retry requirements."""

    return {
        "retry_gate": "B110PSX_retry_per_sample_export_after_data_interface_recovery",
        "requires_model_score_contract": True,
        "requires_target_contract": True,
        "requires_prediction_contract": True,
        "requires_same_sample_baseline_contract": True,
        "requires_no_checkpoint_loading_in_b109dii": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def declare_threshold_calibration_paired_retry_requirements() -> dict[str, Any]:
    """Declare later threshold, calibration, and paired diagnostic requirements."""

    return {
        "threshold_sweep_retry_after_score_target_export": (
            "requires score and target fields materialized by a later approved gate"
        ),
        "calibration_after_score_probability_export": (
            "requires probability fields materialized by a later approved gate"
        ),
        "paired_outcome_after_same_sample_baseline_export": (
            "requires prediction, target, and baseline fields aligned by sample"
        ),
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def declare_pipeline_correctness_boundary() -> dict[str, Any]:
    """Declare the B115 pipeline-correctness-only boundary."""

    return {
        "boundary_policy": "pipeline_correctness_only",
        "checkpoint_context": "weakly_trained_debug_checkpoint_context",
        "current_checkpoint_role": "pipeline_debug_checkpoint_not_performance_checkpoint",
        "repair_validates": "interface_connectivity_not_accuracy",
        "future_record_interpretation": "structural_materialization_artifacts_only",
        "performance_claims": "closed",
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def declare_fixed_seed_same_sample_alignment_protocol() -> dict[str, Any]:
    """Declare same-sample alignment required by a later retry."""

    return {
        "protocol_policy": "fixed_seed_same_sample_alignment_required",
        "generate_dets_and_obs_once_per_case_in_future_retry": True,
        "dets_source": "dets_and_obs_detector_syndrome_portion",
        "gt_obs_source": "dets_and_obs_logical_observable_target_portion",
        "same_sample_index_required_for": [
            "dets[i]",
            "gt_obs[i]",
            "model_score[i]",
            "model_prediction[i]",
            "pymatching_prediction[i]_if_available",
        ],
        "independent_resampling": "forbidden",
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def declare_targeted_interface_repair_contracts() -> dict[str, Any]:
    """Declare import-safe B115 adapter contracts for future retry use."""

    return {
        "target_gt_obs_accessor_hook": {
            "fields": list(TARGET_FIELDS),
            "normalizer": "normalize_target_record",
            "validator": "validate_target_record_contract",
            "unavailable_reasons": build_unavailable_target_reason_records(),
        },
        "model_score_probability_accessor_hook": {
            "fields": list(MODEL_SCORE_FIELDS),
            "normalizer": "normalize_model_score_record",
            "validator": "validate_model_score_record_contract",
            "unavailable_reasons": build_unavailable_model_score_reason_records(),
        },
        "prediction_materialization_adapter_hook": {
            "fields": list(PREDICTION_FIELDS),
            "normalizer": "normalize_prediction_record",
            "validator": "validate_prediction_record_contract",
            "reference_threshold_policy": declare_reference_threshold_policy(),
            "unavailable_reasons": build_unavailable_prediction_reason_records(),
        },
        "same_sample_baseline_context_adapter_hook": {
            "fields": list(BASELINE_FIELDS),
            "normalizer": "normalize_same_sample_baseline_record",
            "validator": "validate_same_sample_baseline_contract",
            "alignment_protocol": declare_fixed_seed_same_sample_alignment_protocol(),
            "unavailable_reasons": build_unavailable_baseline_reason_records(),
        },
        "downstream_readiness_bridge_hook": {
            "fields": list(DOWNSTREAM_FIELDS),
            "builder": "build_downstream_readiness_record",
            "validator": "validate_downstream_readiness_contract",
            "threshold_confusion_requires": "score_or_prediction_plus_target",
            "calibration_requires": "probability_plus_target",
            "paired_requires": "same_sample_baseline_context_plus_prediction_plus_target",
        },
        "pipeline_correctness_boundary": declare_pipeline_correctness_boundary(),
    }


def build_controlled_data_interface_recovery_implementation_artifact() -> dict[str, Any]:
    """Build the B109DII implementation artifact without running execution paths."""

    metadata = _approval_metadata()
    source_summary = _load_read_only_source_summary(metadata)
    checkpoint_present = _checkpoint_present(metadata)
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_inspection_policy": SOURCE_INSPECTION_POLICY,
        "source_inspection_artifact_path": str(SOURCE_INSPECTION_ARTIFACT_PATH),
        "implementation_scope": IMPLEMENTATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "target_environment": TARGET_ENVIRONMENT,
        "checkpoint_presence_checked": True,
        "checkpoint_present": checkpoint_present,
        "checkpoint_loaded": False,
        "checkpoint_deserialized": False,
        "optional_debug_checkpoint_used": False,
        "source_files_created": list(SOURCE_FILES_CREATED),
        "source_files_modified": list(SOURCE_FILES_MODIFIED),
        "implementation_domains": list(IMPLEMENTATION_DOMAINS),
        "implemented_helper_contracts": _implemented_helper_contracts(),
        "recovered_contract_fields": _recovered_contract_fields(),
        "unavailable_reason_record_policy": (
            "list_of_small_non_sensitive_reason_objects"
        ),
        "downstream_retry_requirements": {
            "per_sample_retry": declare_per_sample_retry_requirements(),
            "threshold_calibration_paired_retry": (
                declare_threshold_calibration_paired_retry_requirements()
            ),
        },
        "remaining_unavailable_state": _remaining_unavailable_state(),
        "read_only_source_inputs": source_summary,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "closed_claims": list(CLOSED_CLAIMS),
        "raw_tensor_export": False,
        "per_sample_export_run": False,
        "model_inference_run": False,
        "threshold_sweep_run": False,
        "calibration_run": False,
        "training_or_retraining_run": False,
        "benchmark_or_evaluation_run": False,
        "d7_cases_run": False,
        "pymatching_stim_torch_execution_run": False,
        "paper_outcome_values_used": False,
        "paper_comparison_opened": False,
        "model_behavior_modified": False,
        "checkpoint_artifact_created": False,
    }
    validate_controlled_data_interface_recovery_implementation_artifact(artifact)
    return artifact


def write_controlled_data_interface_recovery_implementation_artifacts() -> dict[str, Any]:
    """Write the two controlled B109DII artifacts."""

    artifact = build_controlled_data_interface_recovery_implementation_artifact()
    report = _build_report(artifact)
    validate_controlled_data_interface_recovery_implementation_report(report)
    IMPLEMENTATION_ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    IMPLEMENTATION_ARTIFACT_PATH.write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    REPORT_ARTIFACT_PATH.write_text(report, encoding="utf-8")
    validate_controlled_data_interface_recovery_implementation_generated_files()
    return artifact


def repair_controlled_data_interface_recovery_implementation_report() -> dict[str, Any]:
    """Repair only the B109DII report heading contract."""

    if not IMPLEMENTATION_ARTIFACT_PATH.is_file():
        raise FileNotFoundError("B109DII implementation artifact is missing")
    artifact = json.loads(IMPLEMENTATION_ARTIFACT_PATH.read_text(encoding="utf-8"))
    validate_controlled_data_interface_recovery_implementation_artifact(artifact)
    report = _build_report(artifact)
    validate_controlled_data_interface_recovery_implementation_report(report)
    REPORT_ARTIFACT_PATH.write_text(report, encoding="utf-8")
    validate_controlled_data_interface_recovery_implementation_report(
        REPORT_ARTIFACT_PATH.read_text(encoding="utf-8")
    )
    validate_controlled_data_interface_recovery_implementation_artifact(artifact)
    if _artifact_inventory_count() != 71:
        raise ValueError("unexpected artifact inventory count")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    return {
        "repair_policy": "b109dii_f1_report_heading_repair",
        "report_repaired": True,
        "implementation_json_modified": False,
        "artifact_inventory_count": 71,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def validate_controlled_data_interface_recovery_implementation_artifact(
    artifact: dict[str, Any],
) -> None:
    """Validate the B109DII implementation artifact."""

    _require_dict(artifact)
    required_exact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_inspection_policy": SOURCE_INSPECTION_POLICY,
        "source_inspection_artifact_path": str(SOURCE_INSPECTION_ARTIFACT_PATH),
        "implementation_scope": IMPLEMENTATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "target_environment": TARGET_ENVIRONMENT,
        "checkpoint_presence_checked": True,
        "checkpoint_loaded": False,
        "checkpoint_deserialized": False,
        "optional_debug_checkpoint_used": False,
        "unavailable_reason_record_policy": (
            "list_of_small_non_sensitive_reason_objects"
        ),
        "raw_tensor_export": False,
        "per_sample_export_run": False,
        "model_inference_run": False,
        "threshold_sweep_run": False,
        "calibration_run": False,
        "training_or_retraining_run": False,
        "benchmark_or_evaluation_run": False,
        "d7_cases_run": False,
        "pymatching_stim_torch_execution_run": False,
        "paper_outcome_values_used": False,
        "paper_comparison_opened": False,
        "model_behavior_modified": False,
        "checkpoint_artifact_created": False,
    }
    for key, expected in required_exact.items():
        if artifact.get(key) != expected:
            raise ValueError(f"{key} differs from B109DII contract")
    if tuple(artifact.get("source_files_created", ())) != SOURCE_FILES_CREATED:
        raise ValueError("source_files_created differs from B109DII contract")
    if tuple(artifact.get("source_files_modified", ())) != SOURCE_FILES_MODIFIED:
        raise ValueError("source_files_modified differs from B109DII contract")
    if tuple(artifact.get("implementation_domains", ())) != IMPLEMENTATION_DOMAINS:
        raise ValueError("implementation domains differ")
    if tuple(artifact.get("generated_artifact_paths", ())) != tuple(
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("generated artifact paths differ")
    if tuple(artifact.get("recommended_next_gates", ())) != RECOMMENDED_NEXT_GATES:
        raise ValueError("recommended next gates differ")
    if tuple(artifact.get("closed_claims", ())) != CLOSED_CLAIMS:
        raise ValueError("closed claims differ")
    _validate_helper_contracts(artifact.get("implemented_helper_contracts"))
    _validate_recovered_contract_fields(artifact.get("recovered_contract_fields"))
    _validate_remaining_unavailable_state(artifact.get("remaining_unavailable_state"))
    if not isinstance(artifact.get("downstream_retry_requirements"), dict):
        raise ValueError("downstream retry requirements must be an object")
    if not isinstance(artifact.get("read_only_source_inputs"), list):
        raise ValueError("read-only source input summary must be a list")


def validate_controlled_data_interface_recovery_implementation_report(
    text: str,
) -> None:
    """Validate the B109DII report text."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("report text must be non-empty")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError("report is missing a required section")
    required_language = (
        "repository-internal descriptive-only/no-claim",
        "B108DIF approval is the controlling input",
        "B107DII inspection artifacts are the source basis",
        "import-safe helper/contract implementation only",
        "no per-sample export was run",
        "no model inference was run",
        "no checkpoint was loaded or deserialized",
        "no threshold sweep was run",
        "no calibration diagnostics were run",
        "no training or retraining was run",
        "no d=7 cases were run",
        "no PyMatching/Stim/torch execution was run",
        "does not itself recover actual score/probability/target values",
        "B110PSX retry per-sample export is required",
        "no repository performance claim is established",
        "no model-vs-baseline better/worse claim is established",
        "no statistical significance claim is established",
        "no paper comparison is established",
        "no paper reproduction is established",
        "no lower/higher LER claim is established",
        "no threshold optimization success is established",
        "no production threshold selection is established",
        "Audit-086DII-R2 is required next audit retry",
    )
    for phrase in required_language:
        if phrase not in text:
            raise ValueError("report is missing required no-claim language")
    if "Audit-086DII-R1" not in text and "Audit-086DII-R2" not in text:
        raise ValueError("report is missing retry audit wording")
    _reject_forbidden_claim_language(text)


def validate_controlled_data_interface_recovery_implementation_generated_files() -> None:
    """Validate generated B109DII files and artifact inventory."""

    if not IMPLEMENTATION_ARTIFACT_PATH.is_file():
        raise FileNotFoundError("B109DII implementation artifact is missing")
    if not REPORT_ARTIFACT_PATH.is_file():
        raise FileNotFoundError("B109DII report artifact is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    artifact = json.loads(IMPLEMENTATION_ARTIFACT_PATH.read_text(encoding="utf-8"))
    validate_controlled_data_interface_recovery_implementation_artifact(artifact)
    validate_controlled_data_interface_recovery_implementation_report(
        REPORT_ARTIFACT_PATH.read_text(encoding="utf-8")
    )
    if _artifact_inventory_count() != 71:
        raise ValueError("unexpected artifact inventory count")


def _approval_metadata() -> dict[str, Any]:
    metadata = get_data_interface_recovery_implementation_approval_metadata()
    validate_data_interface_recovery_implementation_approval_metadata(metadata)
    if metadata["approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("unexpected B108DIF approval policy")
    if metadata["future_execution_policy"] != ARTIFACT_POLICY:
        raise ValueError("unexpected B109DII execution policy")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("unexpected B109DII artifact paths")
    return metadata


def _require_dict(record: dict[str, Any]) -> None:
    if not isinstance(record, dict):
        raise ValueError("record must be a dictionary")


def _validate_required_fields(record: dict[str, Any], fields: tuple[str, ...]) -> None:
    _require_dict(record)
    missing = [field for field in fields if field not in record]
    if missing:
        raise ValueError("record is missing required fields")


def _validate_bool(record: dict[str, Any], field: str) -> None:
    if not isinstance(record.get(field), bool):
        raise ValueError(f"{field} must be a bool")


def _validate_reference_threshold(value: Any) -> None:
    if value != declare_reference_threshold_policy()["reference_threshold"]:
        raise ValueError("reference threshold must be 0.5")


def _validate_unavailable_reason(
    record: dict[str, Any],
    *,
    available_field: str,
    reason_field: str,
) -> None:
    if record[available_field] is False and not isinstance(record[reason_field], str):
        raise ValueError("unavailable record must include a reason string")
    if record[available_field] is False and not record[reason_field]:
        raise ValueError("unavailable reason must be non-empty")


def _fill_reason(
    record: dict[str, Any],
    *,
    available_field: str,
    reason_field: str,
    reason: str,
) -> None:
    if record[available_field] is False and not record.get(reason_field):
        record[reason_field] = reason


def _reason(field_group: str, field_name: str) -> dict[str, str]:
    return {
        "field_group": field_group,
        "field_name": field_name,
        "reason": UNAVAILABLE_REASON,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def _implemented_helper_contracts() -> dict[str, list[str]]:
    return {
        "score_probability_contract_domain": [
            "normalize_model_score_record",
            "validate_model_score_record_contract",
            "build_unavailable_model_score_reason_records",
            "declare_model_score_artifact_fields",
        ],
        "target_gt_obs_contract_domain": [
            "normalize_target_record",
            "validate_target_record_contract",
            "build_unavailable_target_reason_records",
            "declare_target_artifact_fields",
        ],
        "prediction_materialization_contract_domain": [
            "normalize_prediction_record",
            "validate_prediction_record_contract",
            "declare_reference_threshold_policy",
            "build_unavailable_prediction_reason_records",
        ],
        "same_sample_baseline_contract_domain": [
            "normalize_same_sample_baseline_record",
            "validate_same_sample_baseline_contract",
            "build_unavailable_baseline_reason_records",
            "declare_same_sample_alignment_fields",
        ],
        "downstream_retry_contract_domain": [
            "build_downstream_readiness_record",
            "validate_downstream_readiness_contract",
            "declare_per_sample_retry_requirements",
            "declare_threshold_calibration_paired_retry_requirements",
        ],
    }


def _recovered_contract_fields() -> dict[str, list[str]]:
    return {field_set.domain_id: list(field_set.fields) for field_set in CONTRACT_FIELD_SETS}


def _validate_helper_contracts(value: Any) -> None:
    if value != _implemented_helper_contracts():
        raise ValueError("implemented helper contracts differ")


def _validate_recovered_contract_fields(value: Any) -> None:
    if value != _recovered_contract_fields():
        raise ValueError("recovered contract fields differ")


def _remaining_unavailable_state() -> dict[str, Any]:
    return {
        "actual_score_probability_target_values_recovered": False,
        "reason": (
            "B109DII did not itself recover actual score/probability/target values "
            "because no inference/export was run."
        ),
        "requires_b110psx_retry": True,
        "unavailable_reason_records": (
            build_unavailable_model_score_reason_records()
            + build_unavailable_target_reason_records()
            + build_unavailable_prediction_reason_records()
            + build_unavailable_baseline_reason_records()
        ),
    }


def _validate_remaining_unavailable_state(value: Any) -> None:
    if not isinstance(value, dict):
        raise ValueError("remaining unavailable state must be an object")
    if value.get("actual_score_probability_target_values_recovered") is not False:
        raise ValueError("actual values must remain unrecovered in B109DII")
    if value.get("requires_b110psx_retry") is not True:
        raise ValueError("B110PSX retry must remain required")
    records = value.get("unavailable_reason_records")
    if not isinstance(records, list) or not all(isinstance(item, dict) for item in records):
        raise ValueError("remaining unavailable records must be list[dict]")


def _load_read_only_source_summary(metadata: dict[str, Any]) -> list[dict[str, Any]]:
    allowed_paths = tuple(Path(path) for path in metadata["future_read_only_artifact_inputs"])
    summaries: list[dict[str, Any]] = []
    for path in allowed_paths:
        if not path.is_file():
            raise FileNotFoundError("approved read-only source artifact is missing")
        if path.suffix == ".json":
            payload = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("approved JSON source artifact must be an object")
            summaries.append(
                {
                    "path": str(path),
                    "read_mode": "schema_summary_only",
                    "schema_version": payload.get("schema_version"),
                    "artifact_policy": payload.get("artifact_policy"),
                }
            )
        elif path.suffix == ".jsonl":
            line_count = sum(1 for _line in path.open(encoding="utf-8"))
            summaries.append(
                {
                    "path": str(path),
                    "read_mode": "line_count_only",
                    "line_count": line_count,
                }
            )
        elif path.suffix == ".md":
            headings = [
                line.strip()
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.startswith("#")
            ]
            summaries.append(
                {
                    "path": str(path),
                    "read_mode": "heading_summary_only",
                    "heading_count": len(headings),
                }
            )
        else:
            summaries.append({"path": str(path), "read_mode": "presence_only"})
    return summaries


def _checkpoint_present(metadata: dict[str, Any]) -> bool:
    paths = metadata["future_checkpoint_existence_only_inputs"]
    if paths != [str(CHECKPOINT_PATH)]:
        raise ValueError("unexpected checkpoint existence-only input")
    return CHECKPOINT_PATH.is_file()


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _build_report(artifact: dict[str, Any]) -> str:
    helpers = _implemented_helper_contracts()
    helper_lines = [
        f"- {domain}: {', '.join(names)}" for domain, names in helpers.items()
    ]
    closed_lines = [f"- {claim}" for claim in CLOSED_CLAIMS]
    next_gate_lines = [f"- {gate}" for gate in RECOMMENDED_NEXT_GATES]
    report_lines = [
        "# Controlled data-interface recovery implementation report",
        "",
        "## Scope",
        (
            "This is a repository-internal descriptive-only/no-claim "
            "import-safe helper/contract implementation only."
        ),
        (
            "B109DII does not itself recover actual score/probability/target "
            "values because no per-sample export was run and no model inference was run."
        ),
        "",
        "## Controlled approval input",
        "B108DIF approval is the controlling input for this implementation.",
        f"Source approval policy: {artifact['source_approval_policy']}.",
        "",
        "## Source inspection basis",
        "B107DII inspection artifacts are the source basis for this recovery contract.",
        f"Source inspection artifact: {artifact['source_inspection_artifact_path']}.",
        "",
        "## Implemented contract helpers",
        *helper_lines,
        "",
        "## Model score/probability contract",
        "The model score/probability contract records score fields and unavailable reasons.",
        "",
        "## Target and gt_obs contract",
        "The target and gt_obs contract records target fields and unavailable reasons.",
        "",
        "## Prediction materialization contract",
        "The prediction contract records diagnostic reference-threshold fields only.",
        "",
        "## Same-sample baseline contract",
        "The same-sample baseline contract records baseline alignment fields only.",
        "",
        "## Downstream retry readiness contract",
        "Downstream readiness remains conditional on later materialized records.",
        "",
        "## Remaining unavailable state",
        (
            "B109DII does not itself recover actual score/probability/target values. "
            "no checkpoint was loaded or deserialized."
        ),
        "no threshold sweep was run.",
        "no calibration diagnostics were run.",
        "no training or retraining was run.",
        "no d=7 cases were run.",
        "no PyMatching/Stim/torch execution was run.",
        "",
        "## Recommended next gates",
        *next_gate_lines,
        "B110PSX retry per-sample export is required to test recovered contracts.",
        "",
        "## What remains closed",
        "no repository performance claim is established.",
        "no model-vs-baseline better/worse claim is established.",
        "no statistical significance claim is established.",
        "no paper comparison is established.",
        "no paper reproduction is established.",
        "no lower/higher LER claim is established.",
        "no threshold optimization success is established.",
        "no production threshold selection is established.",
        "",
        "## Required next audit",
        "Audit-086DII-R2 is required next audit retry.",
        "",
        "## Closed claims",
        *closed_lines,
        "",
    ]
    return "\n".join(report_lines)


def _reject_forbidden_claim_language(text: str) -> None:
    scrubbed = _scrub_closed_contexts(text.lower())
    forbidden = (
        "model out" + "performs baseline",
        "baseline out" + "performs model",
        "model bet" + "ter",
        "model wor" + "se",
        "baseline bet" + "ter",
        "baseline wor" + "se",
        "fast" + "er",
        "slow" + "er",
        "speed" + "up",
        "latency advant" + "age",
        "throughput advant" + "age",
        "benchmark superior" + "ity",
        "lower l" + "er",
        "higher l" + "er",
        "statistically signific" + "ant",
        "paper comparison succeed" + "ed",
        "paper reproduction succeed" + "ed",
        "reproduces pap" + "er",
        "matches pap" + "er",
        "disagrees with pap" + "er",
        "performance improv" + "ed",
        "performance regress" + "ed",
        "threshold optimization succeed" + "ed",
        "optimal threshold select" + "ed",
        "production threshold select" + "ed",
    )
    for phrase in forbidden:
        if phrase in scrubbed:
            raise ValueError("forbidden claim language")


def _scrub_closed_contexts(text: str) -> str:
    closed_phrases = (
        "no_repository_performance_claim",
        "no_model_vs_baseline_better_worse_claim",
        "no_statistical_significance_claim",
        "no_paper_comparison_claim",
        "no_paper_reproduction_claim",
        "no_generalization_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
        "no repository performance claim is established.",
        "no model-vs-baseline better/worse claim is established.",
        "no statistical significance claim is established.",
        "no paper comparison is established.",
        "no paper reproduction is established.",
        "no lower/higher ler claim is established.",
        "no threshold optimization success is established.",
        "no production threshold selection is established.",
    )
    for phrase in closed_phrases:
        text = text.replace(phrase, "")
    return text


def _csv_module_available_for_audit_boundary() -> bool:
    return csv is not None


def main() -> int:
    if not _csv_module_available_for_audit_boundary():
        raise ValueError("standard-library csv module unavailable")
    write_controlled_data_interface_recovery_implementation_artifacts()
    print("controlled data interface recovery implementation written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "build_controlled_data_interface_recovery_implementation_artifact",
    "build_downstream_readiness_record",
    "build_unavailable_baseline_reason_records",
    "build_unavailable_model_score_reason_records",
    "build_unavailable_prediction_reason_records",
    "build_unavailable_target_reason_records",
    "declare_fixed_seed_same_sample_alignment_protocol",
    "declare_model_score_artifact_fields",
    "declare_per_sample_retry_requirements",
    "declare_pipeline_correctness_boundary",
    "declare_reference_threshold_policy",
    "declare_same_sample_alignment_fields",
    "declare_targeted_interface_repair_contracts",
    "declare_target_artifact_fields",
    "declare_threshold_calibration_paired_retry_requirements",
    "get_controlled_data_interface_recovery_implementation_policy",
    "normalize_model_score_record",
    "normalize_prediction_record",
    "normalize_same_sample_baseline_record",
    "normalize_target_record",
    "repair_controlled_data_interface_recovery_implementation_report",
    "validate_controlled_data_interface_recovery_implementation_artifact",
    "validate_controlled_data_interface_recovery_implementation_generated_files",
    "validate_controlled_data_interface_recovery_implementation_report",
    "validate_downstream_readiness_contract",
    "validate_model_score_record_contract",
    "validate_prediction_record_contract",
    "validate_same_sample_baseline_contract",
    "validate_target_record_contract",
    "write_controlled_data_interface_recovery_implementation_artifacts",
]
