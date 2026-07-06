"""Smoke for B157 bounded retry-after target payload final export."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    bounded_retry_after_target_payload_final_export as b157,
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_integration_record() -> dict[str, object]:
    return {
        "case_id": "dummy_case_0",
        "same_sample_identity": {
            "case_id": "dummy_case_0",
            "same_sample": True,
            "independent_resampling": "forbidden",
        },
        "target_payload_present": True,
        "target_payload_source": "existing_supervised_captured_payload_only",
        "target_source_provenance": {
            "source_path": "in_memory",
            "source_field_path": "StimSupervisedBatch.gt_obs",
            "source_is_prediction_derived": False,
            "source_is_score_derived": False,
        },
        "materialized_target_payload_status": "MATERIALIZED",
        "bounded_execution_status": "EXECUTION_RECORD_CREATED",
        "retry_after_record_status": "PRESENT",
        "integration_status": "INTEGRATED",
        "result_record_status": "PRESENT",
        "same_sample_identity_status": "PASS",
        "target_source_provenance_status": "PASS",
        "fabrication_check": "PASS",
        "prediction_score_derivation_check": "PASS",
        "independent_resampling_check": "PASS",
        "inference_check": "PASS",
        "checkpoint_check": "PASS",
        "torch_stim_pymatching_check": "PASS",
        "metric_check": "PASS",
    }


def main() -> None:
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules

    artifact_path = Path(
        "artifacts/per_sample_diagnostics/"
        "bounded_retry_after_target_payload_final_export.json"
    )
    table_path = Path(
        "artifacts/tables/bounded_retry_after_target_payload_final_export_table.csv"
    )
    report_path = Path(
        "artifacts/reports/bounded_retry_after_target_payload_final_export_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b157.validate_final_export_artifact(artifact)
    assert artifact["gate_id"] == b157.GATE_ID
    assert artifact["status"] == b157.STATUS
    assert artifact["input_integration_artifact"] == str(
        b157.INPUT_INTEGRATION_ARTIFACT
    )
    assert artifact["final_export_scope"] == b157.FINAL_EXPORT_SCOPE
    assert len(artifact["records"]) == 8
    assert all(
        record["final_export_status"] == "FINAL_EXPORT_READY"
        for record in artifact["records"]
    )
    assert all(
        record["export_record_status"] == "PRESENT"
        for record in artifact["records"]
    )
    assert all(record["export_ready"] is True for record in artifact["records"])
    assert all(
        record["raw_tensor_export_check"] == "PASS"
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b157.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "final_export_status" in table_text
    assert "FINAL_EXPORT_READY" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No model inference, metrics" in report_text
    assert "raw tensor export" in report_text

    records = b157.build_final_export_records([_dummy_integration_record()])
    assert len(records) == 1
    assert records[0]["final_export_status"] == "FINAL_EXPORT_READY"
    assert records[0]["export_ready"] is True
    assert records[0]["raw_tensor_export_check"] == "PASS"
    assert records[0]["checkpoint_check"] == "PASS"

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("bounded retry after target payload final export smoke ok")


if __name__ == "__main__":
    main()
