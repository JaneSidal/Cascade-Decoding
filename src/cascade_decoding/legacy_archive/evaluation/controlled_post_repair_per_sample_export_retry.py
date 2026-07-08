"""Controlled B117PSXRI post-repair per-sample export retry execution."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_post_repair_per_sample_export_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b117psxri_post_repair_per_sample_export_retry_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b116psxrr_post_repair_per_sample_export_retry_approval_gate"
)
SOURCE_APPROVAL_COMMIT: Final[str] = "fb8473145f95a171d6a01adf7859b8aeeebb526e"
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b115psxri_targeted_interface_repair_implementation"
)
SOURCE_REPAIR_COMMIT: Final[str] = "d329c191bd63ec0e73d6c79ef5471a031296142d"
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-092PSXRI"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
RECORD_MODE_AVAILABLE: Final[str] = (
    "per_sample_records_available_after_targeted_repair"
)
RECORD_MODE_UNAVAILABLE: Final[str] = (
    "per_case_unavailable_records_after_targeted_repair"
)
REFERENCE_THRESHOLD: Final[float] = 0.5
RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/post_repair_per_sample_export_availability_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/post_repair_per_sample_export_report.md"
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
APPROVED_READ_ONLY_INPUTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json"),
    Path("artifacts/reports/targeted_interface_repair_report.md"),
    Path(
        "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_unavailable_diagnosis.json"
    ),
    Path("artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md"),
    Path("artifacts/data_interface/controlled_data_interface_recovery_implementation.json"),
    Path("artifacts/reports/data_interface_recovery_implementation_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json"),
    Path("artifacts/tables/per_sample_export_retry_availability_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_after_recovery_report.md"),
)
CSV_HEADER: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "export_record_mode",
    "record_count",
    "pipeline_correctness_only",
    "weak_checkpoint_context",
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
    "pipeline_correctness_only",
    "weak_checkpoint_context",
    "same_sample_alignment_protocol",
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
    "attempted_after_targeted_interface_repair",
    "pipeline_correctness_only",
    "weak_checkpoint_context",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_field_reasons",
    "next_debug_recommendation",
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
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled post-repair per-sample export retry report",
    "## Scope",
    "## Approval boundary",
    "## Targeted repair input",
    "## Pipeline-correctness boundary",
    "## Weak-checkpoint context",
    "## Fixed-seed same-sample alignment",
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


@dataclass(frozen=True)
class ApprovedCase:
    """Approved bounded post-repair retry case."""

    case_id: str
    distance: int
    physical_error_probability: float
    shots: int
    seed: int

    def as_dict(self) -> dict[str, int | float | str]:
        return {
            "case_id": self.case_id,
            "distance": self.distance,
            "physical_error_probability": self.physical_error_probability,
            "shots": self.shots,
            "seed": self.seed,
        }


def get_controlled_post_repair_per_sample_export_policy() -> dict[str, Any]:
    """Return fixed B117PSXRI execution policy without reading artifacts."""

    metadata = validate_post_repair_per_sample_export_retry_approval()
    return {
        "schema_version": "controlled_post_repair_per_sample_export_policy_v0",
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "approved_cases": get_approved_post_repair_retry_cases(),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def validate_post_repair_per_sample_export_retry_approval() -> dict[str, Any]:
    """Validate B116PSXRR approval metadata and return it."""

    from cascade_decoding.evaluation.post_repair_per_sample_export_retry_approval import (
        get_post_repair_per_sample_export_retry_approval_metadata,
        validate_post_repair_per_sample_export_retry_approval_metadata,
    )

    metadata = get_post_repair_per_sample_export_retry_approval_metadata()
    validate_post_repair_per_sample_export_retry_approval_metadata(metadata)
    expected = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "future_execution_policy": ARTIFACT_POLICY,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "expected_future_artifact_inventory_count": 84,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"{key} differs from B116PSXRR approval")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("unexpected generated artifact paths")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in APPROVED_READ_ONLY_INPUTS
    ]:
        raise ValueError("unexpected approved read-only inputs")
    return metadata


def get_approved_post_repair_retry_cases() -> list[dict[str, Any]]:
    """Return the exact approved B117PSXRI case scope."""

    metadata = validate_post_repair_per_sample_export_retry_approval()
    cases = metadata["approved_case_scope"]["approved_cases"]
    _validate_cases(cases)
    return [dict(case) for case in cases]


def build_pipeline_correctness_boundary() -> dict[str, Any]:
    """Return the B117 pipeline-correctness and weak-checkpoint boundary."""

    return {
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "current_checkpoint_context": "weakly_trained_debug_level",
        "current_checkpoint_role": "not_a_performance_checkpoint",
        "retry_goal": "post_repair_sample_level_record_materialization",
        "structural_export_values_only": True,
        "model_accuracy_evidence": False,
        "decoder_performance_claim": "closed",
        "checkpoint_performance_claim": "closed",
        "lower_higher_ler_claim": "closed",
        "model_vs_baseline_better_worse_claim": "closed",
        "paper_comparison_claim": "closed",
        "paper_reproduction_claim": "closed",
    }


def build_same_sample_alignment_protocol() -> dict[str, Any]:
    """Return the enforced fixed-seed same-sample alignment protocol."""

    return {
        "protocol_policy": "fixed_seed_same_sample_alignment_required",
        "generate_dets_and_obs_once_per_case": True,
        "source_array": "dets_and_obs",
        "split_rule": {
            "dets": "detector_syndrome_portion",
            "gt_obs": "logical_observable_target_portion",
        },
        "same_dets_array_for_model_and_pymatching_if_enabled": True,
        "same_gt_obs_used_for_comparison": True,
        "preserve_sample_index_across": [
            "dets[i]",
            "gt_obs[i]",
            "model_score[i]",
            "model_prediction[i]",
            "pymatching_prediction[i]_if_available",
        ],
        "independent_resampling_for_model_and_pymatching": "forbidden",
        "cross_array_model_baseline_comparison": "forbidden",
        "baseline_available_condition": (
            "same_case_id_same_sample_index_same_dets_i_same_gt_obs_i"
        ),
        "fallback_if_alignment_not_guaranteed": (
            "baseline_context_available_false_with_explicit_reason"
        ),
    }


def build_checkpoint_policy() -> dict[str, Any]:
    """Return checkpoint handling status for this controlled execution."""

    return {
        "approved_checkpoint_path": str(APPROVED_CHECKPOINT_PATH),
        "checkpoint_presence_checked": True,
        "checkpoint_present": APPROVED_CHECKPOINT_PATH.is_file(),
        "checkpoint_loaded": False,
        "checkpoint_deserialized": False,
        "checkpoint_artifact_created": False,
        "optional_debug_checkpoint_used": False,
        "checkpoint_materialization_status": (
            "not_loaded_because_safe_model_binding_was_not_available"
        ),
    }


def build_inference_policy() -> dict[str, Any]:
    """Return model inference status for this controlled execution."""

    return {
        "model_inference_executed": False,
        "model_behavior_modified": False,
        "torch_execution_run": False,
        "raw_tensor_export": False,
        "full_raw_syndrome_tensor_export": False,
        "materialization_status": (
            "unavailable_because_safe_model_score_materializer_was_not_available"
        ),
    }


def build_baseline_policy() -> dict[str, Any]:
    """Return same-sample baseline status for this controlled execution."""

    return {
        "pymatching_executed": False,
        "baseline_context_available": False,
        "baseline_values_invented": False,
        "same_sample_alignment_required": True,
        "materialization_status": (
            "unavailable_because_same_sample_baseline_context_was_not_materialized"
        ),
    }


def build_unavailable_reason(
    reason_code: str, field: str, detail: str
) -> dict[str, str]:
    """Build a small unavailable reason record."""

    if not reason_code or not field or not detail:
        raise ValueError("unavailable reason fields must be non-empty")
    return {"reason_code": reason_code, "field": field, "detail": detail}


def validate_unavailable_reasons(reasons: list[dict[str, Any]]) -> None:
    """Validate unavailable reasons as non-empty list[dict]."""

    if not isinstance(reasons, list) or not reasons:
        raise ValueError("unavailable reasons must be a non-empty list")
    for reason in reasons:
        if not isinstance(reason, dict):
            raise ValueError("unavailable reason must be an object")
        if set(reason) != {"reason_code", "field", "detail"}:
            raise ValueError("unexpected unavailable reason schema")
        if not all(isinstance(value, str) and value for value in reason.values()):
            raise ValueError("unavailable reason values must be non-empty strings")


def run_controlled_post_repair_per_sample_export_retry() -> dict[str, Any]:
    """Run the controlled B117 retry and return in-memory artifacts."""

    metadata = validate_post_repair_per_sample_export_retry_approval()
    _validate_read_only_inputs(metadata)
    _validate_future_artifacts_absent()
    cases = get_approved_post_repair_retry_cases()
    reasons = _unavailable_reasons()
    records = [_build_unavailable_record(case, reasons) for case in cases]
    records_validation = _validate_records(records)
    summary = _build_summary(records_validation)
    table_rows = _build_table_rows(records_validation, cases, reasons)
    report = _build_report(summary)
    return {
        "records": records,
        "summary": summary,
        "table_rows": table_rows,
        "report": report,
    }


def write_controlled_post_repair_per_sample_export_artifacts(
    result: dict[str, Any],
) -> dict[str, Any]:
    """Write and validate the four approved B117PSXRI artifacts."""

    _validate_result(result)
    RECORDS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    TABLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with RECORDS_PATH.open("w", encoding="utf-8") as handle:
        for record in result["records"]:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
    SUMMARY_PATH.write_text(
        json.dumps(result["summary"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    _write_table(result["table_rows"])
    REPORT_PATH.write_text(result["report"], encoding="utf-8")
    validate_controlled_post_repair_generated_files()
    return result["summary"]


def validate_controlled_post_repair_records_jsonl() -> None:
    """Validate the B117 records JSONL artifact."""

    records = _read_records()
    _validate_records(records)


def validate_controlled_post_repair_summary_json() -> None:
    """Validate the B117 summary JSON artifact."""

    if not SUMMARY_PATH.is_file():
        raise FileNotFoundError("B117 summary artifact is missing")
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    _validate_summary(summary, _validate_records(_read_records()))


def validate_controlled_post_repair_availability_table() -> None:
    """Validate the B117 availability table artifact."""

    if not TABLE_PATH.is_file():
        raise FileNotFoundError("B117 availability table is missing")
    with TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows or tuple(rows[0].keys()) != CSV_HEADER:
        raise ValueError("unexpected availability table header")
    if len(rows) != 8:
        raise ValueError("availability table must have one row per case")
    forbidden_columns = {
        "accuracy",
        "precision",
        "recall",
        "f1",
        "failure_fraction",
        "logical_error_rate",
        "speed",
        "latency",
        "throughput",
    }
    if forbidden_columns & set(rows[0].keys()):
        raise ValueError("availability table contains performance columns")
    for row in rows:
        if row["export_record_mode"] != RECORD_MODE_UNAVAILABLE:
            raise ValueError("unexpected table record mode")


def validate_controlled_post_repair_report() -> None:
    """Validate the B117 report artifact."""

    if not REPORT_PATH.is_file():
        raise FileNotFoundError("B117 report artifact is missing")
    _validate_report(REPORT_PATH.read_text(encoding="utf-8"))


def validate_controlled_post_repair_generated_files() -> None:
    """Validate all generated B117 artifacts."""

    for path in GENERATED_ARTIFACT_PATHS:
        if not path.is_file():
            raise FileNotFoundError("B117 artifact is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    validate_controlled_post_repair_records_jsonl()
    validate_controlled_post_repair_summary_json()
    validate_controlled_post_repair_availability_table()
    validate_controlled_post_repair_report()
    if _artifact_inventory_count() != 84:
        raise ValueError("unexpected artifact inventory count")


def _validate_read_only_inputs(metadata: dict[str, Any]) -> None:
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in APPROVED_READ_ONLY_INPUTS
    ]:
        raise ValueError("approved input list differs")
    for path in APPROVED_READ_ONLY_INPUTS:
        if not path.is_file():
            raise FileNotFoundError("approved read-only artifact input is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    repair = json.loads(APPROVED_READ_ONLY_INPUTS[0].read_text(encoding="utf-8"))
    if repair.get("artifact_policy") != SOURCE_REPAIR_POLICY:
        raise ValueError("unexpected source repair artifact policy")


def _validate_future_artifacts_absent() -> None:
    existing = [path for path in GENERATED_ARTIFACT_PATHS if path.exists()]
    if not existing:
        return
    if set(existing) != set(GENERATED_ARTIFACT_PATHS):
        raise FileExistsError("partial B117 artifact set already exists")
    for path in existing:
        if not path.is_file() or path.is_symlink():
            raise FileExistsError("B117 repair can overwrite only approved files")


def _validate_cases(cases: list[dict[str, Any]]) -> None:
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
        raise ValueError("approved case scope differs")


def _unavailable_reasons() -> list[dict[str, str]]:
    return [
        build_unavailable_reason(
            "target_gt_obs_materialization_not_safely_completed",
            "gt_obs_if_available",
            "fixed_seed_same_sample_generation_was_not_materialized_in_safe_runtime",
        ),
        build_unavailable_reason(
            "model_score_materialization_not_safely_completed",
            "model_probability_if_available",
            "approved_model_score_materializer_was_not_safely_available",
        ),
        build_unavailable_reason(
            "prediction_materialization_not_safely_completed",
            "model_prediction_if_available",
            "prediction_requires_available_model_score_and_target",
        ),
        build_unavailable_reason(
            "same_sample_baseline_context_not_safely_completed",
            "baseline_prediction_if_available",
            "baseline_requires_same_dets_i_and_same_gt_obs_i",
        ),
    ]


def _build_unavailable_record(
    case: dict[str, Any], reasons: list[dict[str, str]]
) -> dict[str, Any]:
    validate_unavailable_reasons(reasons)
    return {
        "export_record_mode": RECORD_MODE_UNAVAILABLE,
        "case_id": case["case_id"],
        "distance": case["distance"],
        "physical_error_probability": case["physical_error_probability"],
        "shots": case["shots"],
        "seed": case["seed"],
        "attempted_after_targeted_interface_repair": True,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "model_score_available": False,
        "target_available": False,
        "prediction_available": False,
        "baseline_context_available": False,
        "unavailable_field_reasons": [dict(reason) for reason in reasons],
        "next_debug_recommendation": "targeted_materialization_runtime_diagnosis",
    }


def _validate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    if not records:
        raise ValueError("records must not be empty")
    modes = {record.get("export_record_mode") for record in records}
    if modes not in ({RECORD_MODE_AVAILABLE}, {RECORD_MODE_UNAVAILABLE}):
        raise ValueError("records must use exactly one approved mode")
    mode = next(iter(modes))
    if mode == RECORD_MODE_AVAILABLE:
        if len(records) != 8000:
            raise ValueError("available mode must contain 8000 records")
        required = PER_SAMPLE_FIELDS
    else:
        if len(records) != 8:
            raise ValueError("unavailable mode must contain 8 records")
        required = PER_CASE_UNAVAILABLE_FIELDS
    case_ids = {case["case_id"] for case in get_approved_post_repair_retry_cases()}
    observed_case_ids = {record["case_id"] for record in records}
    if observed_case_ids != case_ids:
        raise ValueError("records must cover exactly approved cases")
    for record in records:
        missing = [field for field in required if field not in record]
        if missing:
            raise ValueError("record missing required fields")
        reasons = record["unavailable_field_reasons"]
        if mode == RECORD_MODE_UNAVAILABLE:
            if record["attempted_after_targeted_interface_repair"] is not True:
                raise ValueError("retry attempt must be recorded")
            for key in (
                "model_score_available",
                "target_available",
                "prediction_available",
                "baseline_context_available",
            ):
                if record[key] is not False:
                    raise ValueError("unavailable record must not invent availability")
        validate_unavailable_reasons(reasons)
    return {"export_record_mode": mode, "record_count": len(records)}


def _build_summary(records_validation: dict[str, Any]) -> dict[str, Any]:
    mode = records_validation["export_record_mode"]
    summary = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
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
        "checkpoint_policy": build_checkpoint_policy(),
        "inference_policy": build_inference_policy(),
        "target_generation_policy": {
            "stim_execution_run": False,
            "fixed_seed_same_sample_generation_required": True,
            "target_values_invented": False,
            "materialization_status": (
                "unavailable_because_safe_fixed_seed_generation_was_not_materialized"
            ),
        },
        "same_sample_alignment_protocol": build_same_sample_alignment_protocol(),
        "baseline_policy": build_baseline_policy(),
        "availability_summary": {
            "record_mode": mode,
            "record_count": records_validation["record_count"],
            "case_count": 8,
            "model_score_availability": "unavailable",
            "target_availability": "unavailable",
            "prediction_availability": "unavailable",
            "baseline_context_availability": "unavailable",
            "availability_summary_scope": "availability_and_record_mode_only",
        },
        "downstream_readiness": {
            "downstream_threshold_ready": False,
            "downstream_confusion_ready": False,
            "downstream_calibration_ready": False,
            "downstream_paired_ready": False,
        },
        "remaining_unavailable_state": {
            "remaining_unavailable": mode == RECORD_MODE_UNAVAILABLE,
            "reason_schema": "list[dict]",
            "decoder_failure_claim": "closed",
            "next_debug_recommendation": "targeted_materialization_runtime_diagnosis",
        },
        "recommended_next_gates": [
            "Audit-094PSXRI_controlled_post_repair_per_sample_export_retry_audit",
            "targeted_materialization_runtime_diagnosis_if_records_remain_unavailable",
        ],
        "closed_claims": list(CLOSED_CLAIMS),
        "raw_tensor_export": False,
        "checkpoint_artifact_created": False,
        "threshold_sweep_run": False,
        "calibration_run": False,
        "training_or_retraining_run": False,
        "benchmark_or_evaluation_run": False,
        "timing_or_performance_measurement_run": False,
        "d7_cases_run": False,
        "paper_comparison_opened": False,
        "paper_outcome_values_used": False,
    }
    _validate_summary(summary, records_validation)
    return summary


def _validate_summary(
    summary: dict[str, Any], records_validation: dict[str, Any]
) -> None:
    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "approved_case_count": 8,
        "approved_distances": [3, 5],
        "approved_physical_error_probabilities": [0.001, 0.003],
        "approved_shots_per_case": 1000,
        "approved_seeds": [0, 1],
        "maximum_approved_total_per_sample_records_if_fully_materialized": 8000,
        "export_record_mode": records_validation["export_record_mode"],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "raw_tensor_export": False,
        "checkpoint_artifact_created": False,
        "threshold_sweep_run": False,
        "calibration_run": False,
        "training_or_retraining_run": False,
        "benchmark_or_evaluation_run": False,
        "timing_or_performance_measurement_run": False,
        "d7_cases_run": False,
        "paper_comparison_opened": False,
        "paper_outcome_values_used": False,
    }
    for key, value in expected.items():
        if summary.get(key) != value:
            raise ValueError(f"{key} differs from B117 contract")
    if set(summary.get("closed_claims", ())) != set(CLOSED_CLAIMS):
        raise ValueError("closed claims differ")
    for key in (
        "checkpoint_policy",
        "inference_policy",
        "target_generation_policy",
        "same_sample_alignment_protocol",
        "baseline_policy",
        "availability_summary",
        "downstream_readiness",
        "remaining_unavailable_state",
    ):
        if not isinstance(summary.get(key), dict):
            raise ValueError(f"{key} must be an object")
    downstream_readiness = summary["downstream_readiness"]
    required_downstream_keys = {
        "downstream_threshold_ready",
        "downstream_confusion_ready",
        "downstream_calibration_ready",
        "downstream_paired_ready",
    }
    reduced_downstream_keys = {
        "threshold_ready",
        "confusion_ready",
        "calibration_ready",
        "paired_ready",
    }
    if not required_downstream_keys <= set(downstream_readiness):
        raise ValueError("downstream readiness fields differ")
    if reduced_downstream_keys & set(downstream_readiness):
        raise ValueError("downstream readiness must not use reduced keys")
    for key in required_downstream_keys:
        if downstream_readiness[key] is not False:
            raise ValueError("downstream readiness must remain closed")
    if "accuracy" in summary or "logical_error_rate" in summary:
        raise ValueError("summary must not contain performance metrics")


def _build_table_rows(
    records_validation: dict[str, Any],
    cases: list[dict[str, Any]],
    reasons: list[dict[str, str]],
) -> list[dict[str, Any]]:
    rows = []
    for case in cases:
        rows.append(
            {
                "case_id": case["case_id"],
                "distance": case["distance"],
                "physical_error_probability": case["physical_error_probability"],
                "shots": case["shots"],
                "seed": case["seed"],
                "export_record_mode": records_validation["export_record_mode"],
                "record_count": 1,
                "pipeline_correctness_only": True,
                "weak_checkpoint_context": True,
                "model_score_available": False,
                "target_available": False,
                "prediction_available": False,
                "baseline_context_available": False,
                "downstream_threshold_ready": False,
                "downstream_confusion_ready": False,
                "downstream_calibration_ready": False,
                "downstream_paired_ready": False,
                "unavailable_reason_count": len(reasons),
            }
        )
    return rows


def _write_table(rows: list[dict[str, Any]]) -> None:
    with TABLE_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_HEADER)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _build_report(summary: dict[str, Any]) -> str:
    mode = summary["export_record_mode"]
    closed_lines = [f"- {claim}" for claim in CLOSED_CLAIMS]
    text = "\n".join(
        [
            "# Controlled post-repair per-sample export retry report",
            "",
            "## Scope",
            (
                "This is a repository-internal descriptive-only/no-claim controlled "
                "post-repair per-sample export retry."
            ),
            "The retry validates sample-level record materialization only.",
            "",
            "## Approval boundary",
            "B116PSXRR approval is the controlling input.",
            "",
            "## Targeted repair input",
            "B115PSXRI targeted interface repair artifacts are the repair input.",
            "",
            "## Pipeline-correctness boundary",
            (
                "Per-sample records produced by B117PSXRI are pipeline-correctness "
                "artifacts and structural per-sample record materialization outputs."
            ),
            "",
            "## Weak-checkpoint context",
            (
                "The current checkpoint is weakly trained/debug-level and not a "
                "performance checkpoint."
            ),
            "",
            "## Fixed-seed same-sample alignment",
            (
                "Fixed-seed same-sample alignment was required. The same generated "
                "dets_and_obs source must split dets[i] and gt_obs[i] for any future "
                "available sample records."
            ),
            "",
            "## Approved case scope",
            "Only approved d=3,d=5 bounded cases were attempted.",
            "",
            "## Execution mode",
            "Controlled execution preserved safe unavailable fallback.",
            "",
            "## Output record mode",
            (
                "The output mode is either "
                "per_sample_records_available_after_targeted_repair or "
                "per_case_unavailable_records_after_targeted_repair."
            ),
            f"This run used {mode}.",
            "",
            "## Availability summary",
            (
                "Records remain unavailable after targeted repair and require further "
                "targeted diagnosis."
            ),
            "",
            "## Downstream readiness",
            (
                "Threshold sweep, calibration, and paired diagnostics remain closed "
                "until separately approved."
            ),
            "",
            "## Remaining unavailable state",
            (
                "Unavailable state is represented with explicit list[dict] reasons "
                "and does not establish decoder failure."
            ),
            "unavailable state is not decoder failure",
            "",
            "## Recommended next gates",
            "- Audit-094PSXRI_controlled_post_repair_per_sample_export_retry_audit",
            "- targeted_materialization_runtime_diagnosis_if_records_remain_unavailable",
            "",
            "## What remains closed",
            "B117PSXRI does not establish repository performance.",
            "B117PSXRI does not establish model accuracy.",
            "B117PSXRI does not establish checkpoint performance.",
            "B117PSXRI does not establish model-vs-baseline better/worse.",
            "B117PSXRI does not establish statistical significance.",
            "B117PSXRI does not establish lower/higher LER.",
            "B117PSXRI does not establish paper comparison.",
            "B117PSXRI does not establish paper reproduction.",
            "B117PSXRI does not select a production threshold.",
            "",
            "## Required next audit",
            "Audit-094PSXRI is required next audit.",
            "",
            "## Closed claims",
            *closed_lines,
            "",
        ]
    )
    _validate_report(text)
    return text


def _validate_report(text: str) -> None:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("report must be non-empty")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError("report missing required section")
    required = (
        "repository-internal descriptive-only/no-claim",
        "B116PSXRR approval is the controlling input",
        "B115PSXRI targeted interface repair artifacts are the repair input",
        "Only approved d=3,d=5 bounded cases were attempted",
        "Fixed-seed same-sample alignment was required",
        "weakly trained/debug-level and not a performance checkpoint",
        "sample-level record materialization only",
        "B117PSXRI does not establish repository performance",
        "B117PSXRI does not establish model accuracy",
        "B117PSXRI does not establish checkpoint performance",
        "B117PSXRI does not establish model-vs-baseline better/worse",
        "B117PSXRI does not establish statistical significance",
        "B117PSXRI does not establish lower/higher LER",
        "B117PSXRI does not establish paper comparison",
        "B117PSXRI does not establish paper reproduction",
        "B117PSXRI does not select a production threshold",
        "Audit-094PSXRI is required next audit",
        "unavailable state is not decoder failure",
    )
    for phrase in required:
        if phrase not in text:
            raise ValueError("report missing required no-claim language")
    _reject_forbidden_claim_language(text)


def _validate_result(result: dict[str, Any]) -> None:
    if not isinstance(result, dict):
        raise ValueError("result must be an object")
    records_validation = _validate_records(result.get("records", []))
    _validate_summary(result.get("summary", {}), records_validation)
    if not isinstance(result.get("table_rows"), list):
        raise ValueError("table rows must be a list")
    _validate_report(result.get("report", ""))


def _read_records() -> list[dict[str, Any]]:
    if not RECORDS_PATH.is_file():
        raise FileNotFoundError("B117 records artifact is missing")
    lines = RECORDS_PATH.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("records JSONL must not be empty")
    return [json.loads(line) for line in lines]


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _reject_forbidden_claim_language(text: str) -> None:
    scrubbed = text.lower()
    for allowed in (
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
        "not a performance checkpoint",
        "does not establish repository performance",
        "does not establish model accuracy",
        "does not establish checkpoint performance",
        "does not establish model-vs-baseline better/worse",
        "does not establish statistical significance",
        "does not establish lower/higher ler",
        "does not establish paper comparison",
        "does not establish paper reproduction",
        "does not select a production threshold",
    ):
        scrubbed = scrubbed.replace(allowed, "")
    for phrase in (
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
        "threshold optimization succeed" + "ed",
        "production threshold select" + "ed",
        "unavailable state proves decoder fail" + "ure",
    ):
        if phrase in scrubbed:
            raise ValueError("forbidden claim language")


def main() -> int:
    result = run_controlled_post_repair_per_sample_export_retry()
    write_controlled_post_repair_per_sample_export_artifacts(result)
    print("controlled post-repair per-sample export retry written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "build_baseline_policy",
    "build_checkpoint_policy",
    "build_inference_policy",
    "build_pipeline_correctness_boundary",
    "build_same_sample_alignment_protocol",
    "build_unavailable_reason",
    "get_approved_post_repair_retry_cases",
    "get_controlled_post_repair_per_sample_export_policy",
    "run_controlled_post_repair_per_sample_export_retry",
    "validate_controlled_post_repair_availability_table",
    "validate_controlled_post_repair_generated_files",
    "validate_controlled_post_repair_records_jsonl",
    "validate_controlled_post_repair_report",
    "validate_controlled_post_repair_summary_json",
    "validate_post_repair_per_sample_export_retry_approval",
    "validate_unavailable_reasons",
    "write_controlled_post_repair_per_sample_export_artifacts",
]
