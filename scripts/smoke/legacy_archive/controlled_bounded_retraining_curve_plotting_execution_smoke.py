"""Smoke check for B97TRI bounded retraining curve artifacts."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys


_ARTIFACT_PATHS = (
    Path("artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json"),
    Path("artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json"),
    Path("artifacts/tables/bounded_retraining_curve_metrics_table.csv"),
    Path("artifacts/plots/bounded_retraining_loss_curve.svg"),
    Path("artifacts/plots/bounded_retraining_accuracy_curve.svg"),
    Path("artifacts/plots/bounded_retraining_positive_metrics_curve.svg"),
    Path("artifacts/reports/bounded_retraining_curve_diagnostic_report_draft.md"),
)
_OPTIONAL_CHECKPOINT_PATH = Path("artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt")
_CSV_HEADER = (
    "epoch",
    "train_loss",
    "validation_loss",
    "train_accuracy",
    "validation_accuracy",
    "train_positive_precision_if_available",
    "train_positive_recall_if_available",
    "train_positive_f1_if_available",
    "validation_positive_precision_if_available",
    "validation_positive_recall_if_available",
    "validation_positive_f1_if_available",
    "train_balanced_accuracy_if_available",
    "validation_balanced_accuracy_if_available",
    "positive_label_rate_if_available",
    "class_imbalance_ratio_if_available",
    "result_language_scope",
)
_REQUIRED_REPORT_SECTIONS = (
    "# Controlled bounded retraining curve diagnostic report draft",
    "## Scope",
    "## Controlled approval input",
    "## Bounded retraining execution",
    "## Generated artifacts",
    "## Training and validation curves",
    "## Metric availability",
    "## Interpretation boundaries",
    "## Required next audit",
    "## Closed claims",
)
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


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _check_csv(epoch_count: int) -> None:
    with _ARTIFACT_PATHS[2].open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    assert rows
    assert tuple(rows[0]) == _CSV_HEADER
    assert len(rows) == epoch_count + 1
    assert _ARTIFACT_PATHS[2].read_text(encoding="utf-8").endswith("\n")


def _check_svg(path: Path, title: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("<svg ")
    assert title in text
    assert "repository-internal descriptive-only / no-claim" in text
    assert text.endswith("\n")


def _check_report() -> None:
    text = _ARTIFACT_PATHS[6].read_text(encoding="utf-8")
    for section in _REQUIRED_REPORT_SECTIONS:
        assert section in text
    for required in (
        "repository-internal descriptive-only/no-claim",
        "B96TR approval is the controlling input",
        "Retraining was bounded to d=3,d=5 debug cases.",
        "No d=7 training was run.",
        "No paper comparison was opened.",
        "Paper reproduction remains closed.",
        "No repository performance claim is established.",
        "No model-vs-baseline better/worse claim is established.",
        "No statistical significance claim is established.",
        "No speedup/latency/throughput claim is established.",
        "No lower/higher LER claim is established.",
        "No production-ready checkpoint claim is established.",
        "The optional debug checkpoint was not created.",
        "Audit-075TRI",
    ):
        assert required in text
    assert "|" not in text


def main() -> int:
    for name in _OPTIONAL_HEAVY_MODULES:
        sys.modules.pop(name, None)

    import cascade_decoding.evaluation
    from cascade_decoding.evaluation.bounded_retraining_curve_approval import (
        get_bounded_retraining_curve_approval_metadata,
        validate_bounded_retraining_curve_approval_metadata,
    )

    assert not hasattr(
        cascade_decoding.evaluation,
        "controlled_bounded_retraining_curve_plotting_execution",
    )

    from cascade_decoding.evaluation.controlled_bounded_retraining_curve_plotting_execution import (
        validate_controlled_bounded_retraining_curve_generated_files,
        validate_controlled_bounded_retraining_curve_history_artifact,
        validate_controlled_bounded_retraining_curve_summary_artifact,
    )

    approval = get_bounded_retraining_curve_approval_metadata()
    validate_bounded_retraining_curve_approval_metadata(approval)
    assert all(path.is_file() for path in _ARTIFACT_PATHS)
    assert not _OPTIONAL_CHECKPOINT_PATH.exists()

    history = _load_json(_ARTIFACT_PATHS[0])
    summary = _load_json(_ARTIFACT_PATHS[1])
    validate_controlled_bounded_retraining_curve_history_artifact(history)
    validate_controlled_bounded_retraining_curve_summary_artifact(summary)
    epoch_count = len(history["epoch_records"])
    assert 1 <= epoch_count <= 10
    _check_csv(epoch_count)
    _check_svg(_ARTIFACT_PATHS[3], "Bounded retraining loss curve")
    _check_svg(_ARTIFACT_PATHS[4], "Bounded retraining accuracy curve")
    _check_svg(_ARTIFACT_PATHS[5], "Bounded retraining positive metrics curve")
    _check_report()
    validate_controlled_bounded_retraining_curve_generated_files()
    assert _artifact_inventory_count() == 53
    assert not any(name in sys.modules for name in _OPTIONAL_HEAVY_MODULES)
    print("controlled bounded retraining curve plotting execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
