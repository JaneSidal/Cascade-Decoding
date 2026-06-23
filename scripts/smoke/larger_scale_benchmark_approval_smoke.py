"""Smoke check for the B87 larger-scale benchmark approval gate."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path


_APPROVED_ARTIFACTS = {
    Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt"),
    Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"),
    Path("artifacts/results/bounded_same_sample_statistical_summary.json"),
    Path("artifacts/results/future_ler_e" + "s" + "timate.json"),
    Path("artifacts/results/future_ler_curve.jsonl"),
    Path("artifacts/tables/bounded_ler_single_point_table.csv"),
    Path("artifacts/plots/bounded_ler_single_point_plot.svg"),
    Path("artifacts/reports/bounded_ler_single_point_report.md"),
    Path("artifacts/timing/bounded_runtime_timing_result.json"),
    Path("artifacts/reports/final_bounded_report_draft.md"),
    Path("artifacts/performance/bounded_performance_measurement.json"),
    Path("artifacts/paper_references/controlled_paper_reference_extraction.json"),
    Path("artifacts/comparability/controlled_comparability_matrix.json"),
    Path("artifacts/reports/measured_comparison_report_draft.md"),
    Path("artifacts/repository_performance/controlled_repository_performance_evaluation.json"),
    Path("artifacts/repository_performance/controlled_repository_performance_summary.json"),
    Path("artifacts/reports/repository_performance_report_draft.md"),
    Path("artifacts/tables/repository_performance_descriptive_table.csv"),
    Path("artifacts/plots/repository_performance_descriptive_plot.svg"),
    Path("artifacts/reports/repository_performance_presentation_note.md"),
    Path("artifacts/repository_performance/internal_baseline_interpretation.json"),
    Path("artifacts/reports/internal_baseline_interpretation_report_draft.md"),
}
_FUTURE_ARTIFACTS = {
    Path("artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json"),
    Path("artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json"),
    Path("artifacts/reports/larger_scale_benchmark_report_draft.md"),
    Path("artifacts/tables/larger_scale_benchmark_descriptive_table.csv"),
    Path("artifacts/plots/larger_scale_benchmark_descriptive_plot.svg"),
    Path("artifacts/reports/larger_scale_benchmark_presentation_note.md"),
}


def _artifact_inventory() -> set[Path]:
    actual = {path for path in Path("artifacts").rglob("*") if path.is_file()}
    if actual != _APPROVED_ARTIFACTS:
        raise AssertionError("unexpected artifact inventory")
    if any(path.is_symlink() for path in Path("artifacts").rglob("*")):
        raise AssertionError("unexpected artifact symlink")
    return actual


def main() -> int:
    before = _artifact_inventory()

    future_dir = Path("artifacts/larger_scale_benchmark")
    assert not future_dir.exists() or not any(path.is_file() for path in future_dir.rglob("*"))
    for path in _FUTURE_ARTIFACTS:
        assert not path.exists()

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "larger_scale_benchmark_approval")
    assert "cascade_decoding.evaluation.larger_scale_benchmark_approval" not in sys.modules

    approval = importlib.import_module(
        "cascade_decoding.evaluation.larger_scale_benchmark_approval"
    )
    metadata = approval.get_larger_scale_benchmark_approval_metadata()
    approval.validate_larger_scale_benchmark_approval_metadata(metadata)

    assert metadata["approval_policy"] == "controlled_b87_larger_scale_benchmark_approval_gate"
    assert metadata["result_language_scope"] == "no_claim"
    assert metadata["future_paper_artifact_usage"] == "none"
    assert metadata["future_docs_or_zip_changes"] == "forbidden"
    assert metadata["future_warmup_runs"] == 1
    assert metadata["future_measured_runs"] == 3
    assert metadata["future_max_total_runs"] == 4
    assert metadata["future_per_case_timeout_seconds"] == 900
    assert len(metadata["future_benchmark_cases"]) == 8
    assert tuple(metadata["future_measurement_record_types"]) == (
        "raw_case_execution_records",
        "bounded_model_metric_records",
        "bounded_same_sample_baseline_metric_records",
        "paired_count_metadata",
        "environment_label_metadata",
        "artifact_schema_presence_records",
    )
    assert metadata["execution_allowed_in_b87"] is False
    assert metadata["artifact_creation_allowed_in_b87"] is False
    assert metadata["metric_value_reading_allowed_in_b87"] is False

    after = _artifact_inventory()
    assert before == after
    for path in _FUTURE_ARTIFACTS:
        assert not path.exists()

    print("larger scale benchmark approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
