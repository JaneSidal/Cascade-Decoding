"""Controlled B157PSXTR bounded retry-after target payload final export wiring."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B157PSXTR"
STATUS: Final[str] = "completed_bounded_retry_after_target_payload_final_export"
CURRENT_HEAD: Final[str] = "4ea6e8528801de47b3aca0f59f60d3d7d6857cb0"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
FINAL_EXPORT_SCOPE: Final[str] = (
    "final_export_ready_wiring_from_b156_retry_after_target_payload_results"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 147
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 150
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_INTEGRATION_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_result_integration.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_final_export.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/bounded_retry_after_target_payload_final_export_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_retry_after_target_payload_final_export_report.md"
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
    "integration_status",
    "result_record_status",
    "final_export_status",
    "export_record_status",
    "export_ready",
    "fabrication_check",
    "prediction_score_derivation_check",
    "independent_resampling_check",
    "inference_check",
    "metric_check",
    "raw_tensor_export_check",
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
            raise FileExistsError(f"B157 artifact already exists: {path}")


def load_b156_integration_artifact() -> dict[str, Any]:
    """Load and validate the B156 integration artifact."""

    full_path = _root() / INPUT_INTEGRATION_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B157 input integration artifact missing")
    artifact = _read_json(INPUT_INTEGRATION_ARTIFACT)
    if artifact.get("gate_id") != "B156PSXTR":
        raise ValueError("B157 input gate mismatch")
    if artifact.get("status") != (
        "completed_bounded_retry_after_target_payload_result_integration"
    ):
        raise ValueError("B157 input integration status mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B157 input record count mismatch")
    for record in records:
        if record.get("target_payload_present") is not True:
            raise ValueError("B157 input target payload missing")
        if record.get("target_payload_source") != (
            "existing_supervised_captured_payload_only"
        ):
            raise ValueError("B157 input target payload source mismatch")
        if record.get("materialized_target_payload_status") != "MATERIALIZED":
            raise ValueError("B157 input materialized payload status mismatch")
        if record.get("integration_status") != "INTEGRATED":
            raise ValueError("B157 input integration status mismatch")
        if record.get("result_record_status") != "PRESENT":
            raise ValueError("B157 input result record status mismatch")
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
                raise ValueError(f"B157 input safety check mismatch: {key}")
    return artifact


def build_final_export_records(
    integration_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build final export-ready records from B156 integrated result records."""

    records: list[dict[str, Any]] = []
    for source_record in integration_records:
        final_record = {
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
            "integration_status": source_record["integration_status"],
            "result_record_status": source_record["result_record_status"],
            "final_export_status": "FINAL_EXPORT_READY",
            "export_record_status": "PRESENT",
            "export_ready": True,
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
            "raw_tensor_export_check": "PASS",
        }
        records.append(final_record)
    validate_final_export_records(records)
    return records


def validate_final_export_records(records: list[dict[str, Any]]) -> None:
    """Validate B157 final export-ready records."""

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
        "result_record_status",
        "final_export_status",
        "export_record_status",
        "export_ready",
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
    }
    if not records:
        raise ValueError("B157 records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B157 record schema mismatch")
        if record["target_payload_present"] is not True:
            raise ValueError("B157 target payload missing")
        if record["target_payload_source"] != "existing_supervised_captured_payload_only":
            raise ValueError("B157 target payload source mismatch")
        if record["materialized_target_payload_status"] != "MATERIALIZED":
            raise ValueError("B157 materialized target status mismatch")
        if record["bounded_execution_status"] != "EXECUTION_RECORD_CREATED":
            raise ValueError("B157 bounded execution status mismatch")
        if record["retry_after_record_status"] != "PRESENT":
            raise ValueError("B157 retry-after status mismatch")
        if record["integration_status"] != "INTEGRATED":
            raise ValueError("B157 integration status mismatch")
        if record["result_record_status"] != "PRESENT":
            raise ValueError("B157 result record status mismatch")
        if record["final_export_status"] != "FINAL_EXPORT_READY":
            raise ValueError("B157 final export status mismatch")
        if record["export_record_status"] != "PRESENT":
            raise ValueError("B157 export record status mismatch")
        if record["export_ready"] is not True:
            raise ValueError("B157 export ready mismatch")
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
            if record[key] != "PASS":
                raise ValueError(f"B157 record check mismatch: {key}")


def build_final_export_artifact() -> dict[str, Any]:
    """Build the B157 final export JSON artifact."""

    integration = load_b156_integration_artifact()
    records = build_final_export_records(integration["records"])
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_integration_artifact": str(INPUT_INTEGRATION_ARTIFACT),
        "final_export_scope": FINAL_EXPORT_SCOPE,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "final_export_call_chain": (
            "B156 integration JSON -> B157 final export builder -> "
            "final export-ready retry-after target payload records"
        ),
        "actual_target_payload_values_used": True,
        "actual_target_payload_value_source": (
            "B156_integrated_records_from_B155_execution_records_from_B154_"
            "materialized_existing_supervised_captured_payload_only"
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
    validate_final_export_artifact(artifact)
    return artifact


def validate_final_export_artifact(artifact: dict[str, Any]) -> None:
    """Validate B157 final export artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_integration_artifact",
        "final_export_scope",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B157 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B157 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B157 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B157 head mismatch")
    if artifact["input_integration_artifact"] != str(INPUT_INTEGRATION_ARTIFACT):
        raise ValueError("B157 input artifact mismatch")
    validate_final_export_records(artifact["records"])
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B157 safety check mismatch")


def build_final_export_table(artifact: dict[str, Any]) -> str:
    """Build B157 CSV table."""

    validate_final_export_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for record in artifact["records"]:
        row = {
            "case_id": str(record["case_id"]),
            "same_sample_identity": str(record["same_sample_identity"]["case_id"]),
            "target_payload_present": str(record["target_payload_present"]).lower(),
            "target_payload_source": str(record["target_payload_source"]),
            "integration_status": str(record["integration_status"]),
            "result_record_status": str(record["result_record_status"]),
            "final_export_status": str(record["final_export_status"]),
            "export_record_status": str(record["export_record_status"]),
            "export_ready": str(record["export_ready"]).lower(),
            "fabrication_check": str(record["fabrication_check"]),
            "prediction_score_derivation_check": str(
                record["prediction_score_derivation_check"]
            ),
            "independent_resampling_check": str(
                record["independent_resampling_check"]
            ),
            "inference_check": str(record["inference_check"]),
            "metric_check": str(record["metric_check"]),
            "raw_tensor_export_check": str(record["raw_tensor_export_check"]),
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    return "\n".join(lines) + "\n"


def build_final_export_report(artifact: dict[str, Any]) -> str:
    """Build B157 Markdown report."""

    validate_final_export_artifact(artifact)
    lines = [
        "# B157PSXTR Bounded Retry-After Target Payload Final Export",
        "",
        "## Purpose",
        "Wire B156 integrated retry-after target payload result records into final export-ready records.",
        "",
        "## B156 input artifact used",
        f"`{artifact['input_integration_artifact']}`",
        "",
        "## Final export call chain",
        f"`{artifact['final_export_call_chain']}`",
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Final export record count",
        str(len(artifact["records"])),
        "",
        "## Final export status",
        "All B156 integrated result records were wired into final export-ready retry-after target payload records.",
        "",
        "## Safety checks",
        "No model inference, metrics, score/prediction repair, independent resampling, target fabrication, raw tensor export, docs regeneration, zip regeneration, or evidence zip creation occurred.",
        "No checkpoint loading/deserialization, torch, Stim, PyMatching, training, retraining, benchmarking, timing, d=7 work, paper comparison, or performance claim occurred.",
        "",
    ]
    return "\n".join(lines)


def write_final_export_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B157 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B157 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_final_export_artifact()
    table = build_final_export_table(artifact)
    report = build_final_export_report(artifact)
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
        raise ValueError("B157 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_final_export_artifacts()


if __name__ == "__main__":
    main()
