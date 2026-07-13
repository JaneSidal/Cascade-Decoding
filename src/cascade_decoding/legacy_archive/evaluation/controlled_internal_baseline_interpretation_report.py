"""Controlled B85 internal baseline interpretation report draft writer."""

from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent
from typing import Any, Final

from cascade_decoding.evaluation.controlled_internal_baseline_interpretation import (
    validate_controlled_internal_baseline_interpretation_artifact,
)
from cascade_decoding.evaluation.internal_baseline_interpretation_report_policy import (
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
    expected_internal_baseline_interpretation_report_policy_metadata,
)


_TITLE: Final[str] = "# Controlled internal baseline interpretation report draft"
_REQUIRED_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Controlled input",
    "## Evaluation cases",
    "## Repository-internal descriptive interpretation",
    "## Same-sample baseline context",
    "## Interpretation boundaries",
    "## Required next audit",
    "## Closed claims",
)
_FORBIDDEN_REPORT_REFERENCES: Final[tuple[str, ...]] = (
    "artifacts/repository_performance/controlled_repository_performance_evaluation.json",
    "artifacts/paper_references/controlled_paper_reference_extraction.json",
    "artifacts/comparability/controlled_comparability_matrix.json",
    "artifacts/reports/measured_comparison_report_draft.md",
)
_FORBIDDEN_ACTIVE_TEXT: Final[tuple[str, ...]] = (
    "outperforms",
    "is faster",
    "is slower",
    "performance improved",
    "performance regressed",
    "benchmark result established",
    "statistically significant",
    "paper comparison succeeded",
    "paper reproduction succeeded",
)


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _read_source_artifact() -> dict[str, Any]:
    path = Path(SOURCE_ARTIFACT_PATH)
    if not path.is_file():
        raise FileNotFoundError(SOURCE_ARTIFACT_PATH)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("B84 source artifact must contain one JSON object")
    validate_b84_source_artifact(value)
    return value


def validate_b84_source_artifact(source: dict[str, Any]) -> None:
    """Validate the fixed B84 interpretation source before report generation."""

    required = {
        "schema_version": "controlled_internal_baseline_interpretation_v0",
        "artifact_policy": "controlled_b84_internal_baseline_interpretation_artifact",
        "source_approval_policy": "controlled_b83_internal_baseline_interpretation_approval_gate",
        "source_artifact_policy": "use_existing_b79_summary_and_b82_presentation_artifacts_only",
        "interpretation_scope": "same_sample_repository_internal_descriptive_interpretation_only",
        "result_language_scope": "descriptive_only_no_claim",
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "repository_internal_only": True,
    }
    for key, value in required.items():
        _require(source.get(key), value, f"B84 source {key}")
    validate_controlled_internal_baseline_interpretation_artifact(source)
    records = source.get("case_interpretation_records")
    if not isinstance(records, list) or len(records) != 2:
        raise ValueError("B84 case records are not supported")
    differences = source.get("descriptive_difference_records")
    if not isinstance(differences, list) or not differences:
        raise ValueError("B84 descriptive difference records are not supported")
    guards = source.get("non_claim_guards")
    if not isinstance(guards, dict) or any(value is not False for value in guards.values()):
        raise ValueError("B84 source opened unsupported claim guard")


def _case_lines(source: dict[str, Any]) -> str:
    lines: list[str] = []
    for record in source["case_interpretation_records"]:
        lines.append(
            "- "
            f"{record['case_id']}: "
            f"p={record['physical_error_rate']}, "
            f"d={record['distance']}, "
            f"rounds={record['rounds']}, "
            f"shots={record['shots']}, "
            f"seed={record['seed']}, "
            f"threshold={record['threshold']}; "
            "model records exist, same-sample baseline records exist, "
            "paired context exists, descriptive difference records exist."
        )
    return "\n".join(lines)


def _difference_lines(source: dict[str, Any]) -> str:
    lines: list[str] = []
    for record in source["descriptive_difference_records"]:
        lines.append(
            "- descriptive-only/no-claim: "
            f"{record['case_id']} / {record['source_field_name']} / "
            "model minus same-sample baseline arithmetic difference="
            f"{record['arithmetic_difference_model_minus_same_sample_baseline']}"
        )
    return "\n".join(lines)


def build_controlled_internal_baseline_interpretation_report_text() -> str:
    """Build the controlled B85 Markdown report draft from B84 only."""

    source = _read_source_artifact()
    policy = expected_internal_baseline_interpretation_report_policy_metadata()
    text = f"""
{_TITLE}

## Scope

schema_version: {SCHEMA_VERSION}
artifact_policy: {ARTIFACT_POLICY}
source_policy: {SOURCE_POLICY}
result_language_scope: {RESULT_LANGUAGE_SCOPE}
report_scope: {REPORT_SCOPE}
comparison_scope: {COMPARISON_SCOPE}
paper_comparison_policy: {PAPER_COMPARISON_POLICY}
interpretation_policy: {INTERPRETATION_POLICY}

This draft is repository-internal and descriptive-only/no-claim. It is based
only on the controlled B84 internal baseline interpretation artifact.

## Controlled input

- {SOURCE_ARTIFACT_PATH}

## Evaluation cases

{_case_lines(source)}

## Repository-internal descriptive interpretation

The entries below are descriptive-only/no-claim values copied from the B84
repository-internal interpretation artifact. They are not repository performance
claims and they are not model-vs-baseline better/worse claims.

{_difference_lines(source)}

## Same-sample baseline context

The B84 artifact records that model records exist, same-sample baseline records
exist, paired context exists, and descriptive difference records exist. This
report keeps that context repository-internal and descriptive-only/no-claim.

## Interpretation boundaries

Paper comparison closed. Paper reproduction closed. No repository performance claim is established.
No model-vs-baseline better/worse claim is established.
No statistical significance claim is established.
No improvement, regression, speedup, latency advantage, throughput advantage,
benchmark superiority, or LER direction claim is established.

## Required next audit

Audit-063 is required before this report can be treated as a claim-language
audited internal baseline interpretation report draft.

## Closed claims

Closed: repository performance claim. Closed: model-vs-baseline better/worse
claim. Closed: statistical significance claim. Closed: paper comparison.
Closed: paper reproduction.
"""
    normalized = dedent(text).strip() + "\n"
    validate_controlled_internal_baseline_interpretation_report_text(normalized)
    if policy["source_artifact_path"] != SOURCE_ARTIFACT_PATH:
        raise ValueError("B85 report policy source path changed")
    return normalized


def validate_controlled_internal_baseline_interpretation_report_text(text: str) -> None:
    """Validate controlled B85 Markdown report text."""

    if not text.endswith("\n"):
        raise ValueError("report must end with a newline")
    if _TITLE not in text:
        raise ValueError("report title is missing")
    for section in _REQUIRED_SECTIONS:
        if section not in text:
            raise ValueError(f"missing report section: {section}")
    _require(text.count(SOURCE_ARTIFACT_PATH), 1, "controlled input count")
    for forbidden in _FORBIDDEN_REPORT_REFERENCES:
        if forbidden in text:
            raise ValueError(f"forbidden report reference: {forbidden}")
    for case_id in (
        "repo_perf_d3_p001_shots128_seed0",
        "repo_perf_d3_p003_shots128_seed1",
    ):
        if case_id not in text:
            raise ValueError("report missing approved case id")
    required_phrases = (
        "descriptive-only/no-claim",
        "repository-internal",
        "paper comparison closed",
        "paper reproduction closed",
        "no repository performance claim",
        "no model-vs-baseline better/worse claim",
        "no statistical significance claim",
        "model records exist",
        "same-sample baseline records exist",
        "paired context exists",
        "descriptive difference records exist",
        "audit-063",
    )
    lowered = text.lower()
    for phrase in required_phrases:
        if phrase not in lowered:
            raise ValueError(f"missing required phrase: {phrase}")
    for forbidden in _FORBIDDEN_ACTIVE_TEXT:
        if forbidden in lowered:
            raise ValueError(f"forbidden active report text: {forbidden}")
    if "outperforms baseline" in lowered or "baseline outperforms" in lowered:
        raise ValueError("forbidden outperformance report text")


def write_controlled_internal_baseline_interpretation_report() -> Path:
    """Write the controlled B85 Markdown report draft to the fixed path."""

    output = Path(ARTIFACT_PATH)
    text = build_controlled_internal_baseline_interpretation_report_text()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    validate_controlled_internal_baseline_interpretation_report_text(
        output.read_text(encoding="utf-8")
    )
    return output


__all__ = [
    "build_controlled_internal_baseline_interpretation_report_text",
    "validate_b84_source_artifact",
    "validate_controlled_internal_baseline_interpretation_report_text",
    "write_controlled_internal_baseline_interpretation_report",
]
