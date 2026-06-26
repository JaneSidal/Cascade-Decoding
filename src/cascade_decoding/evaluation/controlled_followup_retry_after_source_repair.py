"""Controlled B123PSXRI follow-up retry after source repair execution."""

import csv
from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_followup_retry_after_source_repair_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b123psxri_followup_retry_after_source_repair_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b122psxrr_followup_retry_after_source_repair_approval_gate"
)
SOURCE_APPROVAL_COMMIT: Final[str] = "6cfbadbe9885351ab9662f9535ab6e9dae2b00a7"
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b121psxri_followup_source_repair_implementation"
)
SOURCE_REPAIR_COMMIT: Final[str] = "5f5095890f5b65e50112a455d9f796c5c5189e25"
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-098PSXRI"
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution"
)
SOURCE_DIAGNOSIS_AUDIT: Final[str] = "Audit-096PSXDI-R2"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
RECORD_MODE_AVAILABLE: Final[str] = (
    "per_sample_records_available_after_followup_source_repair"
)
RECORD_MODE_UNAVAILABLE: Final[str] = (
    "per_case_unavailable_records_after_followup_source_repair"
)
REFERENCE_THRESHOLD: Final[float] = 0.5
THRESHOLD_POLICY_SCOPE: Final[str] = (
    "diagnostic_reference_only_not_production_selection"
)

RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_retry_after_source_repair_records.jsonl"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_retry_after_source_repair_summary.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/followup_retry_after_source_repair_availability_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/followup_retry_after_source_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    RECORDS_PATH,
    SUMMARY_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
APPROVED_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
APPROVED_READ_ONLY_INPUTS: Final[tuple[Path, ...]] = (
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_followup_source_repair_after_unavailable_diagnosis.json"
    ),
    Path("artifacts/reports/followup_source_repair_after_unavailable_diagnosis_report.md"),
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_post_repair_per_sample_export_unavailable_diagnosis.json"
    ),
    Path("artifacts/tables/post_repair_per_sample_export_unavailable_reason_table.csv"),
    Path(
        "artifacts/reports/"
        "post_repair_per_sample_export_unavailable_diagnosis_report.md"
    ),
    Path("artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json"),
    Path("artifacts/tables/post_repair_per_sample_export_availability_table.csv"),
    Path("artifacts/reports/post_repair_per_sample_export_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json"),
    Path("artifacts/reports/targeted_interface_repair_report.md"),
)
SOURCE_REPAIR_ARTIFACTS: Final[tuple[Path, ...]] = APPROVED_READ_ONLY_INPUTS[:2]
SOURCE_DIAGNOSIS_ARTIFACTS: Final[tuple[Path, ...]] = APPROVED_READ_ONLY_INPUTS[2:5]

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
    "source_repair_context",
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
    "attempted_after_followup_source_repair",
    "pipeline_correctness_only",
    "weak_checkpoint_context",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_field_reasons",
    "next_debug_recommendation",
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
    "# Controlled follow-up retry after source repair report",
    "## Scope",
    "## Approval boundary",
    "## Source repair input",
    "## Source diagnosis input",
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
FORBIDDEN_TABLE_COLUMNS: Final[set[str]] = {
    "threshold_ready",
    "confusion_ready",
    "calibration_ready",
    "paired_ready",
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


@dataclass(frozen=True)
class ApprovedCase:
    """Approved bounded B123PSXRI case."""

    case_id: str
    distance: int
    physical_error_probability: float
    shots: int
    seed: int

    def as_dict(self) -> dict[str, int | float | str]:
        """Return a plain serializable case record."""

        return {
            "case_id": self.case_id,
            "distance": self.distance,
            "physical_error_probability": self.physical_error_probability,
            "shots": self.shots,
            "seed": self.seed,
        }


def get_controlled_followup_retry_after_source_repair_policy() -> dict[str, Any]:
    """Return fixed B123PSXRI policy metadata without artifact I/O."""

    approval = validate_followup_retry_after_source_repair_approval()
    return {
        "schema_version": "controlled_followup_retry_after_source_repair_policy_v0",
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": approval["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "approved_cases": get_approved_followup_retry_cases(),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def validate_followup_retry_after_source_repair_approval() -> dict[str, Any]:
    """Validate B122PSXRR approval metadata and return it."""

    from cascade_decoding.evaluation.followup_retry_after_source_repair_approval import (
        get_followup_retry_after_source_repair_approval_metadata,
        validate_followup_retry_after_source_repair_approval_metadata,
    )

    metadata = get_followup_retry_after_source_repair_approval_metadata()
    validate_followup_retry_after_source_repair_approval_metadata(metadata)
    expected = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "future_execution_policy": ARTIFACT_POLICY,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "expected_future_artifact_inventory": 93,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"{key} differs from B122PSXRR approval")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("unexpected generated artifact paths")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in APPROVED_READ_ONLY_INPUTS
    ]:
        raise ValueError("unexpected approved read-only inputs")
    return metadata


def validate_source_repair_artifacts() -> dict[str, Any]:
    """Validate B121 source repair artifacts before controlled execution."""

    for path in SOURCE_REPAIR_ARTIFACTS:
        if not path.is_file() or path.is_symlink():
            raise FileNotFoundError("B121 source repair artifact is missing")
    repair = json.loads(SOURCE_REPAIR_ARTIFACTS[0].read_text(encoding="utf-8"))
    if repair.get("artifact_policy") != SOURCE_REPAIR_POLICY:
        raise ValueError("unexpected B121 source repair artifact policy")
    if repair.get("source_diagnosis_policy") != SOURCE_DIAGNOSIS_POLICY:
        raise ValueError("unexpected B121 source diagnosis policy")
    if repair.get("source_diagnosis_audit") != SOURCE_DIAGNOSIS_AUDIT:
        raise ValueError("unexpected B121 source diagnosis audit")
    return {
        "source_repair_policy": repair["artifact_policy"],
        "source_repair_artifacts_present": True,
    }


def validate_source_diagnosis_artifacts() -> dict[str, Any]:
    """Validate B119 diagnosis artifacts before controlled execution."""

    for path in SOURCE_DIAGNOSIS_ARTIFACTS:
        if not path.is_file() or path.is_symlink():
            raise FileNotFoundError("B119 source diagnosis artifact is missing")
    diagnosis = json.loads(SOURCE_DIAGNOSIS_ARTIFACTS[0].read_text(encoding="utf-8"))
    if diagnosis.get("artifact_policy") != SOURCE_DIAGNOSIS_POLICY:
        raise ValueError("unexpected B119 diagnosis artifact policy")
    return {
        "source_diagnosis_policy": diagnosis["artifact_policy"],
        "source_diagnosis_artifacts_present": True,
    }


def get_approved_followup_retry_cases() -> list[dict[str, Any]]:
    """Return the exact approved B123PSXRI case scope."""

    cases = [
        ApprovedCase("d3_p001_shots1000_seed0", 3, 0.001, 1000, 0),
        ApprovedCase("d3_p001_shots1000_seed1", 3, 0.001, 1000, 1),
        ApprovedCase("d3_p003_shots1000_seed0", 3, 0.003, 1000, 0),
        ApprovedCase("d3_p003_shots1000_seed1", 3, 0.003, 1000, 1),
        ApprovedCase("d5_p001_shots1000_seed0", 5, 0.001, 1000, 0),
        ApprovedCase("d5_p001_shots1000_seed1", 5, 0.001, 1000, 1),
        ApprovedCase("d5_p003_shots1000_seed0", 5, 0.003, 1000, 0),
        ApprovedCase("d5_p003_shots1000_seed1", 5, 0.003, 1000, 1),
    ]
    result = [case.as_dict() for case in cases]
    _validate_cases(result)
    return result


def build_pipeline_correctness_boundary() -> dict[str, Any]:
    """Return the B123 pipeline-correctness and weak-checkpoint boundary."""

    return {
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "current_checkpoint_context": "weakly_trained_debug_level",
        "current_checkpoint_role": "not_a_performance_checkpoint",
        "retry_goal": "followup_sample_level_record_materialization_after_source_repair",
        "structural_export_values_only": True,
        "logits_probabilities_interpretation": (
            "structural_export_values_not_accuracy_evidence"
        ),
        "model_accuracy_evidence": False,
        "decoder_performance_claim": "closed",
        "checkpoint_performance_claim": "closed",
        "lower_higher_ler_claim": "closed",
        "model_vs_baseline_better_worse_claim": "closed",
        "paper_comparison_claim": "closed",
        "paper_reproduction_claim": "closed",
    }


def build_same_sample_alignment_protocol() -> dict[str, Any]:
    """Return the fixed-seed same-sample alignment protocol."""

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
        "independent_resampling": "forbidden",
        "cross_sample_comparison": "forbidden",
        "baseline_context_requires_same_sample_alignment": True,
        "baseline_context_unavailable_if_alignment_not_guaranteed": True,
    }


def build_checkpoint_policy() -> dict[str, Any]:
    """Return checkpoint handling status for this controlled execution."""

    checkpoint_present = APPROVED_CHECKPOINT_PATH.is_file()
    return {
        "approved_checkpoint_path": str(APPROVED_CHECKPOINT_PATH),
        "prohibited_checkpoint_path": str(OPTIONAL_DEBUG_CHECKPOINT_PATH),
        "checkpoint_presence_checked": True,
        "checkpoint_present": checkpoint_present,
        "checkpoint_loaded": False,
        "checkpoint_deserialized": False,
        "checkpoint_artifact_created": False,
        "optional_debug_checkpoint_used": False,
        "checkpoint_materialization_status": (
            "not_loaded_because_safe_followup_model_binding_was_not_available"
        ),
        "checkpoint_performance_claim": "closed",
    }


def build_inference_policy() -> dict[str, Any]:
    """Return controlled inference status for this execution."""

    return {
        "model_inference_executed": False,
        "model_behavior_modified": False,
        "torch_execution_run": False,
        "stim_execution_run": False,
        "pymatching_execution_run": False,
        "raw_tensor_export": False,
        "full_raw_syndrome_tensor_export": False,
        "materialization_status": (
            "unavailable_because_followup_score_prediction_materializer_was_not_safe"
        ),
    }


def build_baseline_policy() -> dict[str, Any]:
    """Return same-sample baseline status for this controlled execution."""

    return {
        "pymatching_executed": False,
        "baseline_context_available": False,
        "baseline_values_invented": False,
        "same_sample_alignment_required": True,
        "independent_baseline_resampling": "forbidden",
        "materialization_status": (
            "unavailable_because_same_sample_baseline_context_was_not_materialized"
        ),
    }


def build_source_repair_context() -> dict[str, Any]:
    """Return the B121/B119 source context for B123 records and summary."""

    return {
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "attempted_after_followup_source_repair": True,
        "unavailable_fallback_preserved": True,
        "same_sample_alignment_preservation_recorded": True,
        "downstream_readiness_long_key_schema_preserved": True,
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


def run_controlled_followup_retry_after_source_repair() -> dict[str, Any]:
    """Run the controlled B123 retry and return in-memory artifacts."""

    metadata = validate_followup_retry_after_source_repair_approval()
    validate_source_repair_artifacts()
    validate_source_diagnosis_artifacts()
    _validate_read_only_inputs(metadata)
    _validate_future_artifacts_absent()
    cases = get_approved_followup_retry_cases()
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


def write_controlled_followup_retry_after_source_repair_artifacts(
    result: dict[str, Any],
) -> dict[str, Any]:
    """Write and validate the four approved B123PSXRI artifacts."""

    _validate_result(result)
    for path in GENERATED_ARTIFACT_PATHS:
        path.parent.mkdir(parents=True, exist_ok=True)
    with RECORDS_PATH.open("w", encoding="utf-8") as handle:
        for record in result["records"]:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
    SUMMARY_PATH.write_text(
        json.dumps(result["summary"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    _write_table(result["table_rows"])
    REPORT_PATH.write_text(result["report"], encoding="utf-8")
    validate_controlled_followup_retry_generated_files()
    return result["summary"]


def validate_followup_retry_records_jsonl() -> None:
    """Validate the B123 records JSONL artifact."""

    records = _read_records()
    _validate_records(records)


def validate_followup_retry_summary_json() -> None:
    """Validate the B123 summary JSON artifact."""

    if not SUMMARY_PATH.is_file():
        raise FileNotFoundError("B123 summary artifact is missing")
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    _validate_summary(summary, _validate_records(_read_records()))


def validate_followup_retry_availability_table() -> None:
    """Validate the B123 availability table artifact."""

    if not TABLE_PATH.is_file():
        raise FileNotFoundError("B123 availability table is missing")
    with TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows or tuple(rows[0].keys()) != CSV_HEADER:
        raise ValueError("unexpected availability table header")
    if len(rows) != 8:
        raise ValueError("availability table must have one row per case")
    if FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys()):
        raise ValueError("availability table contains forbidden columns")
    for row in rows:
        if row["export_record_mode"] not in {RECORD_MODE_AVAILABLE, RECORD_MODE_UNAVAILABLE}:
            raise ValueError("unexpected table record mode")
        if row["export_record_mode"] == RECORD_MODE_UNAVAILABLE:
            if row["record_count"] != "1":
                raise ValueError("unavailable mode table row count must be one")


def validate_followup_retry_report() -> None:
    """Validate the B123 report artifact."""

    if not REPORT_PATH.is_file():
        raise FileNotFoundError("B123 report artifact is missing")
    _validate_report(REPORT_PATH.read_text(encoding="utf-8"))


def validate_controlled_followup_retry_generated_files() -> None:
    """Validate all generated B123 artifacts."""

    for path in GENERATED_ARTIFACT_PATHS:
        if not path.is_file() or path.is_symlink():
            raise FileNotFoundError("B123 artifact is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    validate_followup_retry_records_jsonl()
    validate_followup_retry_summary_json()
    validate_followup_retry_availability_table()
    validate_followup_retry_report()
    if _artifact_inventory_count() != 93:
        raise ValueError("unexpected artifact inventory count")


def _validate_read_only_inputs(metadata: dict[str, Any]) -> None:
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in APPROVED_READ_ONLY_INPUTS
    ]:
        raise ValueError("approved input list differs")
    for path in APPROVED_READ_ONLY_INPUTS:
        if not path.is_file() or path.is_symlink():
            raise FileNotFoundError("approved read-only artifact input is missing")
    prior_summary = json.loads(APPROVED_READ_ONLY_INPUTS[6].read_text(encoding="utf-8"))
    if prior_summary.get("export_record_mode") != (
        "per_case_unavailable_records_after_targeted_repair"
    ):
        raise ValueError("unexpected prior retry mode")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")


def _validate_future_artifacts_absent() -> None:
    existing = [path for path in GENERATED_ARTIFACT_PATHS if path.exists()]
    if existing:
        raise FileExistsError("B123 artifacts already exist")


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
            "target_gt_obs_materialization_not_safely_completed_after_followup_repair",
            "gt_obs_if_available",
            "fixed_seed_same_sample_generation_was_not_materialized_in_safe_runtime",
        ),
        build_unavailable_reason(
            "model_score_materialization_not_safely_completed_after_followup_repair",
            "model_probability_if_available",
            "approved_followup_model_score_materializer_was_not_safely_available",
        ),
        build_unavailable_reason(
            "prediction_materialization_not_safely_completed_after_followup_repair",
            "model_prediction_if_available",
            "prediction_requires_available_model_score_and_target",
        ),
        build_unavailable_reason(
            "same_sample_baseline_context_not_safely_completed_after_followup_repair",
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
        "attempted_after_followup_source_repair": True,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "model_score_available": False,
        "target_available": False,
        "prediction_available": False,
        "baseline_context_available": False,
        "unavailable_field_reasons": [dict(reason) for reason in reasons],
        "next_debug_recommendation": (
            "targeted_followup_materialization_runtime_diagnosis"
        ),
    }


def _validate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    if not records:
        raise ValueError("records must not be empty")
    modes = {record.get("export_record_mode") for record in records}
    if modes not in ({RECORD_MODE_AVAILABLE}, {RECORD_MODE_UNAVAILABLE}):
        raise ValueError("records must use exactly one approved mode")
    mode = next(iter(modes))
    required = PER_SAMPLE_FIELDS if mode == RECORD_MODE_AVAILABLE else PER_CASE_UNAVAILABLE_FIELDS
    if mode == RECORD_MODE_AVAILABLE and len(records) != 8000:
        raise ValueError("available mode must contain 8000 records")
    if mode == RECORD_MODE_UNAVAILABLE and len(records) != 8:
        raise ValueError("unavailable mode must contain 8 records")
    case_ids = {case["case_id"] for case in get_approved_followup_retry_cases()}
    if {record["case_id"] for record in records} != case_ids:
        raise ValueError("records must cover exactly approved cases")
    for record in records:
        if [field for field in required if field not in record]:
            raise ValueError("record missing required fields")
        validate_unavailable_reasons(record["unavailable_field_reasons"])
        if mode == RECORD_MODE_UNAVAILABLE:
            if record["attempted_after_followup_source_repair"] is not True:
                raise ValueError("follow-up retry attempt must be recorded")
            for key in (
                "model_score_available",
                "target_available",
                "prediction_available",
                "baseline_context_available",
            ):
                if record[key] is not False:
                    raise ValueError("unavailable record must not invent availability")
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
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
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
        "source_repair_context": build_source_repair_context(),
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
            "next_debug_recommendation": (
                "targeted_followup_materialization_runtime_diagnosis"
            ),
        },
        "recommended_next_gates": [
            "Audit-100PSXRI_controlled_followup_retry_after_source_repair_audit",
            "targeted_followup_materialization_runtime_diagnosis_if_records_remain_unavailable",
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
        "threshold_policy_scope": THRESHOLD_POLICY_SCOPE,
        "threshold_optimization_success_claim": "closed",
        "production_threshold_selection_claim": "closed",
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
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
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
        "threshold_policy_scope": THRESHOLD_POLICY_SCOPE,
        "threshold_optimization_success_claim": "closed",
        "production_threshold_selection_claim": "closed",
    }
    for key, value in expected.items():
        if summary.get(key) != value:
            raise ValueError(f"{key} differs from B123 contract")
    for key in (
        "checkpoint_policy",
        "inference_policy",
        "target_generation_policy",
        "same_sample_alignment_protocol",
        "source_repair_context",
        "baseline_policy",
        "availability_summary",
        "downstream_readiness",
        "remaining_unavailable_state",
    ):
        if not isinstance(summary.get(key), dict):
            raise ValueError(f"{key} must be an object")
    if set(summary.get("closed_claims", ())) != set(CLOSED_CLAIMS):
        raise ValueError("closed claims differ")
    downstream = summary["downstream_readiness"]
    if set(DOWNSTREAM_LONG_KEYS) - set(downstream):
        raise ValueError("downstream readiness fields differ")
    if {"threshold_ready", "confusion_ready", "calibration_ready", "paired_ready"} & set(
        downstream
    ):
        raise ValueError("downstream readiness must not use reduced keys")
    for key in DOWNSTREAM_LONG_KEYS:
        if downstream[key] is not False:
            raise ValueError("downstream readiness must remain closed")
    forbidden_metric_keys = {
        "accuracy",
        "precision",
        "recall",
        "f1",
        "failure_fraction",
        "logical_error_rate",
    }
    if forbidden_metric_keys & set(summary):
        raise ValueError("summary must not contain performance metrics")


def _build_table_rows(
    records_validation: dict[str, Any],
    cases: list[dict[str, Any]],
    reasons: list[dict[str, str]],
) -> list[dict[str, Any]]:
    return [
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
        for case in cases
    ]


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
            "# Controlled follow-up retry after source repair report",
            "",
            "## Scope",
            (
                "This is a repository-internal descriptive-only/no-claim scope "
                "controlled follow-up retry after source repair."
            ),
            "The retry validates sample-level record materialization only.",
            "",
            "## Approval boundary",
            "B122PSXRR approval is the controlling input.",
            "",
            "## Source repair input",
            "B121PSXRI follow-up source repair artifacts are the repair input.",
            "",
            "## Source diagnosis input",
            "B119PSXDI diagnosis artifacts are the diagnosis input.",
            "",
            "## Pipeline-correctness boundary",
            (
                "B123PSXRI is testing follow-up sample-level record materialization "
                "after source repair."
            ),
            (
                "Per-sample records produced by B123PSXRI are pipeline-correctness "
                "artifacts and structural per-sample record materialization outputs."
            ),
            (
                "Logits/probabilities produced by B123PSXRI are structural export "
                "values, not model accuracy evidence."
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
                "dets_and_obs source must split dets[i] and gt_obs[i] for any "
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
                "per_sample_records_available_after_followup_source_repair or "
                "per_case_unavailable_records_after_followup_source_repair."
            ),
            f"This run used {mode}.",
            "",
            "## Availability summary",
            (
                "Records remain unavailable after follow-up source repair and "
                "require further targeted diagnosis."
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
            "- Audit-100PSXRI_controlled_followup_retry_after_source_repair_audit",
            "- targeted_followup_materialization_runtime_diagnosis_if_records_remain_unavailable",
            "",
            "## What remains closed",
            "B123PSXRI does not establish repository performance.",
            "B123PSXRI does not establish model accuracy.",
            "B123PSXRI does not establish checkpoint performance.",
            "B123PSXRI does not establish model-vs-baseline better/worse.",
            "B123PSXRI does not establish statistical significance.",
            "B123PSXRI does not establish lower/higher LER.",
            "B123PSXRI does not establish paper comparison.",
            "B123PSXRI does not establish paper reproduction.",
            "B123PSXRI does not select a production threshold.",
            "",
            "## Required next audit",
            "Audit-100PSXRI is required next audit after B123PSXRI.",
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
        "repository-internal descriptive-only/no-claim scope",
        "B122PSXRR approval is the controlling input",
        "B121PSXRI follow-up source repair artifacts are the repair input",
        "B119PSXDI diagnosis artifacts are the diagnosis input",
        "Only approved d=3,d=5 bounded cases were attempted",
        "Fixed-seed same-sample alignment was required",
        "weakly trained/debug-level and not a performance checkpoint",
        "sample-level record materialization only",
        "B123PSXRI does not establish repository performance",
        "B123PSXRI does not establish model accuracy",
        "B123PSXRI does not establish checkpoint performance",
        "B123PSXRI does not establish model-vs-baseline better/worse",
        "B123PSXRI does not establish statistical significance",
        "B123PSXRI does not establish lower/higher LER",
        "B123PSXRI does not establish paper comparison",
        "B123PSXRI does not establish paper reproduction",
        "B123PSXRI does not select a production threshold",
        "Audit-100PSXRI is required next audit after B123PSXRI",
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
        raise FileNotFoundError("B123 records artifact is missing")
    lines = RECORDS_PATH.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("records JSONL must not be empty")
    return [json.loads(line) for line in lines]


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _reject_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    forbidden = (
        "unavailable state proves decoder failure",
        "model outperforms baseline",
        "baseline outperforms model",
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
    for phrase in forbidden:
        if phrase in lowered:
            raise ValueError("forbidden claim language detected")
    for phrase in ("faster", "slower", "latency advantage", "throughput advantage"):
        if phrase in lowered:
            raise ValueError("forbidden timing claim language detected")


def _main() -> None:
    result = run_controlled_followup_retry_after_source_repair()
    write_controlled_followup_retry_after_source_repair_artifacts(result)
    print("controlled follow-up retry after source repair written")


if __name__ == "__main__":
    _main()


__all__ = [
    "build_baseline_policy",
    "build_checkpoint_policy",
    "build_inference_policy",
    "build_pipeline_correctness_boundary",
    "build_same_sample_alignment_protocol",
    "build_source_repair_context",
    "build_unavailable_reason",
    "get_approved_followup_retry_cases",
    "get_controlled_followup_retry_after_source_repair_policy",
    "run_controlled_followup_retry_after_source_repair",
    "validate_controlled_followup_retry_generated_files",
    "validate_followup_retry_after_source_repair_approval",
    "validate_followup_retry_availability_table",
    "validate_followup_retry_records_jsonl",
    "validate_followup_retry_report",
    "validate_followup_retry_summary_json",
    "validate_source_diagnosis_artifacts",
    "validate_source_repair_artifacts",
    "validate_unavailable_reasons",
    "write_controlled_followup_retry_after_source_repair_artifacts",
]
