"""Smoke check for B101TSI threshold sweep diagnostic artifacts."""

from __future__ import annotations

import csv
import importlib
import json
from pathlib import Path
import sys


_ARTIFACTS = (
    Path("artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json"),
    Path("artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json"),
    Path("artifacts/tables/threshold_sweep_metrics_table.csv"),
    Path("artifacts/plots/threshold_sweep_failure_fraction_curve.svg"),
    Path("artifacts/plots/threshold_sweep_confusion_metrics_curve.svg"),
    Path("artifacts/reports/threshold_sweep_diagnostic_report_draft.md"),
)
_OPTIONAL_DEBUG_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt")
_HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
)
_CSV_HEADER = (
    "case_id",
    "source_case_id",
    "threshold",
    "sample_count",
    "failure_count",
    "failure_fraction",
    "match_count",
    "match_fraction",
    "prediction_disagreement_count_if_available",
    "prediction_disagreement_fraction_if_available",
    "true_positive_count",
    "true_negative_count",
    "false_positive_count",
    "false_negative_count",
    "precision_if_available",
    "recall_if_available",
    "specificity_if_available",
    "balanced_accuracy_if_available",
    "f1_score_if_available",
    "result_language_scope",
)


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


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
    allowed_closed_contexts = (
        "no_model_vs_baseline_better_worse_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
        "no model-vs-baseline better/worse claim is established.",
        "no speedup/latency/throughput claim is established.",
        "no lower/higher ler claim is established.",
        "no threshold optimization success claim is established.",
        "no production threshold selection claim is established.",
    )
    for path in _ARTIFACTS:
        text = path.read_text(encoding="utf-8").lower()
        for allowed in allowed_closed_contexts:
            text = text.replace(allowed, "")
        for phrase in forbidden:
            if phrase in text:
                raise AssertionError("forbidden claim language")


def main() -> int:
    for name in _HEAVY_MODULES:
        sys.modules.pop(name, None)

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "controlled_threshold_sweep_diagnostic_execution"):
        raise AssertionError("B101TSI module unexpectedly exported")

    from cascade_decoding.evaluation.threshold_sweep_diagnostic_approval import (
        get_threshold_sweep_diagnostic_approval_metadata,
        validate_threshold_sweep_diagnostic_approval_metadata,
    )
    from cascade_decoding.evaluation.controlled_threshold_sweep_diagnostic_execution import (
        validate_controlled_threshold_sweep_diagnostics_artifact,
        validate_controlled_threshold_sweep_generated_files,
        validate_controlled_threshold_sweep_summary_artifact,
    )

    approval = get_threshold_sweep_diagnostic_approval_metadata()
    validate_threshold_sweep_diagnostic_approval_metadata(approval)
    if not all(path.is_file() for path in _ARTIFACTS):
        raise AssertionError("missing B101TSI artifact")
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    diagnostics = json.loads(_ARTIFACTS[0].read_text(encoding="utf-8"))
    summary = json.loads(_ARTIFACTS[1].read_text(encoding="utf-8"))
    validate_controlled_threshold_sweep_diagnostics_artifact(diagnostics)
    validate_controlled_threshold_sweep_summary_artifact(summary)

    if len(diagnostics["threshold_grid"]) != 19:
        raise AssertionError("unexpected threshold count")
    if len(diagnostics["diagnostic_cases"]) != 8:
        raise AssertionError("unexpected diagnostic case count")
    if len(diagnostics["score_availability_records"]) != 8:
        raise AssertionError("unexpected score availability count")
    threshold_count = len(diagnostics["threshold_failure_records"])
    if threshold_count not in (0, 152):
        raise AssertionError("unexpected threshold failure record count")
    if threshold_count == 0 and not diagnostics["missing_metric_reasons"]:
        raise AssertionError("missing unavailable metric reason")
    if len(diagnostics["confusion_metric_records"]) not in (0, 152):
        raise AssertionError("unexpected confusion metric count")
    if len(diagnostics["paired_baseline_context_records"]) not in (0, 152):
        raise AssertionError("unexpected paired context count")

    with _ARTIFACTS[2].open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)
    if tuple(header) != _CSV_HEADER:
        raise AssertionError("unexpected CSV header")

    for path, title in (
        (_ARTIFACTS[3], "Threshold sweep failure fraction curve"),
        (_ARTIFACTS[4], "Threshold sweep confusion metrics curve"),
    ):
        text = path.read_text(encoding="utf-8")
        if title not in text:
            raise AssertionError("missing SVG title")
        if "repository-internal descriptive-only / no-claim" not in text:
            raise AssertionError("missing SVG footer")

    report = _ARTIFACTS[5].read_text(encoding="utf-8")
    for section in (
        "## Scope",
        "## Controlled approval input",
        "## Source artifacts",
        "## Threshold grid",
        "## Score and target availability",
        "## Threshold sweep diagnostics",
        "## Confusion metric availability",
        "## Paired baseline context",
        "## Candidate threshold records",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
    ):
        if section not in report:
            raise AssertionError("missing report section")

    _check_claim_language()
    validate_controlled_threshold_sweep_generated_files()
    if _artifact_inventory_count() != 61:
        raise AssertionError("unexpected artifact inventory count")
    if any(name in sys.modules for name in _HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    print("controlled threshold sweep diagnostic execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
