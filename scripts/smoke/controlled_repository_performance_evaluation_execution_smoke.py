"""Smoke check for B78 controlled repository performance evaluation execution."""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path


_EXPECTED_ARTIFACT_COUNT_BEFORE = 14
_EXPECTED_ARTIFACT_COUNT_AFTER = 15
_B78_ARTIFACT = Path(
    "artifacts/repository_performance/controlled_repository_performance_evaluation.json"
)
_FUTURE_B79_ARTIFACT = Path(
    "artifacts/repository_performance/controlled_repository_performance_summary.json"
)
_FUTURE_B80_ARTIFACT = Path("artifacts/reports/repository_performance_report_draft.md")


def _artifact_inventory() -> set[Path]:
    root = Path("artifacts")
    if not root.exists():
        raise AssertionError("artifacts directory is required")
    files = {path for path in root.rglob("*") if path.is_file()}
    if any(path.is_symlink() for path in root.rglob("*")):
        raise AssertionError("unexpected artifact symlink")
    return files


def _validate_inventory_before() -> None:
    actual = _artifact_inventory()
    expected_count = _EXPECTED_ARTIFACT_COUNT_BEFORE
    if _B78_ARTIFACT.exists():
        expected_count = _EXPECTED_ARTIFACT_COUNT_AFTER
    if len(actual) != expected_count:
        raise AssertionError("unexpected starting artifact inventory")
    if _FUTURE_B79_ARTIFACT.exists():
        raise AssertionError("B79 summary artifact must be absent")
    if _FUTURE_B80_ARTIFACT.exists():
        raise AssertionError("B80 report artifact must be absent")


def _validate_inventory_after() -> None:
    actual = _artifact_inventory()
    if len(actual) != _EXPECTED_ARTIFACT_COUNT_AFTER:
        raise AssertionError("unexpected final artifact inventory")
    files = sorted(path for path in _B78_ARTIFACT.parent.iterdir() if path.is_file())
    if files != [_B78_ARTIFACT]:
        raise AssertionError("repository performance directory contains unexpected files")
    if _FUTURE_B79_ARTIFACT.exists():
        raise AssertionError("B79 summary artifact must be absent")
    if _FUTURE_B80_ARTIFACT.exists():
        raise AssertionError("B80 report artifact must be absent")


def main() -> int:
    _validate_inventory_before()

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "controlled_repository_performance_evaluation_execution")
    assert (
        "cascade_decoding.evaluation.controlled_repository_performance_evaluation_execution"
        not in sys.modules
    )

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_repository_performance_evaluation_execution"
    )
    payload = module.create_controlled_repository_performance_evaluation_artifact()
    module.validate_controlled_repository_performance_evaluation_payload(payload)

    written = json.loads(_B78_ARTIFACT.read_text(encoding="utf-8"))
    module.validate_controlled_repository_performance_evaluation_payload(written)
    assert written == payload
    assert len(written["raw_case_execution_records"]) == 8
    assert len(written["bounded_model_metric_records"]) == 8
    assert len(written["bounded_same_sample_baseline_metric_records"]) == 8
    assert len(written["paired_count_metadata"]) == 8
    assert written["paper_artifact_usage"] == "none"
    assert written["paper_comparison_scope"] == "closed"
    assert written["result_language_scope"] == "no_claim"
    assert written["summary_policy"] == "no_summary_no_aggregate_claim_b79_required"
    assert written["report_policy"] == "no_report_generation_b80_required"

    _validate_inventory_after()
    print("controlled repository performance evaluation execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
