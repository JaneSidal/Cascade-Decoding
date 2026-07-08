"""Controlled B156PSXTR bounded retry-after target payload result integration."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B156PSXTR"
STATUS: Final[str] = "completed_bounded_retry_after_target_payload_result_integration"
CURRENT_HEAD: Final[str] = "018acad6d049d9b0181668d983375650e547c4f1"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
INTEGRATION_SCOPE: Final[str] = (
    "bounded_result_integration_from_b155_retry_after_target_payload_execution"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 144
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 147
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_EXECUTION_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_execution.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_result_integration.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/"
    "bounded_retry_after_target_payload_result_integration_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/"
    "bounded_retry_after_target_payload_result_integration_report.md"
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
    "integration_status",
    "result_record_status",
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
            raise FileExistsError(f"B156 artifact already exists: {path}")


def load_b155_execution_artifact() -> dict[str, Any]:
    """Load and validate the B155 execution artifact."""

    full_path = _root() / INPUT_EXECUTION_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B156 input execution artifact missing")
    artifact = _read_json(INPUT_EXECUTION_ARTIFACT)
    if artifact.get("gate_id") != "B155PSXTR":
        raise ValueError("B156 input gate mismatch")
    if artifact.get("status") != (
        "completed_bounded_retry_after_target_payload_execution"
    ):
        raise ValueError("B156 input execution status mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B156 input record count mismatch")
    for record in records:
        if record.get("target_payload_present") is not True:
            raise ValueError("B156 input target payload missing")
        if record.get("target_payload_source") != (
            "existing_supervised_captured_payload_only"
        ):
            raise ValueError("B156 input target payload source mismatch")
        if record.get("materialized_target_payload_status") != "MATERIALIZED":
            raise ValueError("B156 input materialized payload status mismatch")
        if record.get("bounded_execution_status") != "EXECUTION_RECORD_CREATED":
            raise ValueError("B156 input execution status mismatch")
        if record.get("retry_after_record_status") != "PRESENT":
            raise ValueError("B156 input retry-after status mismatch")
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
            if record.get(key) != "PASS":
                raise ValueError(f"B156 input safety check mismatch: {key}")
    return artifact


def build_result_records(execution_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build integrated result records from B155 execution records."""

    records: list[dict[str, Any]] = []
    for source_record in execution_records:
        result_record = {
            "case_id": source_record["case_id"],
            "same_sample_identity": source_record["same_sample_identity"],
            "target_payload_present": source_record["target_payload_present"],
            "target_payload_source": source_record["target_payload_source"],
            "target_source_provenance": source_record["target_source_provenance"],
            "materialized_target_payload_status": source_record[
                "materialized_target_payload_status"
            ],
            "bounded_execution_status": source_record["bounded_execution_status"],
            "retry_after_record_status": source_record["retry_after_record_status"],
            "integration_status": "INTEGRATED",
            "integrated_retry_after_target_payload_status": "PRESENT",
            "result_record_status": "PRESENT",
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
            "inference_check": source_record["inference_check"],
            "checkpoint_check": source_record["checkpoint_check"],
            "torch_stim_pymatching_check": source_record[
                "torch_stim_pymatching_check"
            ],
            "metric_check": source_record["metric_check"],
        }
        records.append(result_record)
    validate_result_records(records)
    return records


def validate_result_records(records: list[dict[str, Any]]) -> None:
    """Validate B156 integrated result records."""

    required = {
        "case_id",
        "same_sample_identity",
        "target_payload_present",
        "target_payload_source",
        "target_source_provenance",
        "materialized_target_payload_status",
        "bounded_execution_status",
        "retry_after_record_status",
        "integration_status",
        "integrated_retry_after_target_payload_status",
        "result_record_status",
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
        raise ValueError("B156 records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B156 record schema mismatch")
        if record["target_payload_present"] is not True:
            raise ValueError("B156 target payload missing")
        if record["target_payload_source"] != "existing_supervised_captured_payload_only":
            raise ValueError("B156 target payload source mismatch")
        if record["materialized_target_payload_status"] != "MATERIALIZED":
            raise ValueError("B156 materialized target status mismatch")
        if record["bounded_execution_status"] != "EXECUTION_RECORD_CREATED":
            raise ValueError("B156 bounded execution status mismatch")
        if record["retry_after_record_status"] != "PRESENT":
            raise ValueError("B156 retry-after status mismatch")
        if record["integration_status"] != "INTEGRATED":
            raise ValueError("B156 integration status mismatch")
        if record["integrated_retry_after_target_payload_status"] != "PRESENT":
            raise ValueError("B156 integrated payload status mismatch")
        if record["result_record_status"] != "PRESENT":
            raise ValueError("B156 result record status mismatch")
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
                raise ValueError(f"B156 record check mismatch: {key}")


def build_result_integration_artifact() -> dict[str, Any]:
    """Build the B156 result integration JSON artifact."""

    execution = load_b155_execution_artifact()
    records = build_result_records(execution["records"])
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_execution_artifact": str(INPUT_EXECUTION_ARTIFACT),
        "integration_scope": INTEGRATION_SCOPE,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "integration_call_chain": (
            "B155 execution JSON -> B156 result integration builder -> "
            "integrated retry-after target payload result records"
        ),
        "actual_target_payload_values_used": True,
        "actual_target_payload_value_source": (
            "B155_execution_records_from_B154_materialized_existing_"
            "supervised_captured_payload_only"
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
    validate_result_integration_artifact(artifact)
    return artifact


def validate_result_integration_artifact(artifact: dict[str, Any]) -> None:
    """Validate B156 result integration artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_execution_artifact",
        "integration_scope",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B156 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B156 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B156 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B156 head mismatch")
    if artifact["input_execution_artifact"] != str(INPUT_EXECUTION_ARTIFACT):
        raise ValueError("B156 input artifact mismatch")
    validate_result_records(artifact["records"])
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B156 safety check mismatch")


def build_result_integration_table(artifact: dict[str, Any]) -> str:
    """Build B156 CSV table."""

    validate_result_integration_artifact(artifact)
    rows = []
    for record in artifact["records"]:
        rows.append(
            {
                "case_id": str(record["case_id"]),
                "same_sample_identity": str(record["same_sample_identity"]["case_id"]),
                "target_payload_present": str(record["target_payload_present"]).lower(),
                "target_payload_source": str(record["target_payload_source"]),
                "bounded_execution_status": str(record["bounded_execution_status"]),
                "retry_after_record_status": str(record["retry_after_record_status"]),
                "integration_status": str(record["integration_status"]),
                "result_record_status": str(record["result_record_status"]),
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
        )
    lines = [",".join(CSV_COLUMNS)]
    for row in rows:
        output = []
        for column in CSV_COLUMNS:
            value = row[column]
            if any(char in value for char in (",", "\"", "\n")):
                value = csv.QUOTE_MINIMAL and json.dumps(value)
            output.append(value)
        lines.append(",".join(output))
    return "\n".join(lines) + "\n"


def build_result_integration_report(artifact: dict[str, Any]) -> str:
    """Build B156 Markdown report."""

    validate_result_integration_artifact(artifact)
    lines = [
        "# B156PSXTR Bounded Retry-After Target Payload Result Integration",
        "",
        "## Purpose",
        "Integrate B155 bounded retry-after target payload execution records into compact result records.",
        "",
        "## B155 input artifact used",
        f"`{artifact['input_execution_artifact']}`",
        "",
        "## Integration call chain",
        f"`{artifact['integration_call_chain']}`",
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Integrated record count",
        str(len(artifact["records"])),
        "",
        "## Integration status",
        "All B155 bounded execution records were integrated into retry-after target payload result records.",
        "",
        "## Safety checks",
        "No model inference, metrics, score/prediction repair, independent resampling, target fabrication, docs regeneration, zip regeneration, or evidence zip creation occurred.",
        "No checkpoint loading/deserialization, torch, Stim, PyMatching, training, retraining, benchmarking, timing, d=7 work, paper comparison, performance claim, or raw tensor export occurred.",
        "",
    ]
    return "\n".join(lines)


def write_result_integration_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B156 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B156 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_result_integration_artifact()
    table = build_result_integration_table(artifact)
    report = build_result_integration_report(artifact)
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
        raise ValueError("B156 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_result_integration_artifacts()


if __name__ == "__main__":
    main()
