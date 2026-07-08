"""Smoke for B156 bounded retry-after target payload result integration."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    bounded_retry_after_target_payload_result_integration as b156,
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_execution_record() -> dict[str, object]:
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
        "bounded_retry_after_target_payload_result_integration.json"
    )
    table_path = Path(
        "artifacts/tables/"
        "bounded_retry_after_target_payload_result_integration_table.csv"
    )
    report_path = Path(
        "artifacts/reports/"
        "bounded_retry_after_target_payload_result_integration_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b156.validate_result_integration_artifact(artifact)
    assert artifact["gate_id"] == b156.GATE_ID
    assert artifact["status"] == b156.STATUS
    assert artifact["input_execution_artifact"] == str(b156.INPUT_EXECUTION_ARTIFACT)
    assert artifact["integration_scope"] == b156.INTEGRATION_SCOPE
    assert len(artifact["records"]) == 8
    assert all(
        record["integration_status"] == "INTEGRATED"
        for record in artifact["records"]
    )
    assert all(
        record["integrated_retry_after_target_payload_status"] == "PRESENT"
        for record in artifact["records"]
    )
    assert all(
        record["result_record_status"] == "PRESENT"
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b156.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "integration_status" in table_text
    assert "INTEGRATED" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No model inference, metrics" in report_text
    assert "No checkpoint loading/deserialization" in report_text

    records = b156.build_result_records([_dummy_execution_record()])
    assert len(records) == 1
    assert records[0]["integration_status"] == "INTEGRATED"
    assert records[0]["result_record_status"] == "PRESENT"
    assert records[0]["checkpoint_check"] == "PASS"
    assert records[0]["torch_stim_pymatching_check"] == "PASS"

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("bounded retry after target payload result integration smoke ok")


if __name__ == "__main__":
    main()
