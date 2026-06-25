"""Smoke validation for controlled B117PSXRI post-repair export retry."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys


FORBIDDEN_MODULES = {
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
}
EXPECTED_ARTIFACT_COUNT = 84
RECORDS_PATH = Path(
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl"
)
SUMMARY_PATH = Path(
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json"
)
TABLE_PATH = Path("artifacts/tables/post_repair_per_sample_export_availability_table.csv")
REPORT_PATH = Path("artifacts/reports/post_repair_per_sample_export_report.md")
OPTIONAL_DEBUG_CHECKPOINT = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
APPROVED_MODES = {
    "per_sample_records_available_after_targeted_repair",
    "per_case_unavailable_records_after_targeted_repair",
}


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _assert_no_forbidden_imports() -> None:
    forbidden = FORBIDDEN_MODULES & set(sys.modules)
    if forbidden:
        raise AssertionError("unexpected optional dependency import")


def _assert_not_exported_by_init() -> None:
    import cascade_decoding.evaluation as evaluation

    exported = set(getattr(evaluation, "__all__", ()))
    if "controlled_post_repair_per_sample_export_retry" in exported:
        raise AssertionError("B117 module must not be exported by evaluation.__init__")


def main() -> int:
    _assert_no_forbidden_imports()
    _assert_not_exported_by_init()

    from cascade_decoding.evaluation.controlled_post_repair_per_sample_export_retry import (
        validate_controlled_post_repair_availability_table,
        validate_controlled_post_repair_generated_files,
        validate_controlled_post_repair_records_jsonl,
        validate_controlled_post_repair_report,
        validate_controlled_post_repair_summary_json,
        validate_post_repair_per_sample_export_retry_approval,
    )

    _assert_no_forbidden_imports()
    validate_post_repair_per_sample_export_retry_approval()
    for path in (RECORDS_PATH, SUMMARY_PATH, TABLE_PATH, REPORT_PATH):
        if not path.is_file():
            raise AssertionError("B117 artifact must exist before smoke")
    if _artifact_count() != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint must remain absent")

    records = [json.loads(line) for line in RECORDS_PATH.read_text(encoding="utf-8").splitlines()]
    modes = {record["export_record_mode"] for record in records}
    if len(modes) != 1 or not modes.issubset(APPROVED_MODES):
        raise AssertionError("unexpected export record mode")
    mode = next(iter(modes))
    if mode == "per_sample_records_available_after_targeted_repair" and len(records) != 8000:
        raise AssertionError("available mode must contain 8000 records")
    if mode == "per_case_unavailable_records_after_targeted_repair" and len(records) != 8:
        raise AssertionError("unavailable mode must contain 8 records")
    for record in records:
        reasons = record["unavailable_field_reasons"]
        if not isinstance(reasons, list) or not all(isinstance(item, dict) for item in reasons):
            raise AssertionError("unavailable reasons must be list[dict]")
        if record["pipeline_correctness_only"] is not True:
            raise AssertionError("missing pipeline-correctness boundary")
        if record["weak_checkpoint_context"] is not True:
            raise AssertionError("missing weak-checkpoint boundary")

    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    if summary["export_record_mode"] != mode:
        raise AssertionError("summary mode differs from records")
    if summary["same_sample_alignment_protocol"]["protocol_policy"] != (
        "fixed_seed_same_sample_alignment_required"
    ):
        raise AssertionError("missing fixed-seed same-sample protocol")
    if summary["raw_tensor_export"] is not False:
        raise AssertionError("raw tensor export must remain false")
    downstream_readiness = summary["downstream_readiness"]
    required_downstream_keys = {
        "downstream_threshold_ready",
        "downstream_confusion_ready",
        "downstream_calibration_ready",
        "downstream_paired_ready",
    }
    reduced_downstream_keys = {
        "threshold_ready",
        "confusion_ready",
        "calibration_ready",
        "paired_ready",
    }
    if not required_downstream_keys <= set(downstream_readiness):
        raise AssertionError("summary downstream readiness long keys missing")
    if reduced_downstream_keys & set(downstream_readiness):
        raise AssertionError("summary downstream readiness uses reduced keys")
    for key in required_downstream_keys:
        if downstream_readiness[key] is not False:
            raise AssertionError("downstream readiness must remain closed")
    report = REPORT_PATH.read_text(encoding="utf-8")
    if "unavailable state is not decoder failure" not in report:
        raise AssertionError("report missing unavailable-state boundary")

    with TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        header = next(csv.reader(handle))
    forbidden_columns = {
        "accuracy",
        "precision",
        "recall",
        "f1",
        "failure_fraction",
        "logical_error_rate",
        "speed",
        "latency",
        "throughput",
    }
    if forbidden_columns & set(header):
        raise AssertionError("availability table contains forbidden columns")

    validate_controlled_post_repair_records_jsonl()
    validate_controlled_post_repair_summary_json()
    validate_controlled_post_repair_availability_table()
    validate_controlled_post_repair_report()
    validate_controlled_post_repair_generated_files()
    _assert_no_forbidden_imports()
    print("controlled post-repair per-sample export retry smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
