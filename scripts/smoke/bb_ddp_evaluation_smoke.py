"""Two-rank smoke for the BB distributed eval-only path."""

from __future__ import annotations

import os
from pathlib import Path
import sys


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


def main() -> None:
    checkpoint = os.environ.get("CASCADE_DDP_EVAL_CHECKPOINT")
    if not checkpoint:
        raise ValueError("CASCADE_DDP_EVAL_CHECKPOINT is required")
    output_root = Path(
        os.environ.get("CASCADE_DDP_EVAL_SMOKE_ROOT", "/tmp/cascade_bb_ddp_eval_smoke")
    )
    _redirect_outputs(output_root)
    sys.argv = [
        sys.argv[0],
        "--eval-only",
        "--eval-checkpoints",
        checkpoint,
        checkpoint,
        "--run-tag",
        "ddp_eval_smoke",
        "--ler-samples",
        "8",
        "--rounds",
        os.environ.get("CASCADE_DDP_EVAL_ROUNDS", "6"),
        "--physical-error-rate",
        os.environ.get("CASCADE_DDP_EVAL_PHYSICAL_ERROR_RATE", "0.001"),
        "--threshold",
        os.environ.get("CASCADE_DDP_EVAL_THRESHOLD", "-0.95"),
        "--seed",
        "13780",
        "--device",
        "cuda",
        "--ddp",
        "--quiet",
    ]
    summary = diagnostic.run_from_args(diagnostic._parse_args())
    if int(os.environ["RANK"]) != 0:
        assert summary is None
        return
    assert summary is not None
    artifact = diagnostic.json.loads(
        diagnostic.CHECKPOINT_LER_JSON_PATH.read_text(encoding="utf-8")
    )
    assert artifact["distributed"]["enabled"] is True
    assert artifact["distributed"]["world_size"] == int(os.environ["WORLD_SIZE"])
    assert artifact["distributed"]["global_ler_samples"] == 8
    assert artifact["distributed"]["local_ler_samples"] == 4
    assert len(artifact["checkpoint_ler"]) == 2
    first, second = artifact["checkpoint_ler"]
    for row in (first, second):
        assert row["sample_count"] == 8
        assert row["success_count"] + row["failure_count"] == 8
        assert row["diagnostic_config"]["same_sample_checkpoint_comparison"] is True
        assert row["diagnostic_config"]["ddp"] is True
    for key in (
        "failure_count",
        "observed_failure_rate",
        "accuracy",
        "balanced_accuracy",
        "tp",
        "tn",
        "fp",
        "fn",
    ):
        assert first[key] == second[key]
    print("bb ddp evaluation smoke ok")


if __name__ == "__main__":
    main()
