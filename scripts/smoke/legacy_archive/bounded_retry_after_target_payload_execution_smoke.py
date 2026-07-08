"""Smoke for B155 bounded retry-after target payload execution."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import bounded_retry_after_target_payload_execution as b155


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_materialization_record() -> dict[str, object]:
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
        "materialization_status": "MATERIALIZED",
        "same_sample_identity_status": "PASS",
        "target_source_provenance_status": "PASS",
        "fabrication_check": "PASS",
        "prediction_score_derivation_check": "PASS",
        "independent_resampling_check": "PASS",
        "inference_check": "PASS",
        "metric_check": "PASS",
    }


def main() -> None:
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules

    artifact_path = Path(
        "artifacts/per_sample_diagnostics/"
        "bounded_retry_after_target_payload_execution.json"
    )
    table_path = Path(
        "artifacts/tables/bounded_retry_after_target_payload_execution_table.csv"
    )
    report_path = Path(
        "artifacts/reports/bounded_retry_after_target_payload_execution_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b155.validate_execution_artifact(artifact)
    assert artifact["gate_id"] == b155.GATE_ID
    assert artifact["status"] == b155.STATUS
    assert artifact["input_materialization_artifact"] == str(
        b155.INPUT_MATERIALIZATION_ARTIFACT
    )
    assert len(artifact["records"]) == 8
    assert all(
        record["bounded_execution_status"] == "EXECUTION_RECORD_CREATED"
        for record in artifact["records"]
    )
    assert all(
        record["retry_after_record_status"] == "PRESENT"
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b155.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "bounded_execution_status" in table_text
    assert "EXECUTION_RECORD_CREATED" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No model inference, metrics" in report_text
    assert "No checkpoint loading/deserialization" in report_text

    records = b155.build_execution_records([_dummy_materialization_record()])
    assert len(records) == 1
    assert records[0]["bounded_execution_status"] == "EXECUTION_RECORD_CREATED"
    assert records[0]["retry_after_record_status"] == "PRESENT"
    assert records[0]["checkpoint_check"] == "PASS"
    assert records[0]["torch_stim_pymatching_check"] == "PASS"

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("bounded retry after target payload execution smoke ok")


if __name__ == "__main__":
    main()
