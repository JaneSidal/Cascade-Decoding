"""Smoke check for B103PSI per-sample score/target export artifacts."""

from __future__ import annotations

import csv
import importlib
import json
from pathlib import Path
import sys


_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json"),
    Path("artifacts/tables/per_sample_score_target_availability_table.csv"),
    Path("artifacts/reports/per_sample_score_target_export_report_draft.md"),
)
_OPTIONAL_DEBUG_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt")
_HEAVY_MODULES = ("torch", "stim", "pymatching", "numpy", "matplotlib", "pandas", "scipy")
_CSV_HEADER = (
    "case_id",
    "source_case_id",
    "distance",
    "rounds",
    "physical_error_rate",
    "shots",
    "seed",
    "export_record_mode",
    "jsonl_record_count_for_case",
    "score_available_count",
    "target_available_count",
    "prediction_available_count",
    "baseline_context_available_count",
    "threshold_sweep_ready_count",
    "confusion_metric_ready_count",
    "paired_outcome_ready_count",
    "missing_score_reason",
    "missing_target_reason",
    "missing_prediction_reason",
    "missing_baseline_reason",
    "result_language_scope",
)


def _load_jsonl_records() -> list[dict[str, object]]:
    text = _ARTIFACTS[0].read_text(encoding="utf-8")
    if not text.endswith("\n"):
        raise AssertionError("JSONL must end with newline")
    return [json.loads(line) for line in text.splitlines()]


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _scrub_closed_contexts(text: str) -> str:
    for phrase in (
        "no_model_vs_baseline_better_worse_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
        "no raw input tensor or full raw syndrome tensor export was performed.",
        "no model-vs-baseline better/worse claim is established.",
        "no speedup/latency/throughput claim is established.",
        "no lower/higher ler claim is established.",
        "no threshold optimization success claim is established.",
        "no production threshold selection claim is established.",
    ):
        text = text.replace(phrase, "")
    return text


def _check_claim_language() -> None:
    forbidden = (
        "model out" + "performs baseline",
        "baseline out" + "performs model",
        "model bet" + "ter",
        "model wor" + "se",
        "baseline bet" + "ter",
        "baseline wor" + "se",
        "fast" + "er",
        "slow" + "er",
        "speed" + "up",
        "latency advant" + "age",
        "throughput advant" + "age",
        "benchmark superior" + "ity",
        "lower l" + "er",
        "higher l" + "er",
        "statistically signific" + "ant",
        "paper comparison succeed" + "ed",
        "paper reproduction succeed" + "ed",
        "reproduces pap" + "er",
        "matches pap" + "er",
        "disagrees with pap" + "er",
        "performance improv" + "ed",
        "performance regress" + "ed",
        "threshold optimization succeed" + "ed",
        "optimal threshold select" + "ed",
        "production threshold select" + "ed",
    )
    for path in _ARTIFACTS:
        text = _scrub_closed_contexts(path.read_text(encoding="utf-8").lower())
        for phrase in forbidden:
            if phrase in text:
                raise AssertionError("forbidden claim language")


def main() -> int:
    for name in _HEAVY_MODULES:
        sys.modules.pop(name, None)

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "controlled_per_sample_score_target_export_execution"):
        raise AssertionError("B103PSI module unexpectedly exported")

    from cascade_decoding.evaluation.per_sample_score_target_export_approval import (
        get_per_sample_score_target_export_approval_metadata,
        validate_per_sample_score_target_export_approval_metadata,
    )
    from cascade_decoding.evaluation.controlled_per_sample_score_target_export_execution import (
        validate_controlled_per_sample_score_target_generated_files,
        validate_controlled_per_sample_score_target_records_file,
        validate_controlled_per_sample_score_target_summary_artifact,
    )

    approval = get_per_sample_score_target_export_approval_metadata()
    validate_per_sample_score_target_export_approval_metadata(approval)
    if not all(path.is_file() for path in _ARTIFACTS):
        raise AssertionError("missing B103PSI artifact")
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    summary = json.loads(_ARTIFACTS[1].read_text(encoding="utf-8"))
    validate_controlled_per_sample_score_target_summary_artifact(summary)
    validate_controlled_per_sample_score_target_records_file(_ARTIFACTS[0])
    if summary["export_record_mode"] not in (
        "per_sample_records_available",
        "per_case_unavailable_records",
    ):
        raise AssertionError("unexpected export record mode")
    if summary["export_record_mode"] == "per_sample_records_available":
        expected_records = 8000
    else:
        expected_records = 8
    if summary["jsonl_record_count"] != expected_records:
        raise AssertionError("unexpected JSONL record count")
    if len(summary["export_cases"]) != 8:
        raise AssertionError("unexpected export case count")
    records = _load_jsonl_records()
    if len(records) != expected_records:
        raise AssertionError("unexpected JSONL line count")
    for record in records:
        reasons = record.get("unavailable_field_reasons")
        if not isinstance(reasons, list):
            raise AssertionError("unavailable_field_reasons must be a list")
        if summary["export_record_mode"] == "per_case_unavailable_records":
            if not reasons:
                raise AssertionError("unavailable records require reason entries")
            for key in (
                "score_available",
                "target_available",
                "prediction_available",
                "baseline_context_available",
                "record_complete_for_threshold_sweep",
                "record_complete_for_confusion_metrics",
                "record_complete_for_paired_outcome",
            ):
                if record[key] is not False:
                    raise AssertionError("unavailable record contains invented availability")
            for key in (
                "model_logit_if_available",
                "model_probability_if_available",
                "target_value_if_available",
                "gt_obs_if_available",
                "model_prediction_if_available",
                "baseline_prediction_if_available",
            ):
                if record[key] is not None:
                    raise AssertionError("unavailable record contains invented values")
        for reason in reasons:
            if not isinstance(reason, dict):
                raise AssertionError("unavailable reason entry must be an object")
            if set(reason) != {"field_group", "field_name", "reason"}:
                raise AssertionError("unexpected unavailable reason entry schema")

    with _ARTIFACTS[2].open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    if tuple(rows[0]) != _CSV_HEADER:
        raise AssertionError("unexpected CSV header")
    if len(rows) != 9:
        raise AssertionError("unexpected CSV row count")

    report = _ARTIFACTS[3].read_text(encoding="utf-8")
    for section in (
        "## Scope",
        "## Controlled approval input",
        "## Source artifacts",
        "## Export cases",
        "## Export record mode",
        "## Score availability",
        "## Target availability",
        "## Prediction availability",
        "## Same-sample baseline availability",
        "## Downstream diagnostic readiness",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
    ):
        if section not in report:
            raise AssertionError("missing report section")

    _check_claim_language()
    validate_controlled_per_sample_score_target_generated_files()
    if _artifact_inventory_count() != 65:
        raise AssertionError("unexpected artifact inventory count")
    if any(name in sys.modules for name in _HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    print("controlled per sample score target export execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
