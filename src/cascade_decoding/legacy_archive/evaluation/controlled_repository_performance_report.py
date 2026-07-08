"""Controlled B80 repository performance report draft writer."""

from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent
from typing import Any, Final

from cascade_decoding.evaluation.repository_performance_report_policy import (
    ARTIFACT_PATH,
    ARTIFACT_POLICY,
    COMPARISON_SCOPE,
    FUTURE_AUDIT_POLICY,
    INTERPRETATION_POLICY,
    PAPER_COMPARISON_POLICY,
    REPORT_SCOPE,
    RESULT_LANGUAGE_SCOPE,
    SCHEMA_VERSION,
    SOURCE_ARTIFACT_PATH,
    SOURCE_POLICY,
)


_SOURCE_REQUIRED_FIELDS: Final[dict[str, Any]] = {
    "schema_version": "controlled_repository_performance_summary_v0",
    "artifact_policy": "controlled_b79_repository_performance_summary_artifact",
    "source_policy": "controlled_b78_repository_performance_evaluation_records_only",
    "result_language_scope": "no_claim",
    "summary_scope": "bounded_repository_internal_descriptive_summary",
    "comparison_scope": "repository_internal_same_sample_descriptive_summary_only",
    "paper_artifact_usage": "none",
    "paper_comparison_scope": "closed",
    "interpretation_policy": "descriptive_summary_only_no_performance_claim",
}
_TITLE: Final[str] = "# Controlled repository performance report draft"
_REQUIRED_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Controlled input",
    "## Evaluation cases",
    "## Source record coverage",
    "## Descriptive observations",
    "## Same-sample internal baseline context",
    "## Interpretation boundaries",
    "## Required next audit",
    "## Closed claims",
)
_APPROVED_REPORT_FILES: Final[tuple[str, ...]] = (
    "bounded_ler_single_point_report.md",
    "final_bounded_report_draft.md",
    "measured_comparison_report_draft.md",
    "repository_performance_report_draft.md",
)
_FORBIDDEN_UNQUALIFIED: Final[tuple[str, ...]] = (
    "benchmark_result",
    "performance_result",
    "improvement",
    "regression",
    "faster",
    "slower",
    "lower",
    "higher",
    "superior",
    "inferior",
    "statistically significant",
    "matches paper",
    "disagrees with paper",
    "raw_stdout",
    "raw_stderr",
    "artifact_hash",
    "hostname",
    "username",
    "process_id",
    "environment_variables",
    "timestamp",
)


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _read_source_summary() -> dict[str, Any]:
    path = Path(SOURCE_ARTIFACT_PATH)
    if not path.is_file():
        raise FileNotFoundError(SOURCE_ARTIFACT_PATH)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("B79 source artifact must contain one JSON object")
    validate_b79_source_summary(value)
    return value


def validate_b79_source_summary(source: dict[str, Any]) -> None:
    """Validate the fixed B79 summary source before report generation."""

    for key, value in _SOURCE_REQUIRED_FIELDS.items():
        _require(source.get(key), value, f"B79 source {key}")
    _require(source.get("paper_comparison_policy"), PAPER_COMPARISON_POLICY, "paper policy")
    _require(source.get("report_policy"), "no_report_generation_b80_required", "report policy")
    _require(source.get("claim_scope"), "no_repository_performance_or_generalization_claim", "claim scope")
    _require(source.get("repository_internal_only"), True, "repository scope")
    if not isinstance(source.get("case_summary_records"), list) or len(source["case_summary_records"]) != 2:
        raise ValueError("B79 source case summaries are not supported")
    if not isinstance(source.get("descriptive_summary_records"), list) or not source["descriptive_summary_records"]:
        raise ValueError("B79 source descriptive records are not supported")
    guards = source.get("non_claim_guards")
    if not isinstance(guards, dict) or any(value is not False for value in guards.values()):
        raise ValueError("B79 source opened unsupported claim guard")


def _case_lines(source: dict[str, Any]) -> str:
    lines: list[str] = []
    for case in source["evaluation_cases"]:
        lines.append(
            "- "
            f"{case['case_id']}: "
            f"p={case['physical_error_rate']}, "
            f"d={case['distance']}, "
            f"rounds={case['rounds']}, "
            f"shots={case['shots']}, "
            f"seed={case['seed']}, "
            f"threshold={case['threshold']} "
            "(condition metadata only)"
        )
    return "\n".join(lines)


def _coverage_lines(source: dict[str, Any]) -> str:
    counts = source["source_record_counts"]
    return "\n".join(
        [
            f"- raw case execution record count: {counts['raw_case_execution_records']}",
            f"- bounded model metric record count: {counts['bounded_model_metric_records']}",
            "- same-sample baseline metric record count: "
            f"{counts['bounded_same_sample_baseline_metric_records']}",
            f"- paired metadata record count: {counts['paired_count_metadata_records']}",
            "- Coverage entries are repository-internal facts, not performance conclusions.",
        ]
    )


def _descriptive_lines(source: dict[str, Any]) -> str:
    lines: list[str] = []
    for record in source["descriptive_summary_records"]:
        lines.append(
            "- descriptive-only/no-claim: "
            f"{record['case_id']} / {record['source_record_group']} / "
            f"{record['source_field_name']} / "
            f"value_count={record['value_count']}, "
            f"observed_values_count={record['observed_values_count']}, "
            f"arithmetic_mean={record['arithmetic_mean']}, "
            f"minimum={record['minimum']}, "
            f"maximum={record['maximum']}, "
            f"sum={record['sum']}"
        )
    return "\n".join(lines)


def build_controlled_repository_performance_report_text() -> str:
    """Build the controlled B80 Markdown report draft from B79 only."""

    source = _read_source_summary()
    text = f"""
{_TITLE}

## Scope

This draft is a repository-internal descriptive report based only on the B79
controlled summary artifact. It makes no repository performance claim, no paper comparison, and no paper reproduction claim.

## Controlled input

- {SOURCE_ARTIFACT_PATH}

## Evaluation cases

{_case_lines(source)}

## Source record coverage

{_coverage_lines(source)}

## Descriptive observations

The entries below are controlled repository-internal descriptive observations.
Each entry is descriptive-only/no-claim.

{_descriptive_lines(source)}

## Same-sample internal baseline context

Model and same-sample baseline descriptive records are both present under the
approved repository-internal same-sample descriptive context. This draft does
not state which path is better or worse, does not compute ratios or differences,
and does not use paper values.

## Interpretation boundaries

This draft does not establish a repository performance claim. It does not
establish a repository generalization claim. Paper comparison remains closed.
Paper reproduction remains closed. This draft does not claim speedup or a
latency conclusion. It does not establish a better or worse conclusion. It does not establish statistical significance.

## Required next audit

Audit-058 is required before this report can be treated as a
claim-language-audited repository performance report draft.

## Closed claims

Metric-level interpretation remains closed until Audit-058 and any later
approved reporting protocol.
"""
    normalized = dedent(text).strip() + "\n"
    validate_controlled_repository_performance_report_text(normalized)
    return normalized


def validate_controlled_repository_performance_report_text(text: str) -> None:
    """Validate controlled B80 Markdown report text."""

    if not text.endswith("\n"):
        raise ValueError("report must end with a newline")
    if _TITLE not in text:
        raise ValueError("report title is missing")
    for section in _REQUIRED_SECTIONS:
        if section not in text:
            raise ValueError(f"missing report section: {section}")
    _require(text.count(SOURCE_ARTIFACT_PATH), 1, "controlled input count")
    if "artifacts/repository_performance/controlled_repository_performance_evaluation.json" in text:
        raise ValueError("B80 report must not reference the B78 source path")
    for case_id in (
        "repo_perf_d3_p001_shots128_seed0",
        "repo_perf_d3_p003_shots128_seed1",
    ):
        if case_id not in text:
            raise ValueError("report missing approved case id")
    if "| " in text or "\n|" in text:
        raise ValueError("Markdown tables are not supported")
    lowered = text.lower()
    for forbidden in _FORBIDDEN_UNQUALIFIED:
        if forbidden in lowered:
            raise ValueError(f"forbidden report text: {forbidden}")
    required_closed = (
        "no repository performance claim",
        "no paper comparison",
        "no paper reproduction claim",
        "does not claim speedup",
        "latency conclusion",
        "better or worse conclusion",
        "does not establish statistical significance",
        "Audit-058",
    )
    for phrase in required_closed:
        if phrase not in text:
            raise ValueError(f"missing closed statement: {phrase}")


def write_controlled_repository_performance_report() -> Path:
    """Write the controlled B80 Markdown report draft to the fixed path."""

    output = Path(ARTIFACT_PATH)
    text = build_controlled_repository_performance_report_text()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    validate_controlled_repository_performance_report_text(
        output.read_text(encoding="utf-8")
    )
    return output


__all__ = [
    "build_controlled_repository_performance_report_text",
    "validate_b79_source_summary",
    "validate_controlled_repository_performance_report_text",
    "write_controlled_repository_performance_report",
]
