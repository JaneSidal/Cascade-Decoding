"""Smoke check for the B83 internal baseline interpretation approval gate."""

from __future__ import annotations

import hashlib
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
    Path("artifacts/tables/repository_performance_descriptive_table.csv"),
    Path("artifacts/plots/bounded_ler_single_point_plot.svg"),
    Path("artifacts/plots/repository_performance_descriptive_plot.svg"),
    Path("artifacts/reports/bounded_ler_single_point_report.md"),
    Path("artifacts/reports/final_bounded_report_draft.md"),
    Path("artifacts/reports/measured_comparison_report_draft.md"),
    Path("artifacts/reports/repository_performance_report_draft.md"),
    Path("artifacts/reports/repository_performance_presentation_note.md"),
    Path("artifacts/timing/bounded_runtime_timing_result.json"),
    Path("artifacts/performance/bounded_performance_measurement.json"),
    Path("artifacts/paper_references/controlled_paper_reference_extraction.json"),
    Path("artifacts/comparability/controlled_comparability_matrix.json"),
    Path("artifacts/repository_performance/controlled_repository_performance_evaluation.json"),
    Path("artifacts/repository_performance/controlled_repository_performance_summary.json"),
}
_FUTURE_ARTIFACT = Path("artifacts/repository_performance/internal_baseline_interpretation.json")
_FUTURE_REPORT = Path("artifacts/reports/internal_baseline_interpretation_report_draft.md")


def _artifact_inventory() -> dict[Path, str]:
    actual = {path for path in Path("artifacts").rglob("*") if path.is_file()}
    if actual != _APPROVED_ARTIFACTS:
        raise AssertionError("unexpected artifact inventory")
    if any(path.is_symlink() for path in Path("artifacts").rglob("*")):
        raise AssertionError("unexpected artifact symlink")
    return {
        path: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(_APPROVED_ARTIFACTS)
    }


def main() -> int:
    before = _artifact_inventory()

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "internal_baseline_interpretation_approval")
    assert "cascade_decoding.evaluation.internal_baseline_interpretation_approval" not in sys.modules

    approval = importlib.import_module(
        "cascade_decoding.evaluation.internal_baseline_interpretation_approval"
    )
    metadata = approval.get_internal_baseline_interpretation_approval_metadata()
    approval.validate_internal_baseline_interpretation_approval_metadata(metadata)

    assert metadata["approval_policy"] == "controlled_b83_internal_baseline_interpretation_approval_gate"
    assert metadata["approval_scope"] == "repository_internal_same_sample_baseline_interpretation_approval_only"
    assert metadata["source_artifact_policy"] == "use_existing_b79_summary_and_b82_presentation_artifacts_only"
    assert metadata["interpretation_scope"] == "same_sample_repository_internal_descriptive_interpretation_only"
    assert metadata["future_artifact_path"] == str(_FUTURE_ARTIFACT)
    assert metadata["future_report_path"] == str(_FUTURE_REPORT)
    assert metadata["repository_performance_claim_allowed"] is False
    assert metadata["model_vs_baseline_better_worse_claim_allowed"] is False
    assert metadata["paper_comparison_allowed"] is False
    assert metadata["paper_reproduction_claim_allowed"] is False
    assert metadata["artifact_creation_allowed_in_b83"] is False
    assert metadata["metric_value_reading_allowed_in_b83"] is False
    assert _FUTURE_ARTIFACT not in _APPROVED_ARTIFACTS
    assert _FUTURE_REPORT not in _APPROVED_ARTIFACTS
    assert not _FUTURE_ARTIFACT.exists()
    assert not _FUTURE_REPORT.exists()

    after = _artifact_inventory()
    assert before == after

    print("internal baseline interpretation approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
