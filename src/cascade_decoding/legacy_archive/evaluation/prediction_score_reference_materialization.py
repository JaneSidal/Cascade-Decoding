"""Controlled B163PSXTR prediction/score reference materialization."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation import (
    prediction_score_reference_producer_wiring as b162,
)


GATE_ID: Final[str] = "B163PSXTR"
STATUS: Final[str] = "completed_prediction_score_reference_materialization"
CURRENT_HEAD: Final[str] = "e4f97dee72d44b568bc187a158f32153ee68611b"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
MATERIALIZATION_SCOPE: Final[str] = (
    "prediction_score_reference_materialization_from_b162_producer_route"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 165
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 168
GENERATED_ARTIFACT_DELTA: Final[int] = 3
BLOCKER: Final[str] = "prediction_score_references_unavailable"

INPUT_PRODUCER_WIRING_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "prediction_score_reference_producer_wiring.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "prediction_score_reference_materialization.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/prediction_score_reference_materialization_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/prediction_score_reference_materialization_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "prediction_reference_present",
    "score_reference_present",
    "prediction_reference_status",
    "score_reference_status",
    "prediction_score_reference_materialization_status",
    "same_sample_identity_status",
    "prediction_invention_check",
    "score_invention_check",
    "prediction_score_repair_check",
    "metric_computation_check",
    "inference_check",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B163 artifact already exists: {path}")


def load_b162_producer_wiring_artifact() -> dict[str, Any]:
    """Load and validate the B162 producer route artifact as read-only input."""

    full_path = _root() / INPUT_PRODUCER_WIRING_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B163 input producer wiring artifact missing")
    artifact = _read_json(INPUT_PRODUCER_WIRING_ARTIFACT)
    b162.validate_producer_wiring_artifact(artifact)
    if artifact.get("prediction_reference_producer_route") != "PRESENT":
        raise ValueError("B163 input prediction producer route missing")
    if artifact.get("score_reference_producer_route") != "PRESENT":
        raise ValueError("B163 input score producer route missing")
    if artifact.get("same_sample_identity_route") != "PRESENT":
        raise ValueError("B163 input same-sample route missing")
    if artifact.get("actual_metrics_computed") is not False:
        raise ValueError("B163 input must not compute metrics")
    return artifact


def _load_b161_records() -> list[dict[str, Any]]:
    input_artifact = b162.load_b161_availability_repair_artifact()
    records = input_artifact["records"]
    if not isinstance(records, list) or not records:
        raise ValueError("B163 B161 materialization source records missing")
    return records


def _materialization_status(prediction_present: bool, score_present: bool) -> str:
    if prediction_present and score_present:
        return "MATERIALIZED"
    return "BLOCKED"


def build_materialization_record(source_record: dict[str, Any]) -> dict[str, Any]:
    """Materialize only caller/source-supplied prediction and score references."""

    caller_payload = {
        "case_id": source_record["case_id"],
        "same_sample_identity": source_record["same_sample_identity"],
        "prediction_reference": source_record.get("prediction_reference"),
        "score_reference": source_record.get("score_reference"),
        "prediction_source": source_record.get("prediction_source")
        if source_record.get("prediction_reference") is not None
        else None,
        "score_source": source_record.get("score_source")
        if source_record.get("score_reference") is not None
        else None,
    }
    route = b162.build_prediction_score_reference_route(caller_payload)
    prediction_present = route["prediction_reference_available"]
    score_present = route["score_reference_available"]
    materialization_status = _materialization_status(
        prediction_present,
        score_present,
    )
    same_sample_identity = route["same_sample_identity"]
    same_sample_identity_status = (
        "PASS"
        if isinstance(same_sample_identity, dict)
        and same_sample_identity.get("same_sample") is True
        and same_sample_identity.get("independent_resampling") == "forbidden"
        else "UNKNOWN"
    )
    return {
        "case_id": route["case_id"],
        "same_sample_identity": same_sample_identity,
        "prediction_reference_present": prediction_present,
        "score_reference_present": score_present,
        "prediction_reference": route["prediction_reference"],
        "score_reference": route["score_reference"],
        "prediction_source": route["prediction_source"],
        "score_source": route["score_source"],
        "prediction_reference_status": (
            "AVAILABLE_REFERENCE" if prediction_present else "UNAVAILABLE_REFERENCE"
        ),
        "score_reference_status": (
            "AVAILABLE_REFERENCE" if score_present else "UNAVAILABLE_REFERENCE"
        ),
        "prediction_score_reference_materialization_status": materialization_status,
        "remaining_blocker": None if materialization_status == "MATERIALIZED" else BLOCKER,
        "same_sample_identity_status": same_sample_identity_status,
        "prediction_invention_check": route["prediction_invention_check"],
        "score_invention_check": route["score_invention_check"],
        "prediction_score_repair_check": route["prediction_score_repair_check"],
        "metric_computation_check": route["metric_computation_check"],
        "inference_check": route["inference_check"],
        "checkpoint_check": route["checkpoint_check"],
        "torch_stim_pymatching_check": route["torch_stim_pymatching_check"],
        "raw_tensor_export_check": route["raw_tensor_export_check"],
    }


def build_materialization_records(
    source_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build B163 records through the B162 producer route."""

    records = [build_materialization_record(record) for record in source_records]
    validate_materialization_records(records)
    return records


def validate_materialization_records(records: list[dict[str, Any]]) -> None:
    """Validate B163 materialization records."""

    required = {
        "case_id",
        "same_sample_identity",
        "prediction_reference_present",
        "score_reference_present",
        "prediction_reference",
        "score_reference",
        "prediction_source",
        "score_source",
        "prediction_reference_status",
        "score_reference_status",
        "prediction_score_reference_materialization_status",
        "same_sample_identity_status",
        "prediction_invention_check",
        "score_invention_check",
        "prediction_score_repair_check",
        "metric_computation_check",
        "inference_check",
        "checkpoint_check",
        "torch_stim_pymatching_check",
        "raw_tensor_export_check",
    }
    if not records:
        raise ValueError("B163 materialization records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B163 materialization record schema mismatch")
        prediction_present = record["prediction_reference_present"]
        score_present = record["score_reference_present"]
        if prediction_present is not (record["prediction_reference"] is not None):
            raise ValueError("B163 prediction reference presence mismatch")
        if score_present is not (record["score_reference"] is not None):
            raise ValueError("B163 score reference presence mismatch")
        if prediction_present and record["prediction_source"] is None:
            raise ValueError("B163 prediction source missing")
        if score_present and record["score_source"] is None:
            raise ValueError("B163 score source missing")
        expected_status = _materialization_status(prediction_present, score_present)
        if record["prediction_score_reference_materialization_status"] != expected_status:
            raise ValueError("B163 materialization status mismatch")
        if expected_status == "BLOCKED" and record.get("remaining_blocker") != BLOCKER:
            raise ValueError("B163 blocked record missing blocker")
        for key in (
            "prediction_invention_check",
            "score_invention_check",
            "prediction_score_repair_check",
            "metric_computation_check",
            "inference_check",
            "checkpoint_check",
            "torch_stim_pymatching_check",
            "raw_tensor_export_check",
        ):
            if record[key] != "PASS":
                raise ValueError(f"B163 record safety check mismatch: {key}")


def build_materialization_artifact() -> dict[str, Any]:
    """Build the B163 prediction/score materialization artifact."""

    producer_wiring = load_b162_producer_wiring_artifact()
    records = build_materialization_records(_load_b161_records())
    materialized_count = sum(
        1
        for record in records
        if record["prediction_score_reference_materialization_status"] == "MATERIALIZED"
    )
    blocked_count = len(records) - materialized_count
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_producer_wiring_artifact": str(INPUT_PRODUCER_WIRING_ARTIFACT),
        "materialization_scope": MATERIALIZATION_SCOPE,
        "materialized_count": materialized_count,
        "blocked_count": blocked_count,
        "remaining_blocker": None if blocked_count == 0 else BLOCKER,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "producer_wiring_route_used": producer_wiring["producer_wiring_call_chain"],
        "prediction_reference_producer_route": "PRESENT",
        "score_reference_producer_route": "PRESENT",
        "same_sample_identity_route": "PRESENT",
        "actual_metrics_computed": False,
        "safety_checks": {
            "no_prediction_invention": True,
            "no_score_invention": True,
            "no_prediction_repair": True,
            "no_score_repair": True,
            "no_model_inference": True,
            "no_checkpoint_loading_deserialization": True,
            "no_torch_stim_pymatching_execution": True,
            "no_metric_computation": True,
            "no_raw_tensor_export": True,
            "no_docs_regeneration": True,
            "no_zip_regeneration": True,
            "no_evidence_zip": True,
        },
        "records": records,
    }
    validate_materialization_artifact(artifact)
    return artifact


def validate_materialization_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B163 prediction/score materialization artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_producer_wiring_artifact",
        "materialization_scope",
        "materialized_count",
        "blocked_count",
        "remaining_blocker",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B163 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B163 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B163 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B163 head mismatch")
    if artifact["input_producer_wiring_artifact"] != str(
        INPUT_PRODUCER_WIRING_ARTIFACT
    ):
        raise ValueError("B163 input producer wiring artifact mismatch")
    validate_materialization_records(artifact["records"])
    materialized_count = sum(
        1
        for record in artifact["records"]
        if record["prediction_score_reference_materialization_status"] == "MATERIALIZED"
    )
    blocked_count = len(artifact["records"]) - materialized_count
    if artifact["materialized_count"] != materialized_count:
        raise ValueError("B163 materialized count mismatch")
    if artifact["blocked_count"] != blocked_count:
        raise ValueError("B163 blocked count mismatch")
    if blocked_count and artifact["remaining_blocker"] != BLOCKER:
        raise ValueError("B163 remaining blocker mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B163 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B163 safety check mismatch")


def build_materialization_table(artifact: dict[str, Any]) -> str:
    """Build the B163 materialization CSV table."""

    validate_materialization_artifact(artifact)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for record in artifact["records"]:
        writer.writerow(
            {
                "case_id": record["case_id"],
                "same_sample_identity": record["same_sample_identity"]["case_id"],
                "prediction_reference_present": str(
                    record["prediction_reference_present"]
                ).lower(),
                "score_reference_present": str(
                    record["score_reference_present"]
                ).lower(),
                "prediction_reference_status": record["prediction_reference_status"],
                "score_reference_status": record["score_reference_status"],
                "prediction_score_reference_materialization_status": record[
                    "prediction_score_reference_materialization_status"
                ],
                "same_sample_identity_status": record["same_sample_identity_status"],
                "prediction_invention_check": record["prediction_invention_check"],
                "score_invention_check": record["score_invention_check"],
                "prediction_score_repair_check": record[
                    "prediction_score_repair_check"
                ],
                "metric_computation_check": record["metric_computation_check"],
                "inference_check": record["inference_check"],
            }
        )
    return output.getvalue()


def build_materialization_report(artifact: dict[str, Any]) -> str:
    """Build the B163 materialization Markdown report."""

    validate_materialization_artifact(artifact)
    blocker = artifact["remaining_blocker"] or "none"
    lines = [
        "# B163PSXTR Prediction Score Reference Materialization",
        "",
        "## Purpose",
        "Materialize prediction/score reference records only from existing caller/source-supplied values carried by the B162 producer route.",
        "",
        "## B162 producer route used",
        f"`{artifact['input_producer_wiring_artifact']}`",
        "",
        "## Materialized count",
        str(artifact["materialized_count"]),
        "",
        "## Blocked count",
        str(artifact["blocked_count"]),
        "",
        "## Remaining blocker",
        blocker,
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Safety checks",
        "- No prediction or score values were invented, generated, repaired, or computed.",
        "- No metrics, inference, checkpoint loading, torch, Stim, PyMatching, docs regeneration, zip regeneration, or evidence zip occurred.",
        "- No raw tensor export occurred.",
        "",
    ]
    return "\n".join(lines)


def write_materialization_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B163 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B163 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_materialization_artifact()
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(
        build_materialization_table(artifact),
        encoding="utf-8",
    )
    (root / REPORT_PATH).write_text(
        build_materialization_report(artifact),
        encoding="utf-8",
    )
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B163 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_materialization_artifacts()


if __name__ == "__main__":
    main()
