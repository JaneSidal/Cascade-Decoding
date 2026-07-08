"""B171 metric input bundle refresh from B170 persisted prediction scores."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation import (
    bounded_prediction_score_export_persistence_after_validation_repair as b170,
)
from cascade_decoding.evaluation import (
    metric_input_bundle_refresh_from_bounded_prediction_score_export as b169,
)


GATE_ID: Final[str] = "B171PSXTR"
STATUS: Final[str] = (
    "completed_metric_input_bundle_refresh_from_persisted_prediction_score_export"
)
CURRENT_HEAD: Final[str] = "a94b7c247194c017585402f65d2fd83d46d02dd0"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
REFRESH_SCOPE: Final[str] = (
    "metric_input_bundle_refresh_from_b170_persisted_prediction_score_export"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 183
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 186
GENERATED_ARTIFACT_DELTA: Final[int] = 3
INPUT_TARGET_CONSOLIDATION_ARTIFACT: Final[Path] = (
    b169.INPUT_TARGET_CONSOLIDATION_ARTIFACT
)
INPUT_PERSISTED_PREDICTION_SCORE_ARTIFACT: Final[Path] = b170.JSON_PATH
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "metric_input_bundle_refresh_from_persisted_prediction_score_export.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/"
    "metric_input_bundle_refresh_from_persisted_prediction_score_export_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/"
    "metric_input_bundle_refresh_from_persisted_prediction_score_export_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = b169.CSV_COLUMNS


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B171 artifact already exists: {path}")


def load_target_consolidation_artifact() -> dict[str, Any]:
    """Load B158 downstream-ready target records."""

    return b169.load_target_consolidation_artifact()


def load_persisted_prediction_score_artifact() -> dict[str, Any]:
    """Load B170 persisted prediction/score values without recomputing them."""

    full_path = _root() / INPUT_PERSISTED_PREDICTION_SCORE_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B171 input persisted prediction/score artifact missing")
    artifact = _read_json(INPUT_PERSISTED_PREDICTION_SCORE_ARTIFACT)
    b170.validate_persisted_prediction_score_artifact(artifact)
    if artifact.get("persisted_prediction_score_count") != 8:
        raise ValueError("B171 input persisted prediction/score count mismatch")
    if artifact.get("blocked_count") != 0:
        raise ValueError("B171 input persisted prediction/score blocked count mismatch")
    if artifact.get("remaining_blocker") is not None:
        raise ValueError("B171 input persisted prediction/score blocker mismatch")
    return artifact


def build_metric_input_refresh_records(
    target_records: list[dict[str, Any]],
    persisted_prediction_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build B171 metric input records without computing metrics."""

    return b169.build_metric_input_refresh_records(
        target_records,
        persisted_prediction_records,
    )


def validate_metric_input_refresh_records(records: list[dict[str, Any]]) -> None:
    """Validate B171 metric input records."""

    b169.validate_metric_input_refresh_records(records)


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
    """Build the B171 metric input refresh artifact."""

    target_artifact = load_target_consolidation_artifact()
    prediction_artifact = load_persisted_prediction_score_artifact()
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
        "input_persisted_prediction_score_artifact": str(
            INPUT_PERSISTED_PREDICTION_SCORE_ARTIFACT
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
    """Validate the B171 metric input refresh artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_target_consolidation_artifact",
        "input_persisted_prediction_score_artifact",
        "refresh_scope",
        "input_target_record_count",
        "input_prediction_score_record_count",
        "metric_ready_count",
        "metric_blocked_count",
        "remaining_blocker",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B171 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B171 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B171 status mismatch")
    validate_metric_input_refresh_records(artifact["records"])
    ready_count = sum(1 for record in artifact["records"] if record["metric_inputs_ready"])
    if artifact["input_target_record_count"] != 8:
        raise ValueError("B171 target input count mismatch")
    if artifact["input_prediction_score_record_count"] != 8:
        raise ValueError("B171 prediction input count mismatch")
    if artifact["metric_ready_count"] != ready_count:
        raise ValueError("B171 metric-ready count mismatch")
    if artifact["metric_blocked_count"] != len(artifact["records"]) - ready_count:
        raise ValueError("B171 metric-blocked count mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B171 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B171 safety check mismatch")


def build_metric_input_refresh_table(artifact: dict[str, Any]) -> str:
    """Build the B171 metric input refresh CSV table."""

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
    """Build the B171 metric input refresh Markdown report."""

    validate_metric_input_refresh_artifact(artifact)
    blocker = artifact["remaining_blocker"] or "none"
    lines = [
        "# B171PSXTR Metric Input Bundle Refresh",
        "",
        "## Purpose",
        "Refresh metric input bundle records from B158 target records and B170 persisted prediction/score records without computing metrics.",
        "",
        "## Target input artifact used",
        f"`{artifact['input_target_consolidation_artifact']}`",
        "",
        "## B170 persisted prediction/score artifact used",
        f"`{artifact['input_persisted_prediction_score_artifact']}`",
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
    """Write exactly the three approved B171 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B171 pre-generation artifact inventory mismatch")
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
        raise ValueError("B171 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_metric_input_refresh_artifacts()


if __name__ == "__main__":
    main()
