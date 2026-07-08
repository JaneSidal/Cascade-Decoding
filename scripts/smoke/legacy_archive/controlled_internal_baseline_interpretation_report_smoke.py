"""Smoke check for B85 controlled internal baseline interpretation report."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path


_REPORT_ARTIFACT = Path("artifacts/reports/internal_baseline_interpretation_report_draft.md")
_SOURCE_ARTIFACT = Path("artifacts/repository_performance/internal_baseline_interpretation.json")
_FORBIDDEN_REFERENCES = (
    "artifacts/repository_performance/controlled_repository_performance_evaluation.json",
    "artifacts/paper_references/controlled_paper_reference_extraction.json",
    "artifacts/comparability/controlled_comparability_matrix.json",
    "artifacts/reports/measured_comparison_report_draft.md",
)
_REQUIRED_SECTIONS = (
    "# Controlled internal baseline interpretation report draft",
    "## Scope",
    "## Controlled input",
    "## Evaluation cases",
    "## Repository-internal descriptive interpretation",
    "## Same-sample baseline context",
    "## Interpretation boundaries",
    "## Required next audit",
    "## Closed claims",
)


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "controlled_internal_baseline_interpretation_report")
    assert "cascade_decoding.evaluation.controlled_internal_baseline_interpretation_report" not in sys.modules

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_internal_baseline_interpretation_report"
    )
    path = module.write_controlled_internal_baseline_interpretation_report()
    assert path == _REPORT_ARTIFACT
    assert _REPORT_ARTIFACT.is_file()
    text = _REPORT_ARTIFACT.read_text(encoding="utf-8")
    assert text.endswith("\n")
    module.validate_controlled_internal_baseline_interpretation_report_text(text)

    for section in _REQUIRED_SECTIONS:
        assert section in text
    assert text.count(str(_SOURCE_ARTIFACT)) == 1
    for forbidden in _FORBIDDEN_REFERENCES:
        assert forbidden not in text
    assert "Audit-063" in text
    assert "paper comparison closed" in text.lower()
    assert "paper reproduction closed" in text.lower()
    assert "no repository performance claim" in text.lower()
    assert "no model-vs-baseline better/worse claim" in text.lower()
    assert "no statistical significance claim" in text.lower()
    forbidden_claims = (
        "model outperforms baseline",
        "baseline outperforms model",
        "model is faster",
        "model is slower",
        "performance improved",
        "performance regressed",
        "benchmark result established",
        "lower ler",
        "higher ler",
        "statistically significant",
        "paper comparison succeeded",
        "paper reproduction succeeded",
    )
    lowered = text.lower()
    for phrase in forbidden_claims:
        assert phrase not in lowered
    print("controlled internal baseline interpretation report smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
