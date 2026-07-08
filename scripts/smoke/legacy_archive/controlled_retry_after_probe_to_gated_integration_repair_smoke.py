"""Smoke for B131PSXRE retry after probe-to-gated integration repair."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import cascade_decoding.evaluation.controlled_retry_after_probe_to_gated_integration_repair as b131


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"
OPTIONAL_DEBUG_CHECKPOINT = (
    ROOT / "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)


def _artifact_inventory_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _read_records() -> list[dict[str, object]]:
    lines = (ROOT / b131.RECORDS_PATH).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def _assert_records(records: list[dict[str, object]], summary: dict[str, object]) -> None:
    mode = summary["retry_after_repair_export_record_mode"]
    assert mode in {b131.SUCCESS_EXPORT_MODE, b131.FALLBACK_EXPORT_MODE}
    assert {record["export_record_mode"] for record in records} == {mode}
    if mode == b131.SUCCESS_EXPORT_MODE:
        assert len(records) == 8000
        required = set(b131.SUCCESS_RECORD_FIELDS)
    else:
        assert len(records) == 8
        required = set(b131.FALLBACK_RECORD_FIELDS)
    assert summary["retry_after_repair_jsonl_record_count"] == len(records)
    for record in records:
        assert required <= set(record)
        assert record["repository_internal_only"] is True
        assert record["result_language_scope"] == b131.RESULT_LANGUAGE_SCOPE
        assert record["pipeline_correctness_only"] is True
        assert record["unavailable_state_is_not_decoder_failure"] is True
        if mode == b131.FALLBACK_EXPORT_MODE:
            assert record["target_available"] is False
            assert record["model_score_available"] is False
            assert record["prediction_available"] is False
            assert record["baseline_context_available"] is False
            assert isinstance(record["unavailable_field_reasons"], list)
            assert record["unavailable_field_reasons"]
            assert isinstance(record["bridge_consumption_summary"], dict)


def _assert_summary(summary: dict[str, object]) -> None:
    assert summary["schema_version"] == b131.SCHEMA_VERSION
    assert summary["artifact_policy"] == b131.ARTIFACT_POLICY
    assert summary["source_approval_policy"] == b131.SOURCE_APPROVAL_POLICY
    assert summary["approval_audit"] == b131.APPROVAL_AUDIT
    assert summary["source_repair_policy"] == b131.SOURCE_REPAIR_POLICY
    assert summary["source_repair_audit"] == b131.SOURCE_REPAIR_AUDIT
    assert summary["source_capture_policy"] == b131.SOURCE_CAPTURE_POLICY
    assert summary["source_capture_audit"] == b131.SOURCE_CAPTURE_AUDIT
    assert summary["source_diagnosis_policy"] == b131.SOURCE_DIAGNOSIS_POLICY
    assert summary["source_diagnosis_audit"] == b131.SOURCE_DIAGNOSIS_AUDIT
    assert summary["source_retry_policy"] == b131.SOURCE_RETRY_POLICY
    assert summary["source_retry_export_record_mode"] == b131.SOURCE_RETRY_EXPORT_RECORD_MODE
    assert summary["source_retry_jsonl_record_count"] == b131.SOURCE_RETRY_JSONL_RECORD_COUNT
    assert summary["bounded_case_scope"] == {
        "distances": [3, 5],
        "physical_error_rates": [0.001, 0.003],
        "seeds": [0, 1],
        "shots_per_case": 1000,
        "total_cases": 8,
        "maximum_per_sample_records_if_available": 8000,
    }
    assert isinstance(summary["bridge_consumption_summary"], dict)
    assert isinstance(summary["target_gt_obs_materialization_summary"], dict)
    assert isinstance(summary["input_feature_alignment_summary"], dict)
    assert isinstance(summary["score_logit_probability_materialization_summary"], dict)
    assert isinstance(summary["prediction_materialization_summary"], dict)
    assert isinstance(summary["unavailable_fallback_summary"], dict)
    assert isinstance(summary["same_sample_alignment_summary"], dict)
    assert summary["generated_artifact_paths"] == [
        str(path) for path in b131.GENERATED_ARTIFACT_PATHS
    ]
    assert summary["required_next_audit"] == b131.REQUIRED_NEXT_AUDIT
    assert summary["repository_internal_only"] is True
    assert summary["result_language_scope"] == b131.RESULT_LANGUAGE_SCOPE
    assert summary["pipeline_correctness_only"] is True
    assert summary["weak_checkpoint_context"] is True
    assert summary["unavailable_state_is_not_decoder_failure"] is True
    assert summary["bounded_mlp_head_training_policy"] == b131.BOUNDED_MLP_HEAD_TRAINING_POLICY
    assert summary["paper_comparison_scope"] == "closed"
    assert summary["paper_reproduction_scope"] == "closed"
    assert summary["paper_outcome_value_usage"] == "forbidden"
    for claim in b131.CLOSED_CLAIMS:
        assert summary["closed_claims"][claim] is True


def _assert_table() -> None:
    with (ROOT / b131.TABLE_PATH).open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    assert tuple(rows[0].keys()) == b131.CSV_COLUMNS
    assert len(rows) == 8
    assert not b131.FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys())


def _assert_report() -> None:
    text = (ROOT / b131.REPORT_PATH).read_text(encoding="utf-8")
    assert text.startswith("# Controlled retry after probe-to-gated integration repair report\n")
    for section in b131.REPORT_SECTIONS:
        assert section in text
    for phrase in b131.FORBIDDEN_CLAIM_PHRASES:
        assert phrase.lower() not in text.lower()


def main() -> int:
    b131.validate_retry_after_integration_repair_approval()
    b131.load_and_validate_b129_repair_artifacts()
    b131.load_and_validate_b127_capture_artifacts()
    b131.load_and_validate_b125_diagnosis_artifacts()
    b131.load_and_validate_b123_retry_artifacts()
    for path in b131.GENERATED_ARTIFACT_PATHS:
        assert (ROOT / path).is_file()
    assert _artifact_inventory_count() == b131.POST_GENERATION_ARTIFACT_COUNT
    summary = json.loads((ROOT / b131.SUMMARY_PATH).read_text(encoding="utf-8"))
    records = _read_records()
    _assert_summary(summary)
    _assert_records(records, summary)
    _assert_table()
    _assert_report()
    b131.validate_retry_after_repair_generated_files()
    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    assert "controlled_retry_after_probe_to_gated_integration_repair" not in init_text
    assert not OPTIONAL_DEBUG_CHECKPOINT.exists()
    print("controlled retry after probe-to-gated integration repair smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
