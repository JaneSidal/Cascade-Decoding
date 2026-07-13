"""Smoke for B159 prediction-target pairing readiness."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import prediction_target_pairing_readiness as b159


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_target_record() -> dict[str, object]:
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
        "downstream_ready": True,
        "final_export_status": "FINAL_EXPORT_READY",
        "final_status": "CONSOLIDATED_EXPORT_READY",
        "fabrication_check": "PASS",
        "prediction_score_derivation_check": "PASS",
        "independent_resampling_check": "PASS",
    }


def _dummy_prediction_reference() -> dict[str, object]:
    return {
        "case_id": "dummy_case_0",
        "prediction_available": False,
        "model_score_available": False,
    }


def main() -> None:
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules

    artifact_path = Path(
        "artifacts/per_sample_diagnostics/prediction_target_pairing_readiness.json"
    )
    table_path = Path("artifacts/tables/prediction_target_pairing_readiness_table.csv")
    report_path = Path(
        "artifacts/reports/prediction_target_pairing_readiness_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b159.validate_pairing_readiness_artifact(artifact)
    assert artifact["gate_id"] == b159.GATE_ID
    assert artifact["status"] == b159.STATUS
    assert artifact["input_target_consolidation_artifact"] == str(
        b159.INPUT_TARGET_CONSOLIDATION_ARTIFACT
    )
    assert artifact["prediction_reference_source"] == str(
        b159.PREDICTION_REFERENCE_SOURCE
    )
    assert artifact["pairing_scope"] == b159.PAIRING_SCOPE
    assert len(artifact["records"]) == 8
    assert artifact["actual_metrics_computed"] is False
    assert artifact["metrics_not_computed_reason"] == "pairing_readiness_only"
    assert artifact["metric_ready_count"] == 0
    assert all(
        record["pairing_status"] == "PAIRED_REFERENCE_ONLY"
        for record in artifact["records"]
    )
    assert all(
        record["prediction_reference_status"] == "UNAVAILABLE_REFERENCE"
        for record in artifact["records"]
    )
    assert all(record["metric_inputs_ready"] is False for record in artifact["records"])
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b159.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "metric_readiness_status" in table_text
    assert "NOT_READY_PREDICTION_OR_SCORE_UNAVAILABLE" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No model inference, metrics" in report_text
    assert "metric inputs remain not ready" in report_text

    records = b159.build_pairing_readiness_records(
        [_dummy_target_record()],
        [_dummy_prediction_reference()],
    )
    assert len(records) == 1
    assert records[0]["prediction_record_present"] is True
    assert records[0]["metric_inputs_ready"] is False
    assert records[0]["metric_computation_check"] == "PASS"
    assert records[0]["score_prediction_repair_check"] == "PASS"

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("prediction target pairing readiness smoke ok")


if __name__ == "__main__":
    main()
