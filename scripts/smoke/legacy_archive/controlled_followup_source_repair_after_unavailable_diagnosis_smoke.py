"""Smoke check for B121PSXRI follow-up source repair artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation.controlled_followup_source_repair_after_unavailable_diagnosis import (
    APPROVED_DIAGNOSIS_INPUTS,
    APPROVED_SOURCE_INPUTS,
    APPROVED_SOURCE_MODIFICATION_SCOPE,
    CLOSED_CLAIMS,
    GENERATED_ARTIFACT_PATHS,
    JSON_ARTIFACT_PATH,
    OPTIONAL_DEBUG_CHECKPOINT_PATH,
    REPAIR_BLOCKER_CATEGORIES,
    REPAIR_DOMAINS,
    REPORT_ARTIFACT_PATH,
    build_controlled_followup_source_repair_artifact,
    validate_controlled_followup_source_repair_artifact,
    validate_controlled_followup_source_repair_generated_files,
    validate_followup_source_repair_approval,
    validate_followup_source_repair_report,
)


ROOT = Path(__file__).resolve().parents[2]
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"


def _artifact_inventory_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict:
    data = json.loads((ROOT / path).read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _assert_no_forbidden_claim_language(text: str) -> None:
    forbidden = (
        "unavailable state proves decoder failure",
        "model outperforms baseline",
        "baseline outperforms model",
        "model better",
        "model worse",
        "baseline better",
        "baseline worse",
        "latency advantage",
        "throughput advantage",
        "benchmark superiority",
        "statistically significant",
        "paper comparison succeeded",
        "paper reproduction succeeded",
        "reproduces paper",
        "matches paper",
        "performance improved",
        "performance regressed",
        "threshold optimization succeeded",
        "optimal threshold selected",
        "production threshold selected",
    )
    allowed_context = (
        "no_",
        "does not establish",
        "closed",
        "forbidden",
        "not ",
        "must not",
    )
    for line in text.lower().splitlines():
        for phrase in forbidden:
            assert phrase not in line or any(marker in line for marker in allowed_context)


def main() -> None:
    validate_followup_source_repair_approval()
    validate_controlled_followup_source_repair_generated_files()

    assert _artifact_inventory_count() == 89
    assert (ROOT / JSON_ARTIFACT_PATH).is_file()
    assert (ROOT / REPORT_ARTIFACT_PATH).is_file()
    assert not (ROOT / OPTIONAL_DEBUG_CHECKPOINT_PATH).exists()

    artifact = _read_json(JSON_ARTIFACT_PATH)
    validate_controlled_followup_source_repair_artifact(artifact)
    assert artifact == build_controlled_followup_source_repair_artifact()
    assert artifact["approved_diagnosis_inputs"] == list(APPROVED_DIAGNOSIS_INPUTS)
    assert artifact["approved_source_inputs"] == list(APPROVED_SOURCE_INPUTS)
    assert artifact["approved_source_modification_scope"] == list(
        APPROVED_SOURCE_MODIFICATION_SCOPE
    )
    assert [domain["domain_id"] for domain in artifact["repair_domains"]] == list(
        REPAIR_DOMAINS
    )
    assert set(artifact["repaired_blocker_categories"]) <= set(REPAIR_BLOCKER_CATEGORIES)
    assert artifact["implemented_source_level_changes"]["hooks"]
    assert artifact["fallback_preservation"]
    assert artifact["same_sample_alignment_preservation"][
        "same_sample_alignment_protocol_preserved"
    ] is True
    assert set(artifact["downstream_readiness_bridge"]) == {
        "downstream_threshold_ready",
        "downstream_confusion_ready",
        "downstream_calibration_ready",
        "downstream_paired_ready",
    }
    assert artifact["next_retry_readiness"]["requires_separately_approved_retry"] is True
    assert artifact["unavailable_state_is_not_decoder_failure"] is True
    assert artifact["closed_claims"] == list(CLOSED_CLAIMS)
    assert artifact["generated_artifact_paths"] == list(GENERATED_ARTIFACT_PATHS)

    report = (ROOT / REPORT_ARTIFACT_PATH).read_text(encoding="utf-8")
    validate_followup_source_repair_report(report)
    _assert_no_forbidden_claim_language(report)
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))
    assert "raw_tensor_export" not in json.dumps(
        artifact.get("implemented_source_level_changes", {}),
        sort_keys=True,
    )

    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    assert "controlled_followup_source_repair_after_unavailable_diagnosis" not in init_text

    print("controlled follow-up source repair smoke ok")


if __name__ == "__main__":
    main()
