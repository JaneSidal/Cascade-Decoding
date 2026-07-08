"""Controlled B155PSXTR bounded retry-after target payload execution."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B155PSXTR"
STATUS: Final[str] = "completed_bounded_retry_after_target_payload_execution"
CURRENT_HEAD: Final[str] = "010da8988d42661c8495b2f0a9ee8eec849d7a86"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
EXECUTION_SCOPE: Final[str] = (
    "bounded_retry_after_execution_records_from_b154_materialized_target_payloads"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 141
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 144
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_MATERIALIZATION_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/retry_after_target_payload_materialization.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/bounded_retry_after_target_payload_execution.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/bounded_retry_after_target_payload_execution_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_retry_after_target_payload_execution_report.md"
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
    "target_payload_source",
    "bounded_execution_status",
    "retry_after_record_status",
    "fabrication_check",
    "prediction_score_derivation_check",
    "independent_resampling_check",
    "inference_check",
    "metric_check",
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
            raise FileExistsError(f"B155 artifact already exists: {path}")


def load_b154_materialization_artifact() -> dict[str, Any]:
    """Load and validate the B154 materialization artifact."""

    full_path = _root() / INPUT_MATERIALIZATION_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B155 input materialization artifact missing")
    artifact = _read_json(INPUT_MATERIALIZATION_ARTIFACT)
    if artifact.get("gate_id") != "B154PSXTR":
        raise ValueError("B155 input gate mismatch")
    if artifact.get("status") != "completed_bounded_target_payload_materialization":
        raise ValueError("B155 input materialization status mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B155 input record count mismatch")
    for record in records:
        if record.get("materialization_status") != "MATERIALIZED":
            raise ValueError("B155 input record is not materialized")
        if record.get("target_payload_present") is not True:
            raise ValueError("B155 input payload missing")
        if record.get("target_payload_source") != (
            "existing_supervised_captured_payload_only"
        ):
            raise ValueError("B155 input payload source mismatch")
        for key in (
            "fabrication_check",
            "prediction_score_derivation_check",
            "independent_resampling_check",
            "inference_check",
            "metric_check",
        ):
            if record.get(key) != "PASS":
                raise ValueError(f"B155 input safety check mismatch: {key}")
    return artifact


def build_execution_records(
    materialization_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build bounded execution/export records from B154 materialized records."""

    records: list[dict[str, Any]] = []
    for source_record in materialization_records:
        same_sample_identity = source_record["same_sample_identity"]
        target_source_provenance = source_record["target_source_provenance"]
        execution_record = {
            "case_id": source_record["case_id"],
            "same_sample_identity": same_sample_identity,
            "target_payload_present": source_record["target_payload_present"],
            "target_payload_source": source_record["target_payload_source"],
            "target_source_provenance": target_source_provenance,
            "materialized_target_payload_status": source_record[
                "materialization_status"
            ],
            "bounded_execution_status": "EXECUTION_RECORD_CREATED",
            "retry_after_record_status": "PRESENT",
            "same_sample_identity_status": source_record[
                "same_sample_identity_status"
            ],
            "target_source_provenance_status": source_record[
                "target_source_provenance_status"
            ],
            "fabrication_check": source_record["fabrication_check"],
            "prediction_score_derivation_check": source_record[
                "prediction_score_derivation_check"
            ],
            "independent_resampling_check": source_record[
                "independent_resampling_check"
            ],
            "inference_check": "PASS",
            "checkpoint_check": "PASS",
            "torch_stim_pymatching_check": "PASS",
            "metric_check": "PASS",
        }
        records.append(execution_record)
    validate_execution_records(records)
    return records


def validate_execution_records(records: list[dict[str, Any]]) -> None:
    """Validate B155 execution records."""

    required = {
        "case_id",
        "same_sample_identity",
        "target_payload_present",
        "target_payload_source",
        "target_source_provenance",
        "materialized_target_payload_status",
        "bounded_execution_status",
        "retry_after_record_status",
        "same_sample_identity_status",
        "target_source_provenance_status",
        "fabrication_check",
        "prediction_score_derivation_check",
        "independent_resampling_check",
        "inference_check",
        "checkpoint_check",
        "torch_stim_pymatching_check",
        "metric_check",
    }
    if not records:
        raise ValueError("B155 records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B155 record schema mismatch")
        if record["target_payload_present"] is not True:
            raise ValueError("B155 target payload missing")
        if record["target_payload_source"] != "existing_supervised_captured_payload_only":
            raise ValueError("B155 target payload source mismatch")
        if record["materialized_target_payload_status"] != "MATERIALIZED":
            raise ValueError("B155 materialized target status mismatch")
        if record["bounded_execution_status"] != "EXECUTION_RECORD_CREATED":
            raise ValueError("B155 execution status mismatch")
        if record["retry_after_record_status"] != "PRESENT":
            raise ValueError("B155 retry-after record status mismatch")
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
        ):
            if record[key] != "PASS":
                raise ValueError(f"B155 record check mismatch: {key}")


def build_execution_artifact() -> dict[str, Any]:
    """Build the B155 execution JSON artifact."""

    materialization = load_b154_materialization_artifact()
    records = build_execution_records(materialization["records"])
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_materialization_artifact": str(INPUT_MATERIALIZATION_ARTIFACT),
        "execution_scope": EXECUTION_SCOPE,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "b153_b154_route_used": (
            "B154 materialization JSON -> B155 execution builder -> "
            "bounded retry-after execution records"
        ),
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
    validate_execution_artifact(artifact)
    return artifact


def validate_execution_artifact(artifact: dict[str, Any]) -> None:
    """Validate B155 execution artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_materialization_artifact",
        "execution_scope",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B155 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B155 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B155 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B155 head mismatch")
    if artifact["input_materialization_artifact"] != str(INPUT_MATERIALIZATION_ARTIFACT):
        raise ValueError("B155 input artifact mismatch")
    validate_execution_records(artifact["records"])
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B155 safety check mismatch")


def build_execution_table(artifact: dict[str, Any]) -> str:
    """Build B155 CSV table."""

    validate_execution_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for record in artifact["records"]:
        row = {
            "case_id": str(record["case_id"]),
            "same_sample_identity": str(record["same_sample_identity"]["case_id"]),
            "target_payload_present": str(record["target_payload_present"]).lower(),
            "target_payload_source": str(record["target_payload_source"]),
            "bounded_execution_status": str(record["bounded_execution_status"]),
            "retry_after_record_status": str(record["retry_after_record_status"]),
            "fabrication_check": str(record["fabrication_check"]),
            "prediction_score_derivation_check": str(
                record["prediction_score_derivation_check"]
            ),
            "independent_resampling_check": str(
                record["independent_resampling_check"]
            ),
            "inference_check": str(record["inference_check"]),
            "metric_check": str(record["metric_check"]),
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    return "\n".join(lines) + "\n"


def build_execution_report(artifact: dict[str, Any]) -> str:
    """Build B155 Markdown report."""

    validate_execution_artifact(artifact)
    lines = [
        "# B155PSXTR Bounded Retry-After Target Payload Execution",
        "",
        "## Purpose",
        "Create bounded retry-after execution records from B154 materialized target payloads.",
        "",
        "## B154 input artifact used",
        f"`{artifact['input_materialization_artifact']}`",
        "",
        "## B153/B154 route used",
        f"`{artifact['b153_b154_route_used']}`",
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Record count",
        str(len(artifact["records"])),
        "",
        "## Bounded execution status",
        "All B154 materialized records were converted into bounded retry-after execution records.",
        "",
        "## Safety checks",
        "No model inference, metrics, score/prediction repair, independent resampling, target fabrication, docs regeneration, zip regeneration, or evidence zip creation occurred.",
        "No checkpoint loading/deserialization, torch, Stim, PyMatching, training, retraining, benchmarking, timing, d=7 work, paper comparison, performance claim, or raw tensor export occurred.",
        "",
    ]
    return "\n".join(lines)


def write_execution_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B155 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B155 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_execution_artifact()
    table = build_execution_table(artifact)
    report = build_execution_report(artifact)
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
        raise ValueError("B155 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_execution_artifacts()


if __name__ == "__main__":
    main()
