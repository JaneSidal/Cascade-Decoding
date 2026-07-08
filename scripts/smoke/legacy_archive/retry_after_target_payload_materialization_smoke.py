"""Smoke for B154 retry-after target payload materialization."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import retry_after_target_payload_materialization as b154


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def main() -> None:
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules

    artifact_path = Path(
        "artifacts/per_sample_diagnostics/retry_after_target_payload_materialization.json"
    )
    table_path = Path(
        "artifacts/tables/retry_after_target_payload_materialization_table.csv"
    )
    report_path = Path(
        "artifacts/reports/retry_after_target_payload_materialization_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b154.validate_materialization_artifact(artifact)
    assert artifact["gate_id"] == b154.GATE_ID
    assert artifact["status"] == b154.STATUS
    assert artifact["materialization_scope"] == b154.MATERIALIZATION_SCOPE
    assert artifact["artifact_inventory_before"] == b154.PRE_GENERATION_ARTIFACT_COUNT
    assert artifact["artifact_inventory_after"] == b154.POST_GENERATION_ARTIFACT_COUNT
    assert artifact["artifact_inventory_delta"] == b154.GENERATED_ARTIFACT_DELTA
    assert artifact["generated_artifact_paths"] == [
        str(path) for path in b154.GENERATED_ARTIFACT_PATHS
    ]
    assert artifact["records"]
    assert all(
        record["target_payload_present"] is True for record in artifact["records"]
    )
    assert all(
        record["materialization_status"] == "MATERIALIZED"
        for record in artifact["records"]
    )
    assert all(
        record["target_payload_source"]
        == "existing_supervised_captured_payload_only"
        for record in artifact["records"]
    )
    assert all(
        record["fabrication_check"] == "PASS" for record in artifact["records"]
    )
    assert all(
        record["prediction_score_derivation_check"] == "PASS"
        for record in artifact["records"]
    )
    assert all(
        record["independent_resampling_check"] == "PASS"
        for record in artifact["records"]
    )
    assert all(value is True for value in artifact["safety_checks"].values())
    assert _artifact_count() == b154.POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "target_payload_present" in table_text
    assert "MATERIALIZED" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "No inference, metrics, score/prediction repair" in report_text
    assert "No torch, Stim, PyMatching" in report_text

    sample_source_records = [
        {
            "case_id": f"smoke_case_{index}",
            "distance": 3,
            "physical_error_rate": 0.001,
            "seed": index,
            "shot_count_for_case": 1,
            "captured_gt_obs_if_available": [index % 2],
        }
        for index in range(b154.retry_after.SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT)
    ]
    payloads = b154.build_caller_supplied_target_payloads(sample_source_records)
    records = b154.build_materialization_records(sample_source_records, payloads)
    assert len(records) == len(sample_source_records)
    assert records[0]["target_payload_present"] is True
    assert records[0]["materialization_status"] == "MATERIALIZED"
    assert records[0]["same_sample_identity_status"] == "PASS"
    assert records[0]["target_source_provenance_status"] == "PASS"

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("retry after target payload materialization smoke ok")


if __name__ == "__main__":
    main()
