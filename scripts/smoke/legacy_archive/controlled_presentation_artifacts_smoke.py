"""Smoke check for B66 controlled presentation artifacts."""

from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from cascade_decoding.evaluation.controlled_presentation_artifacts import (
    create_controlled_presentation_artifacts,
)


_SUMMARY = Path("artifacts/results/bounded_same_sample_statistical_summary.json")
_ESTIMATE = Path("artifacts/results/future_ler_estimate.json")
_CURVE = Path("artifacts/results/future_ler_curve.jsonl")
_TABLE = Path("artifacts/tables/bounded_ler_single_point_table.csv")
_PLOT = Path("artifacts/plots/bounded_ler_single_point_plot.svg")
_REPORT = Path("artifacts/reports/bounded_ler_single_point_report.md")
_CHECKPOINTS = {
    Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt"),
    Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"),
}
_APPROVED_ARTIFACTS = _CHECKPOINTS | {_SUMMARY, _ESTIMATE, _CURVE, _TABLE, _PLOT, _REPORT}
_HEADER = [
    "schema_version",
    "artifact_policy",
    "result_language_scope",
    "statistical_scope",
    "interpretation_policy",
    "presentation_scope",
    "curve_scope",
    "source_curve_path",
    "source_estimate_path",
    "source_summary_path",
    "physical_error_rate",
    "distance",
    "rounds",
    "shots",
    "seed",
    "task",
    "memory_basis",
    "threshold",
    "confidence_level",
    "decoder",
    "estimate",
    "wilson_lower_bound",
    "wilson_upper_bound",
    "both_match_count",
    "both_failure_count",
    "model_failure_pymatching_match_count",
    "model_match_pymatching_failure_count",
]


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _artifact_files() -> set[Path]:
    return {path for path in Path("artifacts").rglob("*") if path.is_file()}


def _load_curve() -> dict:
    lines = [line for line in _CURVE.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(lines) == 1
    return json.loads(lines[0])


def _validate_csv(curve: dict) -> None:
    rows = list(csv.DictReader(io.StringIO(_TABLE.read_text(encoding="utf-8"))))
    assert rows
    assert list(rows[0]) == _HEADER
    assert len(rows) == 2
    assert [row["decoder"] for row in rows] == ["model", "pymatching"]
    paired_counts = curve["paired_count_metadata"]["paired_outcome_counts"]
    for row in rows:
        decoder = row["decoder"]
        estimate = curve["estimates"][decoder]
        assert row["schema_version"] == "bounded_ler_presentation_table_v0"
        assert row["artifact_policy"] == "controlled_b66_presentation_artifacts"
        assert row["result_language_scope"] == "no_claim"
        assert row["statistical_scope"] == "existing_bounded_results_only"
        assert row["interpretation_policy"] == "single_point_curve_only_no_comparison_claim"
        assert row["presentation_scope"] == "bounded_single_point_plot_table_report"
        assert row["curve_scope"] == "bounded_single_point_curve_only"
        assert row["source_curve_path"] == str(_CURVE)
        assert row["source_estimate_path"] == str(_ESTIMATE)
        assert row["source_summary_path"] == str(_SUMMARY)
        assert row["estimate"] == repr(estimate["logical_error_rate_estimate"])
        assert row["wilson_lower_bound"] == repr(estimate["wilson_lower"])
        assert row["wilson_upper_bound"] == repr(estimate["wilson_upper"])
        for key, value in paired_counts.items():
            assert row[key] == str(value)


def _validate_svg(curve: dict) -> None:
    text = _PLOT.read_text(encoding="utf-8")
    root = ET.fromstring(text)
    assert root.tag.endswith("svg")
    assert "script" not in text
    assert "href=" not in text
    assert "base64" not in text
    entries = [node for node in root.iter() if node.attrib.get("class") == "decoder-entry"]
    assert len(entries) == 2
    assert [entry.attrib["data-decoder"] for entry in entries] == ["model", "pymatching"]
    for entry in entries:
        estimate = curve["estimates"][entry.attrib["data-decoder"]]
        assert entry.attrib["data-estimate"] == repr(estimate["logical_error_rate_estimate"])
        assert entry.attrib["data-wilson-lower-bound"] == repr(estimate["wilson_lower"])
        assert entry.attrib["data-wilson-upper-bound"] == repr(estimate["wilson_upper"])


def _validate_report(curve: dict) -> None:
    text = _REPORT.read_text(encoding="utf-8")
    assert "schema_version: bounded_ler_presentation_report_v0" in text
    assert "artifact_policy: controlled_b66_presentation_artifacts" in text
    assert "result_language_scope: no_claim" in text
    assert "statistical_scope: existing_bounded_results_only" in text
    assert "interpretation_policy: single_point_curve_only_no_comparison_claim" in text
    assert "presentation_scope: bounded_single_point_plot_table_report" in text
    assert "curve_scope: bounded_single_point_curve_only" in text
    assert str(_CURVE) in text
    assert str(_ESTIMATE) in text
    assert str(_SUMMARY) in text
    for decoder in ("model", "pymatching"):
        estimate = curve["estimates"][decoder]
        assert repr(estimate["logical_error_rate_estimate"]) in text
        assert repr(estimate["wilson_lower"]) in text
        assert repr(estimate["wilson_upper"]) in text
    assert "%" not in text
    assert "logical_error_rate_estimate" not in text


def main() -> int:
    source_hashes = {path: _hash(path) for path in (_SUMMARY, _ESTIMATE, _CURVE)}
    result = create_controlled_presentation_artifacts()
    assert result.table_path == str(_TABLE)
    assert result.plot_path == str(_PLOT)
    assert result.report_path == str(_REPORT)
    assert _TABLE.is_file()
    assert _PLOT.is_file()
    assert _REPORT.is_file()
    assert {path: _hash(path) for path in (_SUMMARY, _ESTIMATE, _CURVE)} == source_hashes
    assert _artifact_files() == _APPROVED_ARTIFACTS

    curve = _load_curve()
    _validate_csv(curve)
    _validate_svg(curve)
    _validate_report(curve)

    output_hashes = {path: _hash(path) for path in (_TABLE, _PLOT, _REPORT)}
    create_controlled_presentation_artifacts()
    assert {path: _hash(path) for path in (_TABLE, _PLOT, _REPORT)} == output_hashes
    assert _artifact_files() == _APPROVED_ARTIFACTS
    print("controlled presentation artifacts smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
