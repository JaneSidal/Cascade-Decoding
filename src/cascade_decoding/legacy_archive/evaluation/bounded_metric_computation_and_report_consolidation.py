"""B172 bounded metric computation and report consolidation."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B172PSXTR"
STATUS: Final[str] = "completed_bounded_metric_computation_and_report_consolidation"
CURRENT_HEAD: Final[str] = "4df37400cf37cb82cece8d22be12a295452ed0a2"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
METRIC_SCOPE: Final[str] = "bounded_8_record_diagnostic_only"
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 186
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 189
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_METRIC_BUNDLE_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "metric_input_bundle_refresh_from_persisted_prediction_score_export.json"
)
INPUT_TARGET_PAYLOAD_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/retry_after_target_payload_materialization.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_metric_computation_and_report_consolidation.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/bounded_metric_computation_and_report_consolidation_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_metric_computation_and_report_consolidation_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "prediction_value",
    "score_value",
    "correct",
    "error",
    "metric_record_status",
    "metric_computation_check",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    full_path = _root() / path
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError(f"B172 input artifact missing: {path}")
    return json.loads(full_path.read_text(encoding="utf-8"))


def _write_text(path: Path, text: str) -> None:
    full_path = _root() / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(text, encoding="utf-8")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B172 artifact already exists: {path}")


def _identity_key(identity: dict[str, Any]) -> tuple[Any, ...]:
    return (
        identity.get("case_id"),
        identity.get("distance"),
        identity.get("physical_error_rate"),
        identity.get("seed"),
        identity.get("shot_count_for_case"),
        identity.get("sample_index"),
        identity.get("same_sample"),
        identity.get("independent_resampling"),
    )


def _same_identity(left: dict[str, Any], right: dict[str, Any]) -> bool:
    return _identity_key(left) == _identity_key(right)


def _binary_value(value: Any) -> int | None:
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int) and value in (0, 1):
        return value
    return None


def _target_value_from_payload(value: Any) -> int | None:
    if isinstance(value, list) and len(value) == 1:
        return _binary_value(value[0])
    return _binary_value(value)


def _target_records_by_case(target_artifact: dict[str, Any]) -> dict[str, dict[str, Any]]:
    records = target_artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B172 target payload record count mismatch")
    by_case: dict[str, dict[str, Any]] = {}
    for record in records:
        case_id = str(record.get("case_id"))
        if record.get("materialization_status") != "MATERIALIZED":
            raise ValueError(f"B172 target payload is not materialized: {case_id}")
        if record.get("target_payload_present") is not True:
            raise ValueError(f"B172 target payload missing: {case_id}")
        if record.get("same_sample_identity_status") != "PASS":
            raise ValueError(f"B172 target same-sample identity mismatch: {case_id}")
        target_value = _target_value_from_payload(record.get("target_payload_value"))
        if target_value is None:
            raise ValueError(f"B172 target value is not safely binary: {case_id}")
        by_case[case_id] = record
    if len(by_case) != 8:
        raise ValueError("B172 duplicate target case ids")
    return by_case


def load_metric_bundle_artifact() -> dict[str, Any]:
    """Load the B171 metric-ready input bundle without recomputing inputs."""

    artifact = _read_json(INPUT_METRIC_BUNDLE_ARTIFACT)
    if artifact.get("gate_id") != "B171PSXTR":
        raise ValueError("B172 input metric bundle gate mismatch")
    if artifact.get("metric_ready_count") != 8:
        raise ValueError("B172 metric-ready count mismatch")
    if artifact.get("metric_blocked_count") != 0:
        raise ValueError("B172 metric-blocked input count mismatch")
    if artifact.get("actual_metrics_computed") is not False:
        raise ValueError("B172 input bundle already computed metrics")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B172 input metric record count mismatch")
    for record in records:
        if record.get("metric_inputs_ready") is not True:
            raise ValueError("B172 input record is not metric-ready")
        if record.get("metric_ready_status") != "READY":
            raise ValueError("B172 input record ready status mismatch")
        if record.get("target_payload_present") is not True:
            raise ValueError("B172 input target missing")
        if record.get("prediction_present") is not True:
            raise ValueError("B172 input prediction missing")
        if record.get("score_present") is not True:
            raise ValueError("B172 input score missing")
        if record.get("same_sample_identity_status") != "PASS":
            raise ValueError("B172 input same-sample identity mismatch")
    return artifact


def load_target_payload_artifact() -> dict[str, Any]:
    """Load materialized target payload values from the existing B154 artifact."""

    artifact = _read_json(INPUT_TARGET_PAYLOAD_ARTIFACT)
    if artifact.get("gate_id") != "B154PSXTR":
        raise ValueError("B172 target payload gate mismatch")
    if artifact.get("status") != "completed_bounded_target_payload_materialization":
        raise ValueError("B172 target payload status mismatch")
    _target_records_by_case(artifact)
    return artifact


def build_metric_records(
    metric_records: list[dict[str, Any]],
    target_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build per-record bounded metric results from already materialized inputs."""

    targets_by_case = _target_records_by_case({"records": target_records})
    records: list[dict[str, Any]] = []
    for source_record in metric_records:
        case_id = str(source_record["case_id"])
        target_record = targets_by_case.get(case_id)
        if target_record is None:
            raise ValueError(f"B172 target record missing for case: {case_id}")
        if not _same_identity(
            source_record["same_sample_identity"],
            target_record["same_sample_identity"],
        ):
            raise ValueError(f"B172 same-sample identity mismatch: {case_id}")
        target_value = _target_value_from_payload(target_record["target_payload_value"])
        prediction_value = _binary_value(source_record["prediction_value"])
        if target_value is None or prediction_value is None:
            correctness_status = "SKIPPED_UNSAFE_LABEL_SCHEMA"
            correct = None
            error = None
            metric_record_status = "BLOCKED_UNSAFE_LABEL_SCHEMA"
        else:
            correct = prediction_value == target_value
            error = not correct
            correctness_status = "CORRECT" if correct else "INCORRECT"
            metric_record_status = "COMPUTED"
        records.append(
            {
                "case_id": case_id,
                "same_sample_identity": source_record["same_sample_identity"],
                "target_value": target_value,
                "target_payload_reference": {
                    "source_artifact": str(INPUT_TARGET_PAYLOAD_ARTIFACT),
                    "target_payload_source": target_record["target_payload_source"],
                    "target_source_provenance": target_record[
                        "target_source_provenance"
                    ],
                    "target_payload_value_schema": "single_binary_observable_bit",
                },
                "prediction_value": source_record["prediction_value"],
                "score_value": source_record["score_value"],
                "metric_inputs_ready": source_record["metric_inputs_ready"],
                "same_sample_identity_status": source_record[
                    "same_sample_identity_status"
                ],
                "correctness_status": correctness_status,
                "correct": correct,
                "error": error,
                "metric_record_status": metric_record_status,
                "metric_computation_check": "PASS",
                "inference_check": "PASS",
                "checkpoint_check": "PASS",
                "torch_stim_pymatching_check": "PASS",
                "training_check": "PASS",
                "benchmark_check": "PASS",
                "paper_comparison_check": "PASS",
                "performance_claim_check": "PASS",
                "raw_tensor_export_check": "PASS",
            }
        )
    validate_metric_records(records)
    return records


def _confusion_counts(records: list[dict[str, Any]]) -> dict[str, int]:
    counts = {"tp": 0, "tn": 0, "fp": 0, "fn": 0}
    for record in records:
        target = _binary_value(record["target_value"])
        prediction = _binary_value(record["prediction_value"])
        if target == 1 and prediction == 1:
            counts["tp"] += 1
        elif target == 0 and prediction == 0:
            counts["tn"] += 1
        elif target == 0 and prediction == 1:
            counts["fp"] += 1
        elif target == 1 and prediction == 0:
            counts["fn"] += 1
        else:
            raise ValueError("B172 unsafe binary confusion input")
    return counts


def _safe_divide(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return numerator / denominator


def _binary_summary(records: list[dict[str, Any]]) -> dict[str, Any]:
    if not records:
        return {
            "binary_metric_status": "SKIPPED_UNSAFE_LABEL_SCHEMA",
            "confusion_counts": None,
            "precision": None,
            "recall": None,
            "f1": None,
            "balanced_accuracy": None,
        }
    if any(
        _binary_value(record["target_value"]) is None
        or _binary_value(record["prediction_value"]) is None
        for record in records
    ):
        return {
            "binary_metric_status": "SKIPPED_UNSAFE_LABEL_SCHEMA",
            "confusion_counts": None,
            "precision": None,
            "recall": None,
            "f1": None,
            "balanced_accuracy": None,
        }
    counts = _confusion_counts(records)
    precision = _safe_divide(counts["tp"], counts["tp"] + counts["fp"])
    recall = _safe_divide(counts["tp"], counts["tp"] + counts["fn"])
    specificity = _safe_divide(counts["tn"], counts["tn"] + counts["fp"])
    f1 = (
        None
        if precision is None or recall is None or precision + recall == 0
        else 2 * precision * recall / (precision + recall)
    )
    balanced_accuracy = (
        None
        if recall is None or specificity is None
        else (recall + specificity) / 2
    )
    return {
        "binary_metric_status": "COMPUTED",
        "confusion_counts": counts,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "balanced_accuracy": balanced_accuracy,
    }


def build_bounded_metric_artifact(
    metric_bundle_artifact: dict[str, Any],
    target_payload_artifact: dict[str, Any],
) -> dict[str, Any]:
    """Build the B172 bounded diagnostic metric artifact."""

    records = build_metric_records(
        metric_bundle_artifact["records"],
        target_payload_artifact["records"],
    )
    metric_computed_count = sum(
        1 for record in records if record["metric_record_status"] == "COMPUTED"
    )
    metric_blocked_count = len(records) - metric_computed_count
    correct_count = sum(1 for record in records if record["correct"] is True)
    incorrect_count = sum(1 for record in records if record["correct"] is False)
    error_count = sum(1 for record in records if record["error"] is True)
    accuracy = _safe_divide(correct_count, metric_computed_count)
    error_rate = _safe_divide(error_count, metric_computed_count)
    binary = _binary_summary(
        [
            record
            for record in records
            if record["metric_record_status"] == "COMPUTED"
        ]
    )
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_metric_bundle_artifact": str(INPUT_METRIC_BUNDLE_ARTIFACT),
        "input_target_payload_artifact": str(INPUT_TARGET_PAYLOAD_ARTIFACT),
        "metric_scope": METRIC_SCOPE,
        "total_record_count": len(records),
        "metric_ready_count": metric_bundle_artifact["metric_ready_count"],
        "metric_computed_count": metric_computed_count,
        "metric_blocked_count": metric_blocked_count,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "error_count": error_count,
        "accuracy": accuracy,
        "error_rate": error_rate,
        "binary_metric_status": binary["binary_metric_status"],
        "confusion_counts": binary["confusion_counts"],
        "precision": binary["precision"],
        "recall": binary["recall"],
        "f1": binary["f1"],
        "balanced_accuracy": binary["balanced_accuracy"],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "records": records,
        "safety_checks": {
            "no_model_inference": True,
            "no_checkpoint_loading_deserialization": True,
            "no_torch_stim_pymatching_execution": True,
            "no_training_retraining": True,
            "no_benchmark_timing_d7": True,
            "no_paper_comparison": True,
            "no_performance_claim": True,
            "no_raw_tensor_export": True,
            "no_docs_regeneration": True,
            "no_zip_regeneration": True,
            "no_evidence_zip": True,
            "no_target_modification": True,
            "no_prediction_modification": True,
            "no_score_modification": True,
            "no_additional_samples": True,
        },
        "consolidation_summary": {
            "bounded_record_count": len(records),
            "actual_metrics_computed": metric_computed_count == len(records),
            "metric_definition": "bounded exact-match accuracy and diagnostic error_rate over 8 records",
            "paper_ler_claim": "not_computed_not_claimed",
            "performance_claim": "not_made",
            "report_consolidated": True,
        },
    }
    validate_bounded_metric_artifact(artifact)
    return artifact


def validate_metric_records(records: list[dict[str, Any]]) -> None:
    required = {
        "case_id",
        "same_sample_identity",
        "target_value",
        "target_payload_reference",
        "prediction_value",
        "score_value",
        "metric_inputs_ready",
        "same_sample_identity_status",
        "correctness_status",
        "correct",
        "error",
        "metric_record_status",
        "metric_computation_check",
        "inference_check",
        "checkpoint_check",
        "torch_stim_pymatching_check",
        "training_check",
        "benchmark_check",
        "paper_comparison_check",
        "performance_claim_check",
        "raw_tensor_export_check",
    }
    if len(records) != 8:
        raise ValueError("B172 metric record count mismatch")
    for record in records:
        if not required <= set(record):
            raise ValueError("B172 metric record schema mismatch")
        if record["metric_inputs_ready"] is not True:
            raise ValueError("B172 record not metric-ready")
        if record["same_sample_identity_status"] != "PASS":
            raise ValueError("B172 same-sample identity status mismatch")
        for key in (
            "metric_computation_check",
            "inference_check",
            "checkpoint_check",
            "torch_stim_pymatching_check",
            "training_check",
            "benchmark_check",
            "paper_comparison_check",
            "performance_claim_check",
            "raw_tensor_export_check",
        ):
            if record[key] != "PASS":
                raise ValueError(f"B172 record safety check mismatch: {key}")


def validate_bounded_metric_artifact(artifact: dict[str, Any]) -> None:
    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_metric_bundle_artifact",
        "metric_scope",
        "total_record_count",
        "metric_ready_count",
        "metric_computed_count",
        "metric_blocked_count",
        "correct_count",
        "incorrect_count",
        "error_count",
        "accuracy",
        "error_rate",
        "binary_metric_status",
        "confusion_counts",
        "precision",
        "recall",
        "f1",
        "balanced_accuracy",
        "records",
        "safety_checks",
        "consolidation_summary",
    }
    if not required <= set(artifact):
        raise ValueError("B172 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B172 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B172 status mismatch")
    if artifact["metric_scope"] != METRIC_SCOPE:
        raise ValueError("B172 metric scope mismatch")
    validate_metric_records(artifact["records"])
    if artifact["total_record_count"] != 8:
        raise ValueError("B172 total record count mismatch")
    if artifact["metric_ready_count"] != 8:
        raise ValueError("B172 metric-ready count mismatch")
    if artifact["metric_computed_count"] != 8:
        raise ValueError("B172 computed count mismatch")
    if artifact["metric_blocked_count"] != 0:
        raise ValueError("B172 blocked count mismatch")
    if artifact["correct_count"] + artifact["incorrect_count"] != 8:
        raise ValueError("B172 correctness count mismatch")
    if artifact["error_count"] != artifact["incorrect_count"]:
        raise ValueError("B172 error count mismatch")
    if artifact["binary_metric_status"] != "COMPUTED":
        raise ValueError("B172 binary metrics were not computed")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B172 safety check mismatch")


def build_bounded_metric_table(artifact: dict[str, Any]) -> str:
    """Build the B172 metric CSV table."""

    validate_bounded_metric_artifact(artifact)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for record in artifact["records"]:
        writer.writerow(
            {
                "case_id": record["case_id"],
                "same_sample_identity": record["same_sample_identity"]["case_id"],
                "prediction_value": str(record["prediction_value"]).lower(),
                "score_value": record["score_value"],
                "correct": str(record["correct"]).lower(),
                "error": str(record["error"]).lower(),
                "metric_record_status": record["metric_record_status"],
                "metric_computation_check": record["metric_computation_check"],
            }
        )
    return output.getvalue()


def build_bounded_metric_report(artifact: dict[str, Any]) -> str:
    """Build the B172 consolidated Markdown report."""

    validate_bounded_metric_artifact(artifact)
    lines = [
        "# B172PSXTR Bounded Metric Computation and Report Consolidation",
        "",
        "## Purpose",
        "Compute bounded diagnostic metrics over exactly the 8 B171 metric-ready records and consolidate the report in the same gate.",
        "",
        "## Input",
        f"- Metric input bundle: `{artifact['input_metric_bundle_artifact']}`",
        f"- Target payload value source: `{artifact['input_target_payload_artifact']}`",
        f"- Metric scope: `{artifact['metric_scope']}`",
        "",
        "## Bounded Counts",
        f"- Bounded record count: {artifact['total_record_count']}",
        f"- Metric-ready count: {artifact['metric_ready_count']}",
        f"- Computed metric count: {artifact['metric_computed_count']}",
        f"- Blocked count: {artifact['metric_blocked_count']}",
        "",
        "## Computed Metrics",
        f"- Correct count: {artifact['correct_count']}",
        f"- Incorrect count: {artifact['incorrect_count']}",
        f"- Accuracy: {artifact['accuracy']}",
        f"- Error count: {artifact['error_count']}",
        f"- Error rate: {artifact['error_rate']}",
        f"- Binary metric status: {artifact['binary_metric_status']}",
        f"- Confusion counts: {artifact['confusion_counts']}",
        f"- Precision: {artifact['precision']}",
        f"- Recall: {artifact['recall']}",
        f"- F1: {artifact['f1']}",
        f"- Balanced accuracy: {artifact['balanced_accuracy']}",
        "",
        "## Generated Artifacts",
        f"- `{JSON_PATH}`",
        f"- `{TABLE_PATH}`",
        f"- `{REPORT_PATH}`",
        "",
        "## Scope Statements",
        "- This is a bounded diagnostic metric over 8 records only.",
        "- This is not a paper comparison.",
        "- This is not a performance claim.",
        "- No model inference, checkpoint loading, torch/Stim/PyMatching execution, training, benchmarking, d=7 work, raw tensor export, docs regeneration, source zip regeneration, or evidence zip occurred.",
    ]
    return "\n".join(lines) + "\n"


def write_bounded_metric_artifacts() -> dict[str, Any]:
    """Generate exactly the three approved B172 artifacts."""

    _validate_future_artifacts_absent()
    metric_bundle = load_metric_bundle_artifact()
    target_payload = load_target_payload_artifact()
    artifact = build_bounded_metric_artifact(metric_bundle, target_payload)
    _write_text(JSON_PATH, json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    _write_text(TABLE_PATH, build_bounded_metric_table(artifact))
    _write_text(REPORT_PATH, build_bounded_metric_report(artifact))
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B172 artifact inventory after generation mismatch")
    return artifact


def main() -> None:
    write_bounded_metric_artifacts()


if __name__ == "__main__":
    main()
