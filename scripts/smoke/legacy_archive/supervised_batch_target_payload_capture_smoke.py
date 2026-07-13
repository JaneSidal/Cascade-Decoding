"""Smoke checks for B150 supervised-batch target payload capture."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import supervised_batch_target_payload_capture as capture


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    assert _artifact_count() == 135

    generated = capture.validate_generated_files()
    artifact = generated["artifact"]
    assert artifact["schema_version"] == capture.SCHEMA_VERSION
    assert artifact["artifact_policy"] == capture.ARTIFACT_POLICY
    assert artifact["source_approval_policy"] == (
        "controlled_b149psxta_supervised_batch_target_payload_capture_approval_gate"
    )
    assert artifact["task_id"] == "B150PSXTA"
    assert artifact["generated_artifact_inventory_delta"] == 3
    assert artifact["generated_artifact_paths"] == [
        "artifacts/per_sample_diagnostics/supervised_batch_target_payload_capture.json",
        "artifacts/tables/supervised_batch_target_payload_capture_table.csv",
        "artifacts/reports/supervised_batch_target_payload_capture_report.md",
    ]
    for path in artifact["generated_artifact_paths"]:
        assert (ROOT / path).is_file()

    assert artifact["capture_execution_status"]["status"] == (
        "COMPLETED_STRUCTURAL_CAPTURE_ENABLEMENT"
    )
    assert artifact["supervised_batch_target_source_status"]["status"] == "PRESENT"
    assert artifact["dets_and_obs_payload_status"]["status"] == "PRESENT"
    assert artifact["num_obs_payload_status"]["status"] == "PRESENT"
    assert artifact["gt_obs_slice_payload_status"]["status"] == "PRESENT"
    assert artifact["logical_observable_target_payload_status"]["status"] == (
        "PRESENT_AS_GT_OBS_ALIAS"
    )
    assert artifact["target_payload_schema_status"]["status"] == "PASS"
    assert artifact["same_sample_identity_policy"]["status"] == "PASS"
    assert artifact["source_to_retry_record_payload_route_status"]["status"] == (
        "INCOMPLETE"
    )
    assert artifact["retry_record_input_contract_compatibility"]["status"] == "PASS"
    assert artifact["payload_capture_readiness"]["status"] == (
        "NOT_READY_ROUTE_INCOMPLETE"
    )
    assert artifact["payload_capture_result"]["status"] == "STRUCTURAL_ONLY"
    assert artifact["payload_capture_result"]["actual_payload_values_captured"] is False
    assert artifact["target_value_fabrication_check"]["status"] == "PASS"
    assert artifact["target_value_fabrication_check"]["target_values_invented"] is False
    assert artifact["target_value_fabrication_check"]["target_derived_from_prediction"] is False
    assert artifact["target_value_fabrication_check"]["target_derived_from_score"] is False
    assert artifact["target_value_fabrication_check"]["independent_resampling"] is False
    assert artifact["unavailable_reason_policy"]["status"] == "PASS"
    assert artifact["unavailable_reason_policy"]["current_unavailable_reason"][
        "reason_code"
    ] == "supervised_batch_payload_not_supplied_to_retry_record_caller"
    assert all(value is False for value in artifact["forbidden_actions_preserved"].values())
    assert all(value is True for value in artifact["claim_boundaries"].values())
    assert artifact["recommended_next_gate"] == (
        "retry_record_target_payload_caller_contract_repair_approval"
    )

    identity = capture.build_same_sample_identity(
        case_id="case",
        distance=3,
        physical_error_rate=0.001,
        seed=0,
        shot_count_for_case=8,
        sample_index=0,
    )
    provenance = capture.build_target_source_provenance(
        source_path="src/cascade_decoding/adapters/stim_supervised.py",
        source_field_path="StimSupervisedBatch.gt_obs",
        source_expression="dets_and_obs[..., -num_obs:]",
        num_obs=1,
    )
    payload = capture.build_target_payload_from_supervised_batch(
        gt_obs_value=[1.0],
        observable_bits_value=[1],
        num_obs=1,
        same_sample_identity=identity,
        target_source_provenance=provenance,
    )
    assert payload["target_available"] is True
    assert payload["gt_obs_available"] is True
    assert payload["selected_target_field_if_available"] == "gt_obs_if_available"
    capture.validate_target_payload(payload)

    with (ROOT / capture.CAPTURE_TABLE_PATH).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) >= 5
    assert any(row["component"] == "source_to_retry_record_route" for row in rows)

    report = (ROOT / capture.CAPTURE_REPORT_PATH).read_text(encoding="utf-8")
    assert "## Payload capture result" in report
    assert "STRUCTURAL_ONLY" in report
    assert "## Recommended next gate" in report

    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("supervised batch target payload capture smoke ok")


if __name__ == "__main__":
    main()
