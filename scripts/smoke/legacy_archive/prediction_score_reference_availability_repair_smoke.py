"""Smoke for B161 prediction/score reference availability repair."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    prediction_score_reference_availability_repair as b161,
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_metric_bundle_record() -> dict[str, object]:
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
        "prediction_record_present": True,
        "prediction_source": "in_memory",
        "metric_input_bundle_ready": False,
        "metric_blocker": b161.UNAVAILABLE_BLOCKER,
        "fabrication_check": "PASS",
        "prediction_score_derivation_check": "PASS",
        "independent_resampling_check": "PASS",
        "inference_check": "PASS",
        "checkpoint_check": "PASS",
        "torch_stim_pymatching_check": "PASS",
        "metric_computation_check": "PASS",
        "score_prediction_repair_check": "PASS",
        "raw_tensor_export_check": "PASS",
    }


def main() -> None:
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules

    artifact_path = Path(
        "artifacts/per_sample_diagnostics/"
        "prediction_score_reference_availability_repair.json"
    )
    table_path = Path(
        "artifacts/tables/prediction_score_reference_availability_repair_table.csv"
    )
    report_path = Path(
        "artifacts/reports/prediction_score_reference_availability_repair_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b161.validate_availability_repair_artifact(artifact)
    assert artifact["gate_id"] == b161.GATE_ID
    assert artifact["status"] == b161.STATUS
    assert artifact["input_metric_bundle_artifact"] == str(
        b161.INPUT_METRIC_BUNDLE_ARTIFACT
    )
    assert len(artifact["records"]) == 8
    assert artifact["metric_ready_count_before"] == 0
    assert artifact["metric_blocked_count_before"] == 8
    assert artifact["metric_ready_count_after"] == 0
    assert artifact["metric_blocked_count_after"] == 8
    assert artifact["availability_repaired_count"] == 0
    assert artifact["remaining_blocker"] == b161.UNAVAILABLE_BLOCKER
    assert artifact["actual_metrics_computed"] is False
    assert all(
        record["prediction_score_reference_availability_status"]
        == "UNAVAILABLE_IN_EXISTING_REFERENCES"
        for record in artifact["records"]
    )
    assert all(
        record["metric_inputs_ready_after_availability_repair"] is False
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b161.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "prediction_score_reference_availability_status" in table_text
    assert "UNAVAILABLE_IN_EXISTING_REFERENCES" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No predictions or scores were invented" in report_text
    assert b161.UNAVAILABLE_BLOCKER in report_text

    available_records = b161.build_availability_repair_records(
        [_dummy_metric_bundle_record()],
        [
            {
                "case_id": "dummy_case_0",
                "prediction_available": True,
                "model_score_available": True,
                "_reference_source": "in_memory",
                "_canonical_case_id": "dummy_case_0",
            }
        ],
    )
    assert available_records[0]["metric_inputs_ready_after_availability_repair"] is True
    assert available_records[0]["metric_blocker_after_availability_repair"] is None
    assert available_records[0]["prediction_invention_check"] == "PASS"
    assert available_records[0]["score_invention_check"] == "PASS"

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("prediction score reference availability repair smoke ok")


if __name__ == "__main__":
    main()
