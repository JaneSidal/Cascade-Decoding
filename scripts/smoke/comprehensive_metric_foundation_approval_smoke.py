"""Smoke check for B92M comprehensive metric foundation approval."""

from __future__ import annotations

import importlib
from pathlib import Path
import sys


_FUTURE_ARTIFACT_PATHS = (
    Path("artifacts/diagnostics/controlled_training_loss_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_threshold_sweep_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_calibration_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_paired_outcome_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_qec_metric_diagnostics.json"),
    Path("artifacts/diagnostics/controlled_predecoder_metric_diagnostics.json"),
    Path("artifacts/reports/metric_foundation_diagnostic_report_draft.md"),
    Path("artifacts/tables/metric_foundation_diagnostic_summary_table.csv"),
)


def _artifact_inventory_count() -> int:
    root = Path("artifacts")
    if not root.exists():
        return 0
    if any(path.is_symlink() for path in root.rglob("*")):
        raise AssertionError("unexpected artifact symlink")
    return sum(1 for path in root.rglob("*") if path.is_file())


def _diagnostic_artifacts_absent() -> bool:
    for directory in (
        Path("artifacts/diagnostics"),
        Path("artifacts/metrics"),
        Path("artifacts/training_diagnostics"),
    ):
        if directory.exists() and any(path.is_file() for path in directory.rglob("*")):
            return False
    return all(not path.exists() for path in _FUTURE_ARTIFACT_PATHS)


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "comprehensive_metric_foundation_approval")
    assert "cascade_decoding.evaluation.comprehensive_metric_foundation_approval" not in sys.modules
    module = importlib.import_module(
        "cascade_decoding.evaluation.comprehensive_metric_foundation_approval"
    )
    metadata = module.get_comprehensive_metric_foundation_approval_metadata()
    module.validate_comprehensive_metric_foundation_approval_metadata(metadata)
    assert _diagnostic_artifacts_absent()
    assert _artifact_inventory_count() == 29
    print("comprehensive metric foundation approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
