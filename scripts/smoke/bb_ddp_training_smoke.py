"""Four-rank DDP smoke for the optimizer-step BB diagnostic path."""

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
    output_root = Path(os.environ.get("CASCADE_DDP_SMOKE_ROOT", "/tmp/cascade_bb_ddp_smoke"))
    _redirect_outputs(output_root)
    sys.argv = [
        sys.argv[0],
        "--model-input",
        "spacetime-factorized-conv",
        "--run-tag",
        "ddp_smoke",
        "--training-steps",
        "2",
        "--validation-steps",
        "1",
        "--train-samples",
        "8",
        "--validation-samples",
        "8",
        "--rounds",
        "3",
        "--hidden-dim",
        "8",
        "--num-message-passing-layers",
        "1",
        "--batch-size",
        "8",
        "--gradient-accumulation-steps",
        "2",
        "--train-sample-buffer-size",
        "8",
        "--checkpoint-steps",
        "2",
        "--save-best-checkpoint",
        "--physical-error-rate",
        "0.001",
        "--skip-evaluation",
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
    artifact = diagnostic.json.loads(diagnostic.TRAINING_JSON_PATH.read_text(encoding="utf-8"))
    assert artifact["distributed"]["enabled"] is True
    assert artifact["distributed"]["world_size"] == int(os.environ["WORLD_SIZE"])
    assert artifact["distributed"]["global_batch_size"] == 8
    assert artifact["distributed"]["local_batch_size"] == 8 // int(os.environ["WORLD_SIZE"])
    assert artifact["distributed"]["gradient_accumulation_steps"] == 2
    assert artifact["distributed"]["effective_global_batch_size"] == 16
    assert len(artifact["metrics"]) == 2
    assert artifact["metrics"][-1]["samples_seen"] == 32
    assert len(artifact["checkpoints"]) == 1
    checkpoint_path = Path(artifact["checkpoints"][0]["checkpoint_path"])
    checkpoint = diagnostic.load_checkpoint_payload(checkpoint_path)
    assert checkpoint["training_config"]["ddp"] is True
    assert checkpoint["training_config"]["ddp_world_size"] == int(os.environ["WORLD_SIZE"])
    assert checkpoint["training_config"]["gradient_accumulation_steps"] == 2
    assert checkpoint["training_config"]["effective_global_batch_size"] == 16
    assert all(not key.startswith("module.") for key in checkpoint["model_state_dict"])
    print("bb ddp training smoke ok")


if __name__ == "__main__":
    main()
