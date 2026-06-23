"""Smoke check for B94T training/debug data-capture approval."""

from __future__ import annotations

import sys


_OPTIONAL_HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
)
_REQUIRED_GROUP_IDS = (
    "training_history_availability",
    "checkpoint_metadata_availability",
    "future_training_logging_schema",
    "score_target_capture_readiness",
    "threshold_sweep_readiness",
    "calibration_readiness",
    "confidence_postselection_readiness",
    "label_distribution_diagnostics",
    "same_sample_pairing_key_readiness",
    "b95ti_artifact_schema",
)
_REQUIRED_STATUS_LABELS = {
    "available",
    "unavailable",
    "not_applicable",
    "unsupported",
    "invalid_input",
    "not_executed",
}
_REQUIRED_FUTURE_ARTIFACT_PATHS = (
    "artifacts/diagnostics/controlled_training_debug_summary.json",
    "artifacts/diagnostics/controlled_training_history_availability.json",
    "artifacts/diagnostics/controlled_score_target_capture_diagnostics.json",
    "artifacts/diagnostics/controlled_threshold_readiness_diagnostics.json",
    "artifacts/diagnostics/controlled_calibration_readiness_diagnostics.json",
    "artifacts/diagnostics/controlled_confidence_readiness_diagnostics.json",
    "artifacts/reports/training_debug_diagnostic_report_draft.md",
    "artifacts/tables/training_debug_diagnostic_summary_table.csv",
)
_REQUIRED_FORBIDDEN_ACTIONS = (
    "run_d7_cases",
    "run_paper_comparison",
    "use_paper_outcome_values",
    "run_training",
    "fine_tune_model",
    "modify_checkpoints",
    "create_new_checkpoints",
    "claim_repository_performance",
    "claim_model_vs_baseline_better_worse",
    "claim_statistical_significance",
    "claim_speedup_latency_throughput",
    "claim_lower_higher_ler",
    "claim_paper_reproduction",
    "claim_paper_comparable_result",
)


def main() -> int:
    for name in _OPTIONAL_HEAVY_MODULES:
        sys.modules.pop(name, None)

    from cascade_decoding.evaluation.training_debug_data_capture_approval import (
        build_training_debug_data_capture_approval,
        validate_training_debug_data_capture_approval,
    )

    metadata = build_training_debug_data_capture_approval()
    validate_training_debug_data_capture_approval(metadata)
    assert metadata["schema_version"] == "training_debug_data_capture_approval.v1"
    assert metadata["version"] == "training_debug_data_capture_approval.v1"
    assert metadata["batch_id"] == "B94T"
    assert metadata["next_batch"] == "B95TI"
    assert metadata["approval_only"] is True
    for key in (
        "artifacts_created",
        "diagnostics_executed",
        "checkpoint_loaded",
        "training_opened",
        "fine_tuning_opened",
        "checkpoint_modification_opened",
        "checkpoint_created",
        "d7_execution_opened",
        "paper_comparison_opened",
        "paper_outcome_values_used",
        "paper_reproduction_claim_opened",
        "repository_performance_claim_opened",
        "model_vs_baseline_better_worse_claim_opened",
        "statistical_significance_claim_opened",
        "speed_latency_throughput_claim_opened",
        "lower_higher_ler_claim_opened",
    ):
        assert metadata[key] is False
    group_ids = [group["group_id"] for group in metadata["approval_groups"]]
    assert tuple(group_ids) == _REQUIRED_GROUP_IDS
    assert len(group_ids) == len(set(group_ids))
    assert _REQUIRED_STATUS_LABELS <= set(metadata["missing_data_policy"]["status_labels"])
    assert tuple(metadata["future_artifact_paths"]) == _REQUIRED_FUTURE_ARTIFACT_PATHS
    assert metadata["future_artifact_policy"] == "future_b95ti_artifacts_only_b94t_creates_none"
    for action in _REQUIRED_FORBIDDEN_ACTIONS:
        assert action in metadata["future_forbidden_actions"]
    assert not any(name in sys.modules for name in _OPTIONAL_HEAVY_MODULES)
    print("training_debug_data_capture_approval_smoke PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
