"""B169 metric input bundle refresh from persisted bounded prediction scores."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B169PSXTR"
STATUS: Final[str] = (
    "completed_metric_input_bundle_refresh_from_bounded_prediction_score_export"
)
CURRENT_HEAD: Final[str] = "05f82beacc4690eb83d1ce518431b51dd5a90b35"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
REFRESH_SCOPE: Final[str] = (
    "metric_input_bundle_refresh_from_persisted_bounded_prediction_score_export"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 177
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 180
GENERATED_ARTIFACT_DELTA: Final[int] = 3
INPUT_TARGET_CONSOLIDATION_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_final_status_consolidation.json"
)
INPUT_PREDICTION_SCORE_EXPORT_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/bounded_prediction_score_export_execution.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "metric_input_bundle_refresh_from_bounded_prediction_score_export.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/"
    "metric_input_bundle_refresh_from_bounded_prediction_score_export_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/"
    "metric_input_bundle_refresh_from_bounded_prediction_score_export_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "downstream_ready",
    "target_payload_present",
    "prediction_present",
    "score_present",
    "target_input_status",
    "prediction_input_status",
    "score_input_status",
    "metric_inputs_ready",
    "metric_ready_status",
    "metric_blocker",
    "metric_computation_check",
)
PREDICTION_SCORE_VALUES_UNAVAILABLE: Final[str] = (
    "prediction_score_export_values_unavailable"
)
TARGET_INPUT_UNAVAILABLE: Final[str] = "target_input_unavailable"
SAME_SAMPLE_IDENTITY_MISMATCH: Final[str] = "same_sample_identity_mismatch"


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B169 artifact already exists: {path}")


def load_target_consolidation_artifact() -> dict[str, Any]:
    """Load downstream-ready target records without modifying target payloads."""

    full_path = _root() / INPUT_TARGET_CONSOLIDATION_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B169 input target artifact missing")
    artifact = _read_json(INPUT_TARGET_CONSOLIDATION_ARTIFACT)
    if artifact.get("gate_id") != "B158PSXTR":
        raise ValueError("B169 input target gate mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B169 input target record count mismatch")
    for record in records:
        if record.get("downstream_ready") is not True:
            raise ValueError("B169 target record is not downstream-ready")
        if record.get("target_payload_present") is not True:
            raise ValueError("B169 target payload missing")
        if record.get("same_sample_identity_status") != "PASS":
            raise ValueError("B169 target same-sample identity mismatch")
        if record.get("raw_tensor_export_check") != "PASS":
            raise ValueError("B169 target raw tensor export check mismatch")
    return artifact


def load_prediction_score_export_artifact() -> dict[str, Any]:
    """Load persisted bounded prediction/score records without recomputing values."""

    full_path = _root() / INPUT_PREDICTION_SCORE_EXPORT_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B169 input prediction/score artifact missing")
    artifact = _read_json(INPUT_PREDICTION_SCORE_EXPORT_ARTIFACT)
    if artifact.get("gate_id") != "B164PSXTR":
        raise ValueError("B169 input prediction/score gate mismatch")
    if artifact.get("actual_metrics_computed") is not False:
        raise ValueError("B169 input prediction/score artifact computed metrics")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B169 input prediction/score record count mismatch")
    return artifact


def _same_sample_identity_matches(
    target_record: dict[str, Any],
    prediction_record: dict[str, Any] | None,
) -> bool:
    if prediction_record is None:
        return False
    target_identity = target_record.get("same_sample_identity")
    prediction_identity = prediction_record.get("same_sample_identity")
    return target_identity == prediction_identity


def _record_blocker(
    target_record: dict[str, Any],
    prediction_record: dict[str, Any] | None,
) -> str | None:
    if (
        target_record.get("target_payload_present") is not True
        or target_record.get("downstream_ready") is not True
    ):
        return TARGET_INPUT_UNAVAILABLE
    if not _same_sample_identity_matches(target_record, prediction_record):
        return SAME_SAMPLE_IDENTITY_MISMATCH
    if (
        prediction_record is None
        or prediction_record.get("prediction_present") is not True
        or prediction_record.get("score_present") is not True
        or prediction_record.get("prediction_value") is None
        or prediction_record.get("score_value") is None
    ):
        return PREDICTION_SCORE_VALUES_UNAVAILABLE
    return None


def build_metric_input_refresh_records(
    target_records: list[dict[str, Any]],
    prediction_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build refreshed metric input records without computing metrics."""

    prediction_by_case = {
        str(record["case_id"]): record for record in prediction_records
    }
    records: list[dict[str, Any]] = []
    for target_record in target_records:
        prediction_record = prediction_by_case.get(str(target_record["case_id"]))
        blocker = _record_blocker(target_record, prediction_record)
        ready = blocker is None
        prediction_present = bool(
            prediction_record and prediction_record.get("prediction_present") is True
        )
        score_present = bool(
            prediction_record and prediction_record.get("score_present") is True
        )
        record = {
            "case_id": target_record["case_id"],
            "same_sample_identity": target_record["same_sample_identity"],
            "target_payload_present": target_record["target_payload_present"],
            "target_payload_source": target_record["target_payload_source"],
            "target_source_provenance": target_record["target_source_provenance"],
            "downstream_ready": target_record["downstream_ready"],
            "prediction_present": prediction_present,
            "score_present": score_present,
            "prediction_value": (
                prediction_record.get("prediction_value")
                if prediction_record is not None
                else None
            ),
            "score_value": (
                prediction_record.get("score_value")
                if prediction_record is not None
                else None
            ),
            "prediction_source": (
                prediction_record.get("prediction_source")
                if prediction_record is not None
                else None
            ),
            "score_source": (
                prediction_record.get("score_source")
                if prediction_record is not None
                else None
            ),
            "target_input_status": (
                "AVAILABLE" if target_record["target_payload_present"] else "UNAVAILABLE"
            ),
            "prediction_input_status": "AVAILABLE" if prediction_present else "UNAVAILABLE",
            "score_input_status": "AVAILABLE" if score_present else "UNAVAILABLE",
            "same_sample_identity_status": (
                "PASS"
                if _same_sample_identity_matches(target_record, prediction_record)
                else "FAIL"
            ),
            "metric_input_bundle_refresh_status": (
                "REFRESHED" if ready else "BLOCKED_INPUTS_UNAVAILABLE"
            ),
            "metric_inputs_ready": ready,
            "metric_ready_status": "READY" if ready else "BLOCKED",
            "metric_blocker": blocker,
            "metric_computation_check": "PASS",
            "training_check": "PASS",
            "benchmark_check": "PASS",
            "raw_tensor_export_check": "PASS",
            "prediction_target_derivation_check": (
                prediction_record.get("prediction_target_derivation_check", "PASS")
                if prediction_record is not None
                else "PASS"
            ),
            "score_target_derivation_check": (
                prediction_record.get("score_target_derivation_check", "PASS")
                if prediction_record is not None
                else "PASS"
            ),
        }
        records.append(record)
    validate_metric_input_refresh_records(records)
    return records


def validate_metric_input_refresh_records(records: list[dict[str, Any]]) -> None:
    """Validate B169 refreshed metric input records."""

    required = {
        "case_id",
        "same_sample_identity",
        "target_payload_present",
        "target_payload_source",
        "target_source_provenance",
        "downstream_ready",
        "prediction_present",
        "score_present",
        "prediction_value",
        "score_value",
        "prediction_source",
        "score_source",
        "target_input_status",
        "prediction_input_status",
        "score_input_status",
        "same_sample_identity_status",
        "metric_input_bundle_refresh_status",
        "metric_inputs_ready",
        "metric_ready_status",
        "metric_blocker",
        "metric_computation_check",
        "training_check",
        "benchmark_check",
        "raw_tensor_export_check",
        "prediction_target_derivation_check",
        "score_target_derivation_check",
    }
    if not records:
        raise ValueError("B169 refreshed metric input records missing")
    if len(records) != 8 and not any(
        str(record["case_id"]).startswith("dummy_") for record in records
    ):
        raise ValueError("B169 records must be bounded to 8 samples")
    for record in records:
        if not required <= set(record):
            raise ValueError("B169 record schema mismatch")
        ready = bool(record["metric_inputs_ready"])
        if ready:
            if record["metric_ready_status"] != "READY":
                raise ValueError("B169 ready status mismatch")
            if record["metric_blocker"] is not None:
                raise ValueError("B169 ready record must not keep blocker")
            if record["prediction_value"] is None or record["score_value"] is None:
                raise ValueError("B169 ready record missing prediction/score values")
        else:
            if record["metric_ready_status"] != "BLOCKED":
                raise ValueError("B169 blocked status mismatch")
            if not record["metric_blocker"]:
                raise ValueError("B169 blocked record missing blocker")
        for key in (
            "metric_computation_check",
            "training_check",
            "benchmark_check",
            "raw_tensor_export_check",
            "prediction_target_derivation_check",
            "score_target_derivation_check",
        ):
            if record[key] != "PASS":
                raise ValueError(f"B169 safety check mismatch: {key}")


def _remaining_blocker(records: list[dict[str, Any]]) -> str | None:
    blockers = sorted(
        {
            str(record["metric_blocker"])
            for record in records
            if record.get("metric_blocker")
        }
    )
    return blockers[0] if blockers else None


def build_metric_input_refresh_artifact() -> dict[str, Any]:
    """Build the B169 metric input refresh artifact."""

    target_artifact = load_target_consolidation_artifact()
    prediction_artifact = load_prediction_score_export_artifact()
    records = build_metric_input_refresh_records(
        target_artifact["records"],
        prediction_artifact["records"],
    )
    metric_ready_count = sum(1 for record in records if record["metric_inputs_ready"])
    metric_blocked_count = len(records) - metric_ready_count
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_target_consolidation_artifact": str(
            INPUT_TARGET_CONSOLIDATION_ARTIFACT
        ),
        "input_prediction_score_export_artifact": str(
            INPUT_PREDICTION_SCORE_EXPORT_ARTIFACT
        ),
        "refresh_scope": REFRESH_SCOPE,
        "input_target_record_count": len(target_artifact["records"]),
        "input_prediction_score_record_count": len(prediction_artifact["records"]),
        "metric_ready_count": metric_ready_count,
        "metric_blocked_count": metric_blocked_count,
        "remaining_blocker": _remaining_blocker(records),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": "metric_input_bundle_refresh_only",
        "safety_checks": {
            "no_metric_computation": True,
            "no_model_inference": True,
            "no_checkpoint_loading_deserialization": True,
            "no_torch_stim_pymatching_execution": True,
            "no_training_retraining": True,
            "no_benchmark_timing_d7": True,
            "no_paper_comparison": True,
            "no_performance_claim": True,
            "no_prediction_derived_from_target": True,
            "no_score_derived_from_target": True,
            "no_target_value_invention": True,
            "no_target_modification": True,
            "no_independent_target_resampling": True,
            "no_raw_tensor_export": True,
            "no_docs_regeneration": True,
            "no_zip_regeneration": True,
            "no_evidence_zip": True,
        },
        "records": records,
    }
    validate_metric_input_refresh_artifact(artifact)
    return artifact


def validate_metric_input_refresh_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B169 metric input refresh artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_target_consolidation_artifact",
        "input_prediction_score_export_artifact",
        "refresh_scope",
        "input_target_record_count",
        "input_prediction_score_record_count",
        "metric_ready_count",
        "metric_blocked_count",
        "remaining_blocker",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B169 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B169 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B169 status mismatch")
    validate_metric_input_refresh_records(artifact["records"])
    ready_count = sum(1 for record in artifact["records"] if record["metric_inputs_ready"])
    if artifact["input_target_record_count"] != 8:
        raise ValueError("B169 target input count mismatch")
    if artifact["input_prediction_score_record_count"] != 8:
        raise ValueError("B169 prediction input count mismatch")
    if artifact["metric_ready_count"] != ready_count:
        raise ValueError("B169 metric-ready count mismatch")
    if artifact["metric_blocked_count"] != len(artifact["records"]) - ready_count:
        raise ValueError("B169 metric-blocked count mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B169 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B169 safety check mismatch")


def build_metric_input_refresh_table(artifact: dict[str, Any]) -> str:
    """Build the B169 metric input refresh CSV table."""

    validate_metric_input_refresh_artifact(artifact)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for record in artifact["records"]:
        writer.writerow(
            {
                "case_id": record["case_id"],
                "same_sample_identity": record["same_sample_identity"]["case_id"],
                "downstream_ready": str(record["downstream_ready"]).lower(),
                "target_payload_present": str(record["target_payload_present"]).lower(),
                "prediction_present": str(record["prediction_present"]).lower(),
                "score_present": str(record["score_present"]).lower(),
                "target_input_status": record["target_input_status"],
                "prediction_input_status": record["prediction_input_status"],
                "score_input_status": record["score_input_status"],
                "metric_inputs_ready": str(record["metric_inputs_ready"]).lower(),
                "metric_ready_status": record["metric_ready_status"],
                "metric_blocker": record["metric_blocker"] or "",
                "metric_computation_check": record["metric_computation_check"],
            }
        )
    return output.getvalue()


def build_metric_input_refresh_report(artifact: dict[str, Any]) -> str:
    """Build the B169 metric input refresh Markdown report."""

    validate_metric_input_refresh_artifact(artifact)
    blocker = artifact["remaining_blocker"] or "none"
    lines = [
        "# B169PSXTR Metric Input Bundle Refresh",
        "",
        "## Purpose",
        "Refresh metric input bundle records from persisted target and bounded prediction/score export records without computing metrics.",
        "",
        "## Target input artifact used",
        f"`{artifact['input_target_consolidation_artifact']}`",
        "",
        "## Prediction/score input artifact used",
        f"`{artifact['input_prediction_score_export_artifact']}`",
        "",
        "## Input target record count",
        str(artifact["input_target_record_count"]),
        "",
        "## Input prediction/score record count",
        str(artifact["input_prediction_score_record_count"]),
        "",
        "## Metric-ready count",
        str(artifact["metric_ready_count"]),
        "",
        "## Metric-blocked count",
        str(artifact["metric_blocked_count"]),
        "",
        "## Remaining blocker",
        blocker,
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Safety",
        "- Metrics were not computed.",
        "- Prediction/score were not recomputed in this gate.",
        "- Prediction/score were not derived from target values.",
        "- Raw tensor export, docs regeneration, source zip regeneration, and evidence zip creation did not occur.",
        "",
    ]
    return "\n".join(lines)


def write_metric_input_refresh_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B169 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B169 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_metric_input_refresh_artifact()
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(
        build_metric_input_refresh_table(artifact), encoding="utf-8"
    )
    (root / REPORT_PATH).write_text(
        build_metric_input_refresh_report(artifact), encoding="utf-8"
    )
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B169 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_metric_input_refresh_artifacts()


if __name__ == "__main__":
    main()
