"""CPU smoke for the RFC-025 precision, EMA, and LR-schedule controls."""

from __future__ import annotations

import os
from pathlib import Path
import sys
import tempfile


sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_ROOT = REPO_ROOT / "scripts"
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))

import run_bb_training_diagnostic as diagnostic  # noqa: E402


def _redirect_outputs(root: Path) -> None:
    diagnostic.CURRENT_BB_ROOT = root
    diagnostic.CHECKPOINT_DIR = root / "checkpoints"
    diagnostic.METRICS_DIR = root / "metrics"
    diagnostic.REPORT_DIR = root / "reports"
    diagnostic.LOG_DIR = root / "logs"
    diagnostic.TRAINING_JSON_PATH = diagnostic.METRICS_DIR / "bb_training_metrics.json"
    diagnostic.TRAINING_CSV_PATH = diagnostic.METRICS_DIR / "bb_training_metrics.csv"
    diagnostic.CHECKPOINT_LER_JSON_PATH = diagnostic.METRICS_DIR / "bb_checkpoint_ler.json"
    diagnostic.CHECKPOINT_LER_CSV_PATH = diagnostic.METRICS_DIR / "bb_checkpoint_ler.csv"
    diagnostic.SUMMARY_PATH = diagnostic.METRICS_DIR / "bb_training_diagnostic_run.json"
    diagnostic.REPORT_PATH = diagnostic.REPORT_DIR / "bb_training_diagnostic_report.md"
    diagnostic.TRAINING_PROGRESS_LOG_PATH = diagnostic.LOG_DIR / "bb_training_progress.log"
    diagnostic.EVALUATION_PROGRESS_LOG_PATH = diagnostic.LOG_DIR / "bb_evaluation_progress.log"


def _parse(argv: list[str]):
    previous = sys.argv
    try:
        sys.argv = [previous[0], *argv]
        return diagnostic._parse_args()
    finally:
        sys.argv = previous


def main() -> None:
    temporary = tempfile.TemporaryDirectory(prefix="cascade_stage1_")
    root = Path(os.environ.get("CASCADE_STAGE1_SMOKE_ROOT", temporary.name))
    try:
        _redirect_outputs(root)
        args = _parse(
            [
                "--model-input", "raw-detector-mlp",
                "--training-steps", "4",
                "--validation-steps", "1",
                "--train-samples", "4",
                "--validation-samples", "4",
                "--rounds", "3",
                "--hidden-dim", "4",
                "--num-message-passing-layers", "1",
                "--batch-size", "2",
                "--mixed-precision", "bf16",
                "--lr-warmup-steps", "2",
                "--lr-cosine-decay-steps", "2",
                "--lr-min-ratio", "0.1",
                "--learning-rate", "0.001",
                "--ema-decay", "0.9",
                "--validate-with-ema",
                "--cached-train-batch",
                "--physical-error-rate", "0.001",
                "--skip-bb-contract-checks",
                "--skip-evaluation",
                "--device", "cpu",
                "--quiet",
            ]
        )
        diagnostic.run_from_args(args)
        artifact = diagnostic.json.loads(
            diagnostic.TRAINING_JSON_PATH.read_text(encoding="utf-8")
        )
        learning_rates = [row["learning_rate"] for row in artifact["metrics"]]
        assert learning_rates == [0.0005, 0.001, 0.001, 0.00055]
        assert artifact["config"]["mixed_precision"] == "bf16"
        assert all(row["validation_weight_source"] == "ema" for row in artifact["metrics"])

        invalid_profile = _parse(
            [
                "--stage1-profile",
                "--model-input", "spacetime-factorized-conv",
                "--training-steps", "99",
                "--rounds", "12",
                "--loss-mode", "bce",
                "--mixed-precision", "bf16",
                "--physical-error-rate", "0.0055",
                "--curriculum-initial-physical-error-rate", "0.001",
                "--curriculum-warmup-steps", "1",
                "--curriculum-anneal-steps", "1",
                "--weight-decay", "0.003",
                "--ema-decay", "0.9998",
                "--validate-with-ema",
                "--grad-clip-norm", "1.0",
                "--lr-warmup-steps", "1",
                "--lr-cosine-decay-steps", "50",
                "--skip-evaluation",
                "--device", "cpu",
                "--quiet",
            ]
        )
        try:
            diagnostic.run_training(
                invalid_profile,
                progress=diagnostic.ProgressLogger(
                    Path("/tmp/cascade_stage1_invalid_profile.log"),
                    echo=False,
                ),
            )
        except ValueError as exc:
            assert "at most 2%" in str(exc)
        else:
            raise AssertionError("stage-1 curriculum limit was not enforced")
        print("bb stage1 training smoke ok")
    finally:
        temporary.cleanup()


if __name__ == "__main__":
    main()
