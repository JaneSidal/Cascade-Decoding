"""Smoke for B163 prediction/score reference materialization."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    prediction_score_reference_materialization as b163,
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_source_record() -> dict[str, object]:
    return {
        "case_id": "dummy_case_0",
        "same_sample_identity": {
            "case_id": "dummy_case_0",
            "sample_index": 0,
            "same_sample": True,
            "independent_resampling": "forbidden",
        },
        "prediction_reference": {
            "kind": "existing_caller_supplied_reference",
            "field": "model_prediction_if_available",
        },
        "score_reference": {
            "kind": "existing_caller_supplied_reference",
            "field": "model_probability_if_available",
        },
        "prediction_source": "in_memory_caller_payload",
        "score_source": "in_memory_caller_payload",
    }


def main() -> None:
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules

    artifact_path = Path(
        "artifacts/per_sample_diagnostics/"
        "prediction_score_reference_materialization.json"
    )
    table_path = Path(
        "artifacts/tables/prediction_score_reference_materialization_table.csv"
    )
    report_path = Path(
        "artifacts/reports/prediction_score_reference_materialization_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b163.validate_materialization_artifact(artifact)
    assert artifact["gate_id"] == b163.GATE_ID
    assert artifact["status"] == b163.STATUS
    assert artifact["input_producer_wiring_artifact"] == str(
        b163.INPUT_PRODUCER_WIRING_ARTIFACT
    )
    assert artifact["materialized_count"] == 0
    assert artifact["blocked_count"] == 8
    assert artifact["remaining_blocker"] == b163.BLOCKER
    assert artifact["actual_metrics_computed"] is False
    assert len(artifact["records"]) == 8
    assert all(
        record["prediction_reference_present"] is False
        for record in artifact["records"]
    )
    assert all(
        record["score_reference_present"] is False
        for record in artifact["records"]
    )
    assert all(
        record["prediction_score_reference_materialization_status"] == "BLOCKED"
        for record in artifact["records"]
    )
    assert all(
        record["same_sample_identity_status"] == "PASS"
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b163.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "prediction_score_reference_materialization_status" in table_text
    assert "BLOCKED" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No prediction or score values were invented" in report_text
    assert "No metrics, inference, checkpoint loading" in report_text

    materialized_records = b163.build_materialization_records([_dummy_source_record()])
    assert materialized_records[0]["prediction_reference_present"] is True
    assert materialized_records[0]["score_reference_present"] is True
    assert (
        materialized_records[0]["prediction_score_reference_materialization_status"]
        == "MATERIALIZED"
    )
    assert materialized_records[0]["prediction_invention_check"] == "PASS"
    assert materialized_records[0]["score_invention_check"] == "PASS"
    assert materialized_records[0]["prediction_score_repair_check"] == "PASS"
    assert materialized_records[0]["metric_computation_check"] == "PASS"

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("prediction score reference materialization smoke ok")


if __name__ == "__main__":
    main()
