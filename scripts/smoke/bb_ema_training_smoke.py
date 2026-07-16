"""CPU smoke for BB EMA update, validation, and companion checkpoints."""

from __future__ import annotations

import os
from pathlib import Path
import sys
import tempfile

import torch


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


def _args() -> diagnostic.argparse.Namespace:
    sys.argv = [
        sys.argv[0],
        "--model-input",
        "raw-detector-mlp",
        "--run-tag",
        "ema_smoke",
        "--training-steps",
        "3",
        "--validation-steps",
        "1",
        "--train-samples",
        "4",
        "--validation-samples",
        "4",
        "--rounds",
        "3",
        "--hidden-dim",
        "4",
        "--num-message-passing-layers",
        "1",
        "--batch-size",
        "2",
        "--ema-decay",
        "0.9",
        "--validate-with-ema",
        "--cached-train-batch",
        "--checkpoint-steps",
        "3",
        "--physical-error-rate",
        "0.001",
        "--skip-bb-contract-checks",
        "--skip-evaluation",
        "--device",
        "cpu",
        "--quiet",
    ]
    return diagnostic._parse_args()


def _assert_update_rule() -> None:
    torch.manual_seed(7)
    model = torch.nn.Linear(3, 2)
    initial = {key: value.detach().clone() for key, value in model.state_dict().items()}
    ema = diagnostic._make_ema_model(model, decay=0.9)
    assert ema is not None
    with torch.no_grad():
        for parameter in model.parameters():
            parameter.add_(1.0)
    diagnostic._update_ema_model(ema, model, decay=0.9)
    for key, value in ema.state_dict().items():
        expected = initial[key] + 0.1
        torch.testing.assert_close(value, expected, rtol=0.0, atol=1e-7)


def main() -> None:
    _assert_update_rule()
    base = os.environ.get("CASCADE_EMA_SMOKE_ROOT")
    temporary_context = None if base else tempfile.TemporaryDirectory(prefix="cascade_ema_")
    root = Path(base) if base else Path(temporary_context.name)
    try:
        _redirect_outputs(root)
        torch.manual_seed(12345)
        summary = diagnostic.run_from_args(_args())
        assert summary is not None
        artifact = diagnostic.json.loads(
            diagnostic.TRAINING_JSON_PATH.read_text(encoding="utf-8")
        )
        assert all(row["validation_weight_source"] == "ema" for row in artifact["metrics"])
        checkpoint = artifact["checkpoints"][-1]
        raw_payload = diagnostic.load_checkpoint_payload(Path(checkpoint["checkpoint_path"]))
        ema_payload = diagnostic.load_checkpoint_payload(Path(checkpoint["ema_checkpoint_path"]))
        assert raw_payload["training_config"]["checkpoint_weight_source"] == "raw"
        assert ema_payload["training_config"]["checkpoint_weight_source"] == "ema"
        assert any(
            not torch.equal(raw_payload["model_state_dict"][key], ema_payload["model_state_dict"][key])
            for key in raw_payload["model_state_dict"]
        )
        print("bb ema training smoke ok")
    finally:
        if temporary_context is not None:
            temporary_context.cleanup()


if __name__ == "__main__":
    main()
