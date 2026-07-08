"""Controlled B75 measured-comparison report draft writer."""

from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent
from typing import Any, Final

from cascade_decoding.evaluation.measured_comparison_report_policy import (
    ARTIFACT_PATH,
    CLAIM_POLICY,
    COMPARISON_POLICY,
    FUTURE_AUDIT_POLICY,
    REPRODUCTION_POLICY,
    RESULT_LANGUAGE_SCOPE,
    SOURCE_ARTIFACT_PATH,
    build_measured_comparison_report_policy,
)


_TITLE: Final[str] = "# Controlled measured-comparison report draft"
_REQUIRED_SECTIONS: Final[tuple[str, ...]] = (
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
_FORBIDDEN_TERMS: Final[tuple[str, ...]] = (
    "elapsed_time_ns",
    "logical_error_rate",
    "ler" + "_e" + "s" + "timate",
    "wilson",
    "paired_count",
    "total_speedup_factor",
    "lambda",
    "benchmark_result",
    "performance_result",
    "raw_stdout",
    "raw_stderr",
    "artifact_hash",
    "hostname",
    "username",
    "process_id",
    "environment_variables",
    "timestamp",
)
_PAPER_CONTEXTS: Final[tuple[tuple[str, str], ...]] = (
    ("chamberland_ai_predecoders_2026", "Table VIII"),
    ("chamberland_ai_predecoders_2026", "Table X"),
    ("gu_scalable_neural_decoders_2026", "Figure 3"),
    ("gu_scalable_neural_decoders_2026", "Abstract"),
)
_FUTURE_WORK: Final[tuple[str, ...]] = (
    "aligned or explicitly mapped code family",
    "aligned or explicitly mapped noise model",
    "aligned physical error-rate grid",
    "aligned code-distance grid",
    "aligned round definition",
    "aligned shot or sample definition",
    "aligned decoder-stack definition",
    "approved hardware/precision protocol",
    "aligned timing definition",
    "aligned metric definition",
    "aligned statistical confidence protocol",
    "approved reproduction protocol",
    "final claim-language audit",
)


def _read_matrix() -> dict[str, Any]:
    value = json.loads(Path(SOURCE_ARTIFACT_PATH).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("B75 source artifact must contain one object")
    return value


def _require_str(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{label} must be a non-empty string")
    return value


def _require_int(value: Any, label: str) -> int:
    if not isinstance(value, int):
        raise ValueError(f"{label} must be an integer")
    return value


def _require_float(value: Any, label: str) -> float:
    if not isinstance(value, float):
        raise ValueError(f"{label} must be a float")
    return value


def _matrix_summary(matrix: dict[str, Any]) -> dict[str, Any]:
    if matrix.get("comparison_policy") != "comparability_assessment_only_no_metric_comparison":
        raise ValueError("B75 requires the B74 no-metric-comparison policy")
    if matrix.get("future_use_policy") != "b75_measured_comparison_report_draft_input_only":
        raise ValueError("B75 source future-use policy is not supported")

    profile = matrix.get("repository_condition_profile")
    if not isinstance(profile, dict):
        raise ValueError("B75 source repository profile is missing")
    entries = matrix.get("matrix_entries")
    if not isinstance(entries, list) or len(entries) != 4:
        raise ValueError("B75 requires four B74 matrix entries")

    record_contexts: list[tuple[str, str]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("B75 matrix entry is not an object")
        if entry.get("direct_metric_comparison_allowed") is not False:
            raise ValueError("B75 source opened metric comparison")
        if entry.get("paper_reproduction_assessment_allowed") is not False:
            raise ValueError("B75 source opened paper-result recreation assessment")
        if (
            entry.get("comparability_status")
            != "not_directly_comparable_under_current_bounded_smoke_artifacts"
        ):
            raise ValueError("B75 source comparability status is not supported")
        record_contexts.append(
            (
                _require_str(entry.get("paper_key"), "paper_key"),
                _require_str(entry.get("paper_source_locator"), "paper_source_locator"),
            )
        )

    if tuple(record_contexts) != _PAPER_CONTEXTS:
        raise ValueError("B75 source paper contexts are not supported")

    return {
        "physical_error_rate": _require_float(
            profile.get("physical_error_rate"), "physical_error_rate"
        ),
        "distance": _require_int(profile.get("distance"), "distance"),
        "rounds": _require_int(profile.get("rounds"), "rounds"),
        "shots": _require_int(profile.get("shots"), "shots"),
        "target_smoke": _require_str(profile.get("target_smoke"), "target_smoke"),
        "record_contexts": record_contexts,
    }


def build_controlled_measured_comparison_report_text() -> str:
    """Build the controlled B75 Markdown draft from B74 condition metadata."""

    policy = build_measured_comparison_report_policy()
    matrix = _read_matrix()
    summary = _matrix_summary(matrix)

    contexts = "\n".join(
        f"- {paper_key}, {locator}" for paper_key, locator in summary["record_contexts"]
    )
    future_work = "\n".join(f"- {item}" for item in _FUTURE_WORK)
    text = f"""
{_TITLE}

## Scope

This draft is limited to condition-alignment and non-comparability under current artifacts.
Metric-level repository-to-paper conclusions remain closed.

## Controlled inputs

- Controlled comparability matrix artifact: {SOURCE_ARTIFACT_PATH}
- Selected paper-reference records: record keys and source locators only
- Repository condition profile: condition metadata only

## Repository condition profile

- Profile: bounded smoke-scale pipeline
- Physical error rate: {summary["physical_error_rate"]}
- Distance: {summary["distance"]}
- Rounds: {summary["rounds"]}
- Shots: {summary["shots"]}
- Bounded target smoke: {summary["target_smoke"]}
- Measured values: not included

## Paper reference contexts

{contexts}

Paper outcome values are not included.

## Comparability matrix summary

All four matrix entries have:

- direct_metric_comparison_allowed = false
- paper_reproduction_assessment_allowed = false
- comparability_status = not_directly_comparable_under_current_bounded_smoke_artifacts

## Primary blockers

- task scale
- code distance grid
- physical error-rate setting
- shot or sample count
- hardware context
- precision context
- timing definition
- metric definition
- decoder-stack definition
- statistical treatment
- repository result scope

## Allowed current conclusion

The current controlled artifacts support only a condition-alignment summary and
a non-comparability statement. A future protocol required for metric-level
comparison remains outside this draft.

## Required future work before metric-level comparison

{future_work}

## Closed claims

This draft does not make metric-level repository-to-paper conclusions or
paper-result recreation statements. paper-result recreation is not assessed.

Policy tags:

- result_language_scope = {policy.result_language_scope}
- comparison_policy = {policy.comparison_policy}
- reproduction_policy = {policy.reproduction_policy}
- claim_policy = {policy.claim_policy}
- future_audit_policy = {policy.future_audit_policy}
"""
    text = f"{dedent(text).strip()}\n"
    validate_controlled_measured_comparison_report_text(text)
    return text


def validate_controlled_measured_comparison_report_text(text: str) -> None:
    """Validate the controlled Markdown draft before writing."""

    if not text.endswith("\n"):
        raise ValueError("B75 report must end with a final newline")
    if not text.startswith(_TITLE):
        raise ValueError("B75 report title is not supported")
    for section in _REQUIRED_SECTIONS:
        if section not in text:
            raise ValueError(f"{section} is missing")
    for paper_key, locator in _PAPER_CONTEXTS:
        if f"{paper_key}, {locator}" not in text:
            raise ValueError("B75 paper context is missing")
    required_phrases = (
        "condition-alignment summary",
        "non-comparability under current artifacts",
        "future protocol required",
        "Metric-level repository-to-paper conclusions remain closed",
        "paper-result recreation is not assessed",
        "direct_metric_comparison_allowed = false",
        "paper_reproduction_assessment_allowed = false",
        "not_directly_comparable_under_current_bounded_smoke_artifacts",
    )
    for phrase in required_phrases:
        if phrase not in text:
            raise ValueError(f"B75 required phrase missing: {phrase}")

    if "|" in text:
        raise ValueError("B75 report must not contain generated tables")
    if "{" in text or "}" in text:
        raise ValueError("B75 report must not contain raw JSON")
    for forbidden in _FORBIDDEN_TERMS:
        if forbidden in text:
            raise ValueError(f"{forbidden} must not appear in B75 report")
    forbidden_claims = (
        "matches paper",
        "does not match paper",
        "agrees with paper",
        "disagrees with paper",
        "outperforms",
        "underperforms",
        "statistically significant",
    )
    lowered = text.lower()
    for forbidden in forbidden_claims:
        if forbidden in lowered:
            raise ValueError(f"B75 forbidden claim language present: {forbidden}")


def write_controlled_measured_comparison_report() -> Path:
    """Write the fixed B75 Markdown report artifact."""

    text = build_controlled_measured_comparison_report_text()
    path = Path(ARTIFACT_PATH)
    if path.parent != Path("artifacts/reports"):
        raise ValueError("B75 artifact parent is not supported")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    validate_controlled_measured_comparison_report_text(
        path.read_text(encoding="utf-8")
    )
    return path


__all__ = [
    "build_controlled_measured_comparison_report_text",
    "validate_controlled_measured_comparison_report_text",
    "write_controlled_measured_comparison_report",
]
