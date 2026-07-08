"""Tiny smoke for the core observable-decoder training pipeline."""

from __future__ import annotations

from argparse import Namespace
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))
SCRIPT_ROOT = REPO_ROOT / "scripts"
if str(SCRIPT_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPT_ROOT))

from run_training_diagnostic import run_from_args  # noqa: E402

from cascade_decoding.evaluation.evaluate_observable_decoder import (  # noqa: E402
    CHECKPOINT_LER_JSON_PATH,
    validate_checkpoint_ler_artifact,
)
from cascade_decoding.evaluation.plot_training_diagnostics import (  # noqa: E402
    validate_plot_artifact,
)
from cascade_decoding.training.train_observable_decoder import (  # noqa: E402
    TRAINING_JSON_PATH,
    validate_training_metrics_artifact,
)


def _read_json(path: Path) -> dict[str, object]:
    return json.loads((REPO_ROOT / path).read_text(encoding="utf-8"))


def main() -> None:
    args = Namespace(
        distances=[3],
        rounds=None,
        hidden_dim=4,
        num_conv_layers=1,
        conv_kernel_size=3,
        temporal_aggregation="last",
        train_samples=8,
        validation_samples=8,
        epochs=1,
        batch_size=4,
        optimizer="adamw",
        learning_rate=0.001,
        weight_decay=0.0,
        checkpoint_epochs=[1],
        ler_samples=4,
        threshold=0.0,
        threshold_sweep=None,
        seed=178,
        skip_evaluation=False,
    )
    summary = run_from_args(args)
    assert summary["schema_version"] == "core_training_diagnostic_run_v0"
    assert "progress_log_paths" in summary
    for log_path in summary["progress_log_paths"].values():
        full_log_path = REPO_ROOT / str(log_path)
        assert full_log_path.is_file()
        assert full_log_path.read_text(encoding="utf-8").strip()
    training = _read_json(TRAINING_JSON_PATH)
    validate_training_metrics_artifact(training)
    assert len(training["metrics"]) == 1
    assert len(training["checkpoints"]) == 1
    ler = _read_json(CHECKPOINT_LER_JSON_PATH)
    validate_checkpoint_ler_artifact(ler)
    assert len(ler["checkpoint_ler"]) == 1
    plot_summary = {
        "schema_version": "core_training_diagnostic_plots_v0",
        "plot_paths": summary["plot_paths"],
        "training_rows": len(training["metrics"]),
        "checkpoint_ler_rows": len(ler["checkpoint_ler"]),
        "claim_flags": summary["claim_flags"],
    }
    validate_plot_artifact(plot_summary)
    report_path = REPO_ROOT / "artifacts/current/reports/training_diagnostic_report.md"
    assert report_path.is_file()
    report_text = report_path.read_text(encoding="utf-8")
    assert "Diagnostic-only output" in report_text
    assert all(value is False for value in summary["claim_flags"].values())
    print("core training pipeline smoke ok")


if __name__ == "__main__":
    main()
