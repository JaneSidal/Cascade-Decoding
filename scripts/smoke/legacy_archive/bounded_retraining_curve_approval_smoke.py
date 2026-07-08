"""Smoke check for B96TR bounded retraining curve approval metadata."""

from __future__ import annotations

from pathlib import Path
import sys


_FUTURE_ARTIFACT_PATHS = (
    Path("artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json"),
    Path("artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json"),
    Path("artifacts/tables/bounded_retraining_curve_metrics_table.csv"),
    Path("artifacts/plots/bounded_retraining_loss_curve.svg"),
    Path("artifacts/plots/bounded_retraining_accuracy_curve.svg"),
    Path("artifacts/plots/bounded_retraining_positive_metrics_curve.svg"),
    Path("artifacts/reports/bounded_retraining_curve_diagnostic_report_draft.md"),
)
_OPTIONAL_CHECKPOINT_PATH = Path("artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt")
_OPTIONAL_HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
    "seaborn",
    "PIL",
    "plotly",
    "altair",
)


def _artifact_inventory_count() -> int:
    root = Path("artifacts")
    if not root.exists():
        return 0
    return sum(1 for path in root.rglob("*") if path.is_file())


def main() -> int:
    for name in _OPTIONAL_HEAVY_MODULES:
        sys.modules.pop(name, None)

    import cascade_decoding.evaluation

    assert not hasattr(cascade_decoding.evaluation, "bounded_retraining_curve_approval")
    from cascade_decoding.evaluation.bounded_retraining_curve_approval import (
        get_bounded_retraining_curve_approval_metadata,
        validate_bounded_retraining_curve_approval_metadata,
    )

    assert "cascade_decoding.evaluation.bounded_retraining_curve_approval" in sys.modules
    metadata = get_bounded_retraining_curve_approval_metadata()
    validate_bounded_retraining_curve_approval_metadata(metadata)
    assert metadata["future_generated_artifact_paths"] == [str(path) for path in _FUTURE_ARTIFACT_PATHS]
    assert metadata["optional_future_checkpoint_artifact_path"] == str(_OPTIONAL_CHECKPOINT_PATH)
    assert metadata["expected_future_artifact_inventory_count"]["without_optional_checkpoint"] == 53
    assert metadata["expected_future_artifact_inventory_count"]["with_optional_checkpoint"] == 54
    assert all(not path.exists() for path in _FUTURE_ARTIFACT_PATHS)
    assert not _OPTIONAL_CHECKPOINT_PATH.exists()
    assert _artifact_inventory_count() == 46
    assert not any(name in sys.modules for name in _OPTIONAL_HEAVY_MODULES)
    print("bounded retraining curve approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
