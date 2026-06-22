"""Smoke check for B80 controlled repository performance report draft."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path


_SOURCE_ARTIFACT = Path(
    "artifacts/repository_performance/controlled_repository_performance_summary.json"
)
_REPORT_ARTIFACT = Path("artifacts/reports/repository_performance_report_draft.md")
_APPROVED_REPORTS = [
    "bounded_ler_single_point_report.md",
    "final_bounded_report_draft.md",
    "measured_comparison_report_draft.md",
    "repository_performance_report_draft.md",
]


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "controlled_repository_performance_report")
    assert "cascade_decoding.evaluation.controlled_repository_performance_report" not in sys.modules

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_repository_performance_report"
    )
    path = module.write_controlled_repository_performance_report()
    assert path == _REPORT_ARTIFACT
    assert _SOURCE_ARTIFACT.is_file()
    assert _REPORT_ARTIFACT.is_file()
    text = _REPORT_ARTIFACT.read_text(encoding="utf-8")
    assert text.endswith("\n")
    module.validate_controlled_repository_performance_report_text(text)

    for section in (
        "# Controlled repository performance report draft",
        "## Scope",
        "## Controlled input",
        "## Evaluation cases",
        "## Source record coverage",
        "## Descriptive observations",
        "## Same-sample internal baseline context",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
    ):
        assert section in text
    assert text.count(str(_SOURCE_ARTIFACT)) == 1
    assert "repo_perf_d3_p001_shots128_seed0" in text
    assert "repo_perf_d3_p003_shots128_seed1" in text
    assert "Paper comparison remains closed." in text
    assert "Paper reproduction remains closed." in text
    assert "no repository performance claim" in text
    assert "Audit-058" in text
    assert "raw_stdout" not in text
    assert "raw_stderr" not in text
    assert "| " not in text and "\n|" not in text

    reports = sorted(path.name for path in Path("artifacts/reports").iterdir() if path.is_file())
    assert reports == _APPROVED_REPORTS
    print("controlled repository performance report smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
