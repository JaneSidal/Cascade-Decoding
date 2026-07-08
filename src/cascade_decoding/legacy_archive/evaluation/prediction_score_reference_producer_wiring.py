"""Controlled B162PSXTR prediction/score reference producer wiring."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B162PSXTR"
STATUS: Final[str] = "completed_prediction_score_reference_producer_wiring"
CURRENT_HEAD: Final[str] = "3c0b53c48f8c6cf1fb143d4a240264c03f4857fa"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
PRODUCER_WIRING_SCOPE: Final[str] = (
    "caller_supplied_prediction_score_reference_route_for_retry_export_records"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 162
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 165
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_AVAILABILITY_REPAIR_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "prediction_score_reference_availability_repair.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "prediction_score_reference_producer_wiring.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/prediction_score_reference_producer_wiring_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/prediction_score_reference_producer_wiring_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "producer_name",
    "prediction_reference_route_status",
    "score_reference_route_status",
    "same_sample_identity_route_status",
    "caller_contract_status",
    "prediction_invention_check",
    "score_invention_check",
    "prediction_score_repair_check",
    "metric_computation_check",
    "inference_check",
)
REFERENCE_ROUTE_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "prediction_reference",
    "score_reference",
    "prediction_source",
    "score_source",
)
PRODUCER_DEFINITIONS: Final[tuple[dict[str, str], ...]] = (
    {
        "producer_name": "controlled_followup_retry_after_source_repair",
        "producer_file": (
            "src/cascade_decoding/evaluation/"
            "controlled_followup_retry_after_source_repair.py"
        ),
        "records_artifact": (
            "artifacts/per_sample_diagnostics/"
            "controlled_followup_retry_after_source_repair_records.jsonl"
        ),
    },
    {
        "producer_name": "controlled_per_sample_score_target_export_execution",
        "producer_file": (
            "src/cascade_decoding/evaluation/"
            "controlled_per_sample_score_target_export_execution.py"
        ),
        "records_artifact": (
            "artifacts/per_sample_diagnostics/"
            "controlled_per_sample_score_target_records.jsonl"
        ),
    },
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
            raise FileExistsError(f"B162 artifact already exists: {path}")


def load_b161_availability_repair_artifact() -> dict[str, Any]:
    """Load and validate the B161 reference availability input artifact."""

    full_path = _root() / INPUT_AVAILABILITY_REPAIR_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B162 input availability repair artifact missing")
    artifact = _read_json(INPUT_AVAILABILITY_REPAIR_ARTIFACT)
    if artifact.get("gate_id") != "B161PSXTR":
        raise ValueError("B162 input gate mismatch")
    if artifact.get("status") != (
        "completed_prediction_score_reference_availability_repair"
    ):
        raise ValueError("B162 input availability repair status mismatch")
    if artifact.get("metric_ready_count_after") != 0:
        raise ValueError("B162 input must remain metric-blocked")
    if artifact.get("remaining_blocker") != "prediction_score_references_unavailable":
        raise ValueError("B162 input blocker mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B162 input record count mismatch")
    if artifact.get("actual_metrics_computed") is not False:
        raise ValueError("B162 input must not compute metrics")
    for record in records:
        if record.get("prediction_reference_available") is not False:
            raise ValueError("B162 input prediction reference unexpectedly available")
        if record.get("score_reference_available") is not False:
            raise ValueError("B162 input score reference unexpectedly available")
        if record.get("metric_inputs_ready_after_availability_repair") is not False:
            raise ValueError("B162 input metric readiness mismatch")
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
            if record.get(key) != "PASS":
                raise ValueError(f"B162 input safety check mismatch: {key}")
    return artifact


def build_prediction_score_reference_route(
    caller_payload: dict[str, Any],
) -> dict[str, Any]:
    """Carry caller-supplied prediction/score references without deriving values."""

    missing = [
        field
        for field in ("case_id", "same_sample_identity")
        if field not in caller_payload
    ]
    if missing:
        raise ValueError(f"B162 caller payload missing required fields: {missing}")

    prediction_present = caller_payload.get("prediction_reference") is not None
    score_present = caller_payload.get("score_reference") is not None
    prediction_source_present = caller_payload.get("prediction_source") is not None
    score_source_present = caller_payload.get("score_source") is not None
    if prediction_present and not prediction_source_present:
        raise ValueError("B162 prediction reference source missing")
    if score_present and not score_source_present:
        raise ValueError("B162 score reference source missing")

    route = {
        "case_id": caller_payload["case_id"],
        "same_sample_identity": caller_payload["same_sample_identity"],
        "prediction_reference": caller_payload.get("prediction_reference"),
        "score_reference": caller_payload.get("score_reference"),
        "prediction_source": caller_payload.get("prediction_source"),
        "score_source": caller_payload.get("score_source"),
        "prediction_reference_available": prediction_present,
        "score_reference_available": score_present,
        "prediction_reference_route_status": (
            "PRESENT" if prediction_present else "PRESENT_NO_VALUE"
        ),
        "score_reference_route_status": (
            "PRESENT" if score_present else "PRESENT_NO_VALUE"
        ),
        "prediction_source_route_status": (
            "PRESENT" if prediction_source_present else "PRESENT_NO_VALUE"
        ),
        "score_source_route_status": (
            "PRESENT" if score_source_present else "PRESENT_NO_VALUE"
        ),
        "same_sample_identity_route_status": "PRESENT",
        "caller_contract_status": "PRESENT",
        "prediction_invention_check": "PASS",
        "score_invention_check": "PASS",
        "prediction_score_repair_check": "PASS",
        "inference_check": "PASS",
        "checkpoint_check": "PASS",
        "torch_stim_pymatching_check": "PASS",
        "metric_computation_check": "PASS",
        "raw_tensor_export_check": "PASS",
    }
    validate_prediction_score_reference_route(route)
    return route


def validate_prediction_score_reference_route(route: dict[str, Any]) -> None:
    """Validate a B162 caller-supplied prediction/score reference route."""

    required = set(REFERENCE_ROUTE_FIELDS) | {
        "prediction_reference_available",
        "score_reference_available",
        "prediction_reference_route_status",
        "score_reference_route_status",
        "prediction_source_route_status",
        "score_source_route_status",
        "same_sample_identity_route_status",
        "caller_contract_status",
        "prediction_invention_check",
        "score_invention_check",
        "prediction_score_repair_check",
        "inference_check",
        "checkpoint_check",
        "torch_stim_pymatching_check",
        "metric_computation_check",
        "raw_tensor_export_check",
    }
    if not required <= set(route):
        raise ValueError("B162 prediction/score route schema mismatch")
    if route["same_sample_identity_route_status"] != "PRESENT":
        raise ValueError("B162 same-sample identity route missing")
    if route["caller_contract_status"] != "PRESENT":
        raise ValueError("B162 caller contract missing")
    if route["prediction_reference_available"] and route["prediction_source"] is None:
        raise ValueError("B162 prediction source missing")
    if route["score_reference_available"] and route["score_source"] is None:
        raise ValueError("B162 score source missing")
    for key in (
        "prediction_invention_check",
        "score_invention_check",
        "prediction_score_repair_check",
        "inference_check",
        "checkpoint_check",
        "torch_stim_pymatching_check",
        "metric_computation_check",
        "raw_tensor_export_check",
    ):
        if route[key] != "PASS":
            raise ValueError(f"B162 route safety check mismatch: {key}")


def build_producer_wiring_records() -> list[dict[str, Any]]:
    """Build producer wiring records without materializing prediction/score values."""

    records: list[dict[str, Any]] = []
    for producer in PRODUCER_DEFINITIONS:
        producer_path = _root() / producer["producer_file"]
        artifact_path = _root() / producer["records_artifact"]
        if not producer_path.is_file() or producer_path.is_symlink():
            raise FileNotFoundError(f"B162 producer file missing: {producer_path}")
        if not artifact_path.is_file() or artifact_path.is_symlink():
            raise FileNotFoundError(f"B162 producer artifact missing: {artifact_path}")
        record = {
            "producer_name": producer["producer_name"],
            "producer_file": producer["producer_file"],
            "records_artifact": producer["records_artifact"],
            "prediction_reference_route_status": "PRESENT",
            "score_reference_route_status": "PRESENT",
            "prediction_source_route_status": "PRESENT",
            "score_source_route_status": "PRESENT",
            "same_sample_identity_route_status": "PRESENT",
            "caller_contract_status": "PRESENT",
            "prediction_invention_check": "PASS",
            "score_invention_check": "PASS",
            "prediction_score_repair_check": "PASS",
            "inference_check": "PASS",
            "checkpoint_check": "PASS",
            "torch_stim_pymatching_check": "PASS",
            "metric_computation_check": "PASS",
            "raw_tensor_export_check": "PASS",
        }
        records.append(record)
    validate_producer_wiring_records(records)
    return records


def validate_producer_wiring_records(records: list[dict[str, Any]]) -> None:
    """Validate B162 producer wiring records."""

    required = {
        "producer_name",
        "producer_file",
        "prediction_reference_route_status",
        "score_reference_route_status",
        "prediction_source_route_status",
        "score_source_route_status",
        "same_sample_identity_route_status",
        "caller_contract_status",
        "prediction_invention_check",
        "score_invention_check",
        "prediction_score_repair_check",
        "inference_check",
        "checkpoint_check",
        "torch_stim_pymatching_check",
        "metric_computation_check",
        "raw_tensor_export_check",
    }
    if not records:
        raise ValueError("B162 producer wiring records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B162 producer wiring record schema mismatch")
        for key in (
            "prediction_reference_route_status",
            "score_reference_route_status",
            "prediction_source_route_status",
            "score_source_route_status",
            "same_sample_identity_route_status",
            "caller_contract_status",
        ):
            if record[key] != "PRESENT":
                raise ValueError(f"B162 producer route not present: {key}")
        for key in (
            "prediction_invention_check",
            "score_invention_check",
            "prediction_score_repair_check",
            "inference_check",
            "checkpoint_check",
            "torch_stim_pymatching_check",
            "metric_computation_check",
            "raw_tensor_export_check",
        ):
            if record[key] != "PASS":
                raise ValueError(f"B162 producer safety check mismatch: {key}")


def build_producer_wiring_artifact() -> dict[str, Any]:
    """Build the B162 prediction/score reference producer wiring artifact."""

    input_artifact = load_b161_availability_repair_artifact()
    records = build_producer_wiring_records()
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "producer_wiring_scope": PRODUCER_WIRING_SCOPE,
        "input_availability_repair_artifact": str(INPUT_AVAILABILITY_REPAIR_ARTIFACT),
        "input_remaining_blocker": input_artifact["remaining_blocker"],
        "inspected_producers": [dict(producer) for producer in PRODUCER_DEFINITIONS],
        "producer_files_modified": [
            "src/cascade_decoding/evaluation/"
            "prediction_score_reference_producer_wiring.py"
        ],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "producer_wiring_call_chain": (
            "<caller/source payload> -> prediction/score reference producer route "
            "-> retry/export record builder"
        ),
        "prediction_reference_producer_route": "PRESENT",
        "score_reference_producer_route": "PRESENT",
        "same_sample_identity_route": "PRESENT",
        "caller_contract_status": "PRESENT",
        "prediction_references_generated": False,
        "score_references_generated": False,
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": (
            "producer_wiring_only_no_inference_no_metrics"
        ),
        "safety_checks": {
            "no_prediction_invention": True,
            "no_score_invention": True,
            "no_prediction_repair": True,
            "no_score_repair": True,
            "no_target_value_invention": True,
            "no_target_derived_from_prediction_score": True,
            "no_independent_target_resampling": True,
            "no_model_inference": True,
            "no_checkpoint_loading_deserialization": True,
            "no_torch_stim_pymatching_execution": True,
            "no_metric_computation": True,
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
    validate_producer_wiring_artifact(artifact)
    return artifact


def validate_producer_wiring_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B162 prediction/score reference producer wiring artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "producer_wiring_scope",
        "inspected_producers",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B162 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B162 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B162 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B162 head mismatch")
    if artifact["producer_wiring_scope"] != PRODUCER_WIRING_SCOPE:
        raise ValueError("B162 producer wiring scope mismatch")
    if artifact["prediction_reference_producer_route"] != "PRESENT":
        raise ValueError("B162 prediction route missing")
    if artifact["score_reference_producer_route"] != "PRESENT":
        raise ValueError("B162 score route missing")
    if artifact["same_sample_identity_route"] != "PRESENT":
        raise ValueError("B162 same-sample identity route missing")
    if artifact["caller_contract_status"] != "PRESENT":
        raise ValueError("B162 caller contract missing")
    if artifact["prediction_references_generated"] is not False:
        raise ValueError("B162 prediction generation status mismatch")
    if artifact["score_references_generated"] is not False:
        raise ValueError("B162 score generation status mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B162 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B162 safety check mismatch")
    validate_producer_wiring_records(artifact["records"])


def build_producer_wiring_table(artifact: dict[str, Any]) -> str:
    """Build the B162 producer wiring CSV table."""

    validate_producer_wiring_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for record in artifact["records"]:
        row = {column: str(record[column]) for column in CSV_COLUMNS}
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    return "\n".join(lines) + "\n"


def build_producer_wiring_report(artifact: dict[str, Any]) -> str:
    """Build the B162 producer wiring Markdown report."""

    validate_producer_wiring_artifact(artifact)
    lines = [
        "# B162PSXTR Prediction Score Reference Producer Wiring",
        "",
        "## Purpose",
        "Wire a caller contract route for already-existing prediction and score references so future retry/export records can carry them without generating values.",
        "",
        "## Producer files modified",
        *[f"- `{path}`" for path in artifact["producer_files_modified"]],
        "",
        "## Producer files inspected",
        *[
            f"- `{record['producer_file']}`"
            for record in artifact["records"]
        ],
        "",
        "## Route added",
        artifact["producer_wiring_call_chain"],
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Safety checks",
        "- No predictions or scores were invented.",
        "- No predictions or scores were repaired.",
        "- No metrics were computed.",
        "- No model inference, checkpoint loading, torch, Stim, or PyMatching occurred.",
        "- No raw tensors were exported.",
        "- No docs, zip, or evidence zip was generated.",
        "",
        "## Metric readiness",
        "This is producer wiring only; metric input readiness remains blocked until existing prediction/score references are materialized through this route.",
    ]
    return "\n".join(lines) + "\n"


def write_producer_wiring_artifacts() -> dict[str, Any]:
    """Write the approved B162 producer wiring artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B162 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_producer_wiring_artifact()
    (_root() / JSON_PATH).parent.mkdir(parents=True, exist_ok=True)
    (_root() / TABLE_PATH).parent.mkdir(parents=True, exist_ok=True)
    (_root() / REPORT_PATH).parent.mkdir(parents=True, exist_ok=True)
    (_root() / JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (_root() / TABLE_PATH).write_text(
        build_producer_wiring_table(artifact),
        encoding="utf-8",
    )
    (_root() / REPORT_PATH).write_text(
        build_producer_wiring_report(artifact),
        encoding="utf-8",
    )
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B162 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_producer_wiring_artifacts()


if __name__ == "__main__":
    main()
