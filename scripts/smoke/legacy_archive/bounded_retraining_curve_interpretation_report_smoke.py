"""Smoke check for B98TRR bounded retraining curve interpretation artifacts."""

from __future__ import annotations

import json
from pathlib import Path
import sys


_B97TRI_ARTIFACTS = (
    Path("artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json"),
    Path("artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json"),
    Path("artifacts/tables/bounded_retraining_curve_metrics_table.csv"),
    Path("artifacts/plots/bounded_retraining_loss_curve.svg"),
    Path("artifacts/plots/bounded_retraining_accuracy_curve.svg"),
    Path("artifacts/plots/bounded_retraining_positive_metrics_curve.svg"),
    Path("artifacts/reports/bounded_retraining_curve_diagnostic_report_draft.md"),
)
_B98TRR_ARTIFACTS = (
    Path("artifacts/training_diagnostics/controlled_bounded_retraining_curve_interpretation.json"),
    Path("artifacts/reports/bounded_retraining_curve_interpretation_report.md"),
)
_OPTIONAL_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt")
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
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _check_report() -> None:
    text = _B98TRR_ARTIFACTS[1].read_text(encoding="utf-8")
    for required in (
        "# Controlled bounded retraining curve interpretation report",
        "## Scope",
        "## Controlled inputs",
        "## Source curve availability",
        "## Descriptive curve interpretation",
        "## Metric availability interpretation",
        "## Remaining diagnostic gaps",
        "## Recommended next diagnostics",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
        "Audit-076TRR",
    ):
        assert required in text
    assert "|" not in text


def main() -> int:
    for name in _OPTIONAL_HEAVY_MODULES:
        sys.modules.pop(name, None)

    import cascade_decoding.evaluation

    assert not hasattr(
        cascade_decoding.evaluation,
        "bounded_retraining_curve_interpretation_report",
    )

    from cascade_decoding.evaluation.bounded_retraining_curve_interpretation_report import (
        validate_bounded_retraining_curve_interpretation_artifact,
        validate_bounded_retraining_curve_interpretation_generated_files,
    )

    assert all(path.is_file() for path in _B97TRI_ARTIFACTS)
    assert all(path.is_file() for path in _B98TRR_ARTIFACTS)
    assert not _OPTIONAL_CHECKPOINT.exists()
    artifact = json.loads(_B98TRR_ARTIFACTS[0].read_text(encoding="utf-8"))
    validate_bounded_retraining_curve_interpretation_artifact(artifact)
    _check_report()
    validate_bounded_retraining_curve_interpretation_generated_files()
    assert _artifact_inventory_count() == 55
    assert not any(name in sys.modules for name in _OPTIONAL_HEAVY_MODULES)
    print("bounded retraining curve interpretation report smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
