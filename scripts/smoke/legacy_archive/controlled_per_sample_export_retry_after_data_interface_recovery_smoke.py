"""Smoke check for B111PSXI per-sample export retry artifacts."""

from __future__ import annotations

import csv
import importlib
import json
from pathlib import Path
import sys


EXPECTED_ARTIFACT_COUNT = 75
ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json"),
    Path("artifacts/tables/per_sample_export_retry_availability_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_after_recovery_report.md"),
)
OPTIONAL_DEBUG_CHECKPOINT = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
)
CSV_HEADER = (
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "export_record_mode",
    "record_count",
    "model_score_available",
    "target_available",
    "prediction_available",
    "baseline_context_available",
    "downstream_threshold_ready",
    "downstream_confusion_ready",
    "downstream_calibration_ready",
    "downstream_paired_ready",
    "unavailable_reason_count",
)
REPORT_SECTIONS = (
    "# Controlled per-sample export retry after data-interface recovery report",
    "## Scope",
    "## Approval boundary",
    "## Data-interface recovery input",
    "## Approved case scope",
    "## Execution mode",
    "## Output record mode",
    "## Availability summary",
    "## Downstream readiness",
    "## Remaining unavailable state",
    "## Recommended next gates",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
)


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _scrub_closed_contexts(text: str) -> str:
    for phrase in (
        "no_model_vs_baseline_better_worse_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
        "does not establish model-vs-baseline better/worse",
        "does not establish lower/higher ler",
        "does not establish repository performance",
        "does not establish statistical significance",
        "does not establish paper comparison",
        "does not establish paper reproduction",
        "does not select a production threshold",
        "model-vs-baseline better/worse",
        "lower/higher ler",
        "threshold optimization",
        "production threshold selection",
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
    for path in ARTIFACTS:
        text = _scrub_closed_contexts(path.read_text(encoding="utf-8").lower())
        for phrase in forbidden:
            if phrase in text:
                raise AssertionError("forbidden claim language")


def main() -> int:
    for name in HEAVY_MODULES:
        sys.modules.pop(name, None)

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(
        evaluation,
        "controlled_per_sample_export_retry_after_data_interface_recovery",
    ):
        raise AssertionError("B111PSXI module unexpectedly exported")

    approval = importlib.import_module(
        "cascade_decoding.evaluation.per_sample_export_retry_after_data_interface_recovery_approval"
    )
    metadata = (
        approval.get_per_sample_export_retry_after_data_interface_recovery_approval_metadata()
    )
    approval.validate_per_sample_export_retry_after_data_interface_recovery_approval_metadata(
        metadata
    )

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_per_sample_export_retry_after_data_interface_recovery"
    )
    if any(name in sys.modules for name in HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")
    if not all(path.is_file() for path in ARTIFACTS):
        raise AssertionError("missing B111PSXI artifact")
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    records_validation = module.validate_retry_records_jsonl(ARTIFACTS[0])
    summary = json.loads(ARTIFACTS[1].read_text(encoding="utf-8"))
    module.validate_retry_summary(summary)
    if summary["export_record_mode"] not in (
        "per_sample_records_available",
        "per_case_unavailable_records_after_recovery",
    ):
        raise AssertionError("unexpected export record mode")
    if summary["export_record_mode"] != records_validation["export_record_mode"]:
        raise AssertionError("summary and records modes differ")
    if summary["approved_case_count"] != 8:
        raise AssertionError("unexpected approved case count")
    if 7 in summary["approved_distances"]:
        raise AssertionError("d=7 unexpectedly approved")
    if summary["inference_policy"]["raw_tensor_export"]:
        raise AssertionError("raw tensor export unexpectedly enabled")
    if summary["checkpoint_policy"]["checkpoint_loaded"]:
        raise AssertionError("checkpoint loading occurred in unavailable retry")
    if summary["target_generation_policy"]["stim_sampling_executed"]:
        raise AssertionError("Stim sampling occurred in validation smoke")
    if summary["baseline_policy"]["pymatching_executed"]:
        raise AssertionError("PyMatching occurred in validation smoke")

    text = ARTIFACTS[0].read_text(encoding="utf-8")
    if not text.endswith("\n"):
        raise AssertionError("records JSONL must end with newline")
    records = [json.loads(line) for line in text.splitlines()]
    if summary["export_record_mode"] == "per_case_unavailable_records_after_recovery":
        if len(records) != 8:
            raise AssertionError("unexpected unavailable record count")
    for record in records:
        reasons = record.get("unavailable_field_reasons")
        if not isinstance(reasons, list):
            raise AssertionError("unavailable_field_reasons must be list")
        if not reasons:
            raise AssertionError("unavailable reason list must be non-empty")
        for reason in reasons:
            if not isinstance(reason, dict):
                raise AssertionError("unavailable reason entry must be an object")
            if set(reason) != {"field_group", "field_name", "reason"}:
                raise AssertionError("unexpected unavailable reason schema")
        if record["distance"] == 7:
            raise AssertionError("d=7 record found")

    with ARTIFACTS[2].open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    if tuple(rows[0]) != CSV_HEADER:
        raise AssertionError("unexpected availability table header")
    if len(rows) != 9:
        raise AssertionError("unexpected availability table row count")

    report = ARTIFACTS[3].read_text(encoding="utf-8")
    for section in REPORT_SECTIONS:
        if section not in report:
            raise AssertionError("missing report section")
    module.validate_retry_report(report)
    module.validate_controlled_per_sample_export_retry_generated_files()
    _check_claim_language()
    if _artifact_inventory_count() != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")
    if any(name in sys.modules for name in HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    print("controlled per-sample export retry after data-interface recovery smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
