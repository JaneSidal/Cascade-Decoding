"""Controlled B66 presentation artifact generation."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from html import escape
import io
import json
from pathlib import Path
from typing import Any

from cascade_decoding.evaluation.presentation_artifact_policy import (
    PresentationArtifactPolicyRequest,
    build_presentation_artifact_policy_plan,
)


_SUMMARY_PATH = "artifacts/results/bounded_same_sample_statistical_summary.json"
_ESTIMATE_PATH = "artifacts/results/future_ler_estimate.json"
_CURVE_PATH = "artifacts/results/future_ler_curve.jsonl"
_TABLE_PATH = "artifacts/tables/bounded_ler_single_point_table.csv"
_PLOT_PATH = "artifacts/plots/bounded_ler_single_point_plot.svg"
_REPORT_PATH = "artifacts/reports/bounded_ler_single_point_report.md"
_ARTIFACT_POLICY = "controlled_b66_presentation_artifacts"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_STATISTICAL_SCOPE = "existing_bounded_results_only"
_INTERPRETATION_POLICY = "single_point_curve_only_no_comparison_claim"
_PRESENTATION_SCOPE = "bounded_single_point_plot_table_report"
_CURVE_SCOPE = "bounded_single_point_curve_only"
_TABLE_SCHEMA_VERSION = "bounded_ler_presentation_table_v0"
_PLOT_SCHEMA_VERSION = "bounded_ler_presentation_plot_v0"
_REPORT_SCHEMA_VERSION = "bounded_ler_presentation_report_v0"
_SOURCE_ESTIMATE_KEY = "logical_error_rate_" + "estimate"
_DECODERS = ("model", "pymatching")
_COUNT_KEYS = (
    "both_match_count",
    "both_failure_count",
    "model_failure_pymatching_match_count",
    "model_match_pymatching_failure_count",
)
_CSV_HEADER = (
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
    *_COUNT_KEYS,
)


@dataclass(frozen=True)
class ControlledPresentationArtifactsResult:
    """Metadata returned after B66 artifact generation."""

    table_path: str
    plot_path: str
    report_path: str
    artifact_policy: str = _ARTIFACT_POLICY
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE
    statistical_scope: str = _STATISTICAL_SCOPE
    interpretation_policy: str = _INTERPRETATION_POLICY
    presentation_scope: str = _PRESENTATION_SCOPE
    curve_scope: str = _CURVE_SCOPE
    table_schema_version: str = _TABLE_SCHEMA_VERSION
    plot_schema_version: str = _PLOT_SCHEMA_VERSION
    report_schema_version: str = _REPORT_SCHEMA_VERSION
    table_created: bool = True
    plot_created: bool = True
    report_created: bool = True
    timing_performed: bool = False
    benchmark_execution_performed: bool = False
    comparison_claim_made: bool = False
    new_estimate_computation_performed: bool = False


def _load_json_object(path: str) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain one JSON object")
    return value


def _load_curve_jsonl(path: str) -> dict[str, Any]:
    lines = [line for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(lines) != 1:
        raise ValueError("B65 curve JSONL must contain exactly one non-empty line")
    value = json.loads(lines[0])
    if not isinstance(value, dict):
        raise ValueError("B65 curve JSONL row must be one JSON object")
    return value


def _require_equal(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _require_finite_unit(value: Any, label: str) -> None:
    if not isinstance(value, int | float):
        raise ValueError(f"{label} must be numeric")
    number = float(value)
    if not (0.0 <= number <= 1.0):
        raise ValueError(f"{label} must be bounded")


def _validate_estimate_payload(payload: dict[str, Any], label: str) -> None:
    for key in ("num_samples", "num_failures", "num_matches", _SOURCE_ESTIMATE_KEY):
        if key not in payload:
            raise ValueError(f"{label} estimate is missing {key}")
    _require_equal(payload["num_samples"], 8, f"{label} num_samples")
    _require_equal(payload["num_failures"] + payload["num_matches"], 8, f"{label} counts")
    _require_finite_unit(payload[_SOURCE_ESTIMATE_KEY], f"{label} estimate")
    _require_finite_unit(payload["wilson_lower"], f"{label} lower bound")
    _require_finite_unit(payload["wilson_upper"], f"{label} upper bound")
    if not payload["wilson_lower"] <= payload[_SOURCE_ESTIMATE_KEY] <= payload["wilson_upper"]:
        raise ValueError(f"{label} bound ordering is not supported")
    _require_equal(payload["confidence_level"], 0.95, f"{label} confidence_level")


def _validate_sources(
    *,
    summary: dict[str, Any],
    estimate: dict[str, Any],
    curve: dict[str, Any],
) -> dict[str, Any]:
    _require_equal(
        summary.get("schema_version"),
        "bounded_same_sample_statistical_summary_result_v0",
        "B61 schema_version",
    )
    _require_equal(summary.get("result_language_scope"), "no_claim", "B61 language")
    _require_equal(
        estimate.get("schema_version"),
        "bounded_ler_estimate_result_v0",
        "B63 schema_version",
    )
    _require_equal(estimate.get("result_language_scope"), "no_claim", "B63 language")
    _require_equal(
        curve.get("schema_version"),
        "bounded_ler_curve_result_v0",
        "B65 schema_version",
    )
    _require_equal(
        curve.get("artifact_policy"),
        "controlled_b65_ler_curve_result_artifact",
        "B65 artifact_policy",
    )
    _require_equal(curve.get("result_language_scope"), "no_claim", "B65 language")
    _require_equal(
        curve.get("statistical_scope"),
        "bounded_ler_curve_result_artifact",
        "B65 statistical_scope",
    )
    _require_equal(
        curve.get("interpretation_policy"),
        "single_point_curve_only_no_comparison_claim",
        "B65 interpretation_policy",
    )
    _require_equal(curve.get("curve_scope"), _CURVE_SCOPE, "B65 curve_scope")

    provenance = curve.get("provenance", {})
    if not isinstance(provenance, dict):
        raise ValueError("B65 provenance must be an object")
    expected_provenance = {
        "checkpoint_path": "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
        "existing_ler_estimate_result_path": _ESTIMATE_PATH,
        "existing_summary_result_path": _SUMMARY_PATH,
        "task": "surface_code:rotated_memory_x",
        "memory_basis": "X_MEMORY",
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 8,
        "seed": 0,
        "threshold": 0.5,
        "confidence_level": 0.95,
    }
    for key, value in expected_provenance.items():
        _require_equal(provenance.get(key), value, f"B65 provenance {key}")

    for source_name, source in (("B61", summary), ("B63", estimate)):
        source_provenance = source.get("provenance", {})
        for key in ("checkpoint_path", "task", "memory_basis", "distance", "rounds", "shots", "seed", "threshold", "confidence_level"):
            _require_equal(source_provenance.get(key), provenance[key], f"{source_name} provenance {key}")

    point = curve.get("point", {})
    expected_point = {
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 8,
        "seed": 0,
    }
    for key, value in expected_point.items():
        _require_equal(point.get(key), value, f"B65 point {key}")

    curve_estimates = curve.get("estimates", {})
    estimate_estimates = estimate.get("estimates", {})
    if set(curve_estimates) != set(_DECODERS):
        raise ValueError("B65 estimates must contain exactly two decoders")
    for decoder in _DECODERS:
        _validate_estimate_payload(curve_estimates[decoder], decoder)
        _require_equal(
            curve_estimates[decoder],
            estimate_estimates.get(decoder),
            f"{decoder} estimate source consistency",
        )

    paired = curve.get("paired_count_metadata", {})
    _require_equal(paired.get("paired_sample_count"), 8, "paired_sample_count")
    paired_counts = paired.get("paired_outcome_counts", {})
    if set(paired_counts) != set(_COUNT_KEYS):
        raise ValueError("paired_outcome_counts keys are not supported")
    if sum(paired_counts.values()) != 8:
        raise ValueError("paired counts must sum to shots")
    _require_equal(
        paired,
        estimate.get("paired_count_metadata"),
        "paired count source consistency",
    )
    return {
        "provenance": provenance,
        "point": point,
        "estimates": curve_estimates,
        "paired_counts": paired_counts,
    }


def _format_value(value: Any) -> str:
    if isinstance(value, float):
        return repr(value)
    return str(value)


def _rows(validated: dict[str, Any]) -> list[dict[str, str]]:
    provenance = validated["provenance"]
    point = validated["point"]
    paired_counts = validated["paired_counts"]
    rows = []
    for decoder in _DECODERS:
        estimate = validated["estimates"][decoder]
        row = {
            "schema_version": _TABLE_SCHEMA_VERSION,
            "artifact_policy": _ARTIFACT_POLICY,
            "result_language_scope": _RESULT_LANGUAGE_SCOPE,
            "statistical_scope": _STATISTICAL_SCOPE,
            "interpretation_policy": _INTERPRETATION_POLICY,
            "presentation_scope": _PRESENTATION_SCOPE,
            "curve_scope": _CURVE_SCOPE,
            "source_curve_path": _CURVE_PATH,
            "source_estimate_path": _ESTIMATE_PATH,
            "source_summary_path": _SUMMARY_PATH,
            "physical_error_rate": _format_value(point["physical_error_rate"]),
            "distance": _format_value(point["distance"]),
            "rounds": _format_value(point["rounds"]),
            "shots": _format_value(point["shots"]),
            "seed": _format_value(point["seed"]),
            "task": provenance["task"],
            "memory_basis": provenance["memory_basis"],
            "threshold": _format_value(provenance["threshold"]),
            "confidence_level": _format_value(provenance["confidence_level"]),
            "decoder": decoder,
            "estimate": _format_value(estimate[_SOURCE_ESTIMATE_KEY]),
            "wilson_lower_bound": _format_value(estimate["wilson_lower"]),
            "wilson_upper_bound": _format_value(estimate["wilson_upper"]),
        }
        for key in _COUNT_KEYS:
            row[key] = _format_value(paired_counts[key])
        rows.append(row)
    return rows


def _render_csv(rows: list[dict[str, str]]) -> str:
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=_CSV_HEADER, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def _axis_x(value: float) -> float:
    return 160.0 + float(value) * 400.0


def _render_svg(rows: list[dict[str, str]]) -> str:
    y_values = {"model": 150.0, "pymatching": 230.0}
    metadata = (
        "<metadata>"
        f"<schema_version>{_PLOT_SCHEMA_VERSION}</schema_version>"
        f"<artifact_policy>{_ARTIFACT_POLICY}</artifact_policy>"
        f"<result_language_scope>{_RESULT_LANGUAGE_SCOPE}</result_language_scope>"
        f"<statistical_scope>{_STATISTICAL_SCOPE}</statistical_scope>"
        f"<interpretation_policy>{_INTERPRETATION_POLICY}</interpretation_policy>"
        f"<presentation_scope>{_PRESENTATION_SCOPE}</presentation_scope>"
        f"<curve_scope>{_CURVE_SCOPE}</curve_scope>"
        "</metadata>"
    )
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="320" viewBox="0 0 720 320" role="img" aria-label="Bounded single-point estimates">',
        metadata,
        '<title>Bounded single-point estimates</title>',
        '<rect x="0" y="0" width="720" height="320" fill="#ffffff"/>',
        '<text x="80" y="44" font-family="sans-serif" font-size="20" fill="#111111">Bounded single-point estimates</text>',
        '<line x1="160" y1="270" x2="560" y2="270" stroke="#333333" stroke-width="1"/>',
        '<text x="154" y="292" font-family="sans-serif" font-size="12" fill="#333333">0</text>',
        '<text x="554" y="292" font-family="sans-serif" font-size="12" fill="#333333">1</text>',
    ]
    for row in rows:
        decoder = row["decoder"]
        y = y_values[decoder]
        estimate_x = _axis_x(float(row["estimate"]))
        lower_x = _axis_x(float(row["wilson_lower_bound"]))
        upper_x = _axis_x(float(row["wilson_upper_bound"]))
        lines.extend(
            [
                f'<g class="decoder-entry" data-decoder="{escape(decoder)}" data-estimate="{escape(row["estimate"])}" data-wilson-lower-bound="{escape(row["wilson_lower_bound"])}" data-wilson-upper-bound="{escape(row["wilson_upper_bound"])}">',
                f'<text x="80" y="{y + 5:.1f}" font-family="sans-serif" font-size="14" fill="#222222">{escape(decoder)}</text>',
                f'<line x1="{lower_x:.4f}" y1="{y:.1f}" x2="{upper_x:.4f}" y2="{y:.1f}" stroke="#555555" stroke-width="3"/>',
                f'<circle cx="{estimate_x:.4f}" cy="{y:.1f}" r="5" fill="#222222"/>',
                "</g>",
            ]
        )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def _render_report(rows: list[dict[str, str]], validated: dict[str, Any]) -> str:
    point = validated["point"]
    provenance = validated["provenance"]
    paired_counts = validated["paired_counts"]
    lines = [
        "---",
        f"schema_version: {_REPORT_SCHEMA_VERSION}",
        f"artifact_policy: {_ARTIFACT_POLICY}",
        f"result_language_scope: {_RESULT_LANGUAGE_SCOPE}",
        f"statistical_scope: {_STATISTICAL_SCOPE}",
        f"interpretation_policy: {_INTERPRETATION_POLICY}",
        f"presentation_scope: {_PRESENTATION_SCOPE}",
        f"curve_scope: {_CURVE_SCOPE}",
        "---",
        "",
        "# Bounded single-point presentation",
        "",
        "Scope: bounded smoke-scale existing-result presentation only.",
        "",
        "## Sources",
        "",
        f"- Curve source: `{_CURVE_PATH}`",
        f"- Estimate source: `{_ESTIMATE_PATH}`",
        f"- Summary source: `{_SUMMARY_PATH}`",
        "",
        "## Point",
        "",
        f"- Physical error rate: `{_format_value(point['physical_error_rate'])}`",
        f"- Distance: `{_format_value(point['distance'])}`",
        f"- Rounds: `{_format_value(point['rounds'])}`",
        f"- Shots: `{_format_value(point['shots'])}`",
        f"- Seed: `{_format_value(point['seed'])}`",
        f"- Task: `{provenance['task']}`",
        f"- Memory basis: `{provenance['memory_basis']}`",
        f"- Threshold: `{_format_value(provenance['threshold'])}`",
        f"- Confidence level: `{_format_value(provenance['confidence_level'])}`",
        "",
        "## Estimates",
        "",
        "| Decoder | Estimate | Wilson lower bound | Wilson upper bound |",
        "| --- | ---: | ---: | ---: |",
    ]
    for row in rows:
        lines.append(
            f"| {row['decoder']} | {row['estimate']} | {row['wilson_lower_bound']} | {row['wilson_upper_bound']} |"
        )
    lines.extend(
        [
            "",
            "## Paired counts",
            "",
            f"- Both match count: `{paired_counts['both_match_count']}`",
            f"- Both failure count: `{paired_counts['both_failure_count']}`",
            f"- Model failure PyMatching match count: `{paired_counts['model_failure_pymatching_match_count']}`",
            f"- Model match PyMatching failure count: `{paired_counts['model_match_pymatching_failure_count']}`",
            "",
        ]
    )
    return "\n".join(lines)


def _render_all() -> tuple[str, str, str]:
    plan = build_presentation_artifact_policy_plan(
        PresentationArtifactPolicyRequest(
            mode="bounded_single_point_presentation",
            explicit_presentation_artifact_approval=True,
        )
    )
    if not (plan.table_write_allowed and plan.plot_write_allowed and plan.report_write_allowed):
        raise ValueError("B66 output writes are not approved")
    summary = _load_json_object(plan.summary_result_path)
    estimate = _load_json_object(plan.estimate_result_path)
    curve = _load_curve_jsonl(plan.curve_result_path)
    validated = _validate_sources(summary=summary, estimate=estimate, curve=curve)
    rows = _rows(validated)
    return _render_csv(rows), _render_svg(rows), _render_report(rows, validated)


def create_controlled_presentation_artifacts() -> ControlledPresentationArtifactsResult:
    """Create the three approved deterministic B66 presentation artifacts."""

    csv_text, svg_text, report_text = _render_all()
    targets = (
        (_TABLE_PATH, csv_text),
        (_PLOT_PATH, svg_text),
        (_REPORT_PATH, report_text),
    )
    for path_text, _ in targets:
        Path(path_text).parent.mkdir(parents=True, exist_ok=True)
    for path_text, text in targets:
        Path(path_text).write_text(text, encoding="utf-8", newline="\n")
    return ControlledPresentationArtifactsResult(
        table_path=_TABLE_PATH,
        plot_path=_PLOT_PATH,
        report_path=_REPORT_PATH,
    )


__all__ = [
    "ControlledPresentationArtifactsResult",
    "create_controlled_presentation_artifacts",
]
