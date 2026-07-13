"""Controlled B158PSXTR bounded retry-after target payload final status consolidation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B158PSXTR"
STATUS: Final[str] = (
    "completed_bounded_retry_after_target_payload_final_status_consolidation"
)
CURRENT_HEAD: Final[str] = "a27cdd4991ebf88fba0f6dbbc99fbfd64888dbf5"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
CONSOLIDATION_SCOPE: Final[str] = (
    "final_status_consolidation_from_b157_retry_after_target_payload_export"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 150
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 153
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_FINAL_EXPORT_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_final_export.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_final_status_consolidation.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/"
    "bounded_retry_after_target_payload_final_status_consolidation_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/"
    "bounded_retry_after_target_payload_final_status_consolidation_report.md"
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
    "final_export_status",
    "export_record_status",
    "export_ready",
    "final_status",
    "consolidated_record_status",
    "downstream_ready",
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
            raise FileExistsError(f"B158 artifact already exists: {path}")


def load_b157_final_export_artifact() -> dict[str, Any]:
    """Load and validate the B157 final export artifact."""

    full_path = _root() / INPUT_FINAL_EXPORT_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B158 input final export artifact missing")
    artifact = _read_json(INPUT_FINAL_EXPORT_ARTIFACT)
    if artifact.get("gate_id") != "B157PSXTR":
        raise ValueError("B158 input gate mismatch")
    if artifact.get("status") != (
        "completed_bounded_retry_after_target_payload_final_export"
    ):
        raise ValueError("B158 input final export status mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B158 input record count mismatch")
    for record in records:
        if record.get("target_payload_present") is not True:
            raise ValueError("B158 input target payload missing")
        if record.get("target_payload_source") != (
            "existing_supervised_captured_payload_only"
        ):
            raise ValueError("B158 input target payload source mismatch")
        if record.get("materialized_target_payload_status") != "MATERIALIZED":
            raise ValueError("B158 input materialized payload status mismatch")
        if record.get("final_export_status") != "FINAL_EXPORT_READY":
            raise ValueError("B158 input final export status mismatch")
        if record.get("export_record_status") != "PRESENT":
            raise ValueError("B158 input export record status mismatch")
        if record.get("export_ready") is not True:
            raise ValueError("B158 input export-ready mismatch")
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
            if record.get(key) != "PASS":
                raise ValueError(f"B158 input safety check mismatch: {key}")
    return artifact


def build_consolidated_records(
    final_export_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build final consolidated status records from B157 export records."""

    records: list[dict[str, Any]] = []
    for source_record in final_export_records:
        consolidated_record = {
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
            "final_export_status": source_record["final_export_status"],
            "export_record_status": source_record["export_record_status"],
            "export_ready": source_record["export_ready"],
            "final_status": "CONSOLIDATED_EXPORT_READY",
            "consolidated_record_status": "PRESENT",
            "downstream_ready": True,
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
            "raw_tensor_export_check": source_record["raw_tensor_export_check"],
        }
        records.append(consolidated_record)
    validate_consolidated_records(records)
    return records


def validate_consolidated_records(records: list[dict[str, Any]]) -> None:
    """Validate B158 final status consolidated records."""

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
        "final_status",
        "consolidated_record_status",
        "downstream_ready",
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
        raise ValueError("B158 records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B158 record schema mismatch")
        if record["target_payload_present"] is not True:
            raise ValueError("B158 target payload missing")
        if record["target_payload_source"] != "existing_supervised_captured_payload_only":
            raise ValueError("B158 target payload source mismatch")
        if record["final_export_status"] != "FINAL_EXPORT_READY":
            raise ValueError("B158 final export status mismatch")
        if record["export_record_status"] != "PRESENT":
            raise ValueError("B158 export record status mismatch")
        if record["export_ready"] is not True:
            raise ValueError("B158 export-ready mismatch")
        if record["final_status"] != "CONSOLIDATED_EXPORT_READY":
            raise ValueError("B158 final status mismatch")
        if record["consolidated_record_status"] != "PRESENT":
            raise ValueError("B158 consolidated record status mismatch")
        if record["downstream_ready"] is not True:
            raise ValueError("B158 downstream-ready mismatch")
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
                raise ValueError(f"B158 record check mismatch: {key}")


def build_final_status_artifact() -> dict[str, Any]:
    """Build the B158 final status consolidation JSON artifact."""

    final_export = load_b157_final_export_artifact()
    records = build_consolidated_records(final_export["records"])
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_final_export_artifact": str(INPUT_FINAL_EXPORT_ARTIFACT),
        "consolidation_scope": CONSOLIDATION_SCOPE,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "final_status_call_chain": (
            "B157 final export JSON -> B158 final status consolidation builder -> "
            "consolidated export-ready retry-after target payload status records"
        ),
        "actual_target_payload_values_used": True,
        "actual_target_payload_value_source": (
            "B157_final_export_records_from_B156_integrated_records_from_B155_"
            "execution_records_from_B154_materialized_existing_supervised_"
            "captured_payload_only"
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
    validate_final_status_artifact(artifact)
    return artifact


def validate_final_status_artifact(artifact: dict[str, Any]) -> None:
    """Validate B158 final status consolidation artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_final_export_artifact",
        "consolidation_scope",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B158 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B158 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B158 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B158 head mismatch")
    if artifact["input_final_export_artifact"] != str(INPUT_FINAL_EXPORT_ARTIFACT):
        raise ValueError("B158 input artifact mismatch")
    validate_consolidated_records(artifact["records"])
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B158 safety check mismatch")


def build_final_status_table(artifact: dict[str, Any]) -> str:
    """Build B158 CSV table."""

    validate_final_status_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for record in artifact["records"]:
        row = {
            "case_id": str(record["case_id"]),
            "same_sample_identity": str(record["same_sample_identity"]["case_id"]),
            "target_payload_present": str(record["target_payload_present"]).lower(),
            "target_payload_source": str(record["target_payload_source"]),
            "final_export_status": str(record["final_export_status"]),
            "export_record_status": str(record["export_record_status"]),
            "export_ready": str(record["export_ready"]).lower(),
            "final_status": str(record["final_status"]),
            "consolidated_record_status": str(record["consolidated_record_status"]),
            "downstream_ready": str(record["downstream_ready"]).lower(),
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


def build_final_status_report(artifact: dict[str, Any]) -> str:
    """Build B158 Markdown report."""

    validate_final_status_artifact(artifact)
    lines = [
        "# B158PSXTR Bounded Retry-After Target Payload Final Status Consolidation",
        "",
        "## Purpose",
        "Consolidate B157 final export-ready retry-after target payload records into final downstream-ready status records.",
        "",
        "## B157 input artifact used",
        f"`{artifact['input_final_export_artifact']}`",
        "",
        "## Final status call chain",
        f"`{artifact['final_status_call_chain']}`",
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Consolidated record count",
        str(len(artifact["records"])),
        "",
        "## Final status",
        "All B157 final export records were consolidated as downstream-ready retry-after target payload status records.",
        "",
        "## Safety checks",
        "No model inference, metrics, score/prediction repair, independent resampling, target fabrication, raw tensor export, docs regeneration, zip regeneration, or evidence zip creation occurred.",
        "No checkpoint loading/deserialization, torch, Stim, PyMatching, training, retraining, benchmarking, timing, d=7 work, paper comparison, or performance claim occurred.",
        "",
    ]
    return "\n".join(lines)


def write_final_status_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B158 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B158 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_final_status_artifact()
    table = build_final_status_table(artifact)
    report = build_final_status_report(artifact)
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
        raise ValueError("B158 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_final_status_artifacts()


if __name__ == "__main__":
    main()
