"""Smoke for B137PSXRE retry after target-binding repair artifacts."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import cascade_decoding.evaluation.controlled_retry_after_target_binding_repair as b137


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"


def _artifact_inventory_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _read_records() -> list[dict[str, object]]:
    lines = (ROOT / b137.RECORDS_PATH).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def _assert_records(records: list[dict[str, object]]) -> None:
    assert len(records) == b137.SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
    for record in records:
        assert record["export_record_mode"] == b137.EXPORT_RECORD_MODE
        assert record["target_binding_validation_status"] == "PASS"
        assert record["target_available"] is False
        assert record["target_value_if_available"] is None
        assert record["model_score_available"] is False
        assert record["prediction_available"] is False
        assert record["repository_internal_only"] is True
        assert record["result_language_scope"] == b137.RESULT_LANGUAGE_SCOPE
        assert record["pipeline_correctness_only"] is True
        assert record["unavailable_state_is_not_decoder_failure"] is True
        assert record["claim_boundary"] == b137.CLAIM_BOUNDARY
        assert isinstance(record["unavailable_field_reasons"], list)
        assert record["unavailable_field_reasons"]


def _assert_summary(summary: dict[str, object]) -> None:
    assert summary["schema_version"] == b137.SCHEMA_VERSION
    assert summary["artifact_policy"] == b137.ARTIFACT_POLICY
    assert summary["source_approval_policy"] == b137.SOURCE_APPROVAL_POLICY
    assert summary["approval_audit"] == b137.APPROVAL_AUDIT
    assert summary["task_id"] == "B137PSXRE"
    assert summary["source_head_used"] == b137.SOURCE_APPROVAL_COMMIT
    assert summary["approval_head_used"] == b137.SOURCE_APPROVAL_COMMIT
    assert summary["source_target_binding_repair_policy"] == (
        b137.SOURCE_TARGET_BINDING_REPAIR_POLICY
    )
    assert summary["source_target_binding_repair_audit"] == (
        b137.SOURCE_TARGET_BINDING_REPAIR_AUDIT
    )
    assert summary["source_target_binding_repair_commit"] == (
        b137.SOURCE_TARGET_BINDING_REPAIR_COMMIT
    )
    assert summary["source_retry_after_repair_export_record_mode"] == (
        b137.SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    )
    assert summary["source_retry_after_repair_jsonl_record_count"] == (
        b137.SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
    )
    assert summary["repository_internal_only"] is True
    assert summary["result_language_scope"] == b137.RESULT_LANGUAGE_SCOPE
    assert summary["pipeline_correctness_only"] is True
    assert summary["unavailable_state_is_not_decoder_failure"] is True
    assert isinstance(summary["retry_execution_status"], dict)
    assert summary["retry_execution_status"]["retry_executed"] is True
    assert summary["retry_execution_status"]["model_inference_executed"] is False
    assert summary["retry_execution_status"]["checkpoint_loading_executed"] is False
    assert summary["retry_execution_status"]["torch_stim_pymatching_executed"] is False
    assert summary["target_gt_obs_binding_validation_status"]["status"] == "PASS"
    assert summary["target_gt_obs_binding_validation_status"][
        "target_values_materialized"
    ] is False
    assert summary["unavailable_state_if_any"]["status"] == "UNAVAILABLE"
    assert summary["observed_structural_consistency"]["status"] == "PASS"
    assert summary["generated_artifact_inventory_delta"] == (
        b137.GENERATED_ARTIFACT_INVENTORY_DELTA
    )
    assert summary["generated_artifact_paths"] == [
        str(path) for path in b137.GENERATED_ARTIFACT_PATHS
    ]
    assert summary["required_next_audit"] == b137.REQUIRED_NEXT_AUDIT
    for claim in b137.CLOSED_CLAIMS:
        assert summary["claim_boundaries"][claim] is True


def _assert_table() -> None:
    with (ROOT / b137.TABLE_PATH).open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    assert tuple(rows[0].keys()) == b137.CSV_COLUMNS
    assert len(rows) == b137.SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
    assert not b137.FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys())
    for row in rows:
        assert row["target_binding_validation_status"] == "PASS"
        assert row["target_available"] == "false"
        assert row["pipeline_correctness_only"] == "true"
        assert row["no_claim_boundary"] == b137.CLAIM_BOUNDARY


def _assert_report() -> None:
    text = (ROOT / b137.REPORT_PATH).read_text(encoding="utf-8")
    assert text.startswith("# Controlled retry after target-binding repair report\n")
    for section in b137.REPORT_SECTIONS:
        assert section in text
    for phrase in b137.FORBIDDEN_CLAIM_PHRASES:
        assert phrase.lower() not in text.lower()


def main() -> int:
    b137.validate_retry_after_target_binding_repair_approval()
    b137.load_and_validate_read_only_inputs()
    for path in b137.GENERATED_ARTIFACT_PATHS:
        assert (ROOT / path).is_file()
    assert _artifact_inventory_count() == b137.POST_GENERATION_ARTIFACT_COUNT
    records = _read_records()
    summary = json.loads((ROOT / b137.SUMMARY_PATH).read_text(encoding="utf-8"))
    _assert_records(records)
    _assert_summary(summary)
    _assert_table()
    _assert_report()
    b137.validate_retry_after_target_binding_repair_generated_files()
    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    assert "controlled_retry_after_target_binding_repair" not in init_text
    print("retry after target binding repair smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
