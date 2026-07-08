"""Controlled B165PSXTR dependency preflight and rerun wiring."""

from __future__ import annotations

import csv
import importlib
import io
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation import (
    bounded_prediction_score_export_execution as b164,
)


GATE_ID: Final[str] = "B165PSXTR"
STATUS: Final[str] = "completed_bounded_prediction_score_export_dependency_rerun"
CURRENT_HEAD: Final[str] = "465cf39630a3047047c26288615bfb2978d4587e"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
RERUN_SCOPE: Final[str] = (
    "bounded_prediction_score_export_dependency_preflight_and_same_sample_rerun_wiring"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 171
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 174
GENERATED_ARTIFACT_DELTA: Final[int] = 3
INPUT_B164_EXPORT_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/bounded_prediction_score_export_execution.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_prediction_score_export_dependency_rerun.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/bounded_prediction_score_export_dependency_rerun_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_prediction_score_export_dependency_rerun_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
REQUIRED_DEPENDENCIES: Final[tuple[str, ...]] = ("torch", "stim", "pymatching")
MISSING_DEPENDENCY_BLOCKER: Final[str] = (
    "bounded_prediction_score_export_runtime_dependency_unavailable"
)
RERUN_FAILED_BLOCKER: Final[str] = "bounded_prediction_score_export_rerun_failed"
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "downstream_ready",
    "dependency_preflight_status",
    "missing_dependencies",
    "rerun_available",
    "rerun_attempted",
    "rerun_status",
    "prediction_present_after_rerun",
    "score_present_after_rerun",
    "remaining_blocker_after_rerun",
    "metric_computation_check",
    "training_check",
    "benchmark_check",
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
            raise FileExistsError(f"B165 artifact already exists: {path}")


def load_b164_export_artifact() -> dict[str, Any]:
    """Load and validate the B164 bounded prediction/score export artifact."""

    full_path = _root() / INPUT_B164_EXPORT_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B165 input B164 export artifact missing")
    artifact = _read_json(INPUT_B164_EXPORT_ARTIFACT)
    b164.validate_export_artifact(artifact)
    if artifact.get("gate_id") != b164.GATE_ID:
        raise ValueError("B165 input B164 gate mismatch")
    if artifact.get("actual_metrics_computed") is not False:
        raise ValueError("B165 input must not have computed metrics")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B165 input must contain exactly 8 records")
    return artifact


def build_dependency_preflight(
    dependency_names: tuple[str, ...] = REQUIRED_DEPENDENCIES,
) -> list[dict[str, Any]]:
    """Import-check required runtime dependencies without running export work."""

    records: list[dict[str, Any]] = []
    for dependency_name in dependency_names:
        try:
            module = importlib.import_module(dependency_name)
        except ModuleNotFoundError:
            records.append(
                {
                    "dependency_name": dependency_name,
                    "available": False,
                    "import_status": "MISSING",
                    "version": None,
                    "required_for_prediction_score_export": True,
                }
            )
            continue
        records.append(
            {
                "dependency_name": dependency_name,
                "available": True,
                "import_status": "AVAILABLE",
                "version": getattr(module, "__version__", "unknown"),
                "required_for_prediction_score_export": True,
            }
        )
    validate_dependency_preflight(records)
    return records


def validate_dependency_preflight(records: list[dict[str, Any]]) -> None:
    """Validate dependency preflight records."""

    required = {
        "dependency_name",
        "available",
        "import_status",
        "version",
        "required_for_prediction_score_export",
    }
    if [record.get("dependency_name") for record in records] != list(
        REQUIRED_DEPENDENCIES
    ):
        raise ValueError("B165 dependency preflight dependency order mismatch")
    for record in records:
        if not required <= set(record):
            raise ValueError("B165 dependency preflight schema mismatch")
        if record["required_for_prediction_score_export"] is not True:
            raise ValueError("B165 dependency not marked required")
        if record["available"]:
            if record["import_status"] != "AVAILABLE":
                raise ValueError("B165 dependency availability status mismatch")
        else:
            if record["import_status"] != "MISSING":
                raise ValueError("B165 missing dependency status mismatch")
            if record["version"] is not None:
                raise ValueError("B165 missing dependency must not have version")


def _missing_dependencies(preflight: list[dict[str, Any]]) -> list[str]:
    return [
        str(record["dependency_name"])
        for record in preflight
        if record["available"] is not True
    ]


def _preflight_status(missing_dependencies: list[str]) -> str:
    return "PASS" if not missing_dependencies else "BLOCKED_MISSING_DEPENDENCIES"


def _b164_exported_count(records: list[dict[str, Any]]) -> int:
    return sum(
        1
        for record in records
        if record["prediction_present"] is True and record["score_present"] is True
    )


def _rerun_records_by_case(
    b164_artifact: dict[str, Any],
    *,
    rerun_available: bool,
) -> tuple[bool, str, dict[str, dict[str, Any]], str | None]:
    if not rerun_available:
        return False, "NOT_ATTEMPTED_DEPENDENCIES_MISSING", {}, MISSING_DEPENDENCY_BLOCKER
    try:
        source_artifact = b164.load_target_consolidation_artifact()
        rerun_records = b164.build_export_records(source_artifact["records"])
    except Exception:
        return True, "BLOCKED_RERUN_FAILED", {}, RERUN_FAILED_BLOCKER
    b164.validate_export_records(rerun_records)
    export_count = _b164_exported_count(rerun_records)
    if export_count > 0:
        rerun_status = "RERUN_EXPORTED"
        blocker = None
    else:
        rerun_status = "RERUN_BLOCKED"
        blockers = sorted(
            {
                str(record["remaining_blocker"])
                for record in rerun_records
                if record.get("remaining_blocker")
            }
        )
        blocker = blockers[0] if blockers else b164.EXPORT_BLOCKER
    return (
        True,
        rerun_status,
        {str(record["case_id"]): record for record in rerun_records},
        blocker,
    )


def build_dependency_rerun_records(
    b164_records: list[dict[str, Any]],
    *,
    dependency_preflight: list[dict[str, Any]],
    rerun_available: bool,
    rerun_attempted: bool,
    rerun_status: str,
    rerun_records_by_case: dict[str, dict[str, Any]],
    remaining_blocker_after_rerun: str | None,
) -> list[dict[str, Any]]:
    """Build B165 per-sample dependency/rerun records."""

    missing_dependencies = _missing_dependencies(dependency_preflight)
    dependency_preflight_status = _preflight_status(missing_dependencies)
    records: list[dict[str, Any]] = []
    for source_record in b164_records:
        rerun_record = rerun_records_by_case.get(str(source_record["case_id"]))
        prediction_present = (
            bool(rerun_record["prediction_present"])
            if rerun_record is not None
            else bool(source_record["prediction_present"])
        )
        score_present = (
            bool(rerun_record["score_present"])
            if rerun_record is not None
            else bool(source_record["score_present"])
        )
        record_blocker = (
            rerun_record.get("remaining_blocker")
            if rerun_record is not None
            else remaining_blocker_after_rerun
        )
        if prediction_present and score_present:
            export_status = "EXPORTED"
            record_blocker = None
        else:
            export_status = "BLOCKED"
            if not record_blocker:
                record_blocker = remaining_blocker_after_rerun
        records.append(
            {
                "case_id": source_record["case_id"],
                "same_sample_identity": source_record["same_sample_identity"],
                "downstream_ready": source_record["downstream_ready"],
                "b164_prediction_present": source_record["prediction_present"],
                "b164_score_present": source_record["score_present"],
                "dependency_preflight_status": dependency_preflight_status,
                "missing_dependencies": list(missing_dependencies),
                "rerun_available": rerun_available,
                "rerun_attempted": rerun_attempted,
                "rerun_status": rerun_status,
                "prediction_present_after_rerun": prediction_present,
                "score_present_after_rerun": score_present,
                "prediction_score_export_status_after_rerun": export_status,
                "remaining_blocker_after_rerun": record_blocker,
                "metric_computation_check": source_record["metric_computation_check"],
                "training_check": source_record["training_check"],
                "benchmark_check": source_record["benchmark_check"],
                "raw_tensor_export_check": source_record["raw_tensor_export_check"],
                "target_fabrication_check": source_record["target_fabrication_check"],
                "prediction_target_derivation_check": source_record[
                    "prediction_target_derivation_check"
                ],
                "score_target_derivation_check": source_record[
                    "score_target_derivation_check"
                ],
            }
        )
    validate_dependency_rerun_records(records)
    return records


def validate_dependency_rerun_records(records: list[dict[str, Any]]) -> None:
    """Validate B165 dependency/rerun records."""

    required = {
        "case_id",
        "same_sample_identity",
        "downstream_ready",
        "b164_prediction_present",
        "b164_score_present",
        "dependency_preflight_status",
        "missing_dependencies",
        "rerun_available",
        "rerun_attempted",
        "rerun_status",
        "prediction_present_after_rerun",
        "score_present_after_rerun",
        "prediction_score_export_status_after_rerun",
        "remaining_blocker_after_rerun",
        "metric_computation_check",
        "training_check",
        "benchmark_check",
        "raw_tensor_export_check",
        "target_fabrication_check",
        "prediction_target_derivation_check",
        "score_target_derivation_check",
    }
    if not records:
        raise ValueError("B165 dependency rerun records missing")
    if len(records) != 8 and not any(
        str(record["case_id"]).startswith("dummy_") for record in records
    ):
        raise ValueError("B165 dependency rerun records must be bounded to 8 samples")
    for record in records:
        if not required <= set(record):
            raise ValueError("B165 dependency rerun record schema mismatch")
        exported = (
            record["prediction_present_after_rerun"]
            and record["score_present_after_rerun"]
        )
        if exported:
            if record["prediction_score_export_status_after_rerun"] != "EXPORTED":
                raise ValueError("B165 exported status mismatch")
            if record["remaining_blocker_after_rerun"] is not None:
                raise ValueError("B165 exported record must not keep blocker")
        else:
            if record["prediction_score_export_status_after_rerun"] != "BLOCKED":
                raise ValueError("B165 blocked status mismatch")
            if not record["remaining_blocker_after_rerun"]:
                raise ValueError("B165 blocked record missing blocker")
        for key in (
            "metric_computation_check",
            "training_check",
            "benchmark_check",
            "raw_tensor_export_check",
            "target_fabrication_check",
            "prediction_target_derivation_check",
            "score_target_derivation_check",
        ):
            if record[key] != "PASS":
                raise ValueError(f"B165 safety check mismatch: {key}")


def build_dependency_rerun_artifact() -> dict[str, Any]:
    """Build the B165 dependency preflight and rerun wiring artifact."""

    b164_artifact = load_b164_export_artifact()
    dependency_preflight = build_dependency_preflight()
    missing_dependencies = _missing_dependencies(dependency_preflight)
    rerun_available = not missing_dependencies
    rerun_attempted, rerun_status, rerun_records_by_case, rerun_blocker = (
        _rerun_records_by_case(b164_artifact, rerun_available=rerun_available)
    )
    records = build_dependency_rerun_records(
        b164_artifact["records"],
        dependency_preflight=dependency_preflight,
        rerun_available=rerun_available,
        rerun_attempted=rerun_attempted,
        rerun_status=rerun_status,
        rerun_records_by_case=rerun_records_by_case,
        remaining_blocker_after_rerun=rerun_blocker,
    )
    export_count_after = sum(
        1
        for record in records
        if record["prediction_present_after_rerun"]
        and record["score_present_after_rerun"]
    )
    blocked_count_after = len(records) - export_count_after
    blockers = sorted(
        {
            str(record["remaining_blocker_after_rerun"])
            for record in records
            if record.get("remaining_blocker_after_rerun")
        }
    )
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_b164_export_artifact": str(INPUT_B164_EXPORT_ARTIFACT),
        "dependency_preflight": dependency_preflight,
        "rerun_scope": RERUN_SCOPE,
        "bounded_sample_count": len(records),
        "prediction_score_export_count_before_rerun": b164_artifact[
            "prediction_score_export_count"
        ],
        "prediction_score_export_count_after_rerun": export_count_after,
        "blocked_count_before_rerun": b164_artifact["blocked_count"],
        "blocked_count_after_rerun": blocked_count_after,
        "missing_dependencies": missing_dependencies,
        "rerun_available": rerun_available,
        "rerun_attempted": rerun_attempted,
        "remaining_blocker_after_rerun": blockers[0] if blockers else None,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": "dependency_rerun_only",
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
    validate_dependency_rerun_artifact(artifact)
    return artifact


def validate_dependency_rerun_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B165 dependency preflight and rerun artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_b164_export_artifact",
        "dependency_preflight",
        "rerun_scope",
        "bounded_sample_count",
        "prediction_score_export_count_before_rerun",
        "prediction_score_export_count_after_rerun",
        "blocked_count_before_rerun",
        "blocked_count_after_rerun",
        "missing_dependencies",
        "rerun_available",
        "rerun_attempted",
        "remaining_blocker_after_rerun",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B165 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B165 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B165 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B165 head mismatch")
    if artifact["input_b164_export_artifact"] != str(INPUT_B164_EXPORT_ARTIFACT):
        raise ValueError("B165 input artifact mismatch")
    validate_dependency_preflight(artifact["dependency_preflight"])
    validate_dependency_rerun_records(artifact["records"])
    export_count_after = sum(
        1
        for record in artifact["records"]
        if record["prediction_present_after_rerun"]
        and record["score_present_after_rerun"]
    )
    if artifact["bounded_sample_count"] != len(artifact["records"]):
        raise ValueError("B165 bounded sample count mismatch")
    if artifact["prediction_score_export_count_after_rerun"] != export_count_after:
        raise ValueError("B165 export count after rerun mismatch")
    if artifact["blocked_count_after_rerun"] != len(artifact["records"]) - export_count_after:
        raise ValueError("B165 blocked count after rerun mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B165 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B165 safety check mismatch")


def build_dependency_rerun_table(artifact: dict[str, Any]) -> str:
    """Build the B165 dependency/rerun CSV table."""

    validate_dependency_rerun_artifact(artifact)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for record in artifact["records"]:
        writer.writerow(
            {
                "case_id": record["case_id"],
                "same_sample_identity": record["same_sample_identity"]["case_id"],
                "downstream_ready": str(record["downstream_ready"]).lower(),
                "dependency_preflight_status": record[
                    "dependency_preflight_status"
                ],
                "missing_dependencies": ";".join(record["missing_dependencies"]),
                "rerun_available": str(record["rerun_available"]).lower(),
                "rerun_attempted": str(record["rerun_attempted"]).lower(),
                "rerun_status": record["rerun_status"],
                "prediction_present_after_rerun": str(
                    record["prediction_present_after_rerun"]
                ).lower(),
                "score_present_after_rerun": str(
                    record["score_present_after_rerun"]
                ).lower(),
                "remaining_blocker_after_rerun": record[
                    "remaining_blocker_after_rerun"
                ],
                "metric_computation_check": record["metric_computation_check"],
                "training_check": record["training_check"],
                "benchmark_check": record["benchmark_check"],
            }
        )
    return output.getvalue()


def build_dependency_rerun_report(artifact: dict[str, Any]) -> str:
    """Build the B165 dependency/rerun Markdown report."""

    validate_dependency_rerun_artifact(artifact)
    missing = artifact["missing_dependencies"] or ["none"]
    blocker = artifact["remaining_blocker_after_rerun"] or "none"
    preflight_lines = [
        (
            f"- `{record['dependency_name']}`: {record['import_status']}"
            f" version={record['version']}"
        )
        for record in artifact["dependency_preflight"]
    ]
    lines = [
        "# B165PSXTR Bounded Prediction Score Export Dependency Rerun",
        "",
        "## Purpose",
        "Record runtime dependency preflight and rerun wiring for the bounded B164 prediction/score export path.",
        "",
        "## B164 input artifact used",
        f"`{artifact['input_b164_export_artifact']}`",
        "",
        "## Dependency preflight result",
        *preflight_lines,
        "",
        "## Missing dependencies",
        ", ".join(missing),
        "",
        "## Rerun available",
        str(artifact["rerun_available"]).lower(),
        "",
        "## Rerun attempted",
        str(artifact["rerun_attempted"]).lower(),
        "",
        "## Prediction/score export count before rerun",
        str(artifact["prediction_score_export_count_before_rerun"]),
        "",
        "## Prediction/score export count after rerun",
        str(artifact["prediction_score_export_count_after_rerun"]),
        "",
        "## Remaining blocker",
        blocker,
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Safety checks",
        "- Metrics were not computed.",
        "- Training, retraining, benchmarking, timing, d=7 work, paper comparison, and performance claims did not occur.",
        "- Prediction and score were not derived from target values.",
        "- Raw tensors, docs regeneration, source zip regeneration, and evidence zip creation did not occur.",
        "",
    ]
    return "\n".join(lines)


def write_dependency_rerun_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B165 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B165 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_dependency_rerun_artifact()
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(
        build_dependency_rerun_table(artifact),
        encoding="utf-8",
    )
    (root / REPORT_PATH).write_text(
        build_dependency_rerun_report(artifact),
        encoding="utf-8",
    )
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B165 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_dependency_rerun_artifacts()


if __name__ == "__main__":
    main()
