"""Smoke for B135PSXTR target/gt_obs source binding repair artifacts."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import cascade_decoding.evaluation.controlled_target_gt_obs_source_binding_repair as b135


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"
OPTIONAL_DEBUG_CHECKPOINT = (
    ROOT / "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)


def _artifact_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _read_artifact() -> dict[str, object]:
    return json.loads((ROOT / b135.REPAIR_JSON_PATH).read_text(encoding="utf-8"))


def _assert_table() -> None:
    with (ROOT / b135.REPAIR_TABLE_PATH).open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    assert tuple(rows[0].keys()) == b135.CSV_COLUMNS
    assert len(rows) == len(b135.REPAIR_DOMAIN_IDS)
    assert tuple(row["repair_domain"] for row in rows) == b135.REPAIR_DOMAIN_IDS
    assert not b135.FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys())
    for row in rows:
        assert row["pipeline_correctness_only"] == "true"
        assert row["no_claim_boundary"] == b135.CLAIM_BOUNDARY


def _assert_report() -> None:
    text = (ROOT / b135.REPAIR_REPORT_PATH).read_text(encoding="utf-8")
    assert text.startswith("# Controlled target/gt_obs source binding repair report\n")
    for section in b135.REPORT_SECTIONS:
        assert section in text
    for phrase in b135.FORBIDDEN_CLAIM_PHRASES:
        assert phrase.lower() not in text.lower()


def _assert_artifact(artifact: dict[str, object]) -> None:
    assert artifact["schema_version"] == b135.SCHEMA_VERSION
    assert artifact["artifact_policy"] == b135.ARTIFACT_POLICY
    assert artifact["source_approval_policy"] == b135.SOURCE_APPROVAL_POLICY
    assert artifact["approval_audit"] == b135.APPROVAL_AUDIT
    assert artifact["source_post_retry_diagnosis_policy"] == (
        b135.SOURCE_POST_RETRY_DIAGNOSIS_POLICY
    )
    assert artifact["source_post_retry_diagnosis_audit"] == (
        b135.SOURCE_POST_RETRY_DIAGNOSIS_AUDIT
    )
    assert artifact["source_post_retry_diagnosis_commit"] == (
        b135.SOURCE_POST_RETRY_DIAGNOSIS_COMMIT
    )
    assert artifact["source_post_retry_diagnosis_primary_next_gate"] == (
        b135.SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE
    )
    assert artifact["source_retry_after_repair_policy"] == (
        b135.SOURCE_RETRY_AFTER_REPAIR_POLICY
    )
    assert artifact["source_retry_after_repair_export_record_mode"] == (
        b135.SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    )
    assert artifact["source_retry_after_repair_jsonl_record_count"] == 8
    assert artifact["source_repair_policy"] == b135.SOURCE_REPAIR_POLICY
    assert artifact["source_capture_policy"] == b135.SOURCE_CAPTURE_POLICY
    assert artifact["source_diagnosis_policy"] == b135.SOURCE_DIAGNOSIS_POLICY
    assert artifact["source_retry_policy"] == b135.SOURCE_RETRY_POLICY
    assert artifact["source_retry_export_record_mode"] == b135.SOURCE_RETRY_EXPORT_RECORD_MODE
    assert artifact["source_retry_jsonl_record_count"] == 8
    assert artifact["repository_internal_only"] is True
    assert artifact["result_language_scope"] == b135.RESULT_LANGUAGE_SCOPE
    assert artifact["pipeline_correctness_only"] is True
    assert artifact["weak_checkpoint_context"] is True
    assert artifact["unavailable_state_is_not_decoder_failure"] is True
    assert artifact["bounded_mlp_head_training_policy"] == (
        b135.BOUNDED_MLP_HEAD_TRAINING_POLICY
    )
    assert artifact["score_prediction_repair_policy"] == b135.SCORE_PREDICTION_REPAIR_POLICY
    assert artifact["paper_comparison_scope"] == "closed"
    assert artifact["paper_reproduction_scope"] == "closed"
    assert artifact["paper_outcome_value_usage"] == "forbidden"
    assert artifact["approved_post_retry_diagnosis_inputs"] == [
        str(path) for path in b135.B133_ARTIFACTS
    ]
    assert artifact["approved_retry_after_repair_inputs"] == [
        str(path) for path in b135.B131_ARTIFACTS
    ]
    assert artifact["approved_repair_inputs"] == [str(path) for path in b135.B129_ARTIFACTS]
    assert artifact["approved_capture_inputs"] == [str(path) for path in b135.B127_ARTIFACTS]
    assert artifact["approved_diagnosis_inputs"] == [str(path) for path in b135.B125_ARTIFACTS]
    assert artifact["approved_retry_inputs"] == [str(path) for path in b135.B123_ARTIFACTS]
    assert artifact["approved_source_inputs"] == list(b135.APPROVED_SOURCE_INPUTS)
    assert artifact["approved_source_modification_scope"] == list(
        b135.APPROVED_SOURCE_MODIFICATION_SCOPE
    )
    assert len(artifact["target_gt_obs_source_binding_domains"]) == len(
        b135.REPAIR_DOMAIN_IDS
    )
    assert tuple(
        domain["domain_id"] for domain in artifact["target_gt_obs_source_binding_domains"]
    ) == b135.REPAIR_DOMAIN_IDS
    assert artifact["target_candidate_source_inventory"]["candidate_count"] == 3
    assert artifact["target_source_candidate_priority"]["ordered_candidate_fields"] == list(
        b135.SOURCE_CANDIDATE_PRIORITY
    )
    assert artifact["future_retry_target_binding_readiness"][
        "future_retry_requires_separate_approval"
    ] is True
    assert artifact["future_retry_target_binding_readiness"]["retry_executed_by_b135"] is False
    assert artifact["generated_artifact_paths"] == [
        str(path) for path in b135.GENERATED_ARTIFACT_PATHS
    ]
    assert artifact["required_next_audit"] == b135.REQUIRED_NEXT_AUDIT
    assert artifact["recommended_next_gates"]
    for claim in b135.CLOSED_CLAIMS:
        assert artifact["closed_claims"][claim] is True


def main() -> int:
    b135.validate_target_gt_obs_source_binding_repair_approval()
    b135.load_and_validate_b133_post_retry_diagnosis_artifacts()
    b135.load_and_validate_b131_retry_after_repair_artifacts()
    b135.load_and_validate_b129_repair_artifacts()
    b135.load_and_validate_b127_capture_artifacts()
    b135.load_and_validate_b125_diagnosis_artifacts()
    b135.load_and_validate_b123_retry_artifacts()
    b135.validate_target_gt_obs_source_binding_repair_generated_files()
    for path in b135.GENERATED_ARTIFACT_PATHS:
        assert (ROOT / path).is_file()
    assert _artifact_count() == b135.POST_GENERATION_ARTIFACT_COUNT
    assert not OPTIONAL_DEBUG_CHECKPOINT.exists()
    artifact = _read_artifact()
    _assert_artifact(artifact)
    _assert_table()
    _assert_report()
    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    assert "controlled_target_gt_obs_source_binding_repair" not in init_text
    print("controlled target gt obs source binding repair smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
