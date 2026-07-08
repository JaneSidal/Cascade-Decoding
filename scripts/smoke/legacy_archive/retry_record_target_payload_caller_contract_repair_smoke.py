"""Smoke test for B152 retry-record target payload caller repair."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation.retry_record_target_payload_caller_contract_repair import (
    ARTIFACT_POLICY,
    GENERATED_ARTIFACT_PATHS,
    POST_GENERATION_ARTIFACT_COUNT,
    RECOMMENDED_NEXT_GATE,
    SCHEMA_VERSION,
    SOURCE_APPROVAL_POLICY,
    TASK_ID,
    validate_repair_artifact,
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def main() -> None:
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules

    artifact_path = Path(
        "artifacts/per_sample_diagnostics/"
        "retry_record_target_payload_caller_contract_repair.json"
    )
    table_path = Path(
        "artifacts/tables/retry_record_target_payload_caller_contract_repair_table.csv"
    )
    report_path = Path(
        "artifacts/reports/retry_record_target_payload_caller_contract_repair_report.md"
    )
    assert artifact_path.is_file()
    assert table_path.is_file()
    assert report_path.is_file()

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    validate_repair_artifact(artifact)
    assert artifact["schema_version"] == SCHEMA_VERSION
    assert artifact["artifact_policy"] == ARTIFACT_POLICY
    assert artifact["source_approval_policy"] == SOURCE_APPROVAL_POLICY
    assert artifact["task_id"] == TASK_ID
    assert artifact["caller_contract_status_before"]["status"] == "INCOMPLETE"
    assert artifact["caller_contract_status_after"]["status"] == "PRESENT"
    assert artifact["retry_record_builder_call_site_status"]["status"] == "PRESENT"
    assert artifact["supervised_batch_payload_capture_compatibility"]["status"] == "PASS"
    assert artifact["target_payload_route_status"]["status"] == "PRESENT"
    assert artifact["same_sample_identity_route_status"]["status"] == "PRESENT"
    assert artifact["target_source_provenance_route_status"]["status"] == "PRESENT"
    assert artifact["retry_record_input_contract_compatibility"]["status"] == "PASS"
    assert artifact["validation_policy_before"]["status"] == "INCOMPLETE"
    assert artifact["validation_policy_after"]["status"] == "PASS"
    assert artifact["unavailable_reason_policy"]["status"] == "PASS"
    assert artifact["target_value_fabrication_check"]["status"] == "PASS"
    assert (
        artifact["target_value_fabrication_check"][
            "actual_target_payload_values_materialized"
        ]
        is False
    )
    assert all(value is False for value in artifact["forbidden_actions_preserved"].values())
    assert all(value is True for value in artifact["claim_boundaries"].values())
    assert artifact["generated_artifact_paths"] == [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]
    assert artifact["recommended_next_gate"] == RECOMMENDED_NEXT_GATE
    assert _artifact_count() == POST_GENERATION_ARTIFACT_COUNT

    table_text = table_path.read_text(encoding="utf-8")
    assert "caller contract" in table_text
    assert "target payload route" in table_text
    report_text = report_path.read_text(encoding="utf-8")
    assert "Actual target payload values materialized in this execution: `False`" in report_text
    assert "No model inference" in report_text

    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("retry record target payload caller contract repair smoke ok")


if __name__ == "__main__":
    main()
