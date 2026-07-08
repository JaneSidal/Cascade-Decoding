"""Smoke for B162 prediction/score reference producer wiring."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    prediction_score_reference_producer_wiring as b162,
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_caller_payload() -> dict[str, object]:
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
        "prediction_score_reference_producer_wiring.json"
    )
    table_path = Path(
        "artifacts/tables/prediction_score_reference_producer_wiring_table.csv"
    )
    report_path = Path(
        "artifacts/reports/prediction_score_reference_producer_wiring_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b162.validate_producer_wiring_artifact(artifact)
    assert artifact["gate_id"] == b162.GATE_ID
    assert artifact["status"] == b162.STATUS
    assert artifact["input_availability_repair_artifact"] == str(
        b162.INPUT_AVAILABILITY_REPAIR_ARTIFACT
    )
    assert artifact["input_remaining_blocker"] == (
        "prediction_score_references_unavailable"
    )
    assert artifact["prediction_reference_producer_route"] == "PRESENT"
    assert artifact["score_reference_producer_route"] == "PRESENT"
    assert artifact["same_sample_identity_route"] == "PRESENT"
    assert artifact["caller_contract_status"] == "PRESENT"
    assert artifact["prediction_references_generated"] is False
    assert artifact["score_references_generated"] is False
    assert artifact["actual_metrics_computed"] is False
    assert len(artifact["records"]) == 2
    assert all(
        record["prediction_reference_route_status"] == "PRESENT"
        for record in artifact["records"]
    )
    assert all(
        record["score_reference_route_status"] == "PRESENT"
        for record in artifact["records"]
    )
    assert all(
        record["same_sample_identity_route_status"] == "PRESENT"
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b162.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "prediction_reference_route_status" in table_text
    assert "controlled_followup_retry_after_source_repair" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No predictions or scores were invented" in report_text
    assert "No metrics were computed" in report_text

    route = b162.build_prediction_score_reference_route(_dummy_caller_payload())
    assert route["prediction_reference_available"] is True
    assert route["score_reference_available"] is True
    assert route["prediction_reference_route_status"] == "PRESENT"
    assert route["score_reference_route_status"] == "PRESENT"
    assert route["same_sample_identity_route_status"] == "PRESENT"
    assert route["prediction_invention_check"] == "PASS"
    assert route["score_invention_check"] == "PASS"
    assert route["prediction_score_repair_check"] == "PASS"
    assert route["metric_computation_check"] == "PASS"
    b162.validate_prediction_score_reference_route(route)

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("prediction score reference producer wiring smoke ok")


if __name__ == "__main__":
    main()
