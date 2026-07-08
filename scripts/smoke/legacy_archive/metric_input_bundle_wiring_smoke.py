"""Smoke for B160 metric input bundle wiring."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import metric_input_bundle_wiring as b160


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_pairing_record() -> dict[str, object]:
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
        "prediction_reference_status": "UNAVAILABLE_REFERENCE",
        "score_reference_status": "UNAVAILABLE_REFERENCE",
        "pairing_status": "PAIRED_REFERENCE_ONLY",
        "same_sample_pairing_status": "PASS",
        "metric_readiness_status": "NOT_READY_PREDICTION_OR_SCORE_UNAVAILABLE",
        "metric_inputs_ready": False,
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

    artifact_path = Path("artifacts/per_sample_diagnostics/metric_input_bundle_wiring.json")
    table_path = Path("artifacts/tables/metric_input_bundle_wiring_table.csv")
    report_path = Path("artifacts/reports/metric_input_bundle_wiring_report.md")
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b160.validate_metric_input_bundle_artifact(artifact)
    assert artifact["gate_id"] == b160.GATE_ID
    assert artifact["status"] == b160.STATUS
    assert artifact["input_pairing_readiness_artifact"] == str(
        b160.INPUT_PAIRING_READINESS_ARTIFACT
    )
    assert artifact["metric_input_bundle_scope"] == b160.METRIC_INPUT_BUNDLE_SCOPE
    assert len(artifact["records"]) == 8
    assert artifact["metric_ready_count"] == 0
    assert artifact["metric_blocked_count"] == 8
    assert artifact["metric_blocker"] == b160.METRIC_BLOCKER
    assert artifact["actual_metrics_computed"] is False
    assert artifact["metrics_not_computed_reason"] == (
        "metric_input_bundle_wiring_only_prediction_score_unavailable"
    )
    assert all(
        record["metric_input_bundle_status"] == "BLOCKED_INPUTS_UNAVAILABLE"
        for record in artifact["records"]
    )
    assert all(
        record["metric_computation_status"] == "NOT_COMPUTED_INPUTS_UNAVAILABLE"
        for record in artifact["records"]
    )
    assert all(
        record["metric_input_bundle_ready"] is False
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b160.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "metric_blocker" in table_text
    assert b160.METRIC_BLOCKER in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No metrics, model inference" in report_text
    assert b160.METRIC_BLOCKER in report_text

    records = b160.build_metric_input_bundle_records([_dummy_pairing_record()])
    assert len(records) == 1
    assert records[0]["metric_input_bundle_ready"] is False
    assert records[0]["metric_blocker"] == b160.METRIC_BLOCKER
    assert records[0]["metric_computation_check"] == "PASS"
    assert records[0]["score_prediction_repair_check"] == "PASS"

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("metric input bundle wiring smoke ok")


if __name__ == "__main__":
    main()
