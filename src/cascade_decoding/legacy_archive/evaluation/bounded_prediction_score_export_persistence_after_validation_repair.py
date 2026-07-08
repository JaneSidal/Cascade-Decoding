"""Persist repaired bounded prediction/score exports for downstream bundles."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation import (
    bounded_prediction_score_export_execution as b164,
)


GATE_ID: Final[str] = "B170PSXTR"
STATUS: Final[str] = (
    "completed_bounded_prediction_score_export_persistence_after_validation_repair"
)
CURRENT_HEAD: Final[str] = "24b10b23f01886deb3447005cc2cdb34ba2c65b9"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
SOURCE_EXPORT_MODULE: Final[str] = (
    "cascade_decoding.evaluation."
    "bounded_prediction_score_export_execution.build_export_artifact"
)
PERSISTENCE_SCOPE: Final[str] = (
    "persist_repaired_bounded_prediction_score_export_values_only"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 180
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 183
GENERATED_ARTIFACT_DELTA: Final[int] = 3
INPUT_TARGET_CONSOLIDATION_ARTIFACT: Final[Path] = b164.INPUT_TARGET_CONSOLIDATION_ARTIFACT
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_prediction_score_export_persisted_after_validation_repair.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/"
    "bounded_prediction_score_export_persisted_after_validation_repair_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/"
    "bounded_prediction_score_export_persisted_after_validation_repair_report.md"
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
    "prediction_present",
    "score_present",
    "prediction_export_status",
    "score_export_status",
    "same_sample_identity_status",
    "metric_computation_check",
    "training_check",
    "benchmark_check",
    "raw_tensor_export_check",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B170 artifact already exists: {path}")


def _remaining_blocker(records: list[dict[str, Any]]) -> str | None:
    blockers = sorted(
        {
            str(record["remaining_blocker"])
            for record in records
            if record.get("remaining_blocker")
        }
    )
    return blockers[0] if blockers else None


def build_persisted_prediction_score_artifact(
    source_export_artifact: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build B170 persisted prediction/score artifact from repaired B164 output."""

    if source_export_artifact is None:
        source_export_artifact = b164.build_export_artifact()
    b164.validate_export_artifact(source_export_artifact)
    records = list(source_export_artifact["records"])
    persisted_count = sum(
        1
        for record in records
        if record["prediction_present"] is True
        and record["score_present"] is True
        and record["prediction_value"] is not None
        and record["score_value"] is not None
    )
    blocked_count = len(records) - persisted_count
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_target_consolidation_artifact": str(INPUT_TARGET_CONSOLIDATION_ARTIFACT),
        "source_export_module": SOURCE_EXPORT_MODULE,
        "persistence_scope": PERSISTENCE_SCOPE,
        "bounded_sample_count": len(records),
        "persisted_prediction_score_count": persisted_count,
        "blocked_count": blocked_count,
        "remaining_blocker": _remaining_blocker(records),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": "prediction_score_export_persistence_only",
        "actual_prediction_score_values_persisted": persisted_count > 0,
        "safety_checks": {
            "no_metric_computation": True,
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
    validate_persisted_prediction_score_artifact(artifact)
    return artifact


def validate_persisted_prediction_score_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B170 persisted prediction/score artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_target_consolidation_artifact",
        "source_export_module",
        "persistence_scope",
        "bounded_sample_count",
        "persisted_prediction_score_count",
        "blocked_count",
        "remaining_blocker",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B170 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B170 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B170 status mismatch")
    b164.validate_export_records(artifact["records"])
    persisted_count = sum(
        1
        for record in artifact["records"]
        if record["prediction_present"] is True
        and record["score_present"] is True
        and record["prediction_value"] is not None
        and record["score_value"] is not None
    )
    if artifact["bounded_sample_count"] != len(artifact["records"]):
        raise ValueError("B170 bounded sample count mismatch")
    if artifact["persisted_prediction_score_count"] != persisted_count:
        raise ValueError("B170 persisted prediction/score count mismatch")
    if artifact["blocked_count"] != len(artifact["records"]) - persisted_count:
        raise ValueError("B170 blocked count mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B170 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B170 safety check mismatch")


def build_persisted_prediction_score_table(artifact: dict[str, Any]) -> str:
    """Build the B170 persisted prediction/score CSV table."""

    validate_persisted_prediction_score_artifact(artifact)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for record in artifact["records"]:
        writer.writerow(
            {
                "case_id": record["case_id"],
                "same_sample_identity": record["same_sample_identity"]["case_id"],
                "downstream_ready": str(record["downstream_ready"]).lower(),
                "prediction_present": str(record["prediction_present"]).lower(),
                "score_present": str(record["score_present"]).lower(),
                "prediction_export_status": record["prediction_export_status"],
                "score_export_status": record["score_export_status"],
                "same_sample_identity_status": record["same_sample_identity_status"],
                "metric_computation_check": record["metric_computation_check"],
                "training_check": record["training_check"],
                "benchmark_check": record["benchmark_check"],
                "raw_tensor_export_check": record["raw_tensor_export_check"],
            }
        )
    return output.getvalue()


def build_persisted_prediction_score_report(artifact: dict[str, Any]) -> str:
    """Build the B170 persisted prediction/score Markdown report."""

    validate_persisted_prediction_score_artifact(artifact)
    blocker = artifact["remaining_blocker"] or "none"
    lines = [
        "# B170PSXTR Persisted Bounded Prediction Score Export",
        "",
        "## Purpose",
        "Persist actual bounded prediction/score values produced by the repaired B164 export path for downstream metric input bundle refresh.",
        "",
        "## Input target consolidation artifact used",
        f"`{artifact['input_target_consolidation_artifact']}`",
        "",
        "## Repaired B164 export path used",
        f"`{artifact['source_export_module']}`",
        "",
        "## Bounded sample count",
        str(artifact["bounded_sample_count"]),
        "",
        "## Persisted prediction/score count",
        str(artifact["persisted_prediction_score_count"]),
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
        "## Safety",
        "- Metrics were not computed.",
        "- Prediction/score were not derived from target values.",
        "- Raw tensors, docs regeneration, source zip regeneration, and evidence zip creation did not occur.",
        "",
    ]
    return "\n".join(lines)


def write_persisted_prediction_score_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B170 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B170 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_persisted_prediction_score_artifact()
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(
        build_persisted_prediction_score_table(artifact), encoding="utf-8"
    )
    (root / REPORT_PATH).write_text(
        build_persisted_prediction_score_report(artifact), encoding="utf-8"
    )
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B170 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_persisted_prediction_score_artifacts()


if __name__ == "__main__":
    main()
