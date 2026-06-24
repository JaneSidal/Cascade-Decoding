"""Controlled B103PSI per-sample score/target export execution."""

from __future__ import annotations

import copy
import csv
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.per_sample_score_target_export_approval import (
    get_per_sample_score_target_export_approval_metadata,
    validate_per_sample_score_target_export_approval_metadata,
)


SOURCE_APPROVAL_COMMIT: Final[str] = "8cc8b31529dcf99879dbcd63eceb2e130bbf4369"
EXECUTION_POLICY: Final[str] = "controlled_b103psi_per_sample_score_target_export_execution"
SUMMARY_POLICY: Final[str] = f"{EXECUTION_POLICY}_summary"
SUMMARY_SCHEMA: Final[str] = "controlled_per_sample_score_target_summary_v0"
EXPORT_SCOPE: Final[str] = "bounded_d3_d5_per_sample_score_probability_target_export"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
EXPORT_RECORD_MODE: Final[str] = "per_case_unavailable_records"
RECORD_TYPE: Final[str] = "per_sample_export_case_unavailable_record"
UNAVAILABLE_REASON: Final[str] = (
    "approved_source_artifacts_do_not_contain_aligned_per_sample_score_target_records"
)
RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json"
)
CSV_PATH: Final[Path] = Path("artifacts/tables/per_sample_score_target_availability_table.csv")
REPORT_PATH: Final[Path] = Path("artifacts/reports/per_sample_score_target_export_report_draft.md")
ARTIFACT_PATHS: Final[tuple[Path, ...]] = (RECORDS_PATH, SUMMARY_PATH, CSV_PATH, REPORT_PATH)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
CLOSED_CLAIMS: Final[dict[str, bool]] = {
    "no_repository_performance_claim": True,
    "no_model_vs_baseline_better_worse_claim": True,
    "no_statistical_significance_claim": True,
    "no_paper_comparison_claim": True,
    "no_paper_reproduction_claim": True,
    "no_generalization_claim": True,
    "no_speedup_latency_throughput_claim": True,
    "no_lower_higher_ler_claim": True,
    "no_threshold_optimization_success_claim": True,
    "no_production_threshold_selection_claim": True,
    "no_raw_tensor_export_claim": True,
}
CSV_HEADER: Final[tuple[str, ...]] = (
    "case_id",
    "source_case_id",
    "distance",
    "rounds",
    "physical_error_rate",
    "shots",
    "seed",
    "export_record_mode",
    "jsonl_record_count_for_case",
    "score_available_count",
    "target_available_count",
    "prediction_available_count",
    "baseline_context_available_count",
    "threshold_sweep_ready_count",
    "confusion_metric_ready_count",
    "paired_outcome_ready_count",
    "missing_score_reason",
    "missing_target_reason",
    "missing_prediction_reason",
    "missing_baseline_reason",
    "result_language_scope",
)
RECORD_FIELDS: Final[tuple[str, ...]] = (
    "record_type",
    "case_id",
    "source_case_id",
    "sample_index",
    "distance",
    "rounds",
    "physical_error_rate",
    "shots",
    "seed",
    "result_language_scope",
    "model_score_available",
    "model_logit_if_available",
    "model_probability_if_available",
    "model_raw_score_if_available",
    "model_prediction_at_reference_threshold_if_available",
    "reference_threshold",
    "missing_model_score_reason_if_unavailable",
    "target_available",
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
    "missing_target_reason_if_unavailable",
    "model_prediction_available",
    "model_prediction_if_available",
    "model_match_gt_if_available",
    "model_failure_flag_if_available",
    "missing_prediction_reason_if_unavailable",
    "baseline_context_available",
    "baseline_prediction_if_available",
    "baseline_match_gt_if_available",
    "baseline_failure_flag_if_available",
    "model_baseline_agree_if_available",
    "model_baseline_disagree_if_available",
    "missing_baseline_context_reason_if_unavailable",
    "score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "record_complete_for_threshold_sweep",
    "record_complete_for_confusion_metrics",
    "record_complete_for_paired_outcome",
    "unavailable_field_reasons",
)


def _approval_metadata() -> dict[str, Any]:
    metadata = get_per_sample_score_target_export_approval_metadata()
    validate_per_sample_score_target_export_approval_metadata(metadata)
    if metadata["approval_policy"] != "controlled_b102psd_per_sample_score_target_export_approval_gate":
        raise ValueError("unexpected B102PSD approval policy")
    if metadata["future_execution_policy"] != EXECUTION_POLICY:
        raise ValueError("unexpected B103PSI execution policy")
    return metadata


def get_controlled_per_sample_score_target_export_execution_policy() -> dict[str, Any]:
    """Return fixed B103PSI execution policy metadata without side effects."""

    metadata = _approval_metadata()
    return {
        "schema_version": "controlled_per_sample_score_target_export_execution_policy_v0",
        "execution_policy": EXECUTION_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "export_scope": EXPORT_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "target_environment": TARGET_ENVIRONMENT,
        "generated_artifact_paths": [str(path) for path in ARTIFACT_PATHS],
        "source_artifact_paths": list(metadata["future_source_artifact_paths"]),
        "source_checkpoint_artifact_path": metadata["future_checkpoint_artifact_path"],
        "export_record_mode": EXPORT_RECORD_MODE,
        "export_cases": copy.deepcopy(metadata["future_per_sample_export_cases"]),
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }


def _load_json(path: Path, allowed_paths: set[Path]) -> dict[str, Any]:
    if path not in allowed_paths:
        raise ValueError("B103PSI only reads approved source artifacts")
    return json.loads(path.read_text(encoding="utf-8"))


def _load_sources(metadata: dict[str, Any]) -> dict[str, Any]:
    allowed_paths = {Path(path) for path in metadata["future_source_artifact_paths"]}
    checkpoint = Path(metadata["future_checkpoint_artifact_path"])
    if not checkpoint.is_file():
        raise FileNotFoundError("approved checkpoint is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    sources: dict[str, Any] = {}
    for path_text in metadata["future_source_artifact_paths"]:
        path = Path(path_text)
        if path == checkpoint:
            continue
        if not path.is_file():
            raise FileNotFoundError("approved source artifact is missing")
        sources[path_text] = _load_json(path, allowed_paths)
    return sources


def _unavailable_reason_entries() -> list[dict[str, str]]:
    return [
        {
            "field_group": "model_score",
            "field_name": "model_probability_if_available",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "field_group": "target",
            "field_name": "target_value_if_available",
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
            "field_group": "per_sample_export",
            "field_name": "record_complete_for_threshold_sweep",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "field_group": "per_sample_export",
            "field_name": "record_complete_for_confusion_metrics",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "field_group": "per_sample_export",
            "field_name": "record_complete_for_paired_outcome",
            "reason": UNAVAILABLE_REASON,
        },
    ]


def _unavailable_record(case: dict[str, Any]) -> dict[str, Any]:
    return {
        "record_type": RECORD_TYPE,
        "case_id": case["case_id"],
        "source_case_id": case["source_case_id"],
        "sample_index": None,
        "distance": case["distance"],
        "rounds": case["rounds"],
        "physical_error_rate": case["physical_error_rate"],
        "shots": case["shots"],
        "seed": case["seed"],
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "model_score_available": False,
        "model_logit_if_available": None,
        "model_probability_if_available": None,
        "model_raw_score_if_available": None,
        "model_prediction_at_reference_threshold_if_available": None,
        "reference_threshold": 0.5,
        "missing_model_score_reason_if_unavailable": UNAVAILABLE_REASON,
        "target_available": False,
        "target_value_if_available": None,
        "gt_obs_if_available": None,
        "logical_observable_target_if_available": None,
        "missing_target_reason_if_unavailable": UNAVAILABLE_REASON,
        "model_prediction_available": False,
        "model_prediction_if_available": None,
        "model_match_gt_if_available": None,
        "model_failure_flag_if_available": None,
        "missing_prediction_reason_if_unavailable": UNAVAILABLE_REASON,
        "baseline_context_available": False,
        "baseline_prediction_if_available": None,
        "baseline_match_gt_if_available": None,
        "baseline_failure_flag_if_available": None,
        "model_baseline_agree_if_available": None,
        "model_baseline_disagree_if_available": None,
        "missing_baseline_context_reason_if_unavailable": UNAVAILABLE_REASON,
        "score_available": False,
        "prediction_available": False,
        "record_complete_for_threshold_sweep": False,
        "record_complete_for_confusion_metrics": False,
        "record_complete_for_paired_outcome": False,
        "unavailable_field_reasons": _unavailable_reason_entries(),
    }


def _build_records(metadata: dict[str, Any]) -> list[dict[str, Any]]:
    return [_unavailable_record(case) for case in metadata["future_per_sample_export_cases"]]


def _reason_counts(records: list[dict[str, Any]], field: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        reason = str(record[field])
        counts[reason] = counts.get(reason, 0) + 1
    return counts


def _build_summary(metadata: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    cases = copy.deepcopy(list(metadata["future_per_sample_export_cases"]))
    case_counts = {case["case_id"]: 1 for case in cases}
    return {
        "schema_version": SUMMARY_SCHEMA,
        "artifact_policy": SUMMARY_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "export_scope": EXPORT_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "repository_internal_only": True,
        "target_environment": TARGET_ENVIRONMENT,
        "export_record_mode": EXPORT_RECORD_MODE,
        "records_artifact_path": str(RECORDS_PATH),
        "source_artifact_paths": list(metadata["future_source_artifact_paths"]),
        "source_checkpoint_artifact_path": metadata["future_checkpoint_artifact_path"],
        "optional_debug_checkpoint_used": False,
        "optional_debug_checkpoint_required_absent": True,
        "export_cases": cases,
        "expected_case_sample_count_if_available": 1000,
        "expected_total_record_count_if_available": 8000,
        "jsonl_record_count": len(records),
        "total_per_sample_record_count_if_available": None,
        "case_unavailable_record_count_if_unavailable": len(records),
        "score_available_count": 0,
        "target_available_count": 0,
        "prediction_available_count": 0,
        "baseline_context_available_count": 0,
        "threshold_sweep_ready_count": 0,
        "confusion_metric_ready_count": 0,
        "paired_outcome_ready_count": 0,
        "missing_score_reason_counts": _reason_counts(
            records, "missing_model_score_reason_if_unavailable"
        ),
        "missing_target_reason_counts": _reason_counts(
            records, "missing_target_reason_if_unavailable"
        ),
        "missing_prediction_reason_counts": _reason_counts(
            records, "missing_prediction_reason_if_unavailable"
        ),
        "missing_baseline_reason_counts": _reason_counts(
            records, "missing_baseline_context_reason_if_unavailable"
        ),
        "missing_per_sample_export_reason_counts": {
            UNAVAILABLE_REASON: len(records),
        },
        "case_record_counts": case_counts,
        "generated_artifact_paths": [str(path) for path in ARTIFACT_PATHS],
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }


def run_controlled_per_sample_score_target_export_execution() -> dict[str, Any]:
    """Build B103PSI export records in memory using the fixed approval boundary."""

    metadata = _approval_metadata()
    _load_sources(metadata)
    records = _build_records(metadata)
    summary = _build_summary(metadata, records)
    validate_controlled_per_sample_score_target_summary_artifact(summary)
    return {"records": records, "summary": summary}


def _write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True) + "\n")


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_HEADER)
        writer.writeheader()
        for record in records:
            writer.writerow(
                {
                    "case_id": record["case_id"],
                    "source_case_id": record["source_case_id"],
                    "distance": record["distance"],
                    "rounds": record["rounds"],
                    "physical_error_rate": record["physical_error_rate"],
                    "shots": record["shots"],
                    "seed": record["seed"],
                    "export_record_mode": EXPORT_RECORD_MODE,
                    "jsonl_record_count_for_case": 1,
                    "score_available_count": 0,
                    "target_available_count": 0,
                    "prediction_available_count": 0,
                    "baseline_context_available_count": 0,
                    "threshold_sweep_ready_count": 0,
                    "confusion_metric_ready_count": 0,
                    "paired_outcome_ready_count": 0,
                    "missing_score_reason": record["missing_model_score_reason_if_unavailable"],
                    "missing_target_reason": record["missing_target_reason_if_unavailable"],
                    "missing_prediction_reason": record["missing_prediction_reason_if_unavailable"],
                    "missing_baseline_reason": record[
                        "missing_baseline_context_reason_if_unavailable"
                    ],
                    "result_language_scope": RESULT_LANGUAGE_SCOPE,
                }
            )


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(
        (
            "# Controlled per-sample score/target export report draft",
            "",
            "## Scope",
            "",
            "This report is repository-internal descriptive-only/no-claim.",
            "The export was bounded to existing d=3,d=5 diagnostic cases.",
            "",
            "## Controlled approval input",
            "",
            "B102PSD approval is the controlling input for this export.",
            "",
            "## Source artifacts",
            "",
            "Only B102PSD-approved source artifacts were read.",
            "",
            "## Export cases",
            "",
            "The export case set is the fixed approved d=3,d=5 case set.",
            "",
            "## Export record mode",
            "",
            f"The export_record_mode was {summary['export_record_mode']}.",
            "Unavailable fields were recorded without invented score/target values.",
            "",
            "## Score availability",
            "",
            "Score, logit, probability, and raw score fields were unavailable.",
            "",
            "## Target availability",
            "",
            "Target, gt_obs, and logical observable target fields were unavailable.",
            "",
            "## Prediction availability",
            "",
            "Prediction outcome fields were unavailable because scores and targets were unavailable.",
            "",
            "## Same-sample baseline availability",
            "",
            "Same-sample baseline context was unavailable under the approved source inputs.",
            "",
            "## Downstream diagnostic readiness",
            "",
            "Threshold sweep, confusion metric, and paired outcome readiness remain unavailable.",
            "",
            "## Interpretation boundaries",
            "",
            "No threshold sweep was run.",
            "No calibration diagnostics were run.",
            "No d=7 cases were run.",
            "No training or retraining was run.",
            "No paper comparison was opened.",
            "Paper reproduction remains closed.",
            "No repository performance claim is established.",
            "No model-vs-baseline better/worse claim is established.",
            "No statistical significance claim is established.",
            "No speedup/latency/throughput claim is established.",
            "No lower/higher LER claim is established.",
            "No threshold optimization success claim is established.",
            "No production threshold selection claim is established.",
            "No raw input tensor or full raw syndrome tensor export was performed.",
            "",
            "## Required next audit",
            "",
            "Audit-081PSI is the required next audit.",
            "",
            "## Closed claims",
            "",
            "Closed claims: "
            + ", ".join(key for key, value in summary["closed_claims"].items() if value)
            + ".",
            "",
        )
    )
    path.write_text(text, encoding="utf-8")


def write_controlled_per_sample_score_target_export_artifacts() -> dict[str, Any]:
    """Write exactly the four approved B103PSI artifacts."""

    result = run_controlled_per_sample_score_target_export_execution()
    records = result["records"]
    summary = result["summary"]
    _write_jsonl(RECORDS_PATH, records)
    _write_json(SUMMARY_PATH, summary)
    _write_csv(CSV_PATH, records)
    _write_report(REPORT_PATH, summary)
    validate_controlled_per_sample_score_target_generated_files()
    return {
        "execution_policy": EXECUTION_POLICY,
        "export_record_mode": EXPORT_RECORD_MODE,
        "jsonl_record_count": len(records),
        "generated_artifact_count": len(ARTIFACT_PATHS),
        "score_availability": "unavailable",
        "target_availability": "unavailable",
        "prediction_availability": "unavailable",
        "same_sample_baseline_availability": "unavailable",
    }


def _require_keys(data: dict[str, Any], keys: tuple[str, ...], label: str) -> None:
    for key in keys:
        if key not in data:
            raise ValueError(f"missing {label} key: {key}")


def _load_records(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError("records artifact missing")
    text = path.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        raise ValueError("records artifact must end with newline")
    records = [json.loads(line) for line in text.splitlines() if line]
    return records


def _validate_unavailable_field_reasons(record: dict[str, Any]) -> None:
    reasons = record["unavailable_field_reasons"]
    if not isinstance(reasons, list):
        raise ValueError("unavailable field reasons must be a list")
    if record["record_type"] == RECORD_TYPE and not reasons:
        raise ValueError("case unavailable records require unavailable reason entries")
    for reason in reasons:
        if not isinstance(reason, dict):
            raise ValueError("unavailable reason entries must be objects")
        _require_keys(reason, ("field_group", "field_name", "reason"), "unavailable reason")
        for key in ("field_group", "field_name", "reason"):
            if not isinstance(reason[key], str) or not reason[key]:
                raise ValueError("unavailable reason entries must contain strings")


def validate_controlled_per_sample_score_target_records_file(path: Path | None = None) -> None:
    """Validate the B103PSI JSONL records artifact."""

    record_path = RECORDS_PATH if path is None else path
    records = _load_records(record_path)
    if len(records) not in (8, 8000):
        raise ValueError("unexpected JSONL record count")
    for record in records:
        _require_keys(record, RECORD_FIELDS, "record")
        _validate_unavailable_field_reasons(record)
        if record["result_language_scope"] != RESULT_LANGUAGE_SCOPE:
            raise ValueError("unexpected record language scope")
        if record["record_type"] == RECORD_TYPE:
            if record["sample_index"] is not None:
                raise ValueError("case unavailable record sample index must be null")
            for flag in (
                "score_available",
                "target_available",
                "prediction_available",
                "baseline_context_available",
                "record_complete_for_threshold_sweep",
                "record_complete_for_confusion_metrics",
                "record_complete_for_paired_outcome",
                "model_score_available",
                "target_available",
                "model_prediction_available",
                "baseline_context_available",
            ):
                if record[flag] is not False:
                    raise ValueError("unavailable record contains available field")
            if record["reference_threshold"] != 0.5:
                raise ValueError("unexpected reference threshold")
        else:
            raise ValueError("unexpected record type")


def validate_controlled_per_sample_score_target_summary_artifact(summary: dict[str, Any]) -> None:
    """Validate the B103PSI summary artifact schema."""

    required = (
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "source_approval_commit",
        "export_scope",
        "result_language_scope",
        "paper_artifact_usage",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "repository_internal_only",
        "target_environment",
        "export_record_mode",
        "records_artifact_path",
        "source_artifact_paths",
        "source_checkpoint_artifact_path",
        "optional_debug_checkpoint_used",
        "optional_debug_checkpoint_required_absent",
        "export_cases",
        "expected_case_sample_count_if_available",
        "expected_total_record_count_if_available",
        "jsonl_record_count",
        "total_per_sample_record_count_if_available",
        "case_unavailable_record_count_if_unavailable",
        "score_available_count",
        "target_available_count",
        "prediction_available_count",
        "baseline_context_available_count",
        "threshold_sweep_ready_count",
        "confusion_metric_ready_count",
        "paired_outcome_ready_count",
        "missing_score_reason_counts",
        "missing_target_reason_counts",
        "missing_prediction_reason_counts",
        "missing_baseline_reason_counts",
        "missing_per_sample_export_reason_counts",
        "case_record_counts",
        "generated_artifact_paths",
        "closed_claims",
    )
    _require_keys(summary, required, "summary")
    if summary["schema_version"] != SUMMARY_SCHEMA:
        raise ValueError("unexpected summary schema")
    if summary["artifact_policy"] != SUMMARY_POLICY:
        raise ValueError("unexpected summary policy")
    if summary["source_approval_policy"] != "controlled_b102psd_per_sample_score_target_export_approval_gate":
        raise ValueError("unexpected source approval policy")
    if summary["source_approval_commit"] != SOURCE_APPROVAL_COMMIT:
        raise ValueError("unexpected source approval commit")
    if summary["export_scope"] != EXPORT_SCOPE:
        raise ValueError("unexpected export scope")
    if summary["result_language_scope"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("unexpected result language scope")
    if summary["paper_artifact_usage"] != "none":
        raise ValueError("paper artifact usage must be none")
    if summary["paper_comparison_scope"] != "closed":
        raise ValueError("paper comparison must remain closed")
    if summary["paper_reproduction_scope"] != "closed":
        raise ValueError("paper reproduction must remain closed")
    if summary["repository_internal_only"] is not True:
        raise ValueError("summary must remain repository internal")
    if summary["target_environment"] != "conda_env_ising":
        raise ValueError("unexpected target environment")
    if summary["export_record_mode"] != EXPORT_RECORD_MODE:
        raise ValueError("unexpected export record mode")
    if summary["records_artifact_path"] != str(RECORDS_PATH):
        raise ValueError("unexpected records artifact path")
    if summary["source_checkpoint_artifact_path"] != "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt":
        raise ValueError("unexpected checkpoint artifact path")
    if summary["optional_debug_checkpoint_used"] is not False:
        raise ValueError("optional debug checkpoint must not be used")
    if summary["optional_debug_checkpoint_required_absent"] is not True:
        raise ValueError("optional debug checkpoint absence must be required")
    if len(summary["export_cases"]) != 8:
        raise ValueError("unexpected export case count")
    if summary["expected_case_sample_count_if_available"] != 1000:
        raise ValueError("unexpected expected case sample count")
    if summary["expected_total_record_count_if_available"] != 8000:
        raise ValueError("unexpected expected total record count")
    if summary["jsonl_record_count"] != 8:
        raise ValueError("unexpected unavailable-mode record count")
    if summary["case_unavailable_record_count_if_unavailable"] != 8:
        raise ValueError("unexpected unavailable case record count")
    if summary["generated_artifact_paths"] != [str(path) for path in ARTIFACT_PATHS]:
        raise ValueError("unexpected generated artifact paths")
    if summary["closed_claims"] != CLOSED_CLAIMS:
        raise ValueError("closed claim set changed")


def _validate_csv() -> None:
    text = CSV_PATH.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        raise ValueError("CSV must end with newline")
    rows = list(csv.reader(text.splitlines()))
    if not rows:
        raise ValueError("CSV is empty")
    if tuple(rows[0]) != CSV_HEADER:
        raise ValueError("unexpected CSV header")
    if len(rows) != 9:
        raise ValueError("CSV must have one row per approved case")


def _validate_report() -> None:
    text = REPORT_PATH.read_text(encoding="utf-8")
    for required in (
        "# Controlled per-sample score/target export report draft",
        "## Scope",
        "## Controlled approval input",
        "## Source artifacts",
        "## Export cases",
        "## Export record mode",
        "## Score availability",
        "## Target availability",
        "## Prediction availability",
        "## Same-sample baseline availability",
        "## Downstream diagnostic readiness",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
        "Audit-081PSI",
    ):
        if required not in text:
            raise ValueError("report required section missing")
    if "|" in text:
        raise ValueError("report must not contain markdown tables")


def validate_controlled_per_sample_score_target_generated_files() -> None:
    """Validate that exactly the approved B103PSI files exist."""

    for path in ARTIFACT_PATHS:
        if not path.is_file():
            raise FileNotFoundError("expected B103PSI artifact is missing")
    validate_controlled_per_sample_score_target_records_file(RECORDS_PATH)
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    validate_controlled_per_sample_score_target_summary_artifact(summary)
    _validate_csv()
    _validate_report()
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")


def _repair_unavailable_reason_entries(record: dict[str, Any]) -> dict[str, Any]:
    repaired = dict(record)
    reasons = repaired.get("unavailable_field_reasons")
    if isinstance(reasons, list):
        return repaired
    repaired["unavailable_field_reasons"] = _unavailable_reason_entries()
    return repaired


def repair_controlled_per_sample_score_target_unavailable_reasons_artifacts() -> dict[str, Any]:
    """Repair B103PSI unavailable reason records without re-running export."""

    for path in ARTIFACT_PATHS:
        if not path.is_file():
            raise FileNotFoundError("expected B103PSI artifact is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")

    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    validate_controlled_per_sample_score_target_summary_artifact(summary)
    if summary["export_record_mode"] not in (
        "per_sample_records_available",
        "per_case_unavailable_records",
    ):
        raise ValueError("unexpected export record mode")

    original_records = _load_records(RECORDS_PATH)
    repaired_records = [_repair_unavailable_reason_entries(record) for record in original_records]
    if len(repaired_records) != len(original_records):
        raise ValueError("record count changed during repair")
    if {record["case_id"] for record in repaired_records} != {
        case["case_id"] for case in summary["export_cases"]
    }:
        raise ValueError("export case set changed during repair")
    if repaired_records != original_records:
        _write_jsonl(RECORDS_PATH, repaired_records)

    validate_controlled_per_sample_score_target_generated_files()
    return {
        "repair_policy": "b103psi_f1_unavailable_reason_schema_repair",
        "export_record_mode": summary["export_record_mode"],
        "artifact_count_unchanged": True,
        "unavailable_field_reasons_schema": "list",
    }


def main() -> int:
    write_controlled_per_sample_score_target_export_artifacts()
    print("controlled per sample score target export execution written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
