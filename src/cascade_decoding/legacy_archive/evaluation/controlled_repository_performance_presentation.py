"""Controlled B82 repository performance presentation artifact writer."""

from __future__ import annotations

import csv
from html import escape
import io
import json
from pathlib import Path
from textwrap import dedent
from typing import Any, Final

from cascade_decoding.evaluation.repository_performance_presentation_policy import (
    COMPARISON_SCOPE,
    INTERPRETATION_POLICY,
    NOTE_ARTIFACT_PATH,
    NOTE_ARTIFACT_POLICY,
    PAPER_COMPARISON_POLICY,
    PLOT_ARTIFACT_PATH,
    PLOT_ARTIFACT_POLICY,
    PRESENTATION_SCOPE,
    RESULT_LANGUAGE_SCOPE,
    SOURCE_ARTIFACT_PATH,
    SOURCE_POLICY,
    TABLE_ARTIFACT_PATH,
    TABLE_ARTIFACT_POLICY,
    expected_presentation_policy_metadata,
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
_CSV_HEADER: Final[tuple[str, ...]] = (
    "artifact_policy",
    "case_id",
    "source_record_group",
    "source_field_name",
    "run_role_filter",
    "value_count",
    "observed_values_count",
    "arithmetic_mean",
    "minimum",
    "maximum",
    "sum",
    "summary_interpretation",
)
_SKIPPED_PRESENTATION_FIELDS: Final[set[str]] = {"elapsed_time_ns"}
_FORBIDDEN_UNQUALIFIED: Final[tuple[str, ...]] = (
    "benchmark_result",
    "performance_result",
    "improvement",
    "regression",
    "faster",
    "slower",
    "superior",
    "inferior",
    "statistically significant",
    "matches paper",
    "disagrees with paper",
    "reproduces",
    "raw_stdout",
    "raw_stderr",
    "artifact_hash",
    "hostname",
    "username",
    "process_id",
    "environment_variables",
)
_NOTE_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled repository performance presentation note",
    "## Scope",
    "## Controlled input",
    "## Presentation artifacts",
    "## Interpretation boundaries",
    "## Required next audit",
    "## Closed claims",
)
_APPROVED_TABLE_FILES: Final[tuple[str, ...]] = (
    "bounded_ler_single_point_table.csv",
    "repository_performance_descriptive_table.csv",
)
_APPROVED_PLOT_FILES: Final[tuple[str, ...]] = (
    "bounded_ler_single_point_plot.svg",
    "repository_performance_descriptive_plot.svg",
)
_APPROVED_REPORT_FILES: Final[tuple[str, ...]] = (
    "bounded_ler_single_point_report.md",
    "final_bounded_report_draft.md",
    "measured_comparison_report_draft.md",
    "repository_performance_presentation_note.md",
    "repository_performance_report_draft.md",
)


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def validate_b79_source_summary(source: dict[str, Any]) -> None:
    """Validate the fixed B79 source before B82 presentation generation."""

    for key, value in _SOURCE_REQUIRED_FIELDS.items():
        _require(source.get(key), value, f"B79 source {key}")
    _require(source.get("paper_comparison_policy"), PAPER_COMPARISON_POLICY, "paper policy")
    _require(source.get("report_policy"), "no_report_generation_b80_required", "report policy")
    _require(source.get("claim_scope"), "no_repository_performance_or_generalization_claim", "claim scope")
    _require(source.get("repository_internal_only"), True, "repository scope")
    if not isinstance(source.get("case_summary_records"), list) or len(source["case_summary_records"]) != 2:
        raise ValueError("B79 case summaries are not supported")
    records = source.get("descriptive_summary_records")
    if not isinstance(records, list) or not records:
        raise ValueError("B79 descriptive records are not supported")
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("B79 descriptive record must be an object")
        _require(record.get("record_type"), "repository_performance_descriptive_summary_record", "record type")
        _require(record.get("summary_interpretation"), "descriptive_only_no_claim", "record interpretation")
        for field in _CSV_HEADER[1:-1]:
            if field not in record:
                raise ValueError(f"B79 descriptive record missing {field}")
    guards = source.get("non_claim_guards")
    if not isinstance(guards, dict) or any(value is not False for value in guards.values()):
        raise ValueError("B79 source opened unsupported claim guard")


def _read_source_summary() -> dict[str, Any]:
    path = Path(SOURCE_ARTIFACT_PATH)
    if not path.is_file():
        raise FileNotFoundError(SOURCE_ARTIFACT_PATH)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("B79 source artifact must contain one JSON object")
    validate_b79_source_summary(value)
    return value


def _format_value(value: Any) -> str:
    if isinstance(value, float):
        return repr(value)
    return str(value)


def _presentation_records(source: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        record
        for record in source["descriptive_summary_records"]
        if record["source_field_name"] not in _SKIPPED_PRESENTATION_FIELDS
    ]


def _csv_rows(source: dict[str, Any]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for record in _presentation_records(source):
        rows.append(
            {
                "artifact_policy": TABLE_ARTIFACT_POLICY,
                "case_id": str(record["case_id"]),
                "source_record_group": str(record["source_record_group"]),
                "source_field_name": str(record["source_field_name"]),
                "run_role_filter": str(record["run_role_filter"]),
                "value_count": _format_value(record["value_count"]),
                "observed_values_count": _format_value(record["observed_values_count"]),
                "arithmetic_mean": _format_value(record["arithmetic_mean"]),
                "minimum": _format_value(record["minimum"]),
                "maximum": _format_value(record["maximum"]),
                "sum": _format_value(record["sum"]),
                "summary_interpretation": "descriptive_only_no_claim",
            }
        )
    if not rows:
        raise ValueError("B79 has no supported presentation records")
    return rows


def build_repository_performance_descriptive_table_text() -> str:
    """Build the fixed B82 CSV table text from B79 only."""

    source = _read_source_summary()
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(_CSV_HEADER), lineterminator="\n")
    writer.writeheader()
    writer.writerows(_csv_rows(source))
    text = buffer.getvalue()
    validate_repository_performance_descriptive_table_text(text)
    return text


def _selected_plot_records(source: dict[str, Any]) -> list[dict[str, Any]]:
    records = [
        record
        for record in _presentation_records(source)
        if record.get("source_field_name") == "num_failures"
    ]
    if not records:
        records = _presentation_records(source)[:2]
    return records[:4]


def build_repository_performance_descriptive_plot_text() -> str:
    """Build the fixed B82 SVG plot text from B79 only."""

    source = _read_source_summary()
    records = _selected_plot_records(source)
    values = [float(record["arithmetic_mean"]) for record in records]
    max_value = max(values) if values else 1.0
    scale = 180.0 / max(max_value, 1.0)
    width = 760
    height = 120 + 56 * len(records)
    bars: list[str] = []
    for index, record in enumerate(records):
        y = 82 + 56 * index
        bar_width = max(1.0, float(record["arithmetic_mean"]) * scale)
        label = escape(f"{record['case_id']} {record['source_record_group']} {record['source_field_name']}")
        bars.append(
            f'<g class="descriptive-entry" data-case-id="{escape(str(record["case_id"]))}" '
            f'data-source-record-group="{escape(str(record["source_record_group"]))}" '
            f'data-source-field-name="{escape(str(record["source_field_name"]))}" '
            f'data-summary-interpretation="descriptive_only_no_claim">'
            f'<text x="24" y="{y}" font-size="12">{label}</text>'
            f'<rect x="360" y="{y - 14}" width="{bar_width:.6f}" height="18" fill="#4f7cac" />'
            f'<text x="552" y="{y}" font-size="12">descriptive-only/no-claim</text>'
            "</g>"
        )
    body = "\n".join(bars)
    text = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Repository performance descriptive plot">
<title>Repository performance descriptive plot</title>
<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff" />
<text x="24" y="32" font-size="18" font-weight="700">Repository performance descriptive plot</text>
<text x="24" y="56" font-size="13">descriptive-only/no-claim</text>
{body}
</svg>
"""
    validate_repository_performance_descriptive_plot_text(text)
    return text


def build_repository_performance_presentation_note_text() -> str:
    """Build the fixed B82 Markdown note text."""

    text = f"""
# Controlled repository performance presentation note

## Scope

This note describes repository-internal descriptive presentation artifacts only.
It makes no repository performance claim, no model-vs-baseline better/worse
claim, no paper comparison, no paper reproduction, and no statistical
significance claim.

## Controlled input

- {SOURCE_ARTIFACT_PATH}

## Presentation artifacts

- {TABLE_ARTIFACT_PATH}
- {PLOT_ARTIFACT_PATH}

## Interpretation boundaries

The presentation artifacts are descriptive-only/no-claim outputs derived from
B79. Metric-level interpretation remains closed. Paper comparison remains
closed. Paper reproduction remains closed. This note does not claim speedup,
latency, throughput, or statistical significance.

## Required next audit

Audit-060 -- controlled repository performance presentation artifacts audit

## Closed claims

Repository performance claims remain closed. Model-vs-baseline better/worse
claims remain closed. Paper comparison remains closed. Paper reproduction
remains closed.
"""
    normalized = dedent(text).strip() + "\n"
    validate_repository_performance_presentation_note_text(normalized)
    return normalized


def validate_repository_performance_descriptive_table_text(text: str) -> None:
    """Validate fixed B82 CSV table text."""

    if not text.endswith("\n"):
        raise ValueError("CSV table must end with a newline")
    rows = list(csv.DictReader(io.StringIO(text)))
    if not rows:
        raise ValueError("CSV table must contain data rows")
    if list(rows[0]) != list(_CSV_HEADER):
        raise ValueError("CSV header is not supported")
    for row in rows:
        _require(row["artifact_policy"], TABLE_ARTIFACT_POLICY, "table policy")
        _require(row["summary_interpretation"], "descriptive_only_no_claim", "table interpretation")
    _validate_common_text(text, allow_closed=False)


def validate_repository_performance_descriptive_plot_text(text: str) -> None:
    """Validate fixed B82 SVG plot text."""

    if not text.endswith("\n"):
        raise ValueError("SVG plot must end with a newline")
    if "<svg" not in text or "</svg>" not in text:
        raise ValueError("SVG plot is not supported")
    if "Repository performance descriptive plot" not in text:
        raise ValueError("SVG title is missing")
    if "descriptive-only/no-claim" not in text:
        raise ValueError("SVG no-claim label is missing")
    for forbidden in ("<script", "href=", "base64", "javascript"):
        if forbidden in text.lower():
            raise ValueError("SVG contains unsupported external content")
    _validate_common_text(text, allow_closed=False)


def validate_repository_performance_presentation_note_text(text: str) -> None:
    """Validate fixed B82 Markdown presentation note text."""

    if not text.endswith("\n"):
        raise ValueError("presentation note must end with a newline")
    for section in _NOTE_SECTIONS:
        if section not in text:
            raise ValueError(f"missing note section: {section}")
    _require(text.count(SOURCE_ARTIFACT_PATH), 1, "note source count")
    if "artifacts/repository_performance/controlled_repository_performance_evaluation.json" in text:
        raise ValueError("B82 note must not reference the B78 source path")
    _require(text.count(TABLE_ARTIFACT_PATH), 1, "note table count")
    _require(text.count(PLOT_ARTIFACT_PATH), 1, "note plot count")
    if "| " in text or "\n|" in text:
        raise ValueError("Markdown tables are not supported")
    for phrase in (
        "no repository performance claim",
        "no model-vs-baseline better/worse",
        "no paper comparison",
        "no paper reproduction",
        "no statistical",
        "Audit-060",
    ):
        if phrase not in text:
            raise ValueError(f"missing closed statement: {phrase}")
    _validate_common_text(text, allow_closed=True)


def _validate_common_text(text: str, *, allow_closed: bool) -> None:
    lowered = text.lower()
    for forbidden in _FORBIDDEN_UNQUALIFIED:
        if forbidden in lowered:
            raise ValueError(f"forbidden presentation text: {forbidden}")
    if not allow_closed:
        for forbidden in (
            "paper comparison",
            "paper reproduction",
            "better",
            "worse",
            "lower",
            "higher",
            "latency",
            "throughput",
            "speedup",
        ):
            if forbidden in lowered:
                raise ValueError(f"forbidden presentation label: {forbidden}")
    if "raw_stdout" in text or "raw_stderr" in text or "{" in text:
        raise ValueError("raw structured content is not supported")


def build_controlled_repository_performance_presentation_artifacts() -> dict[str, str]:
    """Build all fixed B82 presentation artifact texts from B79 only."""

    metadata = expected_presentation_policy_metadata()
    return {
        "table_path": metadata["table_artifact_path"],
        "plot_path": metadata["plot_artifact_path"],
        "note_path": metadata["note_artifact_path"],
        "table_text": build_repository_performance_descriptive_table_text(),
        "plot_text": build_repository_performance_descriptive_plot_text(),
        "note_text": build_repository_performance_presentation_note_text(),
        "source_path": metadata["source_artifact_path"],
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "presentation_scope": PRESENTATION_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "interpretation_policy": INTERPRETATION_POLICY,
        "table_artifact_policy": TABLE_ARTIFACT_POLICY,
        "plot_artifact_policy": PLOT_ARTIFACT_POLICY,
        "note_artifact_policy": NOTE_ARTIFACT_POLICY,
    }


def write_controlled_repository_performance_presentation_artifacts() -> dict[str, str]:
    """Write exactly the three fixed B82 presentation artifacts."""

    built = build_controlled_repository_performance_presentation_artifacts()
    outputs = (
        (Path(TABLE_ARTIFACT_PATH), built["table_text"], validate_repository_performance_descriptive_table_text),
        (Path(PLOT_ARTIFACT_PATH), built["plot_text"], validate_repository_performance_descriptive_plot_text),
        (Path(NOTE_ARTIFACT_PATH), built["note_text"], validate_repository_performance_presentation_note_text),
    )
    for path, text, validator in outputs:
        path.parent.mkdir(parents=True, exist_ok=True)
        validator(text)
        path.write_text(text, encoding="utf-8")
        validator(path.read_text(encoding="utf-8"))
    _validate_output_directories()
    return {
        "table_path": TABLE_ARTIFACT_PATH,
        "plot_path": PLOT_ARTIFACT_PATH,
        "note_path": NOTE_ARTIFACT_PATH,
    }


def _validate_output_directories() -> None:
    table_files = sorted(path.name for path in Path("artifacts/tables").iterdir() if path.is_file())
    plot_files = sorted(path.name for path in Path("artifacts/plots").iterdir() if path.is_file())
    report_files = sorted(path.name for path in Path("artifacts/reports").iterdir() if path.is_file())
    _require(table_files, sorted(_APPROVED_TABLE_FILES), "table files")
    _require(plot_files, sorted(_APPROVED_PLOT_FILES), "plot files")
    _require(report_files, sorted(_APPROVED_REPORT_FILES), "report files")


__all__ = [
    "build_controlled_repository_performance_presentation_artifacts",
    "build_repository_performance_descriptive_plot_text",
    "build_repository_performance_descriptive_table_text",
    "build_repository_performance_presentation_note_text",
    "validate_b79_source_summary",
    "validate_repository_performance_descriptive_plot_text",
    "validate_repository_performance_descriptive_table_text",
    "validate_repository_performance_presentation_note_text",
    "write_controlled_repository_performance_presentation_artifacts",
]
