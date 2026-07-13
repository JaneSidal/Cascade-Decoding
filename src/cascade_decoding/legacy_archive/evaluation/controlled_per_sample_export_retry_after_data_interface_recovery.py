"""Controlled B111PSXI per-sample export retry after data-interface recovery."""

from __future__ import annotations

import copy
import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.per_sample_export_retry_after_data_interface_recovery_approval import (
    get_per_sample_export_retry_after_data_interface_recovery_approval_metadata,
    validate_per_sample_export_retry_after_data_interface_recovery_approval_metadata,
)


SCHEMA_VERSION: Final[str] = "controlled_per_sample_export_retry_after_recovery_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b111psxi_per_sample_export_retry_after_data_interface_recovery_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b110psx_per_sample_export_retry_after_data_interface_recovery_approval_gate"
)
SOURCE_APPROVAL_COMMIT: Final[str] = "10a7067330ca828a9fc71bce7eb4cc3cec01b5d1"
SOURCE_RECOVERY_POLICY: Final[str] = (
    "controlled_b109dii_data_interface_recovery_implementation"
)
SOURCE_RECOVERY_COMMIT: Final[str] = "28e008f35873f9a149f41186949db7d533b628d1"
SOURCE_RECOVERY_AUDIT: Final[str] = "Audit-086DII-R2"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
EXPORT_RECORD_MODE: Final[str] = "per_case_unavailable_records_after_recovery"
REFERENCE_THRESHOLD: Final[float] = 0.5
UNAVAILABLE_REASON: Final[str] = (
    "data_interface_recovery_artifacts_remain_static_contracts_no_approved_per_sample_materializer"
)
RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/per_sample_export_retry_availability_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/per_sample_export_retry_after_recovery_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    RECORDS_PATH,
    SUMMARY_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
APPROVED_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
READ_ONLY_INPUTS: Final[tuple[Path, ...]] = (
    Path("artifacts/data_interface/controlled_data_interface_recovery_implementation.json"),
    Path("artifacts/reports/data_interface_recovery_implementation_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_result_interpretation.json"),
    Path("artifacts/reports/per_sample_export_data_interface_recovery_plan.md"),
    Path("artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json"),
    Path("artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json"),
    Path("artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json"),
    Path("artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json"),
)
CSV_HEADER: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "export_record_mode",
    "record_count",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "downstream_threshold_ready",
    "downstream_confusion_ready",
    "downstream_calibration_ready",
    "downstream_paired_ready",
    "unavailable_reason_count",
)
PER_SAMPLE_FIELDS: Final[tuple[str, ...]] = (
    "export_record_mode",
    "case_id",
    "sample_index",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "model_score_available",
    "model_logit_if_available",
    "model_probability_if_available",
    "model_raw_score_if_available",
    "target_available",
    "target_value_if_available",
    "gt_obs_if_available",
    "model_prediction_available",
    "model_prediction_if_available",
    "reference_threshold",
    "model_match_gt_if_available",
    "model_failure_flag_if_available",
    "baseline_context_available",
    "baseline_prediction_if_available",
    "baseline_match_gt_if_available",
    "baseline_failure_flag_if_available",
    "model_baseline_agree_if_available",
    "model_baseline_disagree_if_available",
    "unavailable_field_reasons",
)
PER_CASE_UNAVAILABLE_FIELDS: Final[tuple[str, ...]] = (
    "export_record_mode",
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "attempted_after_data_interface_recovery",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_field_reasons",
    "next_debug_recommendation",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled per-sample export retry after data-interface recovery report",
    "## Scope",
    "## Approval boundary",
    "## Data-interface recovery input",
    "## Approved case scope",
    "## Execution mode",
    "## Output record mode",
    "## Availability summary",
    "## Downstream readiness",
    "## Remaining unavailable state",
    "## Recommended next gates",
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
    "no_raw_tensor_export_claim",
)
RECOMMENDED_NEXT_GATES: Final[tuple[str, ...]] = (
    "Audit-088PSXI_controlled_per_sample_export_retry_after_recovery_audit",
    "targeted_score_target_materialization_diagnosis",
    "threshold_confusion_calibration_and_paired_diagnostics_after_records_available",
)


@dataclass(frozen=True)
class RetryArtifactPaths:
    """Fixed B111PSXI output paths."""

    records: Path = RECORDS_PATH
    summary: Path = SUMMARY_PATH
    table: Path = TABLE_PATH
    report: Path = REPORT_PATH


def get_controlled_per_sample_export_retry_policy() -> dict[str, Any]:
    """Return fixed B111PSXI policy metadata without reading artifacts."""

    metadata = validate_controlled_per_sample_export_retry_approval()
    return {
        "schema_version": "controlled_per_sample_export_retry_policy_v0",
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_recovery_policy": SOURCE_RECOVERY_POLICY,
        "source_recovery_commit": SOURCE_RECOVERY_COMMIT,
        "source_recovery_audit": SOURCE_RECOVERY_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "export_record_mode": EXPORT_RECORD_MODE,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "read_only_inputs": [str(path) for path in READ_ONLY_INPUTS],
        "approved_cases": get_approved_retry_cases(),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def declare_targeted_interface_adapter_attempt_order() -> list[dict[str, Any]]:
    """Declare the B115 adapter attempt order without executing adapters."""

    return [
        {
            "attempt_order": 1,
            "hook_id": "target_gt_obs_accessor_hook",
            "required_fields": [
                "target_available",
                "target_value_if_available",
                "gt_obs_if_available",
                "logical_observable_target_if_available",
                "missing_target_reason_if_unavailable",
            ],
            "fallback_reason": "target_gt_obs_accessor_unavailable",
        },
        {
            "attempt_order": 2,
            "hook_id": "model_score_probability_accessor_hook",
            "required_fields": [
                "model_score_available",
                "model_logit_if_available",
                "model_probability_if_available",
                "model_raw_score_if_available",
                "missing_model_score_reason_if_unavailable",
            ],
            "fallback_reason": "model_output_accessor_unavailable",
        },
        {
            "attempt_order": 3,
            "hook_id": "prediction_materialization_adapter_hook",
            "required_fields": [
                "model_prediction_available",
                "model_prediction_if_available",
                "model_match_gt_if_available",
                "model_failure_flag_if_available",
                "missing_prediction_reason_if_unavailable",
            ],
            "fallback_reason": "prediction_materialization_accessor_unavailable",
        },
        {
            "attempt_order": 4,
            "hook_id": "same_sample_baseline_context_adapter_hook",
            "required_fields": [
                "baseline_context_available",
                "baseline_prediction_if_available",
                "baseline_match_gt_if_available",
                "baseline_failure_flag_if_available",
                "missing_baseline_context_reason_if_unavailable",
            ],
            "fallback_reason": "same_sample_baseline_accessor_unavailable",
            "optional_for_initial_structural_success": True,
        },
    ]


def build_targeted_interface_unavailable_reason_records() -> list[dict[str, str]]:
    """Return B115-specific unavailable reasons while preserving list[dict]."""

    return [
        {
            "field_group": "target",
            "field_name": "gt_obs_if_available",
            "reason": "target_gt_obs_accessor_unavailable",
        },
        {
            "field_group": "model_score",
            "field_name": "model_probability_if_available",
            "reason": "model_output_accessor_unavailable",
        },
        {
            "field_group": "prediction",
            "field_name": "model_prediction_if_available",
            "reason": "prediction_materialization_accessor_unavailable",
        },
        {
            "field_group": "baseline_context",
            "field_name": "baseline_prediction_if_available",
            "reason": "same_sample_baseline_accessor_unavailable",
        },
        {
            "field_group": "export_runtime",
            "field_name": "adapter_connection",
            "reason": "recovery_contract_not_connected_to_export_runtime",
        },
        {
            "field_group": "materialization",
            "field_name": "safe_materialization",
            "reason": "insufficient_runtime_adapter_for_materialization",
        },
    ]


def declare_post_repair_retry_runtime_contract() -> dict[str, Any]:
    """Declare B115 retry-runtime connection points and safe fallback."""

    return {
        "adapter_attempt_order": declare_targeted_interface_adapter_attempt_order(),
        "fallback_mode": EXPORT_RECORD_MODE,
        "fallback_reason_schema": "list[dict]",
        "unavailable_reason_records": build_targeted_interface_unavailable_reason_records(),
        "initial_structural_success_requires": [
            "target_available",
            "model_score_available",
            "model_prediction_available",
        ],
        "baseline_context_required_for_initial_structural_success": False,
        "downstream_readiness": {
            "threshold_confusion_requires": "score_or_prediction_plus_target",
            "calibration_requires": "probability_plus_target",
            "paired_requires": "same_sample_baseline_context_plus_prediction_plus_target",
        },
        "retry_execution_in_b115psxri": False,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def get_approved_retry_cases() -> list[dict[str, Any]]:
    """Return approved B111PSXI retry cases from the B110PSX approval gate."""

    metadata = validate_controlled_per_sample_export_retry_approval()
    cases = copy.deepcopy(metadata["approved_case_scope"]["approved_cases"])
    validate_retry_case_scope(cases)
    return cases


def validate_controlled_per_sample_export_retry_approval() -> dict[str, Any]:
    """Validate B110PSX approval metadata and return it."""

    metadata = get_per_sample_export_retry_after_data_interface_recovery_approval_metadata()
    validate_per_sample_export_retry_after_data_interface_recovery_approval_metadata(
        metadata
    )
    if metadata["approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("unexpected B110PSX approval policy")
    if metadata["future_execution_policy"] != ARTIFACT_POLICY:
        raise ValueError("unexpected B111PSXI execution policy")
    if metadata["source_recovery_policy"] != SOURCE_RECOVERY_POLICY:
        raise ValueError("unexpected source recovery policy")
    if metadata["source_recovery_audit"] != SOURCE_RECOVERY_AUDIT:
        raise ValueError("unexpected source recovery audit")
    if metadata["source_recovery_commit"] != SOURCE_RECOVERY_COMMIT:
        raise ValueError("unexpected source recovery commit")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("unexpected generated artifact paths")
    return copy.deepcopy(metadata)


def validate_retry_case_scope(cases: list[dict[str, Any]]) -> None:
    """Validate the exact approved retry case grid."""

    expected = (
        ("d3_p001_shots1000_seed0", 3, 0.001, 1000, 0),
        ("d3_p001_shots1000_seed1", 3, 0.001, 1000, 1),
        ("d3_p003_shots1000_seed0", 3, 0.003, 1000, 0),
        ("d3_p003_shots1000_seed1", 3, 0.003, 1000, 1),
        ("d5_p001_shots1000_seed0", 5, 0.001, 1000, 0),
        ("d5_p001_shots1000_seed1", 5, 0.001, 1000, 1),
        ("d5_p003_shots1000_seed0", 5, 0.003, 1000, 0),
        ("d5_p003_shots1000_seed1", 5, 0.003, 1000, 1),
    )
    observed = tuple(
        (
            case.get("case_id"),
            case.get("distance"),
            case.get("physical_error_probability"),
            case.get("shots"),
            case.get("seed"),
        )
        for case in cases
    )
    if observed != expected:
        raise ValueError("retry case scope differs from B110PSX approval")


def build_per_case_unavailable_record_after_recovery(
    case: dict[str, Any], reasons: list[dict[str, str]]
) -> dict[str, Any]:
    """Build an unavailable retry record without inventing sample values."""

    _validate_approved_case(case)
    _validate_reasons(reasons)
    record = {
        "export_record_mode": "per_case_unavailable_records_after_recovery",
        "case_id": case["case_id"],
        "distance": case["distance"],
        "physical_error_probability": case["physical_error_probability"],
        "shots": case["shots"],
        "seed": case["seed"],
        "attempted_after_data_interface_recovery": True,
        "model_score_available": False,
        "target_available": False,
        "prediction_available": False,
        "baseline_context_available": False,
        "unavailable_field_reasons": copy.deepcopy(reasons),
        "next_debug_recommendation": "targeted_materialization_interface_diagnosis",
    }
    validate_per_case_unavailable_record_after_recovery(record)
    return record


def validate_per_case_unavailable_record_after_recovery(record: dict[str, Any]) -> None:
    """Validate an unavailable retry record."""

    _validate_required_fields(record, PER_CASE_UNAVAILABLE_FIELDS)
    if record["export_record_mode"] != "per_case_unavailable_records_after_recovery":
        raise ValueError("unexpected unavailable record mode")
    _validate_approved_case(record)
    if record["attempted_after_data_interface_recovery"] is not True:
        raise ValueError("retry attempt must be recorded")
    for key in (
        "model_score_available",
        "target_available",
        "prediction_available",
        "baseline_context_available",
    ):
        if record[key] is not False:
            raise ValueError("unavailable record must not invent availability")
    _validate_reasons(record["unavailable_field_reasons"])


def build_per_sample_record_after_recovery(
    case: dict[str, Any], sample_index: int, materialized: dict[str, Any]
) -> dict[str, Any]:
    """Build a per-sample record from already materialized values."""

    _validate_approved_case(case)
    if not isinstance(sample_index, int) or sample_index < 0:
        raise ValueError("sample index must be non-negative")
    if sample_index >= case["shots"]:
        raise ValueError("sample index exceeds approved shots")
    if not isinstance(materialized, dict):
        raise ValueError("materialized values must be a dictionary")
    record = {
        "export_record_mode": "per_sample_records_available",
        "case_id": case["case_id"],
        "sample_index": sample_index,
        "distance": case["distance"],
        "physical_error_probability": case["physical_error_probability"],
        "shots": case["shots"],
        "seed": case["seed"],
        "model_score_available": bool(materialized.get("model_score_available", False)),
        "model_logit_if_available": materialized.get("model_logit_if_available"),
        "model_probability_if_available": materialized.get(
            "model_probability_if_available"
        ),
        "model_raw_score_if_available": materialized.get("model_raw_score_if_available"),
        "target_available": bool(materialized.get("target_available", False)),
        "target_value_if_available": materialized.get("target_value_if_available"),
        "gt_obs_if_available": materialized.get("gt_obs_if_available"),
        "model_prediction_available": bool(
            materialized.get("model_prediction_available", False)
        ),
        "model_prediction_if_available": materialized.get(
            "model_prediction_if_available"
        ),
        "reference_threshold": REFERENCE_THRESHOLD,
        "model_match_gt_if_available": materialized.get("model_match_gt_if_available"),
        "model_failure_flag_if_available": materialized.get(
            "model_failure_flag_if_available"
        ),
        "baseline_context_available": bool(
            materialized.get("baseline_context_available", False)
        ),
        "baseline_prediction_if_available": materialized.get(
            "baseline_prediction_if_available"
        ),
        "baseline_match_gt_if_available": materialized.get(
            "baseline_match_gt_if_available"
        ),
        "baseline_failure_flag_if_available": materialized.get(
            "baseline_failure_flag_if_available"
        ),
        "model_baseline_agree_if_available": materialized.get(
            "model_baseline_agree_if_available"
        ),
        "model_baseline_disagree_if_available": materialized.get(
            "model_baseline_disagree_if_available"
        ),
        "unavailable_field_reasons": copy.deepcopy(
            materialized.get("unavailable_field_reasons", [])
        ),
    }
    validate_per_sample_record_after_recovery(record)
    return record


def validate_per_sample_record_after_recovery(record: dict[str, Any]) -> None:
    """Validate a per-sample retry record."""

    _validate_required_fields(record, PER_SAMPLE_FIELDS)
    if record["export_record_mode"] != "per_sample_records_available":
        raise ValueError("unexpected per-sample record mode")
    _validate_approved_case(record)
    if record["reference_threshold"] != REFERENCE_THRESHOLD:
        raise ValueError("unexpected reference threshold")
    if not isinstance(record["unavailable_field_reasons"], list):
        raise ValueError("unavailable reasons must be a list")
    if not (
        record["model_score_available"]
        and record["target_available"]
        and record["model_prediction_available"]
    ):
        _validate_reasons(record["unavailable_field_reasons"])


def validate_retry_records_jsonl(path: str | Path) -> dict[str, Any]:
    """Validate retry records JSONL and return a compact validation summary."""

    lines = Path(path).read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("records JSONL must not be empty")
    records = [json.loads(line) for line in lines]
    modes = {record.get("export_record_mode") for record in records}
    if modes not in (
        {"per_sample_records_available"},
        {"per_case_unavailable_records_after_recovery"},
    ):
        raise ValueError("records JSONL must use one approved mode")
    mode = next(iter(modes))
    case_ids = {case["case_id"] for case in get_approved_retry_cases()}
    observed_case_ids = {record["case_id"] for record in records}
    if observed_case_ids != case_ids:
        raise ValueError("records must cover exactly the approved cases")
    if mode == "per_case_unavailable_records_after_recovery":
        if len(records) != 8:
            raise ValueError("unavailable mode must contain one record per case")
        for record in records:
            validate_per_case_unavailable_record_after_recovery(record)
    else:
        if len(records) > 8000:
            raise ValueError("per-sample record count exceeds approval")
        for record in records:
            validate_per_sample_record_after_recovery(record)
    by_case: dict[str, int] = {case_id: 0 for case_id in case_ids}
    for record in records:
        by_case[record["case_id"]] += 1
    return {
        "export_record_mode": mode,
        "record_count": len(records),
        "case_count": len(observed_case_ids),
        "records_by_case": by_case,
    }


def build_retry_summary(records_validation: dict[str, Any]) -> dict[str, Any]:
    """Build the B111PSXI summary JSON object."""

    mode = records_validation["export_record_mode"]
    summary = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_recovery_policy": SOURCE_RECOVERY_POLICY,
        "source_recovery_commit": SOURCE_RECOVERY_COMMIT,
        "source_recovery_audit": SOURCE_RECOVERY_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "approved_case_count": 8,
        "approved_distances": [3, 5],
        "approved_physical_error_probabilities": [0.001, 0.003],
        "approved_shots_per_case": 1000,
        "approved_seeds": [0, 1],
        "maximum_approved_total_per_sample_records_if_fully_materialized": 8000,
        "export_record_mode": mode,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "checkpoint_policy": {
            "approved_checkpoint_path": str(APPROVED_CHECKPOINT_PATH),
            "checkpoint_loaded": False,
            "checkpoint_deserialized": False,
            "checkpoint_artifact_created": False,
        },
        "inference_policy": {
            "model_inference_executed": False,
            "model_behavior_modified": False,
            "raw_tensor_export": False,
        },
        "target_generation_policy": {
            "stim_sampling_executed": False,
            "target_values_invented": False,
        },
        "baseline_policy": {
            "pymatching_executed": False,
            "baseline_values_invented": False,
        },
        "availability_summary": {
            "record_mode": mode,
            "record_count": records_validation["record_count"],
            "case_count": records_validation["case_count"],
            "model_score_availability": "unavailable",
            "target_availability": "unavailable",
            "prediction_availability": "unavailable",
            "baseline_context_availability": "unavailable",
        },
        "downstream_readiness": {
            "threshold_ready": False,
            "confusion_ready": False,
            "calibration_ready": False,
            "paired_ready": False,
        },
        "remaining_unavailable_state": {
            "remaining_unavailable": mode
            == "per_case_unavailable_records_after_recovery",
            "reason_schema": "list[dict]",
            "next_debug_recommendation": "targeted_materialization_interface_diagnosis",
        },
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "closed_claims": list(CLOSED_CLAIMS),
    }
    validate_retry_summary(summary)
    return summary


def validate_retry_summary(summary: dict[str, Any]) -> None:
    """Validate B111PSXI summary metadata."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_recovery_policy": SOURCE_RECOVERY_POLICY,
        "source_recovery_commit": SOURCE_RECOVERY_COMMIT,
        "source_recovery_audit": SOURCE_RECOVERY_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "approved_case_count": 8,
        "approved_distances": [3, 5],
        "approved_physical_error_probabilities": [0.001, 0.003],
        "approved_shots_per_case": 1000,
        "approved_seeds": [0, 1],
        "maximum_approved_total_per_sample_records_if_fully_materialized": 8000,
    }
    for key, value in expected.items():
        if summary.get(key) != value:
            raise ValueError(f"unexpected summary field: {key}")
    if summary.get("export_record_mode") not in (
        "per_sample_records_available",
        "per_case_unavailable_records_after_recovery",
    ):
        raise ValueError("unexpected export record mode")
    if summary.get("generated_artifact_paths") != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("unexpected generated artifact paths")
    for key in (
        "checkpoint_policy",
        "inference_policy",
        "target_generation_policy",
        "baseline_policy",
        "availability_summary",
        "downstream_readiness",
        "remaining_unavailable_state",
    ):
        if not isinstance(summary.get(key), dict):
            raise ValueError(f"{key} must be an object")
    if not isinstance(summary.get("recommended_next_gates"), list) or not summary[
        "recommended_next_gates"
    ]:
        raise ValueError("recommended next gates must be non-empty")
    if tuple(summary.get("closed_claims", ())) != CLOSED_CLAIMS:
        raise ValueError("unexpected closed claims")


def write_retry_availability_table(summary: dict[str, Any]) -> None:
    """Write the B111PSXI availability table."""

    validate_retry_summary(summary)
    TABLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    cases = get_approved_retry_cases()
    with TABLE_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_HEADER)
        writer.writeheader()
        for case in cases:
            writer.writerow(
                {
                    "case_id": case["case_id"],
                    "distance": case["distance"],
                    "physical_error_probability": case[
                        "physical_error_probability"
                    ],
                    "shots": case["shots"],
                    "seed": case["seed"],
                    "export_record_mode": summary["export_record_mode"],
                    "record_count": summary["availability_summary"]["record_count"]
                    // len(cases),
                    "model_score_available": False,
                    "target_available": False,
                    "prediction_available": False,
                    "baseline_context_available": False,
                    "downstream_threshold_ready": False,
                    "downstream_confusion_ready": False,
                    "downstream_calibration_ready": False,
                    "downstream_paired_ready": False,
                    "unavailable_reason_count": len(_unavailable_reasons()),
                }
            )


def build_retry_report(summary: dict[str, Any]) -> str:
    """Build the B111PSXI report text."""

    validate_retry_summary(summary)
    mode = summary["export_record_mode"]
    if mode == "per_sample_records_available":
        mode_sentence = (
            "Per-sample records became available for the bounded retry; this is "
            "an availability statement only."
        )
    else:
        mode_sentence = (
            "Records remain unavailable after recovery and require targeted "
            "diagnosis; this is not a decoder failure conclusion."
        )
    text = f"""# Controlled per-sample export retry after data-interface recovery report

## Scope

This artifact is repository-internal, descriptive-only, and no-claim. It covers only the controlled bounded retry after data-interface recovery.

## Approval boundary

B110PSX approval is the controlling input. The diagnostic reference threshold remains 0.5 and is not a production threshold selection.

## Data-interface recovery input

B109DII recovery artifacts are the data-interface recovery input. They are used as audited recovery evidence, not as paper comparison evidence.

## Approved case scope

Only the approved d=3 and d=5 bounded cases were attempted. No d=7 or paper-aligned case was attempted.

## Execution mode

The retry used controlled artifact generation and did not run training, retraining, threshold sweep, calibration, benchmark, timing, paper comparison, or paper reproduction.

## Output record mode

The output record mode is {mode}. {mode_sentence}

## Availability summary

The summary describes record availability only. It does not establish repository performance, model-vs-baseline better/worse, statistical significance, lower/higher LER, paper comparison, or paper reproduction.

## Downstream readiness

Threshold sweep, confusion, calibration, and paired diagnostics remain closed until separately approved.

## Remaining unavailable state

Unavailable fields are represented with null or false availability fields and explicit list[dict] reasons. No score, probability, target, prediction, or baseline value was invented.

## Recommended next gates

- Audit-088PSXI is required next audit.
- Targeted materialization-interface diagnosis remains the next implementation gate if records remain unavailable.
- Downstream threshold, confusion, calibration, and paired diagnostics require a separate approval after records are available.

## What remains closed

Checkpoint artifact creation, raw tensor export, paper outcome value use, paper comparison, threshold optimization, and production threshold selection remain closed.

## Required next audit

Audit-088PSXI is required before any downstream use of this retry artifact.

## Closed claims

- B111PSXI does not establish repository performance.
- B111PSXI does not establish model-vs-baseline better/worse.
- B111PSXI does not establish statistical significance.
- B111PSXI does not establish lower/higher LER.
- B111PSXI does not establish paper comparison.
- B111PSXI does not establish paper reproduction.
- B111PSXI does not select a production threshold.
"""
    validate_retry_report(text)
    return text


def validate_retry_report(text: str) -> None:
    """Validate B111PSXI report text."""

    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError("missing report section")
    _check_forbidden_claim_language(text)


def write_controlled_per_sample_export_retry_artifacts() -> dict[str, Any]:
    """Generate the four controlled B111PSXI artifacts."""

    validate_controlled_per_sample_export_retry_approval()
    _validate_read_only_inputs()
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    records = [
        build_per_case_unavailable_record_after_recovery(case, _unavailable_reasons())
        for case in get_approved_retry_cases()
    ]
    RECORDS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with RECORDS_PATH.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
    records_validation = validate_retry_records_jsonl(RECORDS_PATH)
    summary = build_retry_summary(records_validation)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    write_retry_availability_table(summary)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(build_retry_report(summary), encoding="utf-8")
    validate_controlled_per_sample_export_retry_generated_files()
    return copy.deepcopy(summary)


def validate_controlled_per_sample_export_retry_generated_files() -> None:
    """Validate the generated B111PSXI files."""

    for path in GENERATED_ARTIFACT_PATHS:
        if not path.is_file():
            raise ValueError("missing B111PSXI artifact")
    records_validation = validate_retry_records_jsonl(RECORDS_PATH)
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    validate_retry_summary(summary)
    if summary["export_record_mode"] != records_validation["export_record_mode"]:
        raise ValueError("summary mode differs from records")
    _validate_table(summary)
    validate_retry_report(REPORT_PATH.read_text(encoding="utf-8"))
    if _artifact_inventory_count() != 75:
        raise ValueError("unexpected artifact inventory count")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")


def _validate_approved_case(case: dict[str, Any]) -> None:
    if not isinstance(case, dict):
        raise ValueError("case must be a dictionary")
    allowed = {
        (
            approved["case_id"],
            approved["distance"],
            approved["physical_error_probability"],
            approved["shots"],
            approved["seed"],
        )
        for approved in get_approved_retry_cases()
    }
    observed = (
        case.get("case_id"),
        case.get("distance"),
        case.get("physical_error_probability"),
        case.get("shots"),
        case.get("seed"),
    )
    if observed not in allowed:
        raise ValueError("case is outside the approved retry scope")


def _validate_read_only_inputs() -> None:
    for path in READ_ONLY_INPUTS:
        if not path.is_file():
            raise FileNotFoundError("approved read-only input is missing")
    if not APPROVED_CHECKPOINT_PATH.is_file():
        raise FileNotFoundError("approved bounded checkpoint is missing")
    recovery_artifact = json.loads(READ_ONLY_INPUTS[0].read_text(encoding="utf-8"))
    if recovery_artifact.get("artifact_policy") != SOURCE_RECOVERY_POLICY:
        raise ValueError("unexpected B109DII recovery artifact policy")
    _ = READ_ONLY_INPUTS[1].read_text(encoding="utf-8")


def _unavailable_reasons() -> list[dict[str, str]]:
    return [
        {
            "field_group": "model_score",
            "field_name": "model_logit_if_available",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "field_group": "target",
            "field_name": "gt_obs_if_available",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "field_group": "prediction",
            "field_name": "model_prediction_if_available",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "field_group": "baseline_context",
            "field_name": "baseline_prediction_if_available",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "field_group": "downstream_readiness",
            "field_name": "downstream_threshold_ready",
            "reason": UNAVAILABLE_REASON,
        },
    ]


def _validate_reasons(reasons: list[dict[str, str]]) -> None:
    if not isinstance(reasons, list) or not reasons:
        raise ValueError("unavailable reasons must be a non-empty list")
    for reason in reasons:
        if not isinstance(reason, dict):
            raise ValueError("unavailable reason must be an object")
        if set(reason) != {"field_group", "field_name", "reason"}:
            raise ValueError("unexpected unavailable reason schema")
        if not all(isinstance(value, str) and value for value in reason.values()):
            raise ValueError("unavailable reason values must be non-empty strings")


def _validate_required_fields(record: dict[str, Any], fields: tuple[str, ...]) -> None:
    if not isinstance(record, dict):
        raise ValueError("record must be a dictionary")
    missing = [field for field in fields if field not in record]
    if missing:
        raise ValueError("record is missing required fields")


def _validate_table(summary: dict[str, Any]) -> None:
    with TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows or tuple(rows[0].keys()) != CSV_HEADER:
        raise ValueError("unexpected table header")
    if len(rows) != 8:
        raise ValueError("unexpected table row count")
    for row in rows:
        if row["export_record_mode"] != summary["export_record_mode"]:
            raise ValueError("table mode differs from summary")
        if row["distance"] not in {"3", "5"}:
            raise ValueError("table contains unapproved distance")


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _check_forbidden_claim_language(text: str) -> None:
    scrubbed = text.lower()
    for phrase in (
        "no_model_vs_baseline_better_worse_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
        "does not establish model-vs-baseline better/worse",
        "does not establish lower/higher ler",
        "does not establish repository performance",
        "does not establish statistical significance",
        "does not establish paper comparison",
        "does not establish paper reproduction",
        "does not select a production threshold",
        "model-vs-baseline better/worse",
        "lower/higher ler",
        "threshold optimization",
        "production threshold selection",
    ):
        scrubbed = scrubbed.replace(phrase, "")
    for phrase in (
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
    ):
        if phrase in scrubbed:
            raise ValueError("forbidden claim language")


def main() -> int:
    write_controlled_per_sample_export_retry_artifacts()
    print("controlled per-sample export retry after data-interface recovery written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "build_per_case_unavailable_record_after_recovery",
    "build_per_sample_record_after_recovery",
    "build_targeted_interface_unavailable_reason_records",
    "build_retry_report",
    "build_retry_summary",
    "declare_post_repair_retry_runtime_contract",
    "declare_targeted_interface_adapter_attempt_order",
    "get_approved_retry_cases",
    "get_controlled_per_sample_export_retry_policy",
    "validate_controlled_per_sample_export_retry_approval",
    "validate_controlled_per_sample_export_retry_generated_files",
    "validate_per_case_unavailable_record_after_recovery",
    "validate_per_sample_record_after_recovery",
    "validate_retry_case_scope",
    "validate_retry_records_jsonl",
    "validate_retry_report",
    "validate_retry_summary",
    "write_controlled_per_sample_export_retry_artifacts",
    "write_retry_availability_table",
]
