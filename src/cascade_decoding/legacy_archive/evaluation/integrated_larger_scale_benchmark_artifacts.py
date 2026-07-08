"""Integrated B89I larger-scale benchmark summary/report/presentation artifacts."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from html import escape
import json
import math
from pathlib import Path
from statistics import mean
from typing import Any, Final


SOURCE_EXECUTION_ARTIFACT_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json"
)
SUMMARY_ARTIFACT_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json"
)
REPORT_ARTIFACT_PATH: Final[str] = "artifacts/reports/larger_scale_benchmark_report_draft.md"
TABLE_ARTIFACT_PATH: Final[str] = "artifacts/tables/larger_scale_benchmark_descriptive_table.csv"
PLOT_ARTIFACT_PATH: Final[str] = "artifacts/plots/larger_scale_benchmark_descriptive_plot.svg"
NOTE_ARTIFACT_PATH: Final[str] = "artifacts/reports/larger_scale_benchmark_presentation_note.md"
SCHEMA_VERSION: Final[str] = "integrated_larger_scale_benchmark_summary_v0"
ARTIFACT_POLICY: Final[str] = "integrated_b89i_larger_scale_benchmark_summary_report_presentation"
SOURCE_EXECUTION_POLICY: Final[str] = "controlled_b88_larger_scale_benchmark_execution"
SOURCE_EXECUTION_COMMIT: Final[str] = "37d424d38e761f7cb93da88a74918e75c106c41b"
SOURCE_APPROVAL_POLICY: Final[str] = "controlled_b87_larger_scale_benchmark_approval_gate"
SOURCE_APPROVAL_COMMIT: Final[str] = "50e6385a2f8d79b1edb9311a091e467247bd40dc"
BENCHMARK_SCOPE: Final[str] = "repository_internal_larger_scale_descriptive_benchmark"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
SOURCE_RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
COMPARISON_SCOPE: Final[str] = "repository_internal_same_sample_descriptive_records_only"
PAPER_ARTIFACT_USAGE: Final[str] = "none"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
PAPER_REPRODUCTION_SCOPE: Final[str] = "closed"
REPOSITORY_INTERNAL_ONLY: Final[bool] = True
MEASURED_RUN_COUNT: Final[int] = 3
SOURCE_RECORD_COUNTS: Final[dict[str, int]] = {
    "raw_case_execution_records": 32,
    "bounded_model_metric_records": 24,
    "bounded_same_sample_baseline_metric_records": 24,
    "paired_count_metadata": 24,
}
EXPECTED_CASES: Final[tuple[str, ...]] = (
    "larger_perf_d3_p001_shots1000_seed0",
    "larger_perf_d3_p001_shots1000_seed1",
    "larger_perf_d3_p003_shots1000_seed0",
    "larger_perf_d3_p003_shots1000_seed1",
    "larger_perf_d5_p001_shots1000_seed0",
    "larger_perf_d5_p001_shots1000_seed1",
    "larger_perf_d5_p003_shots1000_seed0",
    "larger_perf_d5_p003_shots1000_seed1",
)
GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    SUMMARY_ARTIFACT_PATH,
    REPORT_ARTIFACT_PATH,
    TABLE_ARTIFACT_PATH,
    PLOT_ARTIFACT_PATH,
    NOTE_ARTIFACT_PATH,
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_generalization_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
)
CSV_HEADER: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "rounds",
    "physical_error_rate",
    "shots",
    "seed",
    "measured_run_count",
    "model_failure_count_mean",
    "model_failure_count_min",
    "model_failure_count_max",
    "baseline_failure_count_mean",
    "baseline_failure_count_min",
    "baseline_failure_count_max",
    "prediction_disagreement_count_mean",
    "prediction_disagreement_count_min",
    "prediction_disagreement_count_max",
    "elapsed_time_ns_mean",
    "elapsed_time_ns_min",
    "elapsed_time_ns_max",
    "result_language_scope",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled larger-scale benchmark integrated report draft",
    "## Scope",
    "## Controlled input",
    "## Execution inventory",
    "## Generated artifacts",
    "## Repository-internal descriptive summary",
    "## Same-sample baseline context",
    "## Interpretation boundaries",
    "## Required next audit",
    "## Closed claims",
)
NOTE_SECTIONS: Final[tuple[str, ...]] = (
    "# Larger-scale benchmark presentation note",
    "## Purpose",
    "## Inputs",
    "## Display artifacts",
    "## Safe presenter language",
    "## Unsafe presenter language",
    "## Next audit",
)
FORBIDDEN_ACTIVE_PHRASES: Final[tuple[str, ...]] = (
    "model outperforms baseline",
    "baseline outperforms model",
    "model is better",
    "baseline is better",
    "model is worse",
    "baseline is worse",
    "benchmark superiority",
    "performance improved",
    "performance regressed",
    "statistically significant result",
    "paper comparison result",
    "paper reproduction result",
    "reproduces paper",
    "matches paper",
    "disagrees with paper",
)


@dataclass(frozen=True)
class _SeriesSummary:
    arithmetic_mean: float
    minimum: int
    maximum: int


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _read_source_artifact() -> dict[str, Any]:
    path = Path(SOURCE_EXECUTION_ARTIFACT_PATH)
    if not path.is_file():
        raise FileNotFoundError(SOURCE_EXECUTION_ARTIFACT_PATH)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("B88 source artifact must contain one JSON object")
    _validate_b88_source_artifact(value)
    return value


def _validate_b88_source_artifact(source: dict[str, Any]) -> None:
    required = {
        "schema_version": "controlled_larger_scale_benchmark_evaluation_v0",
        "artifact_policy": SOURCE_EXECUTION_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "benchmark_scope": BENCHMARK_SCOPE,
        "result_language_scope": SOURCE_RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "paper_reproduction_scope": PAPER_REPRODUCTION_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
    }
    for key, expected in required.items():
        _require(source.get(key), expected, f"B88 source {key}")
    _require(source.get("repository_internal_only"), REPOSITORY_INTERNAL_ONLY, "B88 source scope")
    for group_name, expected_count in SOURCE_RECORD_COUNTS.items():
        records = source.get(group_name)
        if not isinstance(records, list) or len(records) != expected_count:
            raise ValueError(f"B88 source {group_name} count is not supported")
    cases = source.get("benchmark_cases")
    if not isinstance(cases, list) or [case.get("case_id") for case in cases] != list(EXPECTED_CASES):
        raise ValueError("B88 source benchmark cases are not supported")
    for case in cases:
        if case.get("distance") not in (3, 5):
            raise ValueError("unsupported distance")
        _require(case.get("rounds"), case.get("distance"), "rounds")
        if case.get("physical_error_rate") not in (0.001, 0.003):
            raise ValueError("unsupported physical error rate")
        _require(case.get("shots"), 1000, "shots")
        if case.get("seed") not in (0, 1):
            raise ValueError("unsupported seed")
        _require(case.get("threshold"), 0.5, "threshold")


def get_integrated_larger_scale_benchmark_artifact_policy() -> dict[str, Any]:
    """Return fixed B89I policy metadata without reading artifacts."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_execution_policy": SOURCE_EXECUTION_POLICY,
        "source_execution_commit": SOURCE_EXECUTION_COMMIT,
        "source_execution_artifact_path": SOURCE_EXECUTION_ARTIFACT_PATH,
        "benchmark_scope": BENCHMARK_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "paper_reproduction_scope": PAPER_REPRODUCTION_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
        "source_record_counts": dict(SOURCE_RECORD_COUNTS),
        "generated_artifact_paths": list(GENERATED_ARTIFACT_PATHS),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _records_for_case(records: list[dict[str, Any]], case_id: str) -> list[dict[str, Any]]:
    return [record for record in records if record.get("case_id") == case_id]


def _measured(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [record for record in records if record.get("run_role") == "measured"]


def _int_values(records: list[dict[str, Any]], field_name: str) -> list[int]:
    values: list[int] = []
    for record in records:
        value = record.get(field_name)
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{field_name} must be an integer")
        values.append(value)
    if len(values) != MEASURED_RUN_COUNT:
        raise ValueError(f"{field_name} measured count is not supported")
    return values


def _series_summary(values: list[int]) -> _SeriesSummary:
    return _SeriesSummary(float(mean(values)), min(values), max(values))


def _case_summary_record(source: dict[str, Any], case: dict[str, Any]) -> dict[str, Any]:
    case_id = str(case["case_id"])
    raw = _measured(_records_for_case(source["raw_case_execution_records"], case_id))
    model = _measured(_records_for_case(source["bounded_model_metric_records"], case_id))
    baseline = _measured(_records_for_case(source["bounded_same_sample_baseline_metric_records"], case_id))
    paired = _measured(_records_for_case(source["paired_count_metadata"], case_id))
    model_summary = _series_summary(_int_values(model, "failure_count"))
    baseline_summary = _series_summary(_int_values(baseline, "failure_count"))
    paired_summary = _series_summary(_int_values(paired, "prediction_disagreement_count"))
    elapsed_summary = _series_summary(_int_values(raw, "elapsed_time_ns"))
    return {
        "case_id": case_id,
        "distance": case["distance"],
        "rounds": case["rounds"],
        "physical_error_rate": case["physical_error_rate"],
        "shots": case["shots"],
        "seed": case["seed"],
        "threshold": case["threshold"],
        "measured_run_count": MEASURED_RUN_COUNT,
        "model_failure_count_mean": model_summary.arithmetic_mean,
        "model_failure_count_min": model_summary.minimum,
        "model_failure_count_max": model_summary.maximum,
        "baseline_failure_count_mean": baseline_summary.arithmetic_mean,
        "baseline_failure_count_min": baseline_summary.minimum,
        "baseline_failure_count_max": baseline_summary.maximum,
        "prediction_disagreement_count_mean": paired_summary.arithmetic_mean,
        "prediction_disagreement_count_min": paired_summary.minimum,
        "prediction_disagreement_count_max": paired_summary.maximum,
        "elapsed_time_ns_mean": elapsed_summary.arithmetic_mean,
        "elapsed_time_ns_min": elapsed_summary.minimum,
        "elapsed_time_ns_max": elapsed_summary.maximum,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def build_integrated_larger_scale_benchmark_artifacts() -> dict[str, Any]:
    """Build the fixed B89I summary dictionary from the audited B88 artifact."""

    source = _read_source_artifact()
    policy = get_integrated_larger_scale_benchmark_artifact_policy()
    policy["case_summary_records"] = [
        _case_summary_record(source, case) for case in source["benchmark_cases"]
    ]
    validate_integrated_larger_scale_benchmark_summary_artifact(policy)
    return policy


def _format_value(value: Any) -> str:
    if isinstance(value, float):
        if math.isfinite(value):
            return repr(value)
        raise ValueError("non-finite value is not supported")
    return str(value)


def _csv_text(summary: dict[str, Any]) -> str:
    lines = [",".join(CSV_HEADER)]
    for record in summary["case_summary_records"]:
        values = []
        for name in CSV_HEADER:
            text = _format_value(record[name])
            if any(char in text for char in ',"\n'):
                text = '"' + text.replace('"', '""') + '"'
            values.append(text)
        lines.append(",".join(values))
    return "\n".join(lines) + "\n"


def _svg_text(summary: dict[str, Any]) -> str:
    records = summary["case_summary_records"]
    model_values = [float(record["model_failure_count_mean"]) for record in records]
    baseline_values = [float(record["baseline_failure_count_mean"]) for record in records]
    scale_base = max(model_values + baseline_values + [1.0])
    width = 980
    row_height = 44
    height = 122 + row_height * len(records)
    scale = 220.0 / scale_base
    groups: list[str] = []
    for index, record in enumerate(records):
        y = 86 + index * row_height
        model_width = max(1.0, float(record["model_failure_count_mean"]) * scale)
        baseline_width = max(1.0, float(record["baseline_failure_count_mean"]) * scale)
        label = escape(str(record["case_id"]))
        groups.append(
            f'<g class="case-row" data-result-language-scope="descriptive_only_no_claim">'
            f'<text x="24" y="{y}" font-size="11">{label}</text>'
            f'<rect x="390" y="{y - 14}" width="{model_width:.6f}" height="12" fill="#3a6ea5" />'
            f'<rect x="390" y="{y + 2}" width="{baseline_width:.6f}" height="12" fill="#d18f2f" />'
            f'<text x="632" y="{y}" font-size="11">descriptive-only/no-claim</text>'
            "</g>"
        )
    body = "\n".join(groups)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Larger-scale benchmark descriptive counts">
<title>Larger-scale benchmark descriptive counts</title>
<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff" />
<text x="24" y="32" font-size="18" font-weight="700">Larger-scale benchmark descriptive counts</text>
<text x="24" y="56" font-size="13">repository-internal descriptive-only / no-claim</text>
<text x="390" y="72" font-size="11">model mean failure count</text>
<text x="520" y="72" font-size="11">same-sample baseline mean failure count</text>
{body}
<text x="24" y="{height - 20}" font-size="12">repository-internal descriptive-only / no-claim</text>
</svg>
'''


def _report_text() -> str:
    return f'''# Controlled larger-scale benchmark integrated report draft

## Scope

This draft is repository-internal descriptive-only/no-claim material. It does not establish a repository performance claim, a model-vs-baseline better/worse claim, a statistical significance claim, a speedup/latency/throughput claim, or a lower/higher LER claim.

## Controlled input

B88 artifact is the only controlled input: `{SOURCE_EXECUTION_ARTIFACT_PATH}`. B89I does not read paper artifacts, paper comparison artifacts, checkpoints, model files, or raw execution streams.

## Execution inventory

B89I summarizes the audited B88 record inventory without re-running benchmark execution. The source contains the audited larger-scale benchmark case set and measured-record groups required by the B89I policy.

## Generated artifacts

The generated artifacts are the fixed summary JSON, report draft, CSV table, SVG plot, and presentation note declared by the B89I policy.

## Repository-internal descriptive summary

The summary contains one descriptive case summary record for each approved larger-scale case. These records are repository-internal descriptive summaries only and are not interpreted as performance conclusions.

## Same-sample baseline context

Same-sample baseline fields are retained only as repository-internal descriptive context. No model-vs-baseline better/worse claim is established.

## Interpretation boundaries

Paper comparison remains closed. Paper reproduction remains closed. No repository performance claim is established. No model-vs-baseline better/worse claim is established. No statistical significance claim is established. No speedup/latency/throughput claim is established. No lower/higher LER claim is established.

## Required next audit

Audit-067I is required before these integrated larger-scale artifacts are treated as audited.

## Closed claims

{chr(10).join(f'- {claim}' for claim in CLOSED_CLAIMS)}
'''


def _presentation_note_text() -> str:
    return '''# Larger-scale benchmark presentation note

## Purpose

This note defines safe presenter language for B89I larger-scale benchmark descriptive artifacts.

## Inputs

The only input is the audited B88 execution artifact. Paper comparison remains closed and paper reproduction remains closed.

## Display artifacts

Display artifacts are the B89I CSV table, SVG plot, report draft, presentation note, and summary JSON. They are repository-internal descriptive-only/no-claim materials.

## Safe presenter language

Use repository-internal descriptive-only language. Use no-claim wording. Refer only to same-sample descriptive context. State that paper comparison is closed and paper reproduction is closed.

## Unsafe presenter language

Do not say model outperforms baseline. Do not say baseline outperforms model. Do not say model is better. Do not say baseline is better. Avoid faster/slower, speedup, latency advantage, throughput advantage, benchmark superiority, lower/higher LER, statistically significant, paper reproduction, and paper comparison result wording.

## Next audit

Audit-067I is required before presentation use.
'''


def _validate_no_forbidden_active_text(text: str, *, allow_unsafe_warning: bool = False) -> None:
    lowered = text.lower()
    if allow_unsafe_warning:
        return
    for phrase in FORBIDDEN_ACTIVE_PHRASES:
        if phrase in lowered:
            raise ValueError(f"forbidden active claim language: {phrase}")


def validate_integrated_larger_scale_benchmark_summary_artifact(summary: dict[str, Any]) -> None:
    """Validate the B89I summary JSON object."""

    policy = get_integrated_larger_scale_benchmark_artifact_policy()
    for key, expected in policy.items():
        _require(summary.get(key), expected, key)
    records = summary.get("case_summary_records")
    if not isinstance(records, list) or len(records) != len(EXPECTED_CASES):
        raise ValueError("case summary records are not supported")
    if [record.get("case_id") for record in records] != list(EXPECTED_CASES):
        raise ValueError("case summary record IDs are not supported")
    required_record_keys = set(CSV_HEADER) | {"threshold"}
    for record in records:
        if set(record) != required_record_keys:
            raise ValueError("case summary record keys are not supported")
        _require(record["measured_run_count"], MEASURED_RUN_COUNT, "measured run count")
        _require(record["result_language_scope"], RESULT_LANGUAGE_SCOPE, "record scope")
        for key in required_record_keys - {"case_id", "result_language_scope"}:
            if not isinstance(record[key], (int, float)) or isinstance(record[key], bool):
                raise ValueError(f"{key} must be numeric")
    text = json.dumps(summary, sort_keys=True)
    for forbidden in ("hostname", "username", "timestamp", "artifact_hash", "paper numeric"):
        if forbidden in text.lower():
            raise ValueError(f"forbidden summary text: {forbidden}")


def _validate_csv_text(text: str) -> None:
    if not text.endswith("\n"):
        raise ValueError("CSV must end with a newline")
    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0]) != list(CSV_HEADER) or len(rows) != len(EXPECTED_CASES):
        raise ValueError("CSV table structure is not supported")
    for row in rows:
        _require(row["result_language_scope"], RESULT_LANGUAGE_SCOPE, "CSV scope")
    _validate_no_forbidden_active_text(text)


def _validate_svg_text(text: str) -> None:
    if not text.endswith("\n") or "<svg" not in text or "</svg>" not in text:
        raise ValueError("SVG text is not valid")
    for required in (
        "Larger-scale benchmark descriptive counts",
        "repository-internal descriptive-only / no-claim",
    ):
        if required not in text:
            raise ValueError(f"SVG missing {required}")
    if text.count('class="case-row"') != len(EXPECTED_CASES):
        raise ValueError("SVG must contain one row per case")
    _validate_no_forbidden_active_text(text)


def _validate_report_text(text: str) -> None:
    if not text.endswith("\n"):
        raise ValueError("report must end with newline")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"report missing {section}")
    for required in (
        "repository-internal descriptive-only/no-claim",
        "B88 artifact is the only controlled input",
        "without re-running benchmark execution",
        "Paper comparison remains closed",
        "Paper reproduction remains closed",
        "No repository performance claim is established",
        "No model-vs-baseline better/worse claim is established",
        "No statistical significance claim is established",
        "No speedup/latency/throughput claim is established",
        "No lower/higher LER claim is established",
        "Audit-067I",
    ):
        if required not in text:
            raise ValueError(f"report missing required language: {required}")
    if "|" in text:
        raise ValueError("report must not contain Markdown tables")


def _validate_note_text(text: str) -> None:
    if not text.endswith("\n"):
        raise ValueError("presentation note must end with newline")
    for section in NOTE_SECTIONS:
        if section not in text:
            raise ValueError(f"note missing {section}")
    for required in (
        "repository-internal descriptive-only",
        "no-claim",
        "same-sample descriptive context",
        "paper comparison is closed",
        "paper reproduction is closed",
        "model outperforms baseline",
        "baseline outperforms model",
        "model is better",
        "baseline is better",
        "faster/slower",
        "speedup",
        "latency advantage",
        "throughput advantage",
        "benchmark superiority",
        "lower/higher LER",
        "statistically significant",
        "paper reproduction",
        "paper comparison result",
        "Audit-067I",
    ):
        if required not in text:
            raise ValueError(f"note missing required language: {required}")


def validate_integrated_larger_scale_benchmark_generated_files() -> None:
    """Validate all five B89I generated artifacts."""

    summary_path = Path(SUMMARY_ARTIFACT_PATH)
    if not summary_path.is_file():
        raise FileNotFoundError(SUMMARY_ARTIFACT_PATH)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if not isinstance(summary, dict):
        raise ValueError("summary artifact must contain one JSON object")
    validate_integrated_larger_scale_benchmark_summary_artifact(summary)
    _validate_csv_text(Path(TABLE_ARTIFACT_PATH).read_text(encoding="utf-8"))
    _validate_svg_text(Path(PLOT_ARTIFACT_PATH).read_text(encoding="utf-8"))
    _validate_report_text(Path(REPORT_ARTIFACT_PATH).read_text(encoding="utf-8"))
    _validate_note_text(Path(NOTE_ARTIFACT_PATH).read_text(encoding="utf-8"))


def write_integrated_larger_scale_benchmark_artifacts() -> dict[str, str]:
    """Write exactly the five approved B89I descriptive artifacts."""

    summary = build_integrated_larger_scale_benchmark_artifacts()
    texts = {
        SUMMARY_ARTIFACT_PATH: json.dumps(summary, indent=2, sort_keys=True) + "\n",
        TABLE_ARTIFACT_PATH: _csv_text(summary),
        PLOT_ARTIFACT_PATH: _svg_text(summary),
        REPORT_ARTIFACT_PATH: _report_text(),
        NOTE_ARTIFACT_PATH: _presentation_note_text(),
    }
    for path_text in texts:
        Path(path_text).parent.mkdir(parents=True, exist_ok=True)
    for path_text, text in texts.items():
        Path(path_text).write_text(text, encoding="utf-8")
    validate_integrated_larger_scale_benchmark_generated_files()
    return {
        "status": "integrated_larger_scale_benchmark_artifacts_written",
        "artifact_policy": ARTIFACT_POLICY,
        "generated_artifact_count": str(len(GENERATED_ARTIFACT_PATHS)),
    }


def _main() -> int:
    write_integrated_larger_scale_benchmark_artifacts()
    print("integrated larger scale benchmark artifacts written")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())


__all__ = [
    "build_integrated_larger_scale_benchmark_artifacts",
    "get_integrated_larger_scale_benchmark_artifact_policy",
    "validate_integrated_larger_scale_benchmark_generated_files",
    "validate_integrated_larger_scale_benchmark_summary_artifact",
    "write_integrated_larger_scale_benchmark_artifacts",
]
