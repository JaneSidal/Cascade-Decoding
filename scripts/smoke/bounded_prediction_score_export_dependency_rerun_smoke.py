"""Smoke for B165 bounded prediction/score export dependency rerun."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation import (
    bounded_prediction_score_export_dependency_rerun as b165,
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _dummy_b164_record() -> dict[str, object]:
    return {
        "case_id": "dummy_case_0",
        "same_sample_identity": {
            "case_id": "dummy_case_0",
            "same_sample": True,
            "independent_resampling": "forbidden",
            "sample_index": 0,
        },
        "downstream_ready": True,
        "prediction_present": False,
        "score_present": False,
        "metric_computation_check": "PASS",
        "training_check": "PASS",
        "benchmark_check": "PASS",
        "raw_tensor_export_check": "PASS",
        "target_fabrication_check": "PASS",
        "prediction_target_derivation_check": "PASS",
        "score_target_derivation_check": "PASS",
    }


def main() -> None:
    artifact_path = Path(
        "artifacts/per_sample_diagnostics/"
        "bounded_prediction_score_export_dependency_rerun.json"
    )
    table_path = Path(
        "artifacts/tables/bounded_prediction_score_export_dependency_rerun_table.csv"
    )
    report_path = Path(
        "artifacts/reports/bounded_prediction_score_export_dependency_rerun_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b165.validate_dependency_rerun_artifact(artifact)
    assert artifact["gate_id"] == b165.GATE_ID
    assert artifact["status"] == b165.STATUS
    assert artifact["input_b164_export_artifact"] == str(
        b165.INPUT_B164_EXPORT_ARTIFACT
    )
    assert artifact["bounded_sample_count"] == 8
    assert artifact["prediction_score_export_count_before_rerun"] == 0
    assert artifact["actual_metrics_computed"] is False
    assert artifact["metrics_not_computed_reason"] == "dependency_rerun_only"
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
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b165.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "dependency_preflight_status" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "Metrics were not computed" in report_text
    assert "not derived from target values" in report_text

    dummy_preflight = [
        {
            "dependency_name": "torch",
            "available": False,
            "import_status": "MISSING",
            "version": None,
            "required_for_prediction_score_export": True,
        },
        {
            "dependency_name": "stim",
            "available": False,
            "import_status": "MISSING",
            "version": None,
            "required_for_prediction_score_export": True,
        },
        {
            "dependency_name": "pymatching",
            "available": False,
            "import_status": "MISSING",
            "version": None,
            "required_for_prediction_score_export": True,
        },
    ]
    dummy_records = b165.build_dependency_rerun_records(
        [_dummy_b164_record()],
        dependency_preflight=dummy_preflight,
        rerun_available=False,
        rerun_attempted=False,
        rerun_status="NOT_ATTEMPTED_DEPENDENCIES_MISSING",
        rerun_records_by_case={},
        remaining_blocker_after_rerun=b165.MISSING_DEPENDENCY_BLOCKER,
    )
    assert dummy_records[0]["dependency_preflight_status"] == (
        "BLOCKED_MISSING_DEPENDENCIES"
    )
    assert dummy_records[0]["rerun_available"] is False
    assert dummy_records[0]["rerun_attempted"] is False
    assert dummy_records[0]["prediction_present_after_rerun"] is False
    assert dummy_records[0]["score_present_after_rerun"] is False
    assert dummy_records[0]["metric_computation_check"] == "PASS"

    print("bounded prediction score export dependency rerun smoke ok")


if __name__ == "__main__":
    main()
