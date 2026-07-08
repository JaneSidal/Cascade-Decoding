"""Controlled B160PSXTR metric input bundle wiring."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B160PSXTR"
STATUS: Final[str] = "completed_metric_input_bundle_wiring"
CURRENT_HEAD: Final[str] = "611e6ad221cbe78933344e8fecbcdc4809e835c6"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
METRIC_INPUT_BUNDLE_SCOPE: Final[str] = (
    "metric_input_bundle_wiring_from_b159_prediction_target_pairing_readiness"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 156
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 159
GENERATED_ARTIFACT_DELTA: Final[int] = 3
METRIC_BLOCKER: Final[str] = "prediction_score_references_unavailable"

INPUT_PAIRING_READINESS_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/prediction_target_pairing_readiness.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/metric_input_bundle_wiring.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/metric_input_bundle_wiring_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/metric_input_bundle_wiring_report.md"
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
    "prediction_reference_status",
    "score_reference_status",
    "metric_inputs_ready",
    "metric_input_bundle_status",
    "metric_input_bundle_ready",
    "metric_blocker",
    "metric_computation_status",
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


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B160 artifact already exists: {path}")


def load_b159_pairing_readiness_artifact() -> dict[str, Any]:
    """Load and validate the B159 pairing readiness artifact."""

    full_path = _root() / INPUT_PAIRING_READINESS_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B160 input pairing readiness artifact missing")
    artifact = _read_json(INPUT_PAIRING_READINESS_ARTIFACT)
    if artifact.get("gate_id") != "B159PSXTR":
        raise ValueError("B160 input gate mismatch")
    if artifact.get("status") != "completed_prediction_target_pairing_readiness_wiring":
        raise ValueError("B160 input pairing readiness status mismatch")
    if artifact.get("actual_metrics_computed") is not False:
        raise ValueError("B160 input must not have computed metrics")
    if artifact.get("metric_ready_count") != 0:
        raise ValueError("B160 input metric-ready count mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B160 input pairing record count mismatch")
    for record in records:
        if record.get("target_payload_present") is not True:
            raise ValueError("B160 input target payload missing")
        if record.get("downstream_ready") is not True:
            raise ValueError("B160 input target downstream readiness mismatch")
        if record.get("prediction_record_present") is not True:
            raise ValueError("B160 input prediction reference missing")
        if record.get("prediction_reference_status") != "UNAVAILABLE_REFERENCE":
            raise ValueError("B160 input prediction reference status mismatch")
        if record.get("score_reference_status") != "UNAVAILABLE_REFERENCE":
            raise ValueError("B160 input score reference status mismatch")
        if record.get("metric_inputs_ready") is not False:
            raise ValueError("B160 input metric readiness mismatch")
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
            if record.get(key) != "PASS":
                raise ValueError(f"B160 input safety check mismatch: {key}")
    return artifact


def build_metric_input_bundle_records(
    pairing_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build metric input bundle records without computing metrics."""

    records: list[dict[str, Any]] = []
    for source_record in pairing_records:
        bundle_record = {
            "case_id": source_record["case_id"],
            "same_sample_identity": source_record["same_sample_identity"],
            "target_payload_present": source_record["target_payload_present"],
            "target_payload_source": source_record["target_payload_source"],
            "target_source_provenance": source_record["target_source_provenance"],
            "downstream_ready": source_record["downstream_ready"],
            "prediction_record_present": source_record["prediction_record_present"],
            "prediction_source": source_record["prediction_source"],
            "prediction_reference_status": source_record[
                "prediction_reference_status"
            ],
            "score_reference_status": source_record["score_reference_status"],
            "pairing_status": source_record["pairing_status"],
            "same_sample_pairing_status": source_record[
                "same_sample_pairing_status"
            ],
            "metric_readiness_status": source_record["metric_readiness_status"],
            "metric_inputs_ready": source_record["metric_inputs_ready"],
            "metric_input_bundle_status": "BLOCKED_INPUTS_UNAVAILABLE",
            "metric_input_bundle_ready": False,
            "metric_blocker": METRIC_BLOCKER,
            "prediction_input_status": "UNAVAILABLE",
            "score_input_status": "UNAVAILABLE",
            "target_input_status": "AVAILABLE",
            "metric_computation_status": "NOT_COMPUTED_INPUTS_UNAVAILABLE",
            "fabrication_check": source_record["fabrication_check"],
            "prediction_score_derivation_check": source_record[
                "prediction_score_derivation_check"
            ],
            "independent_resampling_check": source_record[
                "independent_resampling_check"
            ],
            "inference_check": source_record["inference_check"],
            "checkpoint_check": source_record["checkpoint_check"],
            "torch_stim_pymatching_check": source_record[
                "torch_stim_pymatching_check"
            ],
            "metric_computation_check": source_record["metric_computation_check"],
            "score_prediction_repair_check": source_record[
                "score_prediction_repair_check"
            ],
            "raw_tensor_export_check": source_record["raw_tensor_export_check"],
        }
        records.append(bundle_record)
    validate_metric_input_bundle_records(records)
    return records


def validate_metric_input_bundle_records(records: list[dict[str, Any]]) -> None:
    """Validate B160 metric input bundle records."""

    required = {
        "case_id",
        "same_sample_identity",
        "target_payload_present",
        "target_payload_source",
        "target_source_provenance",
        "downstream_ready",
        "prediction_record_present",
        "prediction_source",
        "prediction_reference_status",
        "score_reference_status",
        "pairing_status",
        "same_sample_pairing_status",
        "metric_readiness_status",
        "metric_inputs_ready",
        "metric_input_bundle_status",
        "metric_input_bundle_ready",
        "metric_blocker",
        "prediction_input_status",
        "score_input_status",
        "target_input_status",
        "metric_computation_status",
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
        raise ValueError("B160 records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B160 record schema mismatch")
        if record["target_payload_present"] is not True:
            raise ValueError("B160 target payload missing")
        if record["downstream_ready"] is not True:
            raise ValueError("B160 downstream target readiness mismatch")
        if record["prediction_record_present"] is not True:
            raise ValueError("B160 prediction reference missing")
        if record["prediction_reference_status"] != "UNAVAILABLE_REFERENCE":
            raise ValueError("B160 prediction reference status mismatch")
        if record["score_reference_status"] != "UNAVAILABLE_REFERENCE":
            raise ValueError("B160 score reference status mismatch")
        if record["metric_inputs_ready"] is not False:
            raise ValueError("B160 metric inputs must remain not ready")
        if record["metric_input_bundle_status"] != "BLOCKED_INPUTS_UNAVAILABLE":
            raise ValueError("B160 bundle status mismatch")
        if record["metric_input_bundle_ready"] is not False:
            raise ValueError("B160 bundle ready mismatch")
        if record["metric_blocker"] != METRIC_BLOCKER:
            raise ValueError("B160 metric blocker mismatch")
        if record["prediction_input_status"] != "UNAVAILABLE":
            raise ValueError("B160 prediction input status mismatch")
        if record["score_input_status"] != "UNAVAILABLE":
            raise ValueError("B160 score input status mismatch")
        if record["target_input_status"] != "AVAILABLE":
            raise ValueError("B160 target input status mismatch")
        if record["metric_computation_status"] != "NOT_COMPUTED_INPUTS_UNAVAILABLE":
            raise ValueError("B160 metric computation status mismatch")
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
                raise ValueError(f"B160 record check mismatch: {key}")


def build_metric_input_bundle_artifact() -> dict[str, Any]:
    """Build the B160 metric input bundle JSON artifact."""

    pairing = load_b159_pairing_readiness_artifact()
    records = build_metric_input_bundle_records(pairing["records"])
    metric_ready_count = sum(1 for record in records if record["metric_input_bundle_ready"])
    metric_blocked_count = sum(
        1 for record in records if record["metric_input_bundle_ready"] is False
    )
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_pairing_readiness_artifact": str(INPUT_PAIRING_READINESS_ARTIFACT),
        "metric_input_bundle_scope": METRIC_INPUT_BUNDLE_SCOPE,
        "metric_ready_count": metric_ready_count,
        "metric_blocked_count": metric_blocked_count,
        "metric_blocker": METRIC_BLOCKER,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "metric_input_bundle_call_chain": (
            "B159 pairing readiness JSON -> B160 metric input bundle builder -> "
            "metric input bundle records"
        ),
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": (
            "metric_input_bundle_wiring_only_prediction_score_unavailable"
        ),
        "safety_checks": {
            "no_prediction_invention": True,
            "no_score_invention": True,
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
    validate_metric_input_bundle_artifact(artifact)
    return artifact


def validate_metric_input_bundle_artifact(artifact: dict[str, Any]) -> None:
    """Validate B160 metric input bundle artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_pairing_readiness_artifact",
        "metric_input_bundle_scope",
        "metric_ready_count",
        "metric_blocked_count",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B160 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B160 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B160 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B160 head mismatch")
    if artifact["input_pairing_readiness_artifact"] != str(
        INPUT_PAIRING_READINESS_ARTIFACT
    ):
        raise ValueError("B160 input artifact mismatch")
    validate_metric_input_bundle_records(artifact["records"])
    if artifact["metric_ready_count"] != 0:
        raise ValueError("B160 metric-ready count mismatch")
    if artifact["metric_blocked_count"] != len(artifact["records"]):
        raise ValueError("B160 metric-blocked count mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B160 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B160 safety check mismatch")


def build_metric_input_bundle_table(artifact: dict[str, Any]) -> str:
    """Build B160 CSV table."""

    validate_metric_input_bundle_artifact(artifact)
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
            "prediction_reference_status": str(record["prediction_reference_status"]),
            "score_reference_status": str(record["score_reference_status"]),
            "metric_inputs_ready": str(record["metric_inputs_ready"]).lower(),
            "metric_input_bundle_status": str(record["metric_input_bundle_status"]),
            "metric_input_bundle_ready": str(
                record["metric_input_bundle_ready"]
            ).lower(),
            "metric_blocker": str(record["metric_blocker"]),
            "metric_computation_status": str(record["metric_computation_status"]),
            "inference_check": str(record["inference_check"]),
            "metric_computation_check": str(record["metric_computation_check"]),
            "score_prediction_repair_check": str(
                record["score_prediction_repair_check"]
            ),
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    return "\n".join(lines) + "\n"


def build_metric_input_bundle_report(artifact: dict[str, Any]) -> str:
    """Build B160 Markdown report."""

    validate_metric_input_bundle_artifact(artifact)
    lines = [
        "# B160PSXTR Metric Input Bundle Wiring",
        "",
        "## Purpose",
        "Create metric input bundle records from B159 pairing readiness records while preserving unavailable prediction and score references.",
        "",
        "## B159 pairing readiness input artifact used",
        f"`{artifact['input_pairing_readiness_artifact']}`",
        "",
        "## Metric input bundle call chain",
        f"`{artifact['metric_input_bundle_call_chain']}`",
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Input pairing record count",
        str(len(artifact["records"])),
        "",
        "## Metric-ready count",
        str(artifact["metric_ready_count"]),
        "",
        "## Metric-blocked count",
        str(artifact["metric_blocked_count"]),
        "",
        "## Blocker reason",
        artifact["metric_blocker"],
        "",
        "## Safety checks",
        "No metrics, model inference, score/prediction repair, independent resampling, target fabrication, raw tensor export, docs regeneration, zip regeneration, or evidence zip creation occurred.",
        "No checkpoint loading/deserialization, torch, Stim, PyMatching, training, retraining, benchmarking, timing, d=7 work, paper comparison, or performance claim occurred.",
        "",
    ]
    return "\n".join(lines)


def write_metric_input_bundle_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B160 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B160 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_metric_input_bundle_artifact()
    table = build_metric_input_bundle_table(artifact)
    report = build_metric_input_bundle_report(artifact)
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
        raise ValueError("B160 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_metric_input_bundle_artifacts()


if __name__ == "__main__":
    main()
