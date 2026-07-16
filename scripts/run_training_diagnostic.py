"""Run the compact observable-decoder training diagnostic pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.evaluation.evaluate_observable_decoder import (  # noqa: E402
    run_checkpoint_ler_evaluation,
)
from cascade_decoding.evaluation.plot_training_diagnostics import (  # noqa: E402
    generate_training_diagnostic_plots,
    validate_plot_artifact,
)
from cascade_decoding.training.train_observable_decoder import (  # noqa: E402
    CURRENT_ROOT,
    ObservableTrainingConfig,
    run_observable_decoder_training,
    validate_training_metrics_artifact,
)


REPORT_PATH = CURRENT_ROOT / "reports/training_diagnostic_report.md"
LOG_DIR = CURRENT_ROOT / "logs"
TRAINING_PROGRESS_LOG_PATH = LOG_DIR / "training_progress.log"
EVALUATION_PROGRESS_LOG_PATH = LOG_DIR / "evaluation_progress.log"


class ProgressLogger:
    """Print progress messages and persist them to a log file."""

    def __init__(self, path: Path, *, echo: bool) -> None:
        self.path = path
        self.echo = echo
        self.lines: list[str] = []

    def __call__(self, message: str) -> None:
        line = str(message)
        self.lines.append(line)
        if self.echo:
            print(line, flush=True)

    def save(self) -> None:
        full_path = REPO_ROOT / self.path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text("\n".join(self.lines) + ("\n" if self.lines else ""), encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run compact Cascade observable-decoder training diagnostics."
    )
    parser.add_argument("--distances", type=int, nargs="+", default=[3])
    parser.add_argument("--rounds", type=int, default=None)
    parser.add_argument("--hidden-dim", type=int, default=8)
    parser.add_argument("--num-conv-layers", type=int, default=1)
    parser.add_argument("--conv-kernel-size", type=int, default=3)
    parser.add_argument("--temporal-aggregation", default="last")
    parser.add_argument("--train-samples", type=int, default=64)
    parser.add_argument("--validation-samples", type=int, default=32)
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--optimizer", default="adamw")
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--weight-decay", type=float, default=0.0001)
    parser.add_argument("--checkpoint-epochs", type=int, nargs="+", default=[1, 2])
    parser.add_argument("--ler-samples", type=int, default=32)
    parser.add_argument("--threshold", type=float, default=0.0)
    parser.add_argument("--threshold-sweep", type=float, nargs="*", default=None)
    parser.add_argument("--seed", type=int, default=1780)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--output-root", type=Path, default=CURRENT_ROOT)
    parser.add_argument("--skip-evaluation", action="store_true")
    parser.add_argument("--quiet", action="store_true", help="Save progress logs without printing progress lines.")
    return parser.parse_args()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    full_path = REPO_ROOT / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_report(
    *,
    training_artifact: dict[str, Any],
    evaluation_artifact: dict[str, Any] | None,
    plot_artifact: dict[str, Any],
) -> None:
    full_path = REPO_ROOT / REPORT_PATH
    full_path.parent.mkdir(parents=True, exist_ok=True)
    checkpoint_count = len(training_artifact["checkpoints"])
    eval_count = 0 if evaluation_artifact is None else len(evaluation_artifact["checkpoint_ler"])
    lines = [
        "# Core Training Diagnostic Report",
        "",
        "## Scope",
        "Compact observable-decoder training, checkpoint evaluation, plotting, and report generation for model-improvement diagnostics.",
        "",
        "## Training rows",
        str(len(training_artifact["metrics"])),
        "",
        "## Checkpoints saved",
        str(checkpoint_count),
        "",
        "## Checkpoint evaluation rows",
        str(eval_count),
        "",
        "## Plot artifacts",
        *[f"- `{path}`" for path in plot_artifact["plot_paths"].values()],
        "",
        "## Progress logs",
        f"- `{TRAINING_PROGRESS_LOG_PATH}`",
        f"- `{EVALUATION_PROGRESS_LOG_PATH}`",
        "",
        "## Claim boundary",
        "Diagnostic-only output. No paper-level claim, benchmark claim, baseline-comparison claim, or general LER claim is made.",
    ]
    full_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_from_args(args: argparse.Namespace) -> dict[str, Any]:
    """Run train/evaluate/plot/report from parsed CLI arguments."""

    echo_progress = not bool(getattr(args, "quiet", False))
    train_log = ProgressLogger(TRAINING_PROGRESS_LOG_PATH, echo=echo_progress)
    eval_log = ProgressLogger(EVALUATION_PROGRESS_LOG_PATH, echo=echo_progress)
    training_config = ObservableTrainingConfig(
        distances=tuple(args.distances),
        rounds=args.rounds,
        hidden_dim=args.hidden_dim,
        num_conv_layers=args.num_conv_layers,
        conv_kernel_size=args.conv_kernel_size,
        temporal_aggregation=args.temporal_aggregation,
        train_samples=args.train_samples,
        validation_samples=args.validation_samples,
        epochs=args.epochs,
        batch_size=args.batch_size,
        optimizer=args.optimizer,
        learning_rate=args.learning_rate,
        weight_decay=args.weight_decay,
        checkpoint_epochs=tuple(args.checkpoint_epochs),
        seed=args.seed,
        device=args.device,
        output_root=args.output_root,
    )
    training_artifact = run_observable_decoder_training(
        training_config,
        progress=train_log,
    )
    train_log.save()
    validate_training_metrics_artifact(training_artifact)
    evaluation_artifact = None
    if not args.skip_evaluation and training_artifact["checkpoints"]:
        threshold_sweep = None
        if args.threshold_sweep:
            threshold_sweep = tuple(float(value) for value in args.threshold_sweep)
        evaluation_artifact = run_checkpoint_ler_evaluation(
            checkpoints=training_artifact["checkpoints"],
            samples=args.ler_samples,
            seed=args.seed + 7000,
            threshold=args.threshold,
            threshold_sweep=threshold_sweep,
            progress=eval_log,
        )
    else:
        eval_log("eval skipped")
    eval_log.save()
    plot_artifact = generate_training_diagnostic_plots()
    validate_plot_artifact(plot_artifact)
    _write_report(
        training_artifact=training_artifact,
        evaluation_artifact=evaluation_artifact,
        plot_artifact=plot_artifact,
    )
    summary = {
        "schema_version": "core_training_diagnostic_run_v0",
        "training_metrics_path": str(training_artifact["paths"]["training_json"]),
        "checkpoint_ler_path": None
        if evaluation_artifact is None
        else str(evaluation_artifact["paths"]["checkpoint_ler_json"]),
        "report_path": str(REPORT_PATH),
        "plot_paths": plot_artifact["plot_paths"],
        "progress_log_paths": {
            "training": str(TRAINING_PROGRESS_LOG_PATH),
            "evaluation": str(EVALUATION_PROGRESS_LOG_PATH),
        },
        "claim_flags": {
            "paper_level_claim": False,
            "benchmark_claim": False,
            "baseline_comparison_claim": False,
            "general_ler_claim": False,
        },
    }
    _write_json(CURRENT_ROOT / "metrics/training_diagnostic_run.json", summary)
    return summary


def main() -> None:
    summary = run_from_args(_parse_args())
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
