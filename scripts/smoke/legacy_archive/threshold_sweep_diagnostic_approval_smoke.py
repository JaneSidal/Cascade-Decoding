"""Smoke check for the B100TS threshold sweep diagnostic approval gate."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path


_FUTURE_ARTIFACTS = (
    Path("artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json"),
    Path("artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json"),
    Path("artifacts/tables/threshold_sweep_metrics_table.csv"),
    Path("artifacts/plots/threshold_sweep_failure_fraction_curve.svg"),
    Path("artifacts/plots/threshold_sweep_confusion_metrics_curve.svg"),
    Path("artifacts/reports/threshold_sweep_diagnostic_report_draft.md"),
)


def _artifact_inventory() -> set[Path]:
    return {path for path in Path("artifacts").rglob("*") if path.is_file()}


def _assert_future_artifacts_absent() -> None:
    future_dir = Path("artifacts/threshold_diagnostics")
    if future_dir.exists() and any(path.is_file() for path in future_dir.rglob("*")):
        raise AssertionError("unexpected threshold diagnostic artifact")
    if any(path.exists() for path in _FUTURE_ARTIFACTS):
        raise AssertionError("unexpected future threshold sweep artifact")


def main() -> int:
    before = _artifact_inventory()
    if len(before) != 55:
        raise AssertionError("unexpected starting artifact inventory")
    _assert_future_artifacts_absent()

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "threshold_sweep_diagnostic_approval"):
        raise AssertionError("B100TS module unexpectedly exported")
    if "cascade_decoding.evaluation.threshold_sweep_diagnostic_approval" in sys.modules:
        raise AssertionError("B100TS module imported before direct smoke import")

    approval = importlib.import_module(
        "cascade_decoding.evaluation.threshold_sweep_diagnostic_approval"
    )
    metadata = approval.get_threshold_sweep_diagnostic_approval_metadata()
    approval.validate_threshold_sweep_diagnostic_approval_metadata(metadata)

    if metadata["approval_policy"] != "controlled_b100ts_threshold_sweep_diagnostic_approval_gate":
        raise AssertionError("unexpected approval policy")
    if len(metadata["future_threshold_diagnostic_cases"]) != 8:
        raise AssertionError("unexpected diagnostic case count")
    if len(metadata["future_threshold_grid"]) != 19:
        raise AssertionError("unexpected threshold count")
    if len(metadata["future_metric_groups"]) != 6:
        raise AssertionError("unexpected metric group count")
    if tuple(metadata["future_generated_artifact_paths"]) != tuple(str(path) for path in _FUTURE_ARTIFACTS):
        raise AssertionError("unexpected future artifact boundary")
    if metadata["future_calibration_execution_allowed"] is not False:
        raise AssertionError("calibration boundary opened")
    if metadata["future_training_allowed"] is not False:
        raise AssertionError("training boundary opened")
    if metadata["future_retraining_allowed"] is not False:
        raise AssertionError("retraining boundary opened")
    if metadata["future_debug_checkpoint_usage"] != "forbidden":
        raise AssertionError("debug checkpoint boundary opened")
    if metadata["future_paper_outcome_value_usage"] != "forbidden":
        raise AssertionError("paper value boundary opened")
    if metadata["paper_comparison_scope"] != "closed":
        raise AssertionError("paper comparison boundary opened")
    if metadata["paper_reproduction_scope"] != "closed":
        raise AssertionError("paper reproduction boundary opened")

    after = _artifact_inventory()
    if before != after:
        raise AssertionError("artifact inventory changed")
    _assert_future_artifacts_absent()

    print("threshold sweep diagnostic approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
