"""Smoke check for B82 controlled repository performance presentation artifacts."""

from __future__ import annotations

import csv
import importlib
import io
import sys
from pathlib import Path


_SOURCE = Path("artifacts/repository_performance/controlled_repository_performance_summary.json")
_TABLE = Path("artifacts/tables/repository_performance_descriptive_table.csv")
_PLOT = Path("artifacts/plots/repository_performance_descriptive_plot.svg")
_NOTE = Path("artifacts/reports/repository_performance_presentation_note.md")
_REQUIRED_HEADER = [
    "artifact_policy",
    "case_id",
    "source_record_group",
    "source_field_name",
    "run_role_filter",
    "value_count",
    "observed_values_count",
    "arithmetic_mean",
    "minimum",
    "maximum",
    "sum",
    "summary_interpretation",
]
_APPROVED_TABLES = [
    "bounded_ler_single_point_table.csv",
    "repository_performance_descriptive_table.csv",
]
_APPROVED_PLOTS = [
    "bounded_ler_single_point_plot.svg",
    "repository_performance_descriptive_plot.svg",
]
_APPROVED_REPORTS = [
    "bounded_ler_single_point_report.md",
    "final_bounded_report_draft.md",
    "measured_comparison_report_draft.md",
    "repository_performance_presentation_note.md",
    "repository_performance_report_draft.md",
]
_FORBIDDEN_ACTIVE = (
    "benchmark_result",
    "performance_result",
    "improvement",
    "regression",
    "faster",
    "slower",
    "superior",
    "inferior",
    "statistically significant",
    "matches paper",
    "disagrees with paper",
    "reproduces",
)


def _read_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    assert text.endswith("\n")
    return text


def _validate_forbidden(text: str) -> None:
    lowered = text.lower()
    for phrase in _FORBIDDEN_ACTIVE:
        assert phrase not in lowered


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "controlled_repository_performance_presentation")
    assert "cascade_decoding.evaluation.controlled_repository_performance_presentation" not in sys.modules

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_repository_performance_presentation"
    )
    result = module.write_controlled_repository_performance_presentation_artifacts()
    assert result == {
        "table_path": str(_TABLE),
        "plot_path": str(_PLOT),
        "note_path": str(_NOTE),
    }
    assert _SOURCE.is_file()
    assert _TABLE.is_file()
    assert _PLOT.is_file()
    assert _NOTE.is_file()

    table_text = _read_text(_TABLE)
    rows = list(csv.DictReader(io.StringIO(table_text)))
    assert rows
    assert list(rows[0]) == _REQUIRED_HEADER
    assert "elapsed_time_ns" not in table_text
    for row in rows:
        assert row["artifact_policy"] == "controlled_b82_repository_performance_descriptive_table_artifact"
        assert row["summary_interpretation"] == "descriptive_only_no_claim"
    _validate_forbidden(table_text)

    plot_text = _read_text(_PLOT)
    assert "<svg" in plot_text and "</svg>" in plot_text
    assert "Repository performance descriptive plot" in plot_text
    assert "descriptive-only/no-claim" in plot_text
    assert "elapsed_time_ns" not in plot_text
    assert "<script" not in plot_text.lower()
    assert "href=" not in plot_text.lower()
    _validate_forbidden(plot_text)

    note_text = _read_text(_NOTE)
    for section in (
        "# Controlled repository performance presentation note",
        "## Scope",
        "## Controlled input",
        "## Presentation artifacts",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
    ):
        assert section in note_text
    assert note_text.count(str(_SOURCE)) == 1
    assert note_text.count(str(_TABLE)) == 1
    assert note_text.count(str(_PLOT)) == 1
    assert "artifacts/repository_performance/controlled_repository_performance_evaluation.json" not in note_text
    assert "| " not in note_text and "\n|" not in note_text
    assert "no repository performance claim" in note_text
    assert "no model-vs-baseline better/worse" in note_text
    assert "no paper comparison" in note_text
    assert "no paper reproduction" in note_text
    assert "Audit-060" in note_text
    _validate_forbidden(note_text)

    assert sorted(path.name for path in Path("artifacts/tables").iterdir() if path.is_file()) == _APPROVED_TABLES
    assert sorted(path.name for path in Path("artifacts/plots").iterdir() if path.is_file()) == _APPROVED_PLOTS
    assert sorted(path.name for path in Path("artifacts/reports").iterdir() if path.is_file()) == _APPROVED_REPORTS

    print("controlled repository performance presentation smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
