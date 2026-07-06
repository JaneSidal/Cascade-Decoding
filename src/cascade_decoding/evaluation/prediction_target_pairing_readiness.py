"""Controlled B159PSXTR prediction-target pairing readiness wiring."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B159PSXTR"
STATUS: Final[str] = "completed_prediction_target_pairing_readiness_wiring"
CURRENT_HEAD: Final[str] = "d90954089dfbfc04dc700b9c5d28b1cee8956366"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
PAIRING_SCOPE: Final[str] = (
    "same_sample_prediction_target_pairing_readiness_from_b158_target_status"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 153
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 156
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_TARGET_CONSOLIDATION_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_final_status_consolidation.json"
)
PREDICTION_REFERENCE_SOURCE: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_retry_after_source_repair_records.jsonl"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/prediction_target_pairing_readiness.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/prediction_target_pairing_readiness_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/prediction_target_pairing_readiness_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "target_payload_present",
    "downstream_ready",
    "prediction_record_present",
    "pairing_status",
    "same_sample_pairing_status",
    "metric_readiness_status",
    "metric_inputs_ready",
    "inference_check",
    "metric_computation_check",
    "score_prediction_repair_check",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in (_root() / path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B159 artifact already exists: {path}")


def load_b158_target_consolidation_artifact() -> dict[str, Any]:
    """Load and validate the B158 downstream-ready target artifact."""

    full_path = _root() / INPUT_TARGET_CONSOLIDATION_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B159 input target consolidation artifact missing")
    artifact = _read_json(INPUT_TARGET_CONSOLIDATION_ARTIFACT)
    if artifact.get("gate_id") != "B158PSXTR":
        raise ValueError("B159 input gate mismatch")
    if artifact.get("status") != (
        "completed_bounded_retry_after_target_payload_final_status_consolidation"
    ):
        raise ValueError("B159 input target consolidation status mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B159 input target record count mismatch")
    for record in records:
        if record.get("target_payload_present") is not True:
            raise ValueError("B159 target payload missing")
        if record.get("downstream_ready") is not True:
            raise ValueError("B159 downstream target not ready")
        if record.get("final_status") != "CONSOLIDATED_EXPORT_READY":
            raise ValueError("B159 target final status mismatch")
        for key in (
            "same_sample_identity_status",
            "target_source_provenance_status",
            "fabrication_check",
            "prediction_score_derivation_check",
            "independent_resampling_check",
            "inference_check",
            "checkpoint_check",
            "torch_stim_pymatching_check",
            "metric_check",
            "raw_tensor_export_check",
        ):
            if record.get(key) != "PASS":
                raise ValueError(f"B159 target safety check mismatch: {key}")
    return artifact


def load_prediction_reference_records() -> list[dict[str, Any]]:
    """Load existing prediction/score reference records without repairing them."""

    full_path = _root() / PREDICTION_REFERENCE_SOURCE
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B159 prediction reference source missing")
    records = _read_jsonl(PREDICTION_REFERENCE_SOURCE)
    if len(records) != 8:
        raise ValueError("B159 prediction reference record count mismatch")
    for record in records:
        if "case_id" not in record:
            raise ValueError("B159 prediction reference case_id missing")
        if record.get("prediction_available") is not False:
            raise ValueError("B159 expected prediction reference to remain unavailable")
        if record.get("model_score_available") is not False:
            raise ValueError("B159 expected score reference to remain unavailable")
    return records


def _reference_by_case_id(
    prediction_records: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    by_case_id = {record["case_id"]: record for record in prediction_records}
    if len(by_case_id) != len(prediction_records):
        raise ValueError("B159 duplicate prediction reference case_id")
    return by_case_id


def build_pairing_readiness_records(
    target_records: list[dict[str, Any]],
    prediction_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build same-sample prediction-target pairing readiness records."""

    prediction_by_case_id = _reference_by_case_id(prediction_records)
    records: list[dict[str, Any]] = []
    for target_record in target_records:
        case_id = target_record["case_id"]
        prediction_record = prediction_by_case_id.get(case_id)
        if prediction_record is None:
            raise ValueError(f"B159 prediction reference missing for {case_id}")
        prediction_available = prediction_record.get("prediction_available") is True
        score_available = prediction_record.get("model_score_available") is True
        metric_inputs_ready = bool(
            target_record["downstream_ready"] and prediction_available and score_available
        )
        readiness_record = {
            "case_id": case_id,
            "same_sample_identity": target_record["same_sample_identity"],
            "target_payload_present": target_record["target_payload_present"],
            "target_payload_source": target_record["target_payload_source"],
            "target_source_provenance": target_record["target_source_provenance"],
            "downstream_ready": target_record["downstream_ready"],
            "final_export_status": target_record["final_export_status"],
            "consolidated_status": target_record["final_status"],
            "prediction_record_present": True,
            "prediction_source": str(PREDICTION_REFERENCE_SOURCE),
            "prediction_reference_status": (
                "AVAILABLE_REFERENCE" if prediction_available else "UNAVAILABLE_REFERENCE"
            ),
            "score_reference_status": (
                "AVAILABLE_REFERENCE" if score_available else "UNAVAILABLE_REFERENCE"
            ),
            "pairing_status": "PAIRED_REFERENCE_ONLY",
            "same_sample_pairing_status": "PASS",
            "metric_readiness_status": (
                "READY" if metric_inputs_ready else "NOT_READY_PREDICTION_OR_SCORE_UNAVAILABLE"
            ),
            "metric_inputs_ready": metric_inputs_ready,
            "fabrication_check": target_record["fabrication_check"],
            "prediction_score_derivation_check": target_record[
                "prediction_score_derivation_check"
            ],
            "independent_resampling_check": target_record[
                "independent_resampling_check"
            ],
            "inference_check": "PASS",
            "checkpoint_check": "PASS",
            "torch_stim_pymatching_check": "PASS",
            "metric_computation_check": "PASS",
            "score_prediction_repair_check": "PASS",
            "raw_tensor_export_check": "PASS",
        }
        records.append(readiness_record)
    validate_pairing_readiness_records(records)
    return records


def validate_pairing_readiness_records(records: list[dict[str, Any]]) -> None:
    """Validate B159 prediction-target pairing readiness records."""

    required = {
        "case_id",
        "same_sample_identity",
        "target_payload_present",
        "target_payload_source",
        "target_source_provenance",
        "downstream_ready",
        "final_export_status",
        "consolidated_status",
        "prediction_record_present",
        "prediction_source",
        "prediction_reference_status",
        "score_reference_status",
        "pairing_status",
        "same_sample_pairing_status",
        "metric_readiness_status",
        "metric_inputs_ready",
        "fabrication_check",
        "prediction_score_derivation_check",
        "independent_resampling_check",
        "inference_check",
        "checkpoint_check",
        "torch_stim_pymatching_check",
        "metric_computation_check",
        "score_prediction_repair_check",
        "raw_tensor_export_check",
    }
    if not records:
        raise ValueError("B159 records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B159 record schema mismatch")
        if record["target_payload_present"] is not True:
            raise ValueError("B159 target payload missing")
        if record["downstream_ready"] is not True:
            raise ValueError("B159 target downstream readiness mismatch")
        if record["prediction_record_present"] is not True:
            raise ValueError("B159 prediction reference missing")
        if record["pairing_status"] != "PAIRED_REFERENCE_ONLY":
            raise ValueError("B159 pairing status mismatch")
        if record["same_sample_pairing_status"] != "PASS":
            raise ValueError("B159 same-sample pairing mismatch")
        if record["metric_inputs_ready"] is not False:
            raise ValueError("B159 must not mark metric inputs ready yet")
        if record["metric_readiness_status"] != (
            "NOT_READY_PREDICTION_OR_SCORE_UNAVAILABLE"
        ):
            raise ValueError("B159 metric readiness status mismatch")
        if record["prediction_reference_status"] != "UNAVAILABLE_REFERENCE":
            raise ValueError("B159 prediction reference status mismatch")
        if record["score_reference_status"] != "UNAVAILABLE_REFERENCE":
            raise ValueError("B159 score reference status mismatch")
        for key in (
            "fabrication_check",
            "prediction_score_derivation_check",
            "independent_resampling_check",
            "inference_check",
            "checkpoint_check",
            "torch_stim_pymatching_check",
            "metric_computation_check",
            "score_prediction_repair_check",
            "raw_tensor_export_check",
        ):
            if record[key] != "PASS":
                raise ValueError(f"B159 record check mismatch: {key}")


def build_pairing_readiness_artifact() -> dict[str, Any]:
    """Build the B159 pairing readiness JSON artifact."""

    target_artifact = load_b158_target_consolidation_artifact()
    prediction_records = load_prediction_reference_records()
    records = build_pairing_readiness_records(
        target_artifact["records"],
        prediction_records,
    )
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_target_consolidation_artifact": str(
            INPUT_TARGET_CONSOLIDATION_ARTIFACT
        ),
        "prediction_reference_source": str(PREDICTION_REFERENCE_SOURCE),
        "pairing_scope": PAIRING_SCOPE,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "pairing_call_chain": (
            "B158 target consolidation JSON -> existing prediction/score "
            "reference JSONL -> B159 pairing readiness builder -> "
            "prediction-target pairing readiness records"
        ),
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": "pairing_readiness_only",
        "metric_ready_count": sum(1 for record in records if record["metric_inputs_ready"]),
        "safety_checks": {
            "no_target_value_invention": True,
            "no_target_derived_from_prediction_score": True,
            "no_independent_target_resampling": True,
            "no_model_inference": True,
            "no_checkpoint_loading_deserialization": True,
            "no_torch_stim_pymatching_execution": True,
            "no_metric_computation": True,
            "no_score_prediction_repair": True,
            "no_training_retraining_benchmark_timing_d7": True,
            "no_paper_comparison": True,
            "no_performance_claim": True,
            "no_raw_tensor_export": True,
            "no_docs_regeneration": True,
            "no_zip_regeneration": True,
            "no_evidence_zip": True,
        },
        "records": records,
    }
    validate_pairing_readiness_artifact(artifact)
    return artifact


def validate_pairing_readiness_artifact(artifact: dict[str, Any]) -> None:
    """Validate B159 pairing readiness artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_target_consolidation_artifact",
        "prediction_reference_source",
        "pairing_scope",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B159 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B159 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B159 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B159 head mismatch")
    if artifact["input_target_consolidation_artifact"] != str(
        INPUT_TARGET_CONSOLIDATION_ARTIFACT
    ):
        raise ValueError("B159 input target artifact mismatch")
    if artifact["prediction_reference_source"] != str(PREDICTION_REFERENCE_SOURCE):
        raise ValueError("B159 prediction reference source mismatch")
    validate_pairing_readiness_records(artifact["records"])
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B159 metric computation status mismatch")
    if artifact["metric_ready_count"] != 0:
        raise ValueError("B159 metric-ready count mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B159 safety check mismatch")


def build_pairing_readiness_table(artifact: dict[str, Any]) -> str:
    """Build B159 CSV table."""

    validate_pairing_readiness_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for record in artifact["records"]:
        row = {
            "case_id": str(record["case_id"]),
            "same_sample_identity": str(record["same_sample_identity"]["case_id"]),
            "target_payload_present": str(record["target_payload_present"]).lower(),
            "downstream_ready": str(record["downstream_ready"]).lower(),
            "prediction_record_present": str(
                record["prediction_record_present"]
            ).lower(),
            "pairing_status": str(record["pairing_status"]),
            "same_sample_pairing_status": str(record["same_sample_pairing_status"]),
            "metric_readiness_status": str(record["metric_readiness_status"]),
            "metric_inputs_ready": str(record["metric_inputs_ready"]).lower(),
            "inference_check": str(record["inference_check"]),
            "metric_computation_check": str(record["metric_computation_check"]),
            "score_prediction_repair_check": str(
                record["score_prediction_repair_check"]
            ),
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    return "\n".join(lines) + "\n"


def build_pairing_readiness_report(artifact: dict[str, Any]) -> str:
    """Build B159 Markdown report."""

    validate_pairing_readiness_artifact(artifact)
    lines = [
        "# B159PSXTR Prediction Target Pairing Readiness",
        "",
        "## Purpose",
        "Wire downstream-ready target payload records to existing prediction/score reference records by same-sample identity.",
        "",
        "## B158 target consolidation input artifact used",
        f"`{artifact['input_target_consolidation_artifact']}`",
        "",
        "## Prediction reference source used",
        f"`{artifact['prediction_reference_source']}`",
        "",
        "## Pairing call chain",
        f"`{artifact['pairing_call_chain']}`",
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Pairing record count",
        str(len(artifact["records"])),
        "",
        "## Metric-ready count",
        str(artifact["metric_ready_count"]),
        "",
        "## Readiness status",
        "Prediction/score reference records were paired by case_id, but metric inputs remain not ready because prediction and score references are unavailable.",
        "",
        "## Safety checks",
        "No model inference, metrics, score/prediction repair, independent resampling, target fabrication, raw tensor export, docs regeneration, zip regeneration, or evidence zip creation occurred.",
        "No checkpoint loading/deserialization, torch, Stim, PyMatching, training, retraining, benchmarking, timing, d=7 work, paper comparison, or performance claim occurred.",
        "",
    ]
    return "\n".join(lines)


def write_pairing_readiness_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B159 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B159 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_pairing_readiness_artifact()
    table = build_pairing_readiness_table(artifact)
    report = build_pairing_readiness_report(artifact)
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(table, encoding="utf-8")
    (root / REPORT_PATH).write_text(report, encoding="utf-8")
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B159 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_pairing_readiness_artifacts()


if __name__ == "__main__":
    main()
