"""Smoke check for B120PSXRF follow-up source repair approval."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.post_repair_followup_source_repair_approval import (
    get_post_repair_followup_source_repair_approval_metadata,
    validate_post_repair_followup_source_repair_approval_metadata,
)


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"

B119_DIAGNOSIS_ARTIFACTS = (
    "artifacts/per_sample_diagnostics/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis.json",
    "artifacts/tables/post_repair_per_sample_export_unavailable_reason_table.csv",
    "artifacts/reports/post_repair_per_sample_export_unavailable_diagnosis_report.md",
)
B117_RETRY_ARTIFACTS = (
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json",
    "artifacts/tables/post_repair_per_sample_export_availability_table.csv",
    "artifacts/reports/post_repair_per_sample_export_report.md",
)
FUTURE_B121_ARTIFACTS = (
    "artifacts/per_sample_diagnostics/"
    "controlled_followup_source_repair_after_unavailable_diagnosis.json",
    "artifacts/reports/followup_source_repair_after_unavailable_diagnosis_report.md",
)
OPTIONAL_DEBUG_CHECKPOINT = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)

EXPECTED_REPAIR_DOMAINS = [
    "followup_runtime_adapter_connection_repair_domain",
    "followup_target_gt_obs_materialization_repair_domain",
    "followup_model_score_materialization_repair_domain",
    "followup_prediction_materialization_repair_domain",
    "followup_checkpoint_model_binding_boundary_repair_domain",
    "followup_same_sample_alignment_confirmation_repair_domain",
    "followup_downstream_readiness_bridge_repair_domain",
    "followup_unavailable_fallback_preservation_domain",
    "followup_next_retry_readiness_domain",
]
EXPECTED_REPAIR_BLOCKERS = [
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
FALSE_BOUNDARY_FLAGS = [
    "future_heavy_execution_allowed",
    "future_checkpoint_loading_allowed",
    "future_checkpoint_deserialization_allowed",
    "future_model_inference_allowed",
    "future_per_sample_export_allowed",
    "future_stim_execution_allowed",
    "future_pymatching_execution_allowed",
    "future_torch_execution_allowed",
    "future_threshold_sweep_execution_allowed",
    "future_calibration_execution_allowed",
    "future_training_or_retraining_allowed",
    "future_benchmark_or_evaluation_allowed",
    "future_timing_or_performance_measurement_allowed",
    "future_d7_execution_allowed",
    "future_paper_comparison_allowed",
    "future_metric_claim_allowed",
    "future_repository_performance_claim_allowed",
    "future_model_vs_baseline_better_worse_claim_allowed",
    "future_model_accuracy_claim_allowed",
    "future_checkpoint_performance_claim_allowed",
    "future_statistical_significance_claim_allowed",
    "future_speedup_latency_throughput_claim_allowed",
    "future_lower_higher_ler_claim_allowed",
    "future_threshold_optimization_success_claim_allowed",
    "future_production_threshold_selection_claim_allowed",
    "future_raw_tensor_export_allowed",
    "future_unavailable_state_as_decoder_failure_claim_allowed",
    "future_docs_or_zip_changes_allowed",
    "future_retry_execution_allowed",
    "future_materialization_execution_allowed",
]


def _count_artifacts() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _assert_paths_exist(paths: tuple[str, ...]) -> None:
    for path in paths:
        assert (ROOT / path).is_file()


def _assert_paths_absent(paths: tuple[str, ...]) -> None:
    for path in paths:
        assert not (ROOT / path).exists()


def main() -> None:
    metadata = get_post_repair_followup_source_repair_approval_metadata()
    validate_post_repair_followup_source_repair_approval_metadata(metadata)

    before_count = _count_artifacts()
    assert before_count == 87

    _assert_paths_exist(B119_DIAGNOSIS_ARTIFACTS)
    _assert_paths_exist(B117_RETRY_ARTIFACTS)
    _assert_paths_absent(FUTURE_B121_ARTIFACTS)
    assert not (ROOT / OPTIONAL_DEBUG_CHECKPOINT).exists()

    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    assert "post_repair_followup_source_repair_approval" not in init_text

    observed_domains = [
        domain["domain_id"] for domain in metadata["future_repair_domains"]
    ]
    assert observed_domains == EXPECTED_REPAIR_DOMAINS
    assert metadata["future_repair_blocker_categories"] == EXPECTED_REPAIR_BLOCKERS
    assert metadata["future_generated_artifact_paths"] == list(FUTURE_B121_ARTIFACTS)
    assert metadata["unavailable_state_is_not_decoder_failure"] is True

    assert metadata["future_checkpoint_presence_check_allowed"] is True
    for flag in FALSE_BOUNDARY_FLAGS:
        assert metadata[flag] is False

    assert metadata["current_artifact_inventory"] == 87
    assert metadata["expected_future_artifact_inventory_increment"] == 2
    assert metadata["expected_future_artifact_inventory"] == 89
    assert _count_artifacts() == before_count

    print("follow-up source repair approval smoke ok")


if __name__ == "__main__":
    main()
