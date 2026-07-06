"""Smoke for B164 bounded prediction/score export execution."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation import (
    bounded_prediction_score_export_execution as b164,
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_source_record() -> dict[str, object]:
    return {
        "case_id": "dummy_case_0",
        "same_sample_identity": {
            "case_id": "dummy_case_0",
            "distance": 3,
            "physical_error_rate": 0.001,
            "seed": 0,
            "shot_count_for_case": 1,
            "sample_index": 0,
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
        "same_sample_identity_status": "PASS",
    }


def main() -> None:
    artifact_path = Path(
        "artifacts/per_sample_diagnostics/"
        "bounded_prediction_score_export_execution.json"
    )
    table_path = Path(
        "artifacts/tables/bounded_prediction_score_export_execution_table.csv"
    )
    report_path = Path(
        "artifacts/reports/bounded_prediction_score_export_execution_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b164.validate_export_artifact(artifact)
    assert artifact["gate_id"] == b164.GATE_ID
    assert artifact["status"] == b164.STATUS
    assert artifact["input_target_consolidation_artifact"] == str(
        b164.INPUT_TARGET_CONSOLIDATION_ARTIFACT
    )
    assert artifact["bounded_sample_count"] == 8
    assert artifact["actual_metrics_computed"] is False
    assert artifact["metrics_not_computed_reason"] == (
        "bounded_prediction_score_export_only"
    )
    assert all(
        record["metric_computation_check"] == "PASS"
        for record in artifact["records"]
    )
    assert all(
        record["training_check"] == "PASS" for record in artifact["records"]
    )
    assert all(
        record["benchmark_check"] == "PASS" for record in artifact["records"]
    )
    assert all(
        record["raw_tensor_export_check"] == "PASS"
        for record in artifact["records"]
    )
    assert all(
        record["prediction_target_derivation_check"] == "PASS"
        for record in artifact["records"]
    )
    assert all(
        record["score_target_derivation_check"] == "PASS"
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b164.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "prediction_export_status" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "Metrics were not computed" in report_text
    assert "not derived from target values" in report_text

    dummy_record = b164.build_export_record_from_values(
        _dummy_source_record(),
        prediction_value=True,
        score_value=0.75,
        prediction_source="in_memory_bounded_model_prediction",
        score_source="in_memory_bounded_model_score",
    )
    assert dummy_record["prediction_present"] is True
    assert dummy_record["score_present"] is True
    assert dummy_record["prediction_export_status"] == "EXPORTED"
    assert dummy_record["score_export_status"] == "EXPORTED"
    assert dummy_record["metric_computation_check"] == "PASS"
    assert dummy_record["training_check"] == "PASS"
    assert dummy_record["benchmark_check"] == "PASS"

    print("bounded prediction score export execution smoke ok")


if __name__ == "__main__":
    main()
