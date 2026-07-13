"""Smoke check for B92M comprehensive metric foundation approval."""

from __future__ import annotations

import importlib
from pathlib import Path
import sys


_FUTURE_ARTIFACT_PATHS = (
    Path("artifacts/diagnostics/controlled_training_loss_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_threshold_sweep_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_calibration_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_paired_outcome_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_qec_metric_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_predecoder_metric_diagnostics.json"),
    Path("artifacts/reports/metric_foundation_diagnostic_report_draft.md"),
    Path("artifacts/tables/metric_foundation_diagnostic_summary_table.csv"),
)
_OPTIONAL_HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
)
_REQUIRED_METRIC_GROUP_IDS = (
    "nn_training_diagnostics",
    "threshold_sweep_metrics",
    "calibration_metrics",
    "paired_baseline_outcome_metrics",
    "qec_logical_metric_candidates",
    "predecoder_syndrome_metrics",
    "predecoder_plus_global_decoder_metrics",
    "runtime_normalization_metrics",
    "paper_aligned_metric_definitions",
    "b93mi_report_table_schema",
)
_REQUIRED_ALLOWED_ACTIONS = (
    "read_approved_b88_b89i_b91p_artifacts",
    "load_approved_checkpoint_artifacts_in_conda_env_ising",
    "run_controlled_model_inference_for_approved_metric_cases_only",
    "run_threshold_sweep_on_approved_grid_only",
    "compute_calibration_metrics",
    "compute_paired_outcome_metrics",
    "compute_qec_candidate_metrics",
    "attempt_predecoder_metric_extraction_if_inputs_available",
    "record_unavailable_metric_inputs_explicitly",
)
_REQUIRED_FORBIDDEN_ACTIONS = (
    "run_d7_cases",
    "run_paper_aligned_targeted_benchmark_cases",
    "run_training",
    "modify_checkpoints",
    "create_new_checkpoints",
    "parse_pdfs",
    "fetch_papers",
    "use_paper_outcome_values",
    "open_paper_comparison",
    "claim_paper_reproduction",
    "claim_repository_performance",
    "claim_model_vs_baseline_better_worse",
    "claim_statistical_significance",
    "claim_speedup_latency_throughput_advantage",
    "claim_lower_higher_ler",
)
_REQUIRED_MISSING_DATA_STATUS_LABELS = {
    "unavailable",
    "not_applicable",
    "unsupported",
    "invalid_input",
    "not_executed",
}


def _artifact_inventory_count() -> int:
    root = Path("artifacts")
    if not root.exists():
        return 0
    if any(path.is_symlink() for path in root.rglob("*")):
        raise AssertionError("unexpected artifact symlink")
    return sum(1 for path in root.rglob("*") if path.is_file())


def _diagnostic_artifacts_absent() -> bool:
    for directory in (
        Path("artifacts/diagnostics"),
        Path("artifacts/metrics"),
        Path("artifacts/training_diagnostics"),
    ):
        if directory.exists() and any(path.is_file() for path in directory.rglob("*")):
            return False
    return all(not path.exists() for path in _FUTURE_ARTIFACT_PATHS)


def _diagnostic_artifacts_state_is_supported() -> bool:
    present = [path for path in _FUTURE_ARTIFACT_PATHS if path.exists()]
    return len(present) in (0, len(_FUTURE_ARTIFACT_PATHS))


def _validate_contract(metadata: dict) -> None:
    assert metadata["schema_version"] == "comprehensive_metric_foundation_approval.v1"
    assert metadata["version"] == "comprehensive_metric_foundation_approval.v1"
    assert metadata["batch_id"] == "B92M"
    assert metadata["next_batch"] == "B93MI"
    assert metadata["approval_only"] is True
    for key in (
        "artifacts_created",
        "diagnostics_executed",
        "checkpoint_loaded",
        "d7_execution_opened",
        "paper_comparison_opened",
        "paper_outcome_values_used",
        "training_opened",
        "checkpoint_modification_opened",
        "repository_performance_claim_opened",
        "model_vs_baseline_better_worse_claim_opened",
        "statistical_significance_claim_opened",
        "speed_latency_throughput_claim_opened",
        "lower_higher_ler_claim_opened",
    ):
        assert metadata[key] is False
    metric_group_ids = [group["metric_group_id"] for group in metadata["future_metric_groups"]]
    assert metric_group_ids == list(_REQUIRED_METRIC_GROUP_IDS)
    assert len(metric_group_ids) == len(set(metric_group_ids))
    assert all(metric_group_ids)
    for action in _REQUIRED_ALLOWED_ACTIONS:
        assert action in metadata["future_allowed_actions"]
    for action in _REQUIRED_FORBIDDEN_ACTIONS:
        assert action in metadata["future_forbidden_actions"]
    assert metadata["future_training_loss_availability_policy"]
    assert metadata["paper_aligned_metric_candidates"]
    assert metadata["future_paper_comparison_policy"] == "closed_no_paper_result_comparison"
    assert metadata["paper_comparison_scope"] == "closed"
    assert metadata["future_paper_outcome_value_usage"] == "forbidden"
    labels = set(metadata["missing_data_policy"]["required_status_labels"])
    assert _REQUIRED_MISSING_DATA_STATUS_LABELS <= labels
    assert metadata["missing_data_policy"]["fabrication_policy"] == "never_fabricate_missing_values"
    assert (
        metadata["missing_data_policy"]["missing_input_record_policy"]
        == "record_missing_inputs_explicitly_with_reason"
    )
    assert (
        metadata["missing_data_policy"]["availability_flag_policy"]
        == "include_metric_availability_flags_for_each_major_group"
    )


def main() -> int:
    for name in _OPTIONAL_HEAVY_MODULES:
        sys.modules.pop(name, None)
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "comprehensive_metric_foundation_approval")
    assert "cascade_decoding.evaluation.comprehensive_metric_foundation_approval" not in sys.modules
    module = importlib.import_module(
        "cascade_decoding.evaluation.comprehensive_metric_foundation_approval"
    )
    metadata = module.build_comprehensive_metric_foundation_approval()
    module.validate_comprehensive_metric_foundation_approval(metadata)
    _validate_contract(metadata)
    assert not any(name in sys.modules for name in _OPTIONAL_HEAVY_MODULES)
    assert _diagnostic_artifacts_absent() or _diagnostic_artifacts_state_is_supported()
    assert _artifact_inventory_count() in (29, 38, 46)
    print("comprehensive_metric_foundation_approval_smoke PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
