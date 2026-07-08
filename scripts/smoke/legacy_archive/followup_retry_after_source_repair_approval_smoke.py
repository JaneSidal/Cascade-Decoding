"""Smoke check for B122PSXRR follow-up retry approval."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.followup_retry_after_source_repair_approval import (
    APPROVED_CASE_IDS,
    APPROVED_DISTANCES,
    APPROVED_PHYSICAL_ERROR_PROBABILITIES,
    APPROVED_SEEDS,
    APPROVED_SHOTS_PER_CASE,
    CLOSED_CLAIMS,
    DOWNSTREAM_LONG_KEYS,
    FUTURE_GENERATED_ARTIFACT_PATHS,
    SOURCE_DIAGNOSIS_ARTIFACTS,
    SOURCE_REPAIR_ARTIFACTS,
    get_followup_retry_after_source_repair_approval_metadata,
    validate_followup_retry_after_source_repair_approval_metadata,
)


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"
OPTIONAL_DEBUG_CHECKPOINT = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)


def _artifact_inventory_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _assert_paths_exist(paths: tuple[str, ...]) -> None:
    for path in paths:
        assert (ROOT / path).is_file()


def _assert_paths_absent(paths: tuple[str, ...]) -> None:
    for path in paths:
        assert not (ROOT / path).exists()


def main() -> None:
    before_count = _artifact_inventory_count()
    assert before_count == 89

    metadata = get_followup_retry_after_source_repair_approval_metadata()
    validate_followup_retry_after_source_repair_approval_metadata(metadata)

    _assert_paths_exist(SOURCE_REPAIR_ARTIFACTS)
    _assert_paths_exist(SOURCE_DIAGNOSIS_ARTIFACTS)
    _assert_paths_absent(tuple(FUTURE_GENERATED_ARTIFACT_PATHS))
    assert not (ROOT / OPTIONAL_DEBUG_CHECKPOINT).exists()
    assert _artifact_inventory_count() == before_count

    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    assert "followup_retry_after_source_repair_approval" not in init_text

    case_scope = metadata["approved_case_scope"]
    assert case_scope["approved_case_ids"] == list(APPROVED_CASE_IDS)
    assert case_scope["approved_distances"] == list(APPROVED_DISTANCES)
    assert case_scope["approved_physical_error_probabilities"] == list(
        APPROVED_PHYSICAL_ERROR_PROBABILITIES
    )
    assert case_scope["approved_shots_per_case"] == APPROVED_SHOTS_PER_CASE
    assert case_scope["approved_seeds"] == list(APPROVED_SEEDS)
    assert case_scope["approved_case_count"] == 8
    assert (
        case_scope["maximum_approved_total_per_sample_records_if_fully_materialized"]
        == 8000
    )

    assert metadata["future_generated_artifact_paths"] == list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    )
    boundary = metadata["pipeline_correctness_weak_checkpoint_boundary"]
    assert boundary["pipeline_correctness_only"] is True
    assert boundary["weak_checkpoint_context"] is True
    assert boundary["current_checkpoint_role"] == "not_a_performance_checkpoint"
    assert boundary["model_accuracy_evidence"] is False

    protocol = metadata["fixed_seed_same_sample_alignment_protocol"]
    assert protocol["protocol_policy"] == "fixed_seed_same_sample_alignment_required"
    assert protocol["generate_dets_and_obs_once_per_case"] is True
    assert protocol["independent_resampling"] == "forbidden"
    assert protocol["baseline_context_requires_same_sample_alignment"] is True

    inference = metadata["controlled_inference_policy"]
    assert inference["model_inference_allowed"] == "true_only_for_approved_bounded_cases"
    assert inference["threshold_sweep_execution_allowed"] is False
    assert inference["calibration_execution_allowed"] is False
    assert inference["benchmark_or_evaluation_allowed"] is False
    assert inference["d7_execution_allowed"] is False

    summary_schema = metadata["future_summary_json_schema"]
    assert summary_schema["downstream_readiness_required_keys"] == list(
        DOWNSTREAM_LONG_KEYS
    )
    assert set(summary_schema["forbidden_reduced_downstream_keys"]) == {
        "threshold_ready",
        "confusion_ready",
        "calibration_ready",
        "paired_ready",
    }
    assert metadata["closed_claims"] == list(CLOSED_CLAIMS)
    assert metadata["future_metric_claim_allowed"] is False
    assert metadata["future_repository_performance_claim_allowed"] is False
    assert metadata["future_model_accuracy_claim_allowed"] is False
    assert metadata["future_checkpoint_performance_claim_allowed"] is False
    assert metadata["future_model_vs_baseline_better_worse_claim_allowed"] is False
    assert metadata["future_lower_higher_ler_claim_allowed"] is False
    assert metadata["future_threshold_optimization_success_claim_allowed"] is False
    assert metadata["future_production_threshold_selection_claim_allowed"] is False

    print("follow-up retry after source repair approval smoke ok")


if __name__ == "__main__":
    main()
