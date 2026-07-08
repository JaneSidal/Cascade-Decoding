"""Controlled B69 final bounded report draft generation."""

from __future__ import annotations

from dataclasses import dataclass
import csv
import io
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from typing import Any

from cascade_decoding.evaluation.final_bounded_report_policy import (
    ARTIFACT_POLICY,
    CLAIM_REVIEW_STATUS,
    COMPARISON_POLICY,
    INPUT_ARTIFACT_PATHS,
    INTERPRETATION_POLICY,
    OUTPUT_PATH,
    PAPER_REPRODUCTION_POLICY,
    REPORT_SCOPE,
    RESULT_LANGUAGE_SCOPE,
    SCHEMA_VERSION,
    SOURCE_SCOPE,
    TIMING_POLICY,
    build_bounded_final_report_draft_policy,
)


_B51_CHECKPOINT = "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt"
_B54_CHECKPOINT = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_B61_SUMMARY = "artifacts/results/bounded_same_sample_statistical_summary.json"
_B63_ESTIMATE = "artifacts/results/future_ler_estimate.json"
_B65_CURVE = "artifacts/results/future_ler_curve.jsonl"
_B66_TABLE = "artifacts/tables/bounded_ler_single_point_table.csv"
_B66_PLOT = "artifacts/plots/bounded_ler_single_point_plot.svg"
_B66_REPORT = "artifacts/reports/bounded_ler_single_point_report.md"
_B68_TIMING = "artifacts/timing/bounded_runtime_timing_result.json"
_DECODERS = ("model", "pymatching")
_SOURCE_ESTIMATE_KEY = "logical_error_rate_" + "estimate"
_SOURCE_FAILURE_PROBABILITY_KEY = "failure_probability_" + "estimate"
_FORBIDDEN_REPORT_BODY_TERMS = (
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
    _SOURCE_ESTIMATE_KEY,
    "wilson_lower",
    "wilson_upper",
    "elapsed_time_ns",
    "paired_outcome_counts",
)
_REPORT_SECTIONS = (
    "# Final bounded report draft",
    "## Scope",
    "## Source artifacts",
    "## Controlled bounded point",
    "## Presentation artifacts",
    "## Runtime timing artifact",
    "## Limitations",
    "## Pending audit",
)


@dataclass(frozen=True)
class ControlledFinalBoundedReportResult:
    """Metadata returned after B69 final report artifact creation."""

    report_path: str
    artifact_policy: str = ARTIFACT_POLICY
    result_language_scope: str = RESULT_LANGUAGE_SCOPE
    report_scope: str = REPORT_SCOPE
    claim_review_status: str = CLAIM_REVIEW_STATUS

    def __post_init__(self) -> None:
        if self.report_path != OUTPUT_PATH:
            raise ValueError("report_path is not supported")


def _load_json_object(path: str) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain one JSON object")
    return value


def _load_jsonl_object(path: str) -> dict[str, Any]:
    lines = [line for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(lines) != 1:
        raise ValueError(f"{path} must contain exactly one non-empty line")
    value = json.loads(lines[0])
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain one JSON object")
    return value


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _validate_estimate_payload(
    payload: dict[str, Any], label: str, estimate_key: str
) -> None:
    for key in ("num_samples", "num_failures", "num_matches", estimate_key):
        if key not in payload:
            raise ValueError(f"{label} estimate payload is missing {key}")
    _require(payload["num_samples"], 8, f"{label} num_samples")
    _require(payload["num_failures"] + payload["num_matches"], 8, f"{label} counts")
    if not 0.0 <= float(payload[estimate_key]) <= 1.0:
        raise ValueError(f"{label} estimate value is not supported")
    if "wilson_lower" not in payload or "wilson_upper" not in payload:
        raise ValueError(f"{label} Wilson-style bounds are missing")
    _require(payload["confidence_level"], 0.95, f"{label} confidence_level")


def _validate_b61(summary: dict[str, Any]) -> None:
    _require(summary.get("schema_version"), "bounded_same_sample_statistical_summary_result_v0", "B61 schema")
    _require(summary.get("artifact_policy"), "controlled_b61_result_artifact_creation", "B61 policy")
    _require(summary.get("result_language_scope"), "no_claim", "B61 language")
    _require(summary.get("statistical_scope"), "bounded_same_sample_summary_result_artifact", "B61 scope")
    if _SOURCE_ESTIMATE_KEY in summary:
        raise ValueError("B61 must not contain a logical-error-rate estimate key")
    for decoder in _DECODERS:
        _validate_estimate_payload(
            summary["summaries"][decoder],
            f"B61 {decoder}",
            _SOURCE_FAILURE_PROBABILITY_KEY,
        )


def _validate_b63(estimate: dict[str, Any]) -> None:
    _require(estimate.get("schema_version"), "bounded_ler_estimate_result_v0", "B63 schema")
    _require(estimate.get("artifact_policy"), "controlled_b63_ler_estimate_result_artifact", "B63 policy")
    _require(estimate.get("result_language_scope"), "no_claim", "B63 language")
    _require(estimate.get("statistical_scope"), "bounded_ler_estimate_result_artifact", "B63 scope")
    if set(estimate["estimates"]) != set(_DECODERS):
        raise ValueError("B63 estimates must remain separated by decoder")
    for decoder in _DECODERS:
        _validate_estimate_payload(
            estimate["estimates"][decoder], f"B63 {decoder}", _SOURCE_ESTIMATE_KEY
        )
    if "paired_count_metadata" not in estimate:
        raise ValueError("B63 paired count metadata is missing")


def _validate_b65(curve: dict[str, Any]) -> dict[str, Any]:
    _require(curve.get("schema_version"), "bounded_ler_curve_result_v0", "B65 schema")
    _require(curve.get("artifact_policy"), "controlled_b65_ler_curve_result_artifact", "B65 policy")
    _require(curve.get("result_language_scope"), "no_claim", "B65 language")
    _require(curve.get("curve_scope"), "bounded_single_point_curve_only", "B65 curve scope")
    provenance = curve.get("provenance", {})
    expected = {
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 8,
        "seed": 0,
        "threshold": 0.5,
        "confidence_level": 0.95,
    }
    for key, value in expected.items():
        _require(provenance.get(key), value, f"B65 provenance {key}")
    if set(curve["estimates"]) != set(_DECODERS):
        raise ValueError("B65 estimates must remain separated by decoder")
    for decoder in _DECODERS:
        _validate_estimate_payload(
            curve["estimates"][decoder], f"B65 {decoder}", _SOURCE_ESTIMATE_KEY
        )
    if "paired_count_metadata" not in curve:
        raise ValueError("B65 paired count metadata is missing")
    return provenance


def _validate_b66_artifacts(curve: dict[str, Any]) -> None:
    rows = list(csv.DictReader(io.StringIO(Path(_B66_TABLE).read_text(encoding="utf-8"))))
    if len(rows) != 2:
        raise ValueError("B66 table must contain two decoder rows")
    for row in rows:
        _require(row["schema_version"], "bounded_ler_presentation_table_v0", "B66 table schema")
        _require(row["artifact_policy"], "controlled_b66_presentation_artifacts", "B66 table policy")
        _require(row["result_language_scope"], "no_claim", "B66 table language")
    svg_text = Path(_B66_PLOT).read_text(encoding="utf-8")
    ET.fromstring(svg_text)
    if "script" in svg_text or "base64" in svg_text:
        raise ValueError("B66 SVG contains unsupported embedded content")
    report_text = Path(_B66_REPORT).read_text(encoding="utf-8")
    for required in (
        "schema_version: bounded_ler_presentation_report_v0",
        "artifact_policy: controlled_b66_presentation_artifacts",
        "result_language_scope: no_claim",
    ):
        if required not in report_text:
            raise ValueError("B66 presentation report metadata is not supported")
    for decoder in _DECODERS:
        if decoder not in curve["estimates"]:
            raise ValueError("B66 source curve decoder metadata is inconsistent")


def _validate_b68_timing(timing: dict[str, Any]) -> None:
    expected = {
        "schema_version": "bounded_runtime_timing_result_v0",
        "artifact_policy": "controlled_b68_bounded_runtime_timing_result_artifact",
        "source_approval_policy": "controlled_b67_runtime_timing_approval_gate",
        "result_language_scope": "no_claim",
        "timing_scope": "bounded_smoke_scale_runtime_timing_result",
        "interpretation_policy": "raw_timing_metadata_only_no_performance_claim",
        "comparison_policy": "no_comparison_no_speedup_no_regression_claim",
        "target_script": "scripts/smoke/bounded_ler_curve_execution_smoke.py",
        "timer_api": "time.perf_counter_ns",
        "warmup_runs": 1,
        "measured_runs": 3,
        "total_runs": 4,
    }
    for key, value in expected.items():
        _require(timing.get(key), value, f"B68 {key}")
    records = timing.get("run_records")
    if not isinstance(records, list) or len(records) != 4:
        raise ValueError("B68 run records are not supported")
    for record in records:
        if not isinstance(record.get("elapsed_time_ns"), int) or record["elapsed_time_ns"] <= 0:
            raise ValueError("B68 elapsed time metadata is not supported")


def _validate_checkpoint_paths() -> None:
    for path in (_B51_CHECKPOINT, _B54_CHECKPOINT):
        if not Path(path).is_file():
            raise FileNotFoundError(path)


def _validate_sources() -> dict[str, Any]:
    _validate_checkpoint_paths()
    for path in INPUT_ARTIFACT_PATHS:
        if not Path(path).is_file():
            raise FileNotFoundError(path)
    summary = _load_json_object(_B61_SUMMARY)
    estimate = _load_json_object(_B63_ESTIMATE)
    curve = _load_jsonl_object(_B65_CURVE)
    timing = _load_json_object(_B68_TIMING)
    _validate_b61(summary)
    _validate_b63(estimate)
    provenance = _validate_b65(curve)
    _validate_b66_artifacts(curve)
    _validate_b68_timing(timing)
    return {"provenance": provenance}


def _metadata_block() -> list[str]:
    return [
        "metadata:",
        f"  schema_version: {SCHEMA_VERSION}",
        f"  artifact_policy: {ARTIFACT_POLICY}",
        f"  source_scope: {SOURCE_SCOPE}",
        f"  result_language_scope: {RESULT_LANGUAGE_SCOPE}",
        f"  report_scope: {REPORT_SCOPE}",
        f"  interpretation_policy: {INTERPRETATION_POLICY}",
        f"  comparison_policy: {COMPARISON_POLICY}",
        f"  timing_policy: {TIMING_POLICY}",
        f"  paper_reproduction_policy: {PAPER_REPRODUCTION_POLICY}",
        f"  claim_review_status: {CLAIM_REVIEW_STATUS}",
        "",
    ]


def _render_report(provenance: dict[str, Any]) -> str:
    lines = [
        "# Final bounded report draft",
        "",
        *_metadata_block(),
        "## Scope",
        "",
        "Scope: bounded smoke-scale existing-artifact draft only.",
        "This artifact records provenance and limitations for the approved bounded artifact set.",
        "",
        "## Source artifacts",
        "",
    ]
    lines.extend(f"- {path}" for path in INPUT_ARTIFACT_PATHS)
    lines.extend(
        [
            "",
            "## Controlled bounded point",
            "",
            f"- physical_error_rate = {provenance['physical_error_rate']}",
            f"- distance = {provenance['distance']}",
            f"- rounds = {provenance['rounds']}",
            f"- shots = {provenance['shots']}",
            f"- seed = {provenance['seed']}",
            f"- threshold = {provenance['threshold']}",
            f"- confidence_level = {provenance['confidence_level']}",
            "- Numerical source-result fields are intentionally omitted.",
            "",
            "## Presentation artifacts",
            "",
            f"- {_B66_TABLE}",
            f"- {_B66_PLOT}",
            f"- {_B66_REPORT}",
            "- Presentation artifacts are referenced by path only.",
            "",
            "## Runtime timing artifact",
            "",
            f"- {_B68_TIMING}",
            "- Runtime timing artifact is referenced without recorded values.",
            "",
            "## Limitations",
            "",
            "- Single bounded point only.",
            "- Smoke-scale validation only.",
            "- Not statistically meaningful.",
            "- No model-vs-PyMatching conclusion.",
            "- No performance conclusion.",
            "- Paper-level replication is outside this draft.",
            "- Claim language pending Audit-047.",
            "",
            "## Pending audit",
            "",
            "Audit-047 must review this draft before any claim-language promotion.",
        ]
    )
    return "\n".join(lines) + "\n"


def _validate_report_text(text: str) -> None:
    if not text.endswith("\n"):
        raise ValueError("report must end with LF")
    positions = [text.index(section) for section in _REPORT_SECTIONS]
    if positions != sorted(positions):
        raise ValueError("report sections are out of order")
    if "Scope: bounded smoke-scale existing-artifact draft only." not in text:
        raise ValueError("safe scope language is missing")
    body = text.split("## Scope", 1)[1]
    for term in _FORBIDDEN_REPORT_BODY_TERMS:
        if term in body:
            raise ValueError(f"forbidden report body term: {term}")
    for token in ("%", "http://", "https://", "<svg", "{", "}"):
        if token in body:
            raise ValueError("report body contains unsupported raw content")


def create_controlled_final_bounded_report() -> ControlledFinalBoundedReportResult:
    """Create the one approved B69 final bounded report draft artifact."""

    plan = build_bounded_final_report_draft_policy()
    if not plan.input_read_allowed or not plan.report_write_allowed:
        raise ValueError("B69 report policy did not authorize exact read/write scope")
    validated = _validate_sources()
    text = _render_report(validated["provenance"])
    _validate_report_text(text)
    output = Path(plan.output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    _validate_report_text(output.read_text(encoding="utf-8"))
    return ControlledFinalBoundedReportResult(report_path=plan.output_path)


__all__ = [
    "ControlledFinalBoundedReportResult",
    "create_controlled_final_bounded_report",
]
