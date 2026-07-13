"""Smoke check for B89I integrated larger-scale benchmark artifacts."""

from __future__ import annotations

import csv
import importlib
import json
import sys
from pathlib import Path


_SOURCE = Path("artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json")
_SUMMARY = Path("artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json")
_REPORT = Path("artifacts/reports/larger_scale_benchmark_report_draft.md")
_TABLE = Path("artifacts/tables/larger_scale_benchmark_descriptive_table.csv")
_PLOT = Path("artifacts/plots/larger_scale_benchmark_descriptive_plot.svg")
_NOTE = Path("artifacts/reports/larger_scale_benchmark_presentation_note.md")
_REQUIRED_HEADER = [
    "case_id",
    "distance",
    "rounds",
    "physical_error_rate",
    "shots",
    "seed",
    "measured_run_count",
    "model_failure_count_mean",
    "model_failure_count_min",
    "model_failure_count_max",
    "baseline_failure_count_mean",
    "baseline_failure_count_min",
    "baseline_failure_count_max",
    "prediction_disagreement_count_mean",
    "prediction_disagreement_count_min",
    "prediction_disagreement_count_max",
    "elapsed_time_ns_mean",
    "elapsed_time_ns_min",
    "elapsed_time_ns_max",
    "result_language_scope",
]
_REQUIRED_REPORT_SECTIONS = (
    "# Controlled larger-scale benchmark integrated report draft",
    "## Scope",
    "## Controlled input",
    "## Execution inventory",
    "## Generated artifacts",
    "## Repository-internal descriptive summary",
    "## Same-sample baseline context",
    "## Interpretation boundaries",
    "## Required next audit",
    "## Closed claims",
)
_REQUIRED_NOTE_SECTIONS = (
    "# Larger-scale benchmark presentation note",
    "## Purpose",
    "## Inputs",
    "## Display artifacts",
    "## Safe presenter language",
    "## Unsafe presenter language",
    "## Next audit",
)
_ALLOWED_ARTIFACTS = {
"artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt",
"artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
"artifacts/results/bounded_same_sample_statistical_summary.json",
"artifacts/results/future_ler_estimate.json",
"artifacts/results/future_ler_curve.jsonl",
"artifacts/tables/bounded_ler_single_point_table.csv",
"artifacts/plots/bounded_ler_single_point_plot.svg",
"artifacts/reports/bounded_ler_single_point_report.md",
"artifacts/timing/bounded_runtime_timing_result.json",
"artifacts/reports/final_bounded_report_draft.md",
"artifacts/performance/bounded_performance_measurement.json",
"artifacts/paper_references/controlled_paper_reference_extraction.json",
"artifacts/comparability/controlled_comparability_matrix.json",
"artifacts/reports/measured_comparison_report_draft.md",
"artifacts/repository_performance/controlled_repository_performance_evaluation.json",
"artifacts/repository_performance/controlled_repository_performance_summary.json",
"artifacts/reports/repository_performance_report_draft.md",
"artifacts/tables/repository_performance_descriptive_table.csv",
"artifacts/plots/repository_performance_descriptive_plot.svg",
"artifacts/reports/repository_performance_presentation_note.md",
"artifacts/repository_performance/internal_baseline_interpretation.json",
"artifacts/reports/internal_baseline_interpretation_report_draft.md",
"artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json",
"artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json",
"artifacts/reports/larger_scale_benchmark_report_draft.md",
"artifacts/tables/larger_scale_benchmark_descriptive_table.csv",
"artifacts/plots/larger_scale_benchmark_descriptive_plot.svg",
"artifacts/reports/larger_scale_benchmark_presentation_note.md",
}


def _read_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    assert text.endswith("\n")
    return text


def _artifact_inventory() -> set[str]:
    root = Path("artifacts")
    assert root.exists()
    assert not any(path.is_symlink() for path in root.rglob("*"))
    return {str(path) for path in root.rglob("*") if path.is_file()}


def _validate_active_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in (
        "paper comparison result language",
        "paper reproduction result language",
        "reproduces paper",
        "matches paper",
        "disagrees with paper",
    ):
        assert phrase not in lowered


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "integrated_larger_scale_benchmark_artifacts")
    assert "cascade_decoding.evaluation.integrated_larger_scale_benchmark_artifacts" not in sys.modules
    module = importlib.import_module(
        "cascade_decoding.evaluation.integrated_larger_scale_benchmark_artifacts"
    )
    assert _SOURCE.is_file()
    for path in (_SUMMARY, _REPORT, _TABLE, _PLOT, _NOTE):
        assert path.is_file()
    summary = json.loads(_SUMMARY.read_text(encoding="utf-8"))
    module.validate_integrated_larger_scale_benchmark_summary_artifact(summary)
    module.validate_integrated_larger_scale_benchmark_generated_files()
    assert len(summary["case_summary_records"]) == 8

    rows = list(csv.DictReader(_TABLE.read_text(encoding="utf-8").splitlines()))
    assert len(rows) == 8
    assert list(rows[0]) == _REQUIRED_HEADER
    for row in rows:
        assert row["result_language_scope"] == "descriptive_only_no_claim"
    _validate_active_claim_language(_TABLE.read_text(encoding="utf-8"))

    svg_text = _read_text(_PLOT)
    assert "<svg" in svg_text and "</svg>" in svg_text
    assert "Larger-scale benchmark descriptive counts" in svg_text
    assert "repository-internal descriptive-only / no-claim" in svg_text
    assert svg_text.count('class="case-row"') == 8
    _validate_active_claim_language(svg_text)

    report_text = _read_text(_REPORT)
    for section in _REQUIRED_REPORT_SECTIONS:
        assert section in report_text
    assert "B88 artifact is the only controlled input" in report_text
    assert "without re-running benchmark execution" in report_text
    assert "Audit-067I" in report_text
    assert "|" not in report_text

    note_text = _read_text(_NOTE)
    for section in _REQUIRED_NOTE_SECTIONS:
        assert section in note_text
    assert "repository-internal descriptive-only" in note_text
    assert "no-claim" in note_text
    assert "same-sample descriptive context" in note_text
    assert "paper comparison is closed" in note_text
    assert "paper reproduction is closed" in note_text
    assert "Audit-067I" in note_text

    assert _artifact_inventory() == _ALLOWED_ARTIFACTS
    print("integrated larger scale benchmark artifacts smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
