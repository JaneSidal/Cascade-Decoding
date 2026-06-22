"""Smoke check for B69 controlled final bounded report draft."""

from pathlib import Path

from cascade_decoding.evaluation.controlled_final_bounded_report import (
    create_controlled_final_bounded_report,
)
from cascade_decoding.evaluation.final_bounded_report_policy import (
    INPUT_ARTIFACT_PATHS,
    OUTPUT_PATH,
)


_OUTPUT = Path(OUTPUT_PATH)
_SECTIONS = (
    "# Final bounded report draft",
    "## Scope",
    "## Source artifacts",
    "## Controlled bounded point",
    "## Presentation artifacts",
    "## Runtime timing artifact",
    "## Limitations",
    "## Pending audit",
)
_FORBIDDEN_BODY_TERMS = (
    "logical_error_rate_estimate",
    "wilson_lower",
    "wilson_upper",
    "elapsed_time_ns",
    "paired_outcome_counts",
    "better",
    "worse",
    "superior",
    "inferior",
    "faster",
    "slower",
    "speedup",
    "latency",
    "throughput",
    "benchmark_result",
    "performance_result",
    "improvement",
    "regression",
    "statistically significant",
)


def _artifact_files() -> list[Path]:
    return sorted(path for path in Path("artifacts").rglob("*") if path.is_file())


def _assert_report(text: str) -> None:
    assert text.endswith("\n")
    assert "schema_version: final_bounded_report_draft_v0" in text
    assert "artifact_policy: controlled_b69_final_bounded_report_draft_artifact" in text
    assert "source_scope: existing_bounded_artifacts_only" in text
    assert "result_language_scope: no_claim" in text
    assert "report_scope: bounded_smoke_scale_final_draft" in text
    assert "interpretation_policy: bounded_smoke_scale_no_performance_or_comparison_claim" in text
    assert "comparison_policy: no_comparison_no_speedup_no_regression_claim" in text
    assert "timing_policy: raw_timing_artifact_referenced_without_values" in text
    assert "paper_reproduction_policy: no_paper_reproduction_claim" in text
    assert "claim_review_status: draft_pending_audit_047" in text
    positions = [text.index(section) for section in _SECTIONS]
    assert positions == sorted(positions)
    assert "Scope: bounded smoke-scale existing-artifact draft only." in text
    for path in INPUT_ARTIFACT_PATHS:
        assert path in text
    for line in (
        "physical_error_rate = 0.001",
        "distance = 3",
        "rounds = 3",
        "shots = 8",
        "seed = 0",
        "threshold = 0.5",
        "confidence_level = 0.95",
        "Single bounded point only.",
        "Smoke-scale validation only.",
        "Not statistically meaningful.",
        "No model-vs-PyMatching conclusion.",
        "No performance conclusion.",
        "Claim language pending Audit-047.",
    ):
        assert line in text
    body = text.split("## Scope", 1)[1]
    for term in _FORBIDDEN_BODY_TERMS:
        assert term not in body
    assert "%" not in body
    assert "http://" not in text
    assert "https://" not in text
    assert "<svg" not in text
    assert "{" not in body
    assert "}" not in body


def main() -> int:
    before = {path: path.read_bytes() for path in (Path(p) for p in INPUT_ARTIFACT_PATHS)}
    result = create_controlled_final_bounded_report()
    assert result.report_path == OUTPUT_PATH
    assert _OUTPUT.is_file()
    text = _OUTPUT.read_text(encoding="utf-8")
    _assert_report(text)
    assert {path: path.read_bytes() for path in before} == before

    first = _OUTPUT.read_bytes()
    create_controlled_final_bounded_report()
    assert _OUTPUT.read_bytes() == first
    assert {path: path.read_bytes() for path in before} == before

    expected = sorted([*(Path(path) for path in INPUT_ARTIFACT_PATHS), _OUTPUT])
    assert _artifact_files() == expected
    print("controlled final bounded report smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
