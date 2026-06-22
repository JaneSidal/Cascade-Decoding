"""Smoke check for B75 controlled measured-comparison report draft."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.controlled_measured_comparison_report import (
    validate_controlled_measured_comparison_report_text,
    write_controlled_measured_comparison_report,
)
from cascade_decoding.evaluation.measured_comparison_report_policy import (
    ARTIFACT_PATH,
    SOURCE_ARTIFACT_PATH,
)


_REPORT = Path(ARTIFACT_PATH)
_SOURCE = Path(SOURCE_ARTIFACT_PATH)
_APPROVED_REPORTS = sorted(
    Path(path)
    for path in (
        "artifacts/reports/bounded_ler_single_point_report.md",
        "artifacts/reports/final_bounded_report_draft.md",
        "artifacts/reports/measured_comparison_report_draft.md",
    )
)
_REQUIRED_SECTIONS = (
    "# Controlled measured-comparison report draft",
    "## Scope",
    "## Controlled inputs",
    "## Repository condition profile",
    "## Paper reference contexts",
    "## Comparability matrix summary",
    "## Primary blockers",
    "## Allowed current conclusion",
    "## Required future work before metric-level comparison",
    "## Closed claims",
)
_FORBIDDEN = (
    "elapsed_time_ns",
    "logical_error_rate",
    "ler" + "_e" + "s" + "timate",
    "wilson",
    "paired_count",
    "total_speedup_factor",
    "lambda",
    "benchmark_result",
    "performance_result",
)


def _report_files() -> list[Path]:
    if not Path("artifacts/reports").exists():
        return []
    return sorted(path for path in Path("artifacts/reports").iterdir() if path.is_file())


def _assert_report(text: str) -> None:
    validate_controlled_measured_comparison_report_text(text)
    for section in _REQUIRED_SECTIONS:
        assert section in text
    assert SOURCE_ARTIFACT_PATH in text
    assert "chamberland_ai_predecoders_2026, Table VIII" in text
    assert "chamberland_ai_predecoders_2026, Table X" in text
    assert "gu_scalable_neural_decoders_2026, Figure 3" in text
    assert "gu_scalable_neural_decoders_2026, Abstract" in text
    assert "direct_metric_comparison_allowed = false" in text
    assert "paper-result recreation is not assessed" in text
    for forbidden in _FORBIDDEN:
        assert forbidden not in text
    assert _report_files() == _APPROVED_REPORTS


def main() -> int:
    assert _SOURCE.is_file()
    path = write_controlled_measured_comparison_report()
    assert path == _REPORT
    assert _REPORT.is_file()
    data = _REPORT.read_bytes()
    assert data.endswith(b"\n")
    text = data.decode("utf-8")
    _assert_report(text)
    print("controlled measured comparison report smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
