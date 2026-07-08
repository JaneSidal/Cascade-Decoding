"""Smoke check for B91P paper-aligned comparison gap analysis."""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path


_ARTIFACT = Path("artifacts/comparability/paper_aligned_comparison_gap_analysis.json")
_ALLOWED_ARTIFACT_COUNT = 29
_REQUIRED_GAPS = {
    "distance_coverage_gap",
    "physical_error_rate_alignment_gap",
    "shot_count_gap",
    "seed_coverage_gap",
    "metric_definition_gap",
    "runtime_definition_gap",
    "decoder_architecture_gap",
    "baseline_definition_gap",
    "hardware_environment_gap",
    "paper_outcome_usage_gap",
}
_FORBIDDEN_SIDE_ARTIFACTS = (
    Path("artifacts/reports/paper_aligned_comparison_gap_analysis_report.md"),
    Path("artifacts/tables/paper_aligned_comparison_gap_analysis_table.csv"),
    Path("artifacts/plots/paper_aligned_comparison_gap_analysis_plot.svg"),
)


def _artifact_inventory() -> set[Path]:
    root = Path("artifacts")
    assert root.exists()
    assert not any(path.is_symlink() for path in root.rglob("*"))
    return {path for path in root.rglob("*") if path.is_file()}


def _validate_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in (
        "model outperforms baseline",
        "baseline outperforms model",
        "paper comparison succeeded",
        "paper reproduction succeeded",
        "reproduces paper",
        "matches paper",
        "disagrees with paper",
        "repository result is comparable to paper result",
        "repository result confirms paper result",
    ):
        assert phrase not in lowered


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "paper_aligned_comparison_gap_analysis")
    assert "cascade_decoding.evaluation.paper_aligned_comparison_gap_analysis" not in sys.modules
    module = importlib.import_module(
        "cascade_decoding.evaluation.paper_aligned_comparison_gap_analysis"
    )
    assert _ARTIFACT.is_file()
    artifact = json.loads(_ARTIFACT.read_text(encoding="utf-8"))
    module.validate_paper_aligned_comparison_gap_analysis_artifact(artifact)
    assert len(artifact["paper_alignment_candidate_records"]) == 2
    assert {record["gap_category"] for record in artifact["gap_records"]} == _REQUIRED_GAPS
    assert len(artifact["recommended_next_targeted_benchmark_cases"]) == 6
    for case in artifact["recommended_next_targeted_benchmark_cases"]:
        assert case["approval_status"] == "candidate_only_not_approved_for_execution_in_b91p"
        assert case["case_scope"] == "paper_aligned_targeted_repository_internal_candidate"
    for path in _FORBIDDEN_SIDE_ARTIFACTS:
        assert not path.exists()
    assert len(_artifact_inventory()) == _ALLOWED_ARTIFACT_COUNT
    _validate_claim_language(json.dumps(artifact, sort_keys=True))
    print("paper aligned comparison gap analysis smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
