"""Controlled B95TI training/debug instrumentation diagnostics."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.training_debug_capture import (
    NO_CLAIM_STATUS,
    SUMMARY_TABLE_COLUMNS,
    b95ti_artifact_schema_records,
    calibration_readiness_record,
    checkpoint_metadata_availability_record,
    confidence_readiness_record,
    future_training_logging_schema_record,
    label_distribution_diagnostics_record,
    normalize_summary_row,
    same_sample_pairing_key_readiness_record,
    score_target_capture_readiness_record,
    threshold_readiness_record,
    training_history_availability_record,
)
from cascade_decoding.evaluation.training_debug_data_capture_approval import (
    build_training_debug_data_capture_approval,
    validate_training_debug_data_capture_approval,
)


SCHEMA_VERSION: Final[str] = "controlled_training_debug_diagnostics_v0"
BATCH_ID: Final[str] = "B95TI"
SOURCE_APPROVAL_BATCH: Final[str] = "B94T"
SOURCE_EVALUATION_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json"
)
SOURCE_SUMMARY_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json"
)
SUMMARY_PATH: Final[str] = "artifacts/diagnostics/controlled_training_debug_summary.json"
TRAINING_HISTORY_PATH: Final[str] = (
    "artifacts/diagnostics/controlled_training_history_availability.json"
)
SCORE_TARGET_PATH: Final[str] = (
    "artifacts/diagnostics/controlled_score_target_capture_diagnostics.json"
)
THRESHOLD_PATH: Final[str] = (
    "artifacts/diagnostics/controlled_threshold_readiness_diagnostics.json"
)
CALIBRATION_PATH: Final[str] = (
    "artifacts/diagnostics/controlled_calibration_readiness_diagnostics.json"
)
CONFIDENCE_PATH: Final[str] = (
    "artifacts/diagnostics/controlled_confidence_readiness_diagnostics.json"
)
REPORT_PATH: Final[str] = "artifacts/reports/training_debug_diagnostic_report_draft.md"
TABLE_PATH: Final[str] = "artifacts/tables/training_debug_diagnostic_summary_table.csv"
GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    SUMMARY_PATH,
    TRAINING_HISTORY_PATH,
    SCORE_TARGET_PATH,
    THRESHOLD_PATH,
    CALIBRATION_PATH,
    CONFIDENCE_PATH,
    REPORT_PATH,
    TABLE_PATH,
)
GROUP_IDS: Final[tuple[str, ...]] = (
    "training_history_availability",
    "checkpoint_metadata_availability",
    "future_training_logging_schema",
    "score_target_capture_readiness",
    "threshold_sweep_readiness",
    "calibration_readiness",
    "confidence_postselection_readiness",
    "label_distribution_diagnostics",
    "same_sample_pairing_key_readiness",
    "b95ti_artifact_schema",
)
CASE_KEY_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "rounds",
    "physical_error_rate",
    "shots",
    "seed",
)


def _read_json(path: str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain one JSON object")
    return data


def _provenance() -> dict[str, Any]:
    return {
        "source_approval_batch": SOURCE_APPROVAL_BATCH,
        "source_approval_module": "cascade_decoding.evaluation.training_debug_data_capture_approval",
        "source_evaluation_artifact_path": SOURCE_EVALUATION_PATH,
        "source_summary_artifact_path": SOURCE_SUMMARY_PATH,
        "diagnostic_batch": BATCH_ID,
        "result_language_scope": NO_CLAIM_STATUS,
        "paper_comparison_scope": "closed",
        "checkpoint_policy": "checkpoint_paths_recorded_only_no_checkpoint_deserialization",
    }


def _base_artifact(group_id: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "batch_id": BATCH_ID,
        "source_approval_batch": SOURCE_APPROVAL_BATCH,
        "diagnostic_group_id": group_id,
        "repository_internal_descriptive_only_no_claim": True,
        "paper_comparison_opened": False,
        "paper_outcome_values_used": False,
        "paper_reproduction_claim_opened": False,
        "repository_performance_claim_opened": False,
        "model_vs_baseline_better_worse_claim_opened": False,
        "statistical_significance_claim_opened": False,
        "speed_latency_throughput_claim_opened": False,
        "lower_higher_ler_claim_opened": False,
        "d7_execution_opened": False,
        "training_opened": False,
        "fine_tuning_opened": False,
        "checkpoint_modification_opened": False,
        "checkpoint_created": False,
        "checkpoint_loaded": False,
        "readiness_or_availability_flags": {},
        "missing_input_records": [],
        "provenance": _provenance(),
        "result_language_scope": NO_CLAIM_STATUS,
    }


def _validate_approval() -> dict[str, Any]:
    approval = build_training_debug_data_capture_approval()
    validate_training_debug_data_capture_approval(approval)
    if approval["next_batch"] != BATCH_ID:
        raise ValueError("B95TI requires B94T approval next_batch")
    if approval["future_case_scope"]["forbidden_distances"] != [7]:
        raise ValueError("B95TI requires d=7 to remain forbidden")
    if approval["paper_comparison_scope"] != "closed":
        raise ValueError("paper comparison must remain closed")
    return approval


def _validate_sources(evaluation: dict[str, Any], summary: dict[str, Any]) -> None:
    if evaluation.get("schema_version") != "controlled_larger_scale_benchmark_evaluation_v0":
        raise ValueError("unsupported larger-scale evaluation source")
    if summary.get("schema_version") != "integrated_larger_scale_benchmark_summary_v0":
        raise ValueError("unsupported larger-scale summary source")
    if evaluation.get("paper_comparison_scope") != "closed":
        raise ValueError("paper comparison must remain closed in source evaluation")
    cases = evaluation.get("benchmark_cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("larger-scale evaluation source must contain benchmark cases")
    for case in cases:
        if case.get("distance") not in (3, 5):
            raise ValueError("B95TI may use only existing d=3,d=5 cases")
        if case.get("rounds") != case.get("distance"):
            raise ValueError("B95TI requires distance-matched rounds")


def _approved_cases(evaluation: dict[str, Any]) -> list[dict[str, Any]]:
    return sorted(
        [
            {
                "case_id": case["case_id"],
                "distance": case["distance"],
                "rounds": case["rounds"],
                "physical_error_rate": case["physical_error_rate"],
                "shots": case["shots"],
                "seed": case["seed"],
                "threshold": case["threshold"],
            }
            for case in evaluation["benchmark_cases"]
            if case["distance"] in (3, 5)
        ],
        key=lambda case: (case["distance"], case["physical_error_rate"], case["seed"], case["case_id"]),
    )


def _ensure_output_paths_safe() -> None:
    existing = [path for path in GENERATED_ARTIFACT_PATHS if Path(path).exists()]
    if existing:
        raise FileExistsError(f"B95TI artifacts already exist: {existing}")


def _training_history_artifact() -> dict[str, Any]:
    reason = "existing approved artifacts do not contain training loss history records"
    artifact = _base_artifact("training_history_availability")
    record = training_history_availability_record(status="unavailable", reason=reason)
    artifact.update(record)
    artifact["readiness_or_availability_flags"] = record["training_history_availability_flags"]
    artifact["missing_input_records"] = record["missing_training_history_inputs"]
    return artifact


def _checkpoint_record(evaluation: dict[str, Any]) -> dict[str, Any]:
    reason = "checkpoint paths are visible, but checkpoint metadata was not deserialized in B95TI"
    paths = evaluation.get("checkpoint_artifact_paths", [])
    if not isinstance(paths, list):
        paths = []
    return checkpoint_metadata_availability_record(
        checkpoint_paths=[str(path) for path in paths],
        checkpoint_loaded=False,
        reason=reason,
    )


def _score_target_artifact(cases: list[dict[str, Any]]) -> dict[str, Any]:
    reason = "existing approved artifacts contain aggregate counts but not per-sample scores, probabilities, or targets"
    artifact = _base_artifact("score_target_capture_readiness")
    records = [score_target_capture_readiness_record(case=case, status="unavailable", reason=reason) for case in cases]
    artifact["score_target_capture_records"] = records
    artifact["readiness_or_availability_flags"] = {
        "case_records": "available",
        "raw_scores": "unavailable",
        "logits": "unavailable",
        "probabilities": "unavailable",
        "targets": "unavailable",
        "per_sample_predictions": "unavailable",
    }
    artifact["missing_input_records"] = [
        {
            "field": "per_sample_scores_probabilities_targets",
            "status": "unavailable",
            "reason": reason,
        }
    ]
    return artifact


def _threshold_artifact(score_target_record_count: int) -> dict[str, Any]:
    reason = "threshold readiness requires per-sample score/target records, which are unavailable"
    artifact = _base_artifact("threshold_sweep_readiness")
    record = threshold_readiness_record(score_target_record_count, reason)
    artifact.update(record)
    artifact["readiness_or_availability_flags"] = record["threshold_readiness_flags"]
    artifact["missing_input_records"] = record["missing_threshold_inputs"]
    return artifact


def _calibration_artifact(probability_count: int, target_count: int) -> dict[str, Any]:
    reason = "calibration readiness requires probability and target records, which are unavailable"
    artifact = _base_artifact("calibration_readiness")
    record = calibration_readiness_record(probability_count, target_count, reason)
    artifact.update(record)
    artifact["readiness_or_availability_flags"] = record["calibration_readiness_flags"]
    artifact["missing_input_records"] = record["missing_calibration_inputs"]
    return artifact


def _confidence_artifact(confidence_count: int) -> dict[str, Any]:
    reason = "confidence/post-selection readiness requires confidence scores, which are unavailable"
    artifact = _base_artifact("confidence_postselection_readiness")
    record = confidence_readiness_record(confidence_count, reason)
    artifact.update(record)
    artifact["readiness_or_availability_flags"] = record["confidence_readiness_flags"]
    artifact["missing_input_records"] = record["missing_confidence_inputs"]
    return artifact


def _summary_rows(
    cases: list[dict[str, Any]],
    training: dict[str, Any],
    checkpoint: dict[str, Any],
    future_schema: dict[str, Any],
    score_target: dict[str, Any],
    threshold: dict[str, Any],
    calibration: dict[str, Any],
    confidence: dict[str, Any],
    label_distribution: dict[str, Any],
    pairing: dict[str, Any],
    artifact_schema: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    case_count = len(cases)
    return [
        normalize_summary_row(
            "training_history_availability",
            "training_history_records",
            "unavailable",
            0,
            0,
            "existing approved artifacts do not contain training loss history records",
            "unavailable",
            "metric unavailable with reason; no training was run",
        ),
        normalize_summary_row(
            "checkpoint_metadata_availability",
            "checkpoint_metadata_records",
            checkpoint["status"],
            len(checkpoint["checkpoint_paths_observed"]),
            0,
            "checkpoint metadata was not deserialized",
            checkpoint["status"],
            "checkpoint paths recorded only; checkpoint_loaded is false",
        ),
        normalize_summary_row(
            "future_training_logging_schema",
            "future_logging_schema_records",
            future_schema["status"],
            len(future_schema) - 1,
            0,
            "",
            "available",
            "schema definitions only; no training execution",
        ),
        normalize_summary_row(
            "score_target_capture_readiness",
            "score_target_capture_records",
            "unavailable",
            len(score_target["score_target_capture_records"]),
            case_count,
            "per-sample scores, probabilities, and targets are unavailable",
            "unavailable",
            "score/target capture readiness only",
        ),
        normalize_summary_row(
            "threshold_sweep_readiness",
            "threshold_grid_records",
            "unavailable",
            len(threshold["threshold_grid"]),
            case_count,
            "score/target records are unavailable",
            "unavailable",
            "threshold/calibration readiness only",
        ),
        normalize_summary_row(
            "calibration_readiness",
            "calibration_input_records",
            "unavailable",
            calibration["probability_record_count"] + calibration["target_record_count"],
            case_count,
            "probability and target records are unavailable",
            "unavailable",
            "metric unavailable with reason",
        ),
        normalize_summary_row(
            "confidence_postselection_readiness",
            "confidence_input_records",
            "unavailable",
            0,
            case_count,
            "confidence scores are unavailable",
            "unavailable",
            "confidence/post-selection readiness only",
        ),
        normalize_summary_row(
            "label_distribution_diagnostics",
            "label_distribution_records",
            "unavailable",
            0,
            0,
            "label distribution records are unavailable",
            "unavailable",
            "metric unavailable with reason",
        ),
        normalize_summary_row(
            "same_sample_pairing_key_readiness",
            "same_sample_pairing_key_records",
            "available",
            len(cases),
            case_count,
            "per-sample keys are unavailable",
            "available",
            "same-sample aggregate case/run keys are visible without better/worse conclusion",
        ),
        normalize_summary_row(
            "b95ti_artifact_schema",
            "b95ti_artifact_schema_records",
            "available",
            len(artifact_schema),
            0,
            "",
            "available",
            "B95TI artifact schema records are repository-internal descriptive-only/no-claim",
        ),
    ]


def _summary_artifact(
    cases: list[dict[str, Any]],
    training: dict[str, Any],
    checkpoint: dict[str, Any],
    future_schema: dict[str, Any],
    score_target: dict[str, Any],
    threshold: dict[str, Any],
    calibration: dict[str, Any],
    confidence: dict[str, Any],
    label_distribution: dict[str, Any],
    pairing: dict[str, Any],
    artifact_schema: list[dict[str, Any]],
) -> dict[str, Any]:
    summary = _base_artifact("controlled_training_debug_summary")
    rows = _summary_rows(
        cases,
        training,
        checkpoint,
        future_schema,
        score_target,
        threshold,
        calibration,
        confidence,
        label_distribution,
        pairing,
        artifact_schema,
    )
    summary["diagnostic_group_ids"] = list(GROUP_IDS)
    summary["generated_artifact_paths"] = list(GENERATED_ARTIFACT_PATHS)
    summary["approved_case_ids"] = [case["case_id"] for case in cases]
    summary["approved_case_count"] = len(cases)
    summary["training_history_availability"] = training
    summary["checkpoint_metadata_availability"] = checkpoint
    summary["future_training_logging_schema"] = future_schema
    summary["score_target_capture_readiness"] = {
        "status": "unavailable",
        "record_count": len(score_target["score_target_capture_records"]),
        "reason": "per-sample scores, probabilities, and targets are unavailable",
    }
    summary["threshold_sweep_readiness"] = {
        "threshold_ready": threshold["threshold_ready"],
        "threshold_grid": threshold["threshold_grid"],
    }
    summary["calibration_readiness"] = {
        "ece_ready": calibration["ece_ready"],
        "mce_ready": calibration["mce_ready"],
        "brier_ready": calibration["brier_ready"],
        "nll_ready_if_stable": calibration["nll_ready_if_stable"],
    }
    summary["confidence_postselection_readiness"] = confidence
    summary["label_distribution_diagnostics"] = label_distribution
    summary["same_sample_pairing_key_readiness"] = pairing
    summary["b95ti_artifact_schema"] = artifact_schema
    summary["summary_table_rows"] = rows
    summary["readiness_or_availability_flags"] = {row["diagnostic_group_id"]: row["status"] for row in rows}
    summary["missing_input_records"] = [row for row in rows if row["missing_reason"]]
    return summary


def _write_json(path: str, value: dict[str, Any]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_table(path: str, rows: list[dict[str, Any]]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_TABLE_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row[key] for key in SUMMARY_TABLE_COLUMNS})


def _write_report(path: str, rows: list[dict[str, Any]]) -> None:
    lines = [
        "# Training/debug data-capture diagnostic report draft",
        "",
        "This report is repository-internal descriptive-only/no-claim.",
        "",
        "Paper comparison remains closed.",
        "",
        "Model-vs-baseline better/worse conclusion remains closed.",
        "",
        "This draft records training/debug data-capture diagnostics for existing repository-internal d=3 and d=5 artifacts.",
        "",
        "score/target capture readiness only is reported; missing score, probability, target, and label inputs are recorded as metric unavailable with reason.",
        "",
        "threshold/calibration readiness only is reported; no threshold selection conclusion is opened.",
        "",
        "## Diagnostic Group Inventory",
        "",
        "| diagnostic_group_id | status | record_count | missing_reason |",
        "| --- | --- | ---: | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['diagnostic_group_id']} | {row['status']} | {row['record_count']} | {row['missing_reason']} |"
        )
    lines.extend(
        [
            "",
            "## Safety Gates",
            "",
            "- paper comparison remains closed",
            "- model-vs-baseline better/worse conclusion remains closed",
            "- no training was run",
            "- no fine-tuning was run",
            "- no checkpoint was modified or created",
            "- no d=7 execution occurred",
            "- no statistical significance claim is opened",
            "- no speedup, latency, or throughput claim is opened",
            "- no lower LER or higher LER claim is opened",
            "",
            "## Forbidden wording guard",
            "",
            "The following phrases are forbidden as official conclusions: model is worse; baseline is better; performance regression; outperforms; speedup; latency improvement; throughput improvement; statistical significance; lower LER; higher LER; paper reproduction; paper-comparable result; training improved performance; calibration improved performance.",
        ]
    )
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_controlled_training_debug_diagnostics() -> dict[str, Any]:
    """Create the approved B95TI diagnostics artifacts."""

    _ensure_output_paths_safe()
    _validate_approval()
    evaluation = _read_json(SOURCE_EVALUATION_PATH)
    summary_source = _read_json(SOURCE_SUMMARY_PATH)
    _validate_sources(evaluation, summary_source)
    cases = _approved_cases(evaluation)

    training = _training_history_artifact()
    checkpoint = _checkpoint_record(evaluation)
    future_schema = future_training_logging_schema_record()
    score_target = _score_target_artifact(cases)
    threshold = _threshold_artifact(0)
    calibration = _calibration_artifact(0, 0)
    confidence = _confidence_artifact(0)
    label_distribution = label_distribution_diagnostics_record(
        "label distribution records are unavailable in existing approved artifacts"
    )
    pairing = same_sample_pairing_key_readiness_record(
        list(CASE_KEY_FIELDS),
        "per-sample sample keys are unavailable in aggregate artifacts",
    )
    artifact_schema = b95ti_artifact_schema_records(GENERATED_ARTIFACT_PATHS)
    summary = _summary_artifact(
        cases,
        training,
        checkpoint,
        future_schema,
        score_target,
        threshold,
        calibration,
        confidence,
        label_distribution,
        pairing,
        artifact_schema,
    )

    _write_json(TRAINING_HISTORY_PATH, training)
    _write_json(SCORE_TARGET_PATH, score_target)
    _write_json(THRESHOLD_PATH, threshold)
    _write_json(CALIBRATION_PATH, calibration)
    _write_json(CONFIDENCE_PATH, confidence)
    _write_json(SUMMARY_PATH, summary)
    _write_table(TABLE_PATH, summary["summary_table_rows"])
    _write_report(REPORT_PATH, summary["summary_table_rows"])
    return summary


__all__ = [
    "GENERATED_ARTIFACT_PATHS",
    "run_controlled_training_debug_diagnostics",
]
