"""Smoke validation for B118PSXRD unavailable-diagnosis approval."""

from pathlib import Path

from cascade_decoding.evaluation.post_repair_per_sample_export_unavailable_diagnosis_approval import (
    get_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata,
    validate_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata,
)


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
INIT_FILE = ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"

B117_ARTIFACTS = [
    ARTIFACTS / "per_sample_diagnostics" / "controlled_post_repair_per_sample_export_records.jsonl",
    ARTIFACTS / "per_sample_diagnostics" / "controlled_post_repair_per_sample_export_summary.json",
    ARTIFACTS / "tables" / "post_repair_per_sample_export_availability_table.csv",
    ARTIFACTS / "reports" / "post_repair_per_sample_export_report.md",
]
B115_ARTIFACTS = [
    ARTIFACTS / "per_sample_diagnostics" / "controlled_targeted_interface_repair.json",
    ARTIFACTS / "reports" / "targeted_interface_repair_report.md",
]
FUTURE_B119_ARTIFACTS = [
    ARTIFACTS
    / "per_sample_diagnostics"
    / "controlled_post_repair_per_sample_export_unavailable_diagnosis.json",
    ARTIFACTS / "tables" / "post_repair_per_sample_export_unavailable_reason_table.csv",
    ARTIFACTS / "reports" / "post_repair_per_sample_export_unavailable_diagnosis_report.md",
]
OPTIONAL_DEBUG_CHECKPOINT = (
    ARTIFACTS / "checkpoints" / "checkpoint_bounded_retraining_debug.pt"
)
EXPECTED_DOMAINS = [
    "post_repair_record_mode_diagnosis_domain",
    "unavailable_reason_taxonomy_domain",
    "runtime_adapter_connection_diagnosis_domain",
    "target_gt_obs_materialization_diagnosis_domain",
    "model_score_materialization_diagnosis_domain",
    "prediction_materialization_diagnosis_domain",
    "checkpoint_model_binding_diagnosis_domain",
    "same_sample_baseline_context_diagnosis_domain",
    "downstream_readiness_blocker_diagnosis_domain",
    "fallback_preservation_diagnosis_domain",
    "next_repair_recommendation_domain",
]
EXPECTED_TAXONOMY = [
    "post_repair_unavailable_mode_persisted",
    "target_gt_obs_materialization_unavailable_after_targeted_repair",
    "model_score_materialization_unavailable_after_targeted_repair",
    "prediction_materialization_unavailable_after_targeted_repair",
    "same_sample_baseline_context_unavailable_after_targeted_repair",
    "checkpoint_model_binding_or_loading_boundary_unavailable",
    "runtime_adapter_connection_incomplete_or_not_reached",
    "same_sample_generation_or_alignment_not_confirmed",
    "downstream_readiness_blocked_by_missing_materialized_fields",
    "conservative_unavailable_fallback_preserved",
    "requires_followup_source_level_repair_before_next_retry",
]


def _count_artifacts() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def main() -> None:
    metadata = (
        get_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata()
    )
    validate_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata(
        metadata
    )

    for artifact in B117_ARTIFACTS:
        assert artifact.exists()
    for artifact in B115_ARTIFACTS:
        assert artifact.exists()
    for artifact in FUTURE_B119_ARTIFACTS:
        assert not artifact.exists()
    assert not OPTIONAL_DEBUG_CHECKPOINT.exists()
    assert _count_artifacts() == 84

    observed_domains = [
        domain["domain_id"] for domain in metadata["future_diagnosis_domains"]
    ]
    assert observed_domains == EXPECTED_DOMAINS
    assert metadata["future_blocker_taxonomy"] == EXPECTED_TAXONOMY
    assert metadata["unavailable_state_is_not_decoder_failure"] is True
    assert metadata["future_unavailable_state_as_decoder_failure_claim_allowed"] is False

    init_text = INIT_FILE.read_text(encoding="utf-8")
    assert (
        "post_repair_per_sample_export_unavailable_diagnosis_approval"
        not in init_text
    )

    print("post-repair unavailable diagnosis approval smoke ok")


if __name__ == "__main__":
    main()
