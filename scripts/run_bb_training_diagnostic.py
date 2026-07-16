"""Run BB Tanner-graph decoder training/evaluation diagnostics."""

from __future__ import annotations

import argparse
from contextlib import nullcontext
import copy
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import torch  # noqa: E402
import torch.distributed as dist  # noqa: E402
from torch.nn.parallel import DistributedDataParallel  # noqa: E402

from cascade_decoding.checkpoints.schema import make_minimal_checkpoint_payload  # noqa: E402
from cascade_decoding.checkpoints.torch_io import (  # noqa: E402
    load_checkpoint_payload,
    save_checkpoint_payload,
)
from cascade_decoding.codes.bb import (  # noqa: E402
    BBStimNoiseConfig,
    BBStimSampleBatch,
    BBTannerGraphBatch,
    bb_logical_supports_to_observable_specs,
    extract_bb_logical_supports,
    make_bb_detector_sample_batch,
    make_bb_memory_circuit,
    make_bb_tanner_graph_batch,
    make_bb144_code_geometry,
    split_bb_sample_batch,
)
from cascade_decoding.models.bb.cascade_bb_decoder import (  # noqa: E402
    CascadeBBDecoder,
    CascadeBBDecoderConfig,
    make_bb_factorized_relation_metadata,
)


CURRENT_BB_ROOT = Path(os.environ.get("CASCADE_BB_OUTPUT_ROOT", "artifacts/current_bb"))
CHECKPOINT_DIR = CURRENT_BB_ROOT / "checkpoints"
METRICS_DIR = CURRENT_BB_ROOT / "metrics"
REPORT_DIR = CURRENT_BB_ROOT / "reports"
LOG_DIR = CURRENT_BB_ROOT / "logs"
TRAINING_JSON_PATH = METRICS_DIR / "bb_training_metrics.json"
TRAINING_CSV_PATH = METRICS_DIR / "bb_training_metrics.csv"
CHECKPOINT_LER_JSON_PATH = METRICS_DIR / "bb_checkpoint_ler.json"
CHECKPOINT_LER_CSV_PATH = METRICS_DIR / "bb_checkpoint_ler.csv"
SUMMARY_PATH = METRICS_DIR / "bb_training_diagnostic_run.json"
REPORT_PATH = REPORT_DIR / "bb_training_diagnostic_report.md"
TRAINING_PROGRESS_LOG_PATH = LOG_DIR / "bb_training_progress.log"
EVALUATION_PROGRESS_LOG_PATH = LOG_DIR / "bb_evaluation_progress.log"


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
        description="Run compact BB Tanner-graph decoder training diagnostics."
    )
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument(
        "--training-steps",
        type=int,
        default=None,
        help=(
            "Run optimizer-step based training instead of epoch based training. "
            "When set, fresh on-the-fly train batches are used unless --cached-train-batch is also set."
        ),
    )
    parser.add_argument("--train-samples", type=int, default=32)
    parser.add_argument("--validation-samples", type=int, default=16)
    parser.add_argument("--ler-samples", type=int, default=16)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--hidden-dim", type=int, default=32)
    parser.add_argument("--num-message-passing-layers", type=int, default=2)
    parser.add_argument("--bb-bottleneck-ratio", type=int, default=4)
    parser.add_argument(
        "--mup-base-hidden-dim",
        type=int,
        default=None,
        help="Enable official MuP using this positive base width and a 2x delta width.",
    )
    parser.add_argument(
        "--bb-convolution-backend",
        choices=("pytorch", "triton"),
        default="pytorch",
    )
    parser.add_argument(
        "--compile-model",
        action="store_true",
        help="Compile the model with torch.compile before optional DDP wrapping.",
    )
    parser.add_argument(
        "--compile-mode",
        choices=("default", "reduce-overhead", "max-autotune"),
        default="default",
    )
    parser.add_argument(
        "--model-input",
        choices=("raw-detector-mlp", "spacetime-factorized-conv"),
        default="spacetime-factorized-conv",
        help=(
            "Use the BB detector-history factorized convolution decoder or a "
            "raw-detector-bit MLP diagnostic baseline."
        ),
    )
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--weight-decay", type=float, default=0.0001)
    parser.add_argument(
        "--mixed-precision",
        choices=("none", "bf16"),
        default="none",
        help="Autocast model forward and loss computation to bfloat16 when requested.",
    )
    parser.add_argument(
        "--lr-warmup-steps",
        type=int,
        default=0,
        help="Linear learning-rate warmup optimizer steps. Zero disables warmup.",
    )
    parser.add_argument(
        "--lr-cosine-decay-steps",
        type=int,
        default=0,
        help="Cosine decay steps after warmup. Zero keeps the learning rate constant.",
    )
    parser.add_argument(
        "--lr-min-ratio",
        type=float,
        default=0.1,
        help="Final learning-rate ratio used by cosine decay.",
    )
    parser.add_argument(
        "--stage1-profile",
        action="store_true",
        help="Validate the RFC-025 paper-aligned BB stage-1 configuration.",
    )
    parser.add_argument(
        "--ema-decay",
        type=float,
        default=0.0,
        help="EMA decay in [0,1). Zero disables EMA.",
    )
    parser.add_argument(
        "--validate-with-ema",
        action="store_true",
        help="Use EMA weights for validation metrics and best-checkpoint selection.",
    )
    parser.add_argument(
        "--loss-mode",
        choices=("bce", "bce-shot-softmax"),
        default="bce",
        help=(
            "Training objective. bce is bit-wise BCE. bce-shot-softmax adds a "
            "differentiable worst-observable-per-shot penalty to reduce all-observable shot failures."
        ),
    )
    parser.add_argument(
        "--shot-loss-weight",
        type=float,
        default=0.25,
        help="Weight of the shot-level penalty when --loss-mode=bce-shot-softmax.",
    )
    parser.add_argument(
        "--shot-loss-warmup-steps",
        type=int,
        default=0,
        help="Keep the shot-level penalty at 0 for this many optimizer steps.",
    )
    parser.add_argument(
        "--shot-loss-anneal-steps",
        type=int,
        default=0,
        help="Linearly anneal the shot-level penalty to --shot-loss-weight after warmup.",
    )
    parser.add_argument(
        "--normalize-shot-loss",
        action="store_true",
        help=(
            "Subtract log(num_observables) from the shot softmax term. This keeps gradients "
            "unchanged but makes the reported bce-shot-softmax loss have a zero-valued floor."
        ),
    )
    parser.add_argument("--physical-error-rate", type=float, default=0.01)
    parser.add_argument(
        "--run-tag",
        default=None,
        help=(
            "Optional checkpoint filename tag. Defaults to a physical-error-rate tag "
            "such as p001 or p003 to prevent curriculum checkpoints from overwriting."
        ),
    )
    parser.add_argument("--checkpoint-epochs", type=int, nargs="+", default=[1, 2])
    parser.add_argument(
        "--checkpoint-steps",
        type=int,
        nargs="+",
        default=None,
        help="Optimizer steps at which to save checkpoints in --training-steps mode.",
    )
    parser.add_argument(
        "--validation-steps",
        type=int,
        default=600,
        help="Step interval for validation/logging in --training-steps mode.",
    )
    parser.add_argument(
        "--save-best-checkpoint",
        action="store_true",
        help="Also save the model state with the lowest validation loss as a stable checkpoint.",
    )
    parser.add_argument(
        "--best-checkpoint-metric",
        choices=("validation_loss", "balanced_accuracy", "observed_failure_rate"),
        default="validation_loss",
        help="Metric used by --save-best-checkpoint.",
    )
    parser.add_argument(
        "--fresh-train-samples",
        action="store_true",
        help="Document and force fresh on-the-fly train sample generation in --training-steps mode.",
    )
    parser.add_argument(
        "--train-sample-buffer-size",
        type=int,
        default=0,
        help=(
            "Generate this many BB train shots at once and slice mini-batches from the buffer "
            "in --training-steps mode. 0 disables buffering."
        ),
    )
    parser.add_argument(
        "--generate-cache-only",
        action="store_true",
        help="Generate a sharded BB sample cache and exit without training.",
    )
    parser.add_argument(
        "--cache-output-path",
        type=Path,
        default=None,
        help="Output directory for --generate-cache-only. Contains manifest.json and shard_*.pt files.",
    )
    parser.add_argument(
        "--cache-shots",
        type=int,
        default=None,
        help="Number of shots to generate when --generate-cache-only is set.",
    )
    parser.add_argument(
        "--cache-shard-size",
        type=int,
        default=16384,
        help="Number of shots per shard when generating or reading a sample cache.",
    )
    parser.add_argument(
        "--train-cache-path",
        type=Path,
        default=None,
        help="Read training mini-batches from a sharded BB sample cache directory.",
    )
    parser.add_argument(
        "--validation-cache-path",
        type=Path,
        default=None,
        help="Read validation batches from a sharded BB sample cache directory.",
    )
    parser.add_argument(
        "--validation-refresh-steps",
        type=int,
        default=0,
        help=(
            "Validation batch refresh policy in --training-steps mode: 0 refreshes every validation "
            "like the legacy path, a negative value fixes the first validation batch, and a positive "
            "value refreshes after that many optimizer steps."
        ),
    )
    parser.add_argument(
        "--skip-training-validation",
        action="store_true",
        help="Disable all validation batch generation and validation forwards during step training.",
    )
    parser.add_argument(
        "--curriculum-initial-physical-error-rate",
        type=float,
        default=None,
        help="Initial physical error rate before annealing to --physical-error-rate.",
    )
    parser.add_argument(
        "--curriculum-warmup-steps",
        type=int,
        default=0,
        help="Number of initial steps held at --curriculum-initial-physical-error-rate.",
    )
    parser.add_argument(
        "--curriculum-anneal-steps",
        type=int,
        default=0,
        help="Number of steps used to linearly anneal to --physical-error-rate.",
    )
    parser.add_argument(
        "--grad-clip-norm",
        type=float,
        default=None,
        help="Optional max gradient norm applied after backward().",
    )
    parser.add_argument(
        "--gradient-accumulation-steps",
        type=int,
        default=1,
        help=(
            "Number of micro-batches accumulated before each optimizer step in "
            "--training-steps mode. Effective global batch size is "
            "--batch-size multiplied by this value."
        ),
    )
    parser.add_argument(
        "--skip-bb-contract-checks",
        action="store_true",
        help="Disable lightweight BB geometry/metadata/batch contract checks during batch creation.",
    )
    parser.add_argument("--threshold", type=float, default=0.0)
    parser.add_argument(
        "--threshold-sweep",
        action="store_true",
        help="During checkpoint evaluation, sweep thresholds and report the best balanced accuracy.",
    )
    parser.add_argument(
        "--threshold-sweep-values",
        type=float,
        nargs="+",
        default=None,
        help="Explicit threshold values to sweep during checkpoint evaluation.",
    )
    parser.add_argument("--threshold-sweep-min", type=float, default=-3.0)
    parser.add_argument("--threshold-sweep-max", type=float, default=3.0)
    parser.add_argument("--threshold-sweep-steps", type=int, default=61)
    parser.add_argument("--seed", type=int, default=1780)
    parser.add_argument(
        "--deterministic",
        action="store_true",
        help="Request deterministic PyTorch algorithms for reproducibility gates.",
    )
    parser.add_argument("--device", default="auto")
    parser.add_argument(
        "--ddp",
        action="store_true",
        help=(
            "Enable single-node distributed training or eval-only execution under torchrun. "
            "Global sample counts are divided evenly across ranks."
        ),
    )
    parser.add_argument(
        "--ddp-backend",
        choices=("auto", "nccl", "gloo"),
        default="auto",
        help="DDP process-group backend. auto selects nccl for CUDA and gloo otherwise.",
    )
    parser.add_argument(
        "--resume-from-checkpoint",
        type=Path,
        default=None,
        help="Load BB model weights from an existing checkpoint.",
    )
    parser.add_argument(
        "--eval-only",
        action="store_true",
        help="Skip training and evaluate checkpoints listed by --eval-checkpoints.",
    )
    parser.add_argument(
        "--eval-checkpoints",
        type=Path,
        nargs="+",
        default=None,
        help="Checkpoint paths to evaluate when --eval-only is set.",
    )
    parser.add_argument(
        "--cached-train-batch",
        action="store_true",
        help="Reuse one train/validation batch across epochs for fixed-batch overfit diagnostics.",
    )
    parser.add_argument("--skip-evaluation", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    return parser.parse_args()


def _round(value: float) -> float:
    return round(float(value), 8)


def _git_head() -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return "unknown"
    return result.stdout.strip() or "unknown"


def _resolve(path: Path) -> Path:
    return REPO_ROOT / path


def _resolve_device(device: str) -> torch.device:
    normalized = device.strip().lower()
    if normalized == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if normalized == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA device requested but torch.cuda.is_available() is false")
    return torch.device(normalized)


@dataclass(frozen=True)
class DistributedContext:
    """Single-node process metadata for optional distributed execution."""

    enabled: bool
    rank: int
    local_rank: int
    world_size: int
    device: torch.device
    backend: str | None

    @property
    def is_main(self) -> bool:
        return self.rank == 0


def _initialize_distributed(args: argparse.Namespace) -> DistributedContext:
    if not args.ddp:
        return DistributedContext(
            enabled=False,
            rank=0,
            local_rank=0,
            world_size=1,
            device=_resolve_device(args.device),
            backend=None,
        )
    if args.generate_cache_only:
        raise ValueError("--ddp cannot be combined with --generate-cache-only")
    if not args.eval_only:
        if args.training_steps is None:
            raise ValueError("--ddp training is supported only with --training-steps")
        if not args.skip_evaluation:
            raise ValueError("--ddp training requires --skip-evaluation")
    missing = tuple(name for name in ("RANK", "LOCAL_RANK", "WORLD_SIZE") if name not in os.environ)
    if missing:
        raise ValueError(f"--ddp must be launched with torchrun; missing environment: {missing}")
    rank = int(os.environ["RANK"])
    local_rank = int(os.environ["LOCAL_RANK"])
    world_size = int(os.environ["WORLD_SIZE"])
    if world_size <= 1:
        raise ValueError("--ddp requires WORLD_SIZE greater than 1")
    requested_device = str(args.device).strip().lower()
    if requested_device not in ("auto", "cuda"):
        raise ValueError("--ddp requires --device auto or --device cuda")
    if not torch.cuda.is_available():
        raise ValueError("--ddp requires CUDA for this BB execution path")
    if local_rank < 0 or local_rank >= torch.cuda.device_count():
        raise ValueError(
            f"LOCAL_RANK {local_rank} is outside visible CUDA device count {torch.cuda.device_count()}"
        )
    torch.cuda.set_device(local_rank)
    device = torch.device("cuda", local_rank)
    backend = "nccl" if args.ddp_backend == "auto" else str(args.ddp_backend)
    if backend != "nccl":
        raise ValueError("CUDA BB DDP currently requires the nccl backend")
    dist.init_process_group(backend=backend, init_method="env://", device_id=device)
    return DistributedContext(
        enabled=True,
        rank=rank,
        local_rank=local_rank,
        world_size=world_size,
        device=device,
        backend=backend,
    )


def _destroy_distributed(context: DistributedContext | None) -> None:
    if context is not None and context.enabled and dist.is_initialized():
        dist.destroy_process_group()


def _local_count(global_count: int, *, name: str, context: DistributedContext) -> int:
    count = int(global_count)
    if not context.enabled:
        return count
    if count % context.world_size != 0:
        raise ValueError(
            f"{name}={count} must be divisible by DDP world_size={context.world_size}"
        )
    local = count // context.world_size
    if local <= 0:
        raise ValueError(f"{name} must provide at least one sample per DDP rank")
    return local


def _distributed_mean(value: torch.Tensor, context: DistributedContext) -> torch.Tensor:
    result = value.detach().clone()
    if context.enabled:
        dist.all_reduce(result, op=dist.ReduceOp.SUM)
        result /= context.world_size
    return result


def _distributed_concat(value: torch.Tensor, context: DistributedContext) -> torch.Tensor:
    detached = value.detach().contiguous()
    if not context.enabled:
        return detached
    gathered = [torch.empty_like(detached) for _ in range(context.world_size)]
    dist.all_gather(gathered, detached)
    return torch.cat(gathered, dim=0)


def _unwrap_model(model: torch.nn.Module) -> torch.nn.Module:
    unwrapped = model
    while True:
        if isinstance(unwrapped, DistributedDataParallel):
            unwrapped = unwrapped.module
            continue
        original = getattr(unwrapped, "_orig_mod", None)
        if original is not None:
            unwrapped = original
            continue
        return unwrapped


def _autocast_context(args: argparse.Namespace, device: torch.device):
    if args.mixed_precision == "none":
        return nullcontext()
    if args.mixed_precision != "bf16":
        raise ValueError(f"unsupported mixed precision mode: {args.mixed_precision}")
    return torch.autocast(device_type=device.type, dtype=torch.bfloat16)


def _learning_rate_factor(args: argparse.Namespace, completed_steps: int) -> float:
    """Return the LR multiplier for the next optimizer update."""

    warmup_steps = int(args.lr_warmup_steps)
    decay_steps = int(args.lr_cosine_decay_steps)
    min_ratio = float(args.lr_min_ratio)
    next_step = int(completed_steps) + 1
    if warmup_steps > 0 and next_step <= warmup_steps:
        return next_step / warmup_steps
    if decay_steps <= 0:
        return 1.0
    decay_progress = min(1.0, max(0.0, (next_step - warmup_steps - 1) / decay_steps))
    cosine = 0.5 * (1.0 + math.cos(math.pi * decay_progress))
    return min_ratio + (1.0 - min_ratio) * cosine


def _make_lr_scheduler(
    optimizer: torch.optim.Optimizer,
    args: argparse.Namespace,
) -> torch.optim.lr_scheduler.LambdaLR | None:
    if int(args.lr_warmup_steps) == 0 and int(args.lr_cosine_decay_steps) == 0:
        return None
    return torch.optim.lr_scheduler.LambdaLR(
        optimizer,
        lr_lambda=lambda completed_steps: _learning_rate_factor(args, completed_steps),
    )


def _noise_config(physical_error_rate: float) -> BBStimNoiseConfig:
    return BBStimNoiseConfig(
        after_clifford_depolarization=float(physical_error_rate),
        before_round_data_depolarization=float(physical_error_rate),
        before_measure_flip_probability=float(physical_error_rate),
        after_reset_flip_probability=float(physical_error_rate),
    )


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]], columns: tuple[str, ...]) -> None:
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({column: row.get(column) for column in columns})
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(output.getvalue(), encoding="utf-8")


def _json_safe(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return tuple(_json_safe(item) for item in value)
    return value


def _args_config(args: argparse.Namespace) -> dict[str, Any]:
    return {key: _json_safe(value) for key, value in vars(args).items()}


TRAINING_CSV_COLUMNS = (
    "training_mode",
    "step",
    "epoch",
    "label",
    "rounds",
    "noise_p",
    "samples_seen",
    "train_loss",
    "validation_loss",
    "batch_loss_mean",
    "optimizer_step_count",
    "learning_rate",
    "validation_weight_source",
    "train_accuracy",
    "validation_accuracy",
    "balanced_accuracy",
    "train_success_count",
    "train_failure_count",
    "train_observed_failure_rate",
    "validation_success_count",
    "validation_failure_count",
    "observed_failure_rate",
    "train_target_positive_rate",
    "train_predicted_positive_rate",
    "validation_target_positive_rate",
    "validation_predicted_positive_rate",
    "target_positive_rate",
    "predicted_positive_rate",
    "train_logit_mean",
    "train_logit_std",
    "train_logit_min",
    "train_logit_max",
    "validation_logit_mean",
    "validation_logit_std",
    "validation_logit_min",
    "validation_logit_max",
    "tp",
    "tn",
    "fp",
    "fn",
    "checkpoint_path",
    "best_checkpoint_path",
)


CHECKPOINT_LER_CSV_COLUMNS = (
    "label",
    "checkpoint_epoch",
    "checkpoint_step",
    "checkpoint_path",
    "threshold",
    "sample_count",
    "success_count",
    "failure_count",
    "observed_failure_rate",
    "accuracy",
    "balanced_accuracy",
    "target_positive_rate",
    "predicted_positive_rate",
    "threshold_sweep_enabled",
    "threshold_sweep_best_threshold",
    "threshold_sweep_best_accuracy",
    "threshold_sweep_best_balanced_accuracy",
    "threshold_sweep_best_observed_failure_rate",
)


@dataclass(frozen=True)
class BBTrainingDataContext:
    """Reusable BB geometry/logical metadata for diagnostic training."""

    geometry: Any
    logical_supports: Any
    logical_observables: Any


def _make_data_context() -> BBTrainingDataContext:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    return BBTrainingDataContext(
        geometry=geometry,
        logical_supports=supports,
        logical_observables=z_specs,
    )


class BBCompiledSamplerCache:
    """Cache custom BB Stim circuits and compiled detector samplers by noise p."""

    def __init__(self, *, context: BBTrainingDataContext, rounds: int, seed: int) -> None:
        self.context = context
        self.rounds = int(rounds)
        self.seed = int(seed)
        self._cache: dict[tuple[float, ...], dict[str, Any]] = {}

    @staticmethod
    def _noise_key(noise: BBStimNoiseConfig) -> tuple[float, ...]:
        return (
            float(noise.after_clifford_depolarization),
            float(noise.before_round_data_depolarization),
            float(noise.before_measure_flip_probability),
            float(noise.after_reset_flip_probability),
        )

    def make_sample_batch(
        self,
        *,
        shots: int,
        noise: BBStimNoiseConfig,
    ):
        key = self._noise_key(noise)
        cached = self._cache.get(key)
        if cached is None:
            result = make_bb_memory_circuit(
                geometry=self.context.geometry,
                rounds=self.rounds,
                logical_observables=self.context.logical_observables,
                noise=noise,
            )
            sampler = result.circuit.compile_detector_sampler(seed=self.seed + len(self._cache))
            cached = {
                "result": result,
                "sampler": sampler,
                "sample_calls": 0,
            }
            self._cache[key] = cached
        result = cached["result"]
        sampler = cached["sampler"]
        cached["sample_calls"] = int(cached["sample_calls"]) + 1
        dets_and_obs = sampler.sample(shots=shots, append_observables=True)
        raw_batch = BBStimSampleBatch(
            dets_and_obs=dets_and_obs,
            num_detectors=result.circuit.num_detectors,
            num_observables=result.circuit.num_observables,
            label=self.context.geometry.label,
            rounds=self.rounds,
            shots=shots,
            seed=self.seed,
            logical_observable_status=result.logical_observable_status,
            boundary_detector_status=result.boundary_detector_status,
            noise_config=noise,
        )
        return split_bb_sample_batch(raw_batch, circuit=result.circuit)

    @property
    def cached_noise_count(self) -> int:
        return len(self._cache)


class BBStepSampleBuffer:
    """Generate a larger BB batch and feed multiple optimizer mini-batches."""

    def __init__(
        self,
        *,
        data_context: BBTrainingDataContext,
        sampler_cache: BBCompiledSamplerCache,
        device: torch.device,
        buffer_size: int,
        batch_size: int,
        rounds: int,
        generator: torch.Generator,
        check_contract: bool,
    ) -> None:
        self.data_context = data_context
        self.sampler_cache = sampler_cache
        self.device = device
        self.buffer_size = int(buffer_size)
        self.batch_size = int(batch_size)
        self.rounds = int(rounds)
        self.generator = generator
        self.check_contract = bool(check_contract)
        self._batch: dict[str, torch.Tensor] | None = None
        self._permutation: torch.Tensor | None = None
        self._cursor = 0
        self._noise_key: float | None = None
        self.refresh_count = 0

    def _refill(self, *, noise_p: float) -> None:
        shots = max(self.batch_size, self.buffer_size)
        batch = _to_device(
            _make_batch(
                shots=shots,
                seed=0,
                rounds=self.rounds,
                physical_error_rate=noise_p,
                data_context=self.data_context,
                sampler_cache=self.sampler_cache,
                check_contract=self.check_contract,
            ),
            self.device,
        )
        self._batch = batch
        self._permutation = torch.randperm(
            int(batch["gt_obs"].shape[0]),
            generator=self.generator,
            device="cpu",
        )
        self._cursor = 0
        self._noise_key = float(noise_p)
        self.refresh_count += 1

    def next_batch(self, *, noise_p: float) -> dict[str, torch.Tensor]:
        if self.buffer_size <= self.batch_size:
            return _to_device(
                _make_batch(
                    shots=self.batch_size,
                    seed=0,
                    rounds=self.rounds,
                    physical_error_rate=noise_p,
                    data_context=self.data_context,
                    sampler_cache=self.sampler_cache,
                    check_contract=self.check_contract,
                ),
                self.device,
            )
        needs_refill = (
            self._batch is None
            or self._permutation is None
            or self._noise_key != float(noise_p)
            or self._cursor + self.batch_size > int(self._permutation.shape[0])
        )
        if needs_refill:
            self._refill(noise_p=noise_p)
        assert self._batch is not None
        assert self._permutation is not None
        indices = self._permutation[self._cursor : self._cursor + self.batch_size].to(self.device)
        self._cursor += self.batch_size
        return _slice_batch(self._batch, indices)


def _to_device(batch: BBTannerGraphBatch, device: torch.device) -> dict[str, torch.Tensor]:
    return {
        "check_features": batch.check_features.to(device),
        "data_features": batch.data_features.to(device),
        "edge_index": batch.edge_index.to(device),
        "edge_basis": batch.edge_basis.to(device),
        "logical_support_index": batch.logical_support_index.to(device),
        "raw_detector_bits": batch.raw_detector_bits.to(device),
        "detector_history": batch.detector_history.to(device),
        "detector_mask": batch.detector_mask.to(device),
        "gt_obs": batch.gt_obs.to(device),
    }


def _dict_to_device(batch: dict[str, torch.Tensor], device: torch.device) -> dict[str, torch.Tensor]:
    return {
        key: value.to(device) if torch.is_tensor(value) else value
        for key, value in batch.items()
    }


def _slice_batch(
    batch: dict[str, torch.Tensor],
    indices: torch.Tensor,
) -> dict[str, torch.Tensor]:
    batch_keys = {
        "check_features",
        "data_features",
        "raw_detector_bits",
        "detector_history",
        "gt_obs",
    }
    static_keys = {
        "edge_index",
        "edge_basis",
        "logical_support_index",
        "detector_mask",
    }
    sliced: dict[str, torch.Tensor] = {}
    for key in batch_keys:
        if key in batch:
            sliced[key] = batch[key][indices]
    for key in static_keys:
        if key in batch:
            sliced[key] = batch[key]
    return sliced


def _cache_tensors_for_model_input(
    batch: BBTannerGraphBatch,
    *,
    model_input: str,
) -> dict[str, torch.Tensor]:
    full = _to_device(batch, torch.device("cpu"))
    if model_input == "spacetime-factorized-conv":
        keys = ("detector_history", "detector_mask", "logical_support_index", "gt_obs")
    elif model_input == "raw-detector-mlp":
        keys = ("raw_detector_bits", "gt_obs")
    else:
        raise ValueError(f"unsupported model_input: {model_input}")
    return {key: full[key] for key in keys}


SAMPLE_CACHE_SCHEMA_VERSION = "bb_sample_cache_v0"
SAMPLE_CACHE_SHARD_SCHEMA_VERSION = "bb_sample_cache_shard_v0"
SAMPLE_CACHE_SAMPLE_KEYS = frozenset(
    {
        "check_features",
        "data_features",
        "raw_detector_bits",
        "detector_history",
        "gt_obs",
    }
)


def _cache_path(path: Path) -> Path:
    return path if path.is_absolute() else _resolve(path)


def _validate_fixed_noise_cache_args(args: argparse.Namespace) -> None:
    if args.curriculum_initial_physical_error_rate is not None:
        raise ValueError("sample caches are fixed-p; disable curriculum when using --train-cache-path")
    if int(args.curriculum_warmup_steps) != 0 or int(args.curriculum_anneal_steps) != 0:
        raise ValueError("sample caches are fixed-p; curriculum warmup/anneal must be 0")


class BBDiskSampleCache:
    """Read sharded BB samples from disk and feed shuffled mini-batches."""

    def __init__(
        self,
        *,
        path: Path,
        model_input: str,
        rounds: int,
        physical_error_rate: float,
        batch_size: int,
        device: torch.device,
        generator: torch.Generator,
        distributed_rank: int = 0,
        distributed_world_size: int = 1,
    ) -> None:
        self.path = _cache_path(path)
        self.model_input = str(model_input)
        self.rounds = int(rounds)
        self.physical_error_rate = float(physical_error_rate)
        self.batch_size = int(batch_size)
        self.device = device
        self.generator = generator
        self.distributed_rank = int(distributed_rank)
        self.distributed_world_size = int(distributed_world_size)
        self.global_batch_size = self.batch_size * self.distributed_world_size
        self.manifest = self._load_manifest()
        self.shard_files = tuple(str(item["file"]) for item in self.manifest["shards"])
        self._shard_order = torch.empty(0, dtype=torch.long)
        self._shard_cursor = 0
        self._current_batch: dict[str, torch.Tensor] | None = None
        self._current_permutation: torch.Tensor | None = None
        self._current_cursor = 0
        self.refresh_count = 0
        if self.batch_size <= 0:
            raise ValueError("cache batch_size must be positive")
        if not 0 <= self.distributed_rank < self.distributed_world_size:
            raise ValueError("cache distributed rank must be within world size")
        if self.global_batch_size > int(self.manifest["shard_size"]):
            raise ValueError("cache global batch size must be <= cache shard size")
        if len(self.shard_files) <= 0:
            raise ValueError("sample cache has no shards")

    def _load_manifest(self) -> dict[str, Any]:
        manifest_path = self.path / "manifest.json"
        if not manifest_path.exists():
            raise FileNotFoundError(f"sample cache manifest not found: {manifest_path}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("schema_version") != SAMPLE_CACHE_SCHEMA_VERSION:
            raise ValueError("sample cache schema_version mismatch")
        if str(manifest.get("model_input")) != self.model_input:
            raise ValueError(
                "sample cache model_input mismatch: "
                f"{manifest.get('model_input')} != {self.model_input}"
            )
        if int(manifest.get("rounds")) != self.rounds:
            raise ValueError(
                f"sample cache rounds mismatch: {manifest.get('rounds')} != {self.rounds}"
            )
        cached_p = float(manifest.get("physical_error_rate"))
        if not math.isclose(cached_p, self.physical_error_rate, rel_tol=0.0, abs_tol=1e-12):
            raise ValueError(
                "sample cache physical_error_rate mismatch: "
                f"{cached_p} != {self.physical_error_rate}"
            )
        return manifest

    def _reset_shard_order(self) -> None:
        self._shard_order = torch.randperm(
            len(self.shard_files),
            generator=self.generator,
            device="cpu",
        )
        self._shard_cursor = 0

    def _load_next_shard(self) -> None:
        tensors: dict[str, torch.Tensor] | None = None
        shots = 0
        for _ in range(len(self.shard_files)):
            if self._shard_cursor >= int(self._shard_order.shape[0]):
                self._reset_shard_order()
            shard_index = int(self._shard_order[self._shard_cursor].item())
            self._shard_cursor += 1
            shard_path = self.path / self.shard_files[shard_index]
            shard = torch.load(shard_path, map_location="cpu")
            if shard.get("schema_version") != SAMPLE_CACHE_SHARD_SCHEMA_VERSION:
                raise ValueError(f"sample cache shard schema mismatch: {shard_path}")
            candidate_tensors = dict(shard["tensors"])
            candidate_shots = int(candidate_tensors["gt_obs"].shape[0])
            if candidate_shots >= self.global_batch_size:
                tensors = candidate_tensors
                shots = candidate_shots
                break
        if tensors is None:
            raise ValueError("no sample cache shard is large enough for requested batch_size")
        self._current_batch = tensors
        self._current_permutation = torch.randperm(
            shots,
            generator=self.generator,
            device="cpu",
        )
        self._current_cursor = 0
        self.refresh_count += 1

    def next_batch(self) -> dict[str, torch.Tensor]:
        needs_shard = (
            self._current_batch is None
            or self._current_permutation is None
            or self._current_cursor + self.global_batch_size > int(self._current_permutation.shape[0])
        )
        if needs_shard:
            self._load_next_shard()
        assert self._current_batch is not None
        assert self._current_permutation is not None
        global_indices = self._current_permutation[
            self._current_cursor : self._current_cursor + self.global_batch_size
        ]
        local_start = self.distributed_rank * self.batch_size
        indices = global_indices[local_start : local_start + self.batch_size]
        self._current_cursor += self.global_batch_size
        return _dict_to_device(_slice_batch(self._current_batch, indices), self.device)


def generate_sample_cache(args: argparse.Namespace, *, progress: ProgressLogger) -> dict[str, Any]:
    if args.cache_output_path is None:
        raise ValueError("--generate-cache-only requires --cache-output-path")
    if args.cache_shots is None or int(args.cache_shots) <= 0:
        raise ValueError("--generate-cache-only requires positive --cache-shots")
    if int(args.cache_shard_size) <= 0:
        raise ValueError("--cache-shard-size must be positive")
    _validate_fixed_noise_cache_args(args)
    output_path = _cache_path(args.cache_output_path)
    if output_path.exists() and any(output_path.iterdir()):
        raise FileExistsError(f"cache output path is not empty: {output_path}")
    output_path.mkdir(parents=True, exist_ok=True)

    data_context = _make_data_context()
    sampler_cache = BBCompiledSamplerCache(
        context=data_context,
        rounds=args.rounds,
        seed=args.seed + 45000,
    )
    total_shots = int(args.cache_shots)
    shard_size = int(args.cache_shard_size)
    remaining = total_shots
    shard_index = 0
    shards: list[dict[str, Any]] = []
    tensor_keys: tuple[str, ...] | None = None
    progress(
        (
            "bb sample cache start "
            f"path={args.cache_output_path} shots={total_shots} shard_size={shard_size} "
            f"rounds={args.rounds} noise_p={args.physical_error_rate} model_input={args.model_input}"
        )
    )
    while remaining > 0:
        shots = min(shard_size, remaining)
        batch = _make_batch(
            shots=shots,
            seed=args.seed + 90000 + shard_index,
            rounds=args.rounds,
            physical_error_rate=args.physical_error_rate,
            data_context=data_context,
            sampler_cache=sampler_cache,
            check_contract=not args.skip_bb_contract_checks,
        )
        tensors = _cache_tensors_for_model_input(batch, model_input=args.model_input)
        tensor_keys = tuple(sorted(tensors))
        shard_name = f"shard_{shard_index:06d}.pt"
        torch.save(
            {
                "schema_version": SAMPLE_CACHE_SHARD_SCHEMA_VERSION,
                "shard_index": shard_index,
                "shots": shots,
                "tensors": tensors,
            },
            output_path / shard_name,
        )
        shards.append({"index": shard_index, "file": shard_name, "shots": shots})
        remaining -= shots
        shard_index += 1
        progress(
            (
                "bb sample cache shard saved "
                f"shard={shard_index}/{math.ceil(total_shots / shard_size)} "
                f"shots_done={total_shots - remaining}/{total_shots} file={shard_name}"
            )
        )
    manifest = {
        "schema_version": SAMPLE_CACHE_SCHEMA_VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "current_head": _git_head(),
        "claim_scope": "diagnostic sample cache only",
        "paper_level_claim": False,
        "benchmark_claim": False,
        "model_input": args.model_input,
        "label": data_context.geometry.label,
        "rounds": int(args.rounds),
        "physical_error_rate": float(args.physical_error_rate),
        "noise_config": _json_safe(_noise_config(float(args.physical_error_rate)).__dict__),
        "shots": total_shots,
        "shard_size": shard_size,
        "num_shards": len(shards),
        "seed": int(args.seed),
        "tensor_keys": tensor_keys or (),
        "sample_axis_keys": tuple(
            key for key in (tensor_keys or ()) if key in SAMPLE_CACHE_SAMPLE_KEYS
        ),
        "static_keys": tuple(
            key for key in (tensor_keys or ()) if key not in SAMPLE_CACHE_SAMPLE_KEYS
        ),
        "shards": shards,
        "config": _args_config(args),
    }
    (output_path / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    progress(f"bb sample cache saved manifest={output_path / 'manifest.json'}")
    return {
        "schema_version": "bb_sample_cache_generation_run_v0",
        "cache_path": str(args.cache_output_path),
        "manifest_path": str(output_path / "manifest.json"),
        "manifest": manifest,
    }


def _validate_bb_batch_contract(
    batch: BBTannerGraphBatch,
    *,
    context: BBTrainingDataContext,
    shots: int,
    rounds: int,
) -> None:
    geometry = context.geometry
    if int(batch.gt_obs.shape[0]) != int(shots):
        raise ValueError("BB batch gt_obs shot count does not match requested shots")
    if tuple(batch.gt_obs.shape) != (int(shots), int(geometry.num_obs)):
        raise ValueError("BB batch gt_obs shape does not match BB geometry")
    if int(batch.raw_detector_bits.shape[0]) != int(shots):
        raise ValueError("BB raw_detector_bits shot count does not match requested shots")
    if tuple(batch.check_features.shape) != (
        int(shots),
        int(geometry.num_z_checks + geometry.num_x_checks),
        3,
    ):
        raise ValueError("BB check_features shape does not match BB check geometry")
    if tuple(batch.data_features.shape) != (int(shots), int(geometry.num_data_qubits), 1):
        raise ValueError("BB data_features shape does not match BB data geometry")
    if tuple(batch.detector_history.shape)[0] != int(shots):
        raise ValueError("BB detector_history shot count does not match requested shots")
    if tuple(batch.detector_history.shape)[2:] != (2, int(geometry.m), int(geometry.n)):
        raise ValueError("BB detector_history spatial/basis shape does not match geometry")
    if tuple(batch.detector_mask.shape) != tuple(batch.detector_history.shape)[1:]:
        raise ValueError("BB detector_mask shape must match detector_history without batch")
    if int(batch.detector_mask.sum().item()) != int(batch.raw_detector_bits.shape[1]):
        raise ValueError("BB detector_mask detector count does not match raw detector width")
    if tuple(batch.edge_index.shape)[0] != 2:
        raise ValueError("BB edge_index must have shape (2, E)")
    if int(batch.edge_index.shape[1]) != int(batch.edge_basis.shape[0]):
        raise ValueError("BB edge_index and edge_basis sizes disagree")
    if int(batch.edge_index.shape[1]) != int(batch.metadata["num_edges"]):
        raise ValueError("BB metadata num_edges does not match edge_index")
    if int(batch.edge_index[0].min().item()) < 0 or int(batch.edge_index[1].min().item()) < 0:
        raise ValueError("BB edge_index contains negative indices")
    if int(batch.edge_index[0].max().item()) >= int(geometry.num_z_checks + geometry.num_x_checks):
        raise ValueError("BB edge_index check node out of range")
    if int(batch.edge_index[1].max().item()) >= int(geometry.num_data_qubits):
        raise ValueError("BB edge_index data node out of range")
    if tuple(batch.logical_support_index.shape)[0] != 2:
        raise ValueError("BB logical_support_index must have shape (2, S)")
    if int(batch.logical_support_index.shape[1]) <= 0:
        raise ValueError("BB logical_support_index must not be empty")
    if int(batch.logical_support_index[0].min().item()) < 0:
        raise ValueError("BB logical support observable index contains negatives")
    if int(batch.logical_support_index[0].max().item()) >= int(geometry.num_obs):
        raise ValueError("BB logical support observable index out of range")
    if int(batch.logical_support_index[1].min().item()) < 0:
        raise ValueError("BB logical support data index contains negatives")
    if int(batch.logical_support_index[1].max().item()) >= int(geometry.num_data_qubits):
        raise ValueError("BB logical support data index out of range")
    metadata = batch.metadata
    expected_metadata = {
        "label": geometry.label,
        "input_format": "bb_detector_history_and_tanner_graph_v0",
        "detector_history_format": "B,T,check_basis,m,n",
        "check_basis_axis": ("Z", "X"),
        "check_basis_coord_values": {"Z": 2.0, "X": 3.0},
        "check_node_order": ("Z checks", "X checks"),
        "data_node_order": ("A data block", "B data block"),
        "bb_matrix_blocks": {"H_Z": ("A", "B"), "H_X": ("B^T", "A^T")},
    }
    for key, expected_value in expected_metadata.items():
        if metadata.get(key) != expected_value:
            raise ValueError(f"BB batch metadata mismatch for {key}")
    if metadata.get("a_terms") != tuple((int(dx), int(dy)) for dx, dy in geometry.a_terms):
        raise ValueError("BB batch metadata a_terms do not match geometry")
    if metadata.get("b_terms") != tuple((int(dx), int(dy)) for dx, dy in geometry.b_terms):
        raise ValueError("BB batch metadata b_terms do not match geometry")
    if int(metadata.get("num_check_nodes", -1)) != int(geometry.num_z_checks + geometry.num_x_checks):
        raise ValueError("BB metadata num_check_nodes does not match geometry")
    if int(metadata.get("num_data_nodes", -1)) != int(geometry.num_data_qubits):
        raise ValueError("BB metadata num_data_nodes does not match geometry")
    if int(batch.metadata.get("raw_detector_feature_dim", -1)) != int(batch.raw_detector_bits.shape[1]):
        raise ValueError("BB raw detector feature dim metadata does not match tensor")


def _forward_model(
    model: torch.nn.Module,
    batch: dict[str, torch.Tensor],
    *,
    model_input: str,
) -> torch.Tensor:
    if model_input == "raw-detector-mlp":
        return model(raw_detector_bits=batch["raw_detector_bits"])
    if model_input == "spacetime-factorized-conv":
        return model(
            detector_history=batch["detector_history"],
            detector_mask=batch["detector_mask"],
            logical_support_index=batch["logical_support_index"],
        )
    raise ValueError(f"unsupported model_input: {model_input}")


def _make_batch(
    *,
    shots: int,
    seed: int,
    rounds: int,
    physical_error_rate: float,
    data_context: BBTrainingDataContext | None = None,
    sampler_cache: BBCompiledSamplerCache | None = None,
    check_contract: bool = True,
) -> BBTannerGraphBatch:
    context = _make_data_context() if data_context is None else data_context
    noise = _noise_config(physical_error_rate)
    if sampler_cache is None:
        samples = make_bb_detector_sample_batch(
            geometry=context.geometry,
            rounds=rounds,
            shots=shots,
            seed=seed,
            logical_observables=context.logical_observables,
            noise=noise,
        )
    else:
        samples = sampler_cache.make_sample_batch(
            shots=shots,
            noise=noise,
        )
    batch = make_bb_tanner_graph_batch(
        samples,
        geometry=context.geometry,
        logical_supports=context.logical_supports,
    )
    if check_contract:
        _validate_bb_batch_contract(
            batch,
            context=context,
            shots=shots,
            rounds=rounds,
        )
    return batch


def _binary_metrics(logits: torch.Tensor, targets: torch.Tensor, *, threshold: float) -> dict[str, Any]:
    predictions = (logits >= threshold).to(dtype=torch.int64)
    target_bits = targets.to(dtype=torch.int64)
    total = int(target_bits.numel())
    correct = int((predictions == target_bits).sum().detach().cpu().item())
    tp = int(((predictions == 1) & (target_bits == 1)).sum().detach().cpu().item())
    tn = int(((predictions == 0) & (target_bits == 0)).sum().detach().cpu().item())
    fp = int(((predictions == 1) & (target_bits == 0)).sum().detach().cpu().item())
    fn = int(((predictions == 0) & (target_bits == 1)).sum().detach().cpu().item())
    tpr = 0.0 if tp + fn == 0 else tp / (tp + fn)
    tnr = 0.0 if tn + fp == 0 else tn / (tn + fp)
    return {
        "accuracy": _round(correct / total),
        "balanced_accuracy": _round((tpr + tnr) / 2.0),
        "target_positive_rate": _round((tp + fn) / total),
        "predicted_positive_rate": _round((tp + fp) / total),
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
    }


def _logit_stats(logits: torch.Tensor) -> dict[str, Any]:
    values = logits.detach().float()
    return {
        "logit_mean": _round(float(values.mean().cpu())),
        "logit_std": _round(float(values.std(unbiased=False).cpu())),
        "logit_min": _round(float(values.min().cpu())),
        "logit_max": _round(float(values.max().cpu())),
    }


def _failure_metrics(logits: torch.Tensor, targets: torch.Tensor, *, threshold: float) -> dict[str, Any]:
    predictions = (logits >= threshold).to(dtype=torch.int64)
    target_bits = targets.to(dtype=torch.int64)
    per_shot_failure = (predictions != target_bits).any(dim=1)
    failures = int(per_shot_failure.sum().detach().cpu().item())
    shots = int(target_bits.shape[0])
    return {
        "sample_count": shots,
        "success_count": shots - failures,
        "failure_count": failures,
        "observed_failure_rate": _round(failures / shots),
    }


def _training_loss(
    logits: torch.Tensor,
    targets: torch.Tensor,
    *,
    loss_mode: str,
    shot_loss_weight: float,
    normalize_shot_loss: bool,
) -> torch.Tensor:
    per_observable = torch.nn.functional.binary_cross_entropy_with_logits(
        logits,
        targets,
        reduction="none",
    )
    bit_loss = per_observable.mean()
    if loss_mode == "bce":
        return bit_loss
    if loss_mode != "bce-shot-softmax":
        raise ValueError(f"unsupported loss_mode: {loss_mode}")
    if shot_loss_weight < 0:
        raise ValueError("shot_loss_weight must be non-negative")
    # Smooth max over observable losses within a shot. This keeps bit-wise BCE
    # while putting extra pressure on the observable most likely to cause a
    # per-shot logical failure.
    shot_loss = torch.logsumexp(per_observable, dim=1).mean()
    if normalize_shot_loss:
        shot_loss = shot_loss - math.log(float(per_observable.shape[1]))
    return bit_loss + float(shot_loss_weight) * shot_loss


def _effective_shot_loss_weight(args: argparse.Namespace, step: int) -> float:
    if args.loss_mode != "bce-shot-softmax":
        return 0.0
    target_weight = float(args.shot_loss_weight)
    warmup_steps = max(0, int(args.shot_loss_warmup_steps))
    anneal_steps = max(0, int(args.shot_loss_anneal_steps))
    if int(step) <= warmup_steps:
        return 0.0
    if anneal_steps <= 0:
        return target_weight
    progress = min(1.0, max(0.0, (int(step) - warmup_steps) / anneal_steps))
    return target_weight * progress


def _checkpoint_score(row: dict[str, Any], metric: str) -> float:
    if metric == "validation_loss":
        return float(row["validation_loss"])
    if metric == "balanced_accuracy":
        return float(row["balanced_accuracy"])
    if metric == "observed_failure_rate":
        return float(row["observed_failure_rate"])
    raise ValueError(f"unsupported best checkpoint metric: {metric}")


def _checkpoint_is_better(
    *,
    candidate: float,
    best: float | None,
    metric: str,
) -> bool:
    if best is None:
        return True
    if metric == "validation_loss":
        return candidate < best
    if metric == "balanced_accuracy":
        return candidate > best
    if metric == "observed_failure_rate":
        return candidate < best
    raise ValueError(f"unsupported best checkpoint metric: {metric}")


def _threshold_sweep_values(args: argparse.Namespace) -> tuple[float, ...]:
    if args.threshold_sweep_values is not None:
        values = tuple(float(value) for value in args.threshold_sweep_values)
        if not values:
            raise ValueError("threshold_sweep_values must not be empty")
        return values
    steps = int(args.threshold_sweep_steps)
    if steps < 2:
        raise ValueError("threshold_sweep_steps must be at least 2")
    minimum = float(args.threshold_sweep_min)
    maximum = float(args.threshold_sweep_max)
    if maximum <= minimum:
        raise ValueError("threshold_sweep_max must be greater than threshold_sweep_min")
    return tuple(float(value) for value in torch.linspace(minimum, maximum, steps).tolist())


def _threshold_sweep_metrics(
    logits: torch.Tensor,
    targets: torch.Tensor,
    *,
    thresholds: tuple[float, ...],
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for threshold in thresholds:
        failure = _failure_metrics(logits, targets, threshold=threshold)
        binary = _binary_metrics(logits.detach(), targets, threshold=threshold)
        rows.append(
            {
                "threshold": _round(threshold),
                **failure,
                **binary,
            }
        )
    best = max(
        rows,
        key=lambda row: (
            float(row["balanced_accuracy"]),
            float(row["accuracy"]),
            -float(row["observed_failure_rate"]),
        ),
    )
    return {
        "thresholds": rows,
        "best": dict(best),
    }


def _noise_p_for_step(args: argparse.Namespace, step: int) -> float:
    target = float(args.physical_error_rate)
    initial = args.curriculum_initial_physical_error_rate
    if initial is None:
        return target
    initial = float(initial)
    warmup_steps = max(0, int(args.curriculum_warmup_steps))
    anneal_steps = max(0, int(args.curriculum_anneal_steps))
    if step <= warmup_steps:
        return initial
    if anneal_steps <= 0:
        return target
    anneal_progress = min(1.0, max(0.0, (step - warmup_steps) / anneal_steps))
    return initial + (target - initial) * anneal_progress


def _make_metric_row(
    *,
    training_mode: str,
    step: int | None,
    epoch: int | None,
    geometry_label: str,
    rounds: int,
    noise_p: float,
    samples_seen: int,
    train_loss: torch.Tensor,
    validation_loss: torch.Tensor,
    batch_loss_mean: float,
    optimizer_step_count: int,
    learning_rate: float,
    train_logits: torch.Tensor,
    train_targets: torch.Tensor,
    validation_logits: torch.Tensor,
    validation_targets: torch.Tensor,
    threshold: float,
) -> dict[str, Any]:
    train_metrics = _binary_metrics(train_logits.detach(), train_targets, threshold=threshold)
    val_metrics = _binary_metrics(validation_logits.detach(), validation_targets, threshold=threshold)
    train_failure = _failure_metrics(train_logits.detach(), train_targets, threshold=threshold)
    val_failure = _failure_metrics(validation_logits.detach(), validation_targets, threshold=threshold)
    train_logit_stats = _logit_stats(train_logits)
    val_logit_stats = _logit_stats(validation_logits)
    return {
        "training_mode": training_mode,
        "step": "" if step is None else step,
        "epoch": "" if epoch is None else epoch,
        "label": geometry_label,
        "rounds": rounds,
        "noise_p": _round(noise_p),
        "samples_seen": samples_seen,
        "train_loss": _round(float(train_loss.detach().cpu())),
        "validation_loss": _round(float(validation_loss.detach().cpu())),
        "batch_loss_mean": _round(batch_loss_mean),
        "optimizer_step_count": optimizer_step_count,
        "learning_rate": _round(learning_rate),
        "train_accuracy": train_metrics["accuracy"],
        "validation_accuracy": val_metrics["accuracy"],
        "balanced_accuracy": val_metrics["balanced_accuracy"],
        "train_success_count": train_failure["success_count"],
        "train_failure_count": train_failure["failure_count"],
        "train_observed_failure_rate": train_failure["observed_failure_rate"],
        "validation_success_count": val_failure["success_count"],
        "validation_failure_count": val_failure["failure_count"],
        "observed_failure_rate": val_failure["observed_failure_rate"],
        "train_target_positive_rate": train_metrics["target_positive_rate"],
        "train_predicted_positive_rate": train_metrics["predicted_positive_rate"],
        "validation_target_positive_rate": val_metrics["target_positive_rate"],
        "validation_predicted_positive_rate": val_metrics["predicted_positive_rate"],
        "target_positive_rate": val_metrics["target_positive_rate"],
        "predicted_positive_rate": val_metrics["predicted_positive_rate"],
        "train_logit_mean": train_logit_stats["logit_mean"],
        "train_logit_std": train_logit_stats["logit_std"],
        "train_logit_min": train_logit_stats["logit_min"],
        "train_logit_max": train_logit_stats["logit_max"],
        "validation_logit_mean": val_logit_stats["logit_mean"],
        "validation_logit_std": val_logit_stats["logit_std"],
        "validation_logit_min": val_logit_stats["logit_min"],
        "validation_logit_max": val_logit_stats["logit_max"],
        "tp": val_metrics["tp"],
        "tn": val_metrics["tn"],
        "fp": val_metrics["fp"],
        "fn": val_metrics["fn"],
    }


class BBRawDetectorMLP(torch.nn.Module):
    """Raw-detector-bit baseline used to diagnose BB target learnability."""

    def __init__(
        self,
        *,
        input_dim: int,
        num_observables: int,
        hidden_dim: int,
        num_hidden_layers: int,
    ) -> None:
        super().__init__()
        if input_dim <= 0:
            raise ValueError("input_dim must be positive")
        if num_observables <= 0:
            raise ValueError("num_observables must be positive")
        if hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if num_hidden_layers <= 0:
            raise ValueError("num_hidden_layers must be positive")

        layers: list[torch.nn.Module] = []
        current_dim = input_dim
        for _ in range(num_hidden_layers):
            layers.append(torch.nn.Linear(current_dim, hidden_dim))
            layers.append(torch.nn.SiLU())
            current_dim = hidden_dim
        layers.append(torch.nn.Linear(current_dim, num_observables))
        self.network = torch.nn.Sequential(*layers)

    def forward(self, *, raw_detector_bits: torch.Tensor) -> torch.Tensor:
        if raw_detector_bits.ndim != 2:
            raise ValueError("raw_detector_bits must have shape (B, num_detectors)")
        return self.network(raw_detector_bits.float())


def _raw_detector_feature_dim(*, rounds: int) -> int:
    geometry = make_bb144_code_geometry()
    core_detector_count = max(0, int(rounds) - 1) * (
        geometry.num_z_checks + geometry.num_x_checks
    )
    return core_detector_count + 2 * geometry.num_z_checks


def _model_from_config(
    *,
    model_input: str,
    hidden_dim: int,
    num_message_passing_layers: int,
    rounds: int,
    bb_bottleneck_ratio: int = 4,
    bb_convolution_backend: str = "pytorch",
    parameterization: str = "standard",
) -> torch.nn.Module:
    geometry = make_bb144_code_geometry()
    if model_input == "raw-detector-mlp":
        return BBRawDetectorMLP(
            input_dim=_raw_detector_feature_dim(rounds=rounds),
            num_observables=geometry.num_obs,
            hidden_dim=hidden_dim,
            num_hidden_layers=num_message_passing_layers,
        )
    if model_input == "spacetime-factorized-conv":
        return CascadeBBDecoder(
            geometry=geometry,
            num_observables=geometry.num_obs,
            config=CascadeBBDecoderConfig(
                hidden_dim=hidden_dim,
                num_conv_layers=num_message_passing_layers,
                bottleneck_ratio=bb_bottleneck_ratio,
                convolution_backend=bb_convolution_backend,
                parameterization=parameterization,
            ),
        )
    raise ValueError(f"unsupported model_input: {model_input}")


def _configure_mup_model(model: torch.nn.Module, *, args: argparse.Namespace) -> None:
    """Attach official MuP base shapes and rescale freshly initialized parameters."""

    if args.mup_base_hidden_dim is None:
        return
    _set_mup_base_shapes(
        model,
        model_input=args.model_input,
        base_width=int(args.mup_base_hidden_dim),
        num_message_passing_layers=args.num_message_passing_layers,
        rounds=args.rounds,
        bb_bottleneck_ratio=args.bb_bottleneck_ratio,
    )


def _set_mup_base_shapes(
    model: torch.nn.Module,
    *,
    model_input: str,
    base_width: int,
    num_message_passing_layers: int,
    rounds: int,
    bb_bottleneck_ratio: int,
) -> None:
    """Set MuP shapes for fresh construction or checkpoint reconstruction."""

    try:
        import mup
    except ImportError as error:
        raise RuntimeError(
            "--mup-base-hidden-dim requires the optional 'mup' dependency"
        ) from error
    delta_width = 2 * base_width
    base_model = _model_from_config(
        model_input=model_input,
        hidden_dim=base_width,
        num_message_passing_layers=num_message_passing_layers,
        rounds=rounds,
        bb_bottleneck_ratio=bb_bottleneck_ratio,
        bb_convolution_backend="pytorch",
        parameterization="mup",
    )
    delta_model = _model_from_config(
        model_input=model_input,
        hidden_dim=delta_width,
        num_message_passing_layers=num_message_passing_layers,
        rounds=rounds,
        bb_bottleneck_ratio=bb_bottleneck_ratio,
        bb_convolution_backend="pytorch",
        parameterization="mup",
    )
    mup.set_base_shapes(model, base_model, delta=delta_model)


def _checkpoint_stem(model_input: str) -> str:
    return {
        "raw-detector-mlp": "bb144_raw_detector_mlp",
        "spacetime-factorized-conv": "bb144_spacetime_factorized_conv",
    }[model_input]


def _physical_error_rate_tag(physical_error_rate: float) -> str:
    scaled = int(round(float(physical_error_rate) * 1_000_000))
    tag = f"{scaled:06d}".rstrip("0")
    return f"p{tag or '0'}"


def _checkpoint_run_tag(args: argparse.Namespace) -> str:
    if args.run_tag is not None and str(args.run_tag).strip():
        normalized = str(args.run_tag).strip().replace("/", "_").replace("\\", "_")
        return normalized
    return _physical_error_rate_tag(float(args.physical_error_rate))


def _save_checkpoint(
    *,
    model: torch.nn.Module,
    epoch: int,
    args: argparse.Namespace,
    metric_snapshot: dict[str, Any],
    checkpoint_name: str | None = None,
    step: int | None = None,
    weight_source: str = "raw",
    optimizer: torch.optim.Optimizer | None = None,
    lr_scheduler: torch.optim.lr_scheduler.LRScheduler | None = None,
    ema_model: torch.nn.Module | None = None,
    generator: torch.Generator | None = None,
) -> dict[str, Any]:
    if weight_source not in ("raw", "ema"):
        raise ValueError(f"unsupported checkpoint weight source: {weight_source}")
    checkpoint_model = _unwrap_model(model)
    checkpoint_stem = _checkpoint_stem(args.model_input)
    run_tag = _checkpoint_run_tag(args)
    checkpoint_prefix = f"{checkpoint_stem}_{run_tag}"
    checkpoint_file = checkpoint_name or f"{checkpoint_prefix}_epoch_{epoch:03d}"
    path = CHECKPOINT_DIR / f"{checkpoint_file}.pt"
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    geometry = make_bb144_code_geometry()
    relation_metadata = (
        make_bb_factorized_relation_metadata(geometry)
        if args.model_input == "spacetime-factorized-conv"
        else None
    )
    payload = make_minimal_checkpoint_payload(
        git_commit=_git_head(),
        model_class={
            "raw-detector-mlp": "BBRawDetectorMLP",
            "spacetime-factorized-conv": "CascadeBBDecoder",
        }[args.model_input],
        model_config={
            "model_input": args.model_input,
            "hidden_dim": args.hidden_dim,
            "num_message_passing_layers": args.num_message_passing_layers,
            "rounds": args.rounds,
            "bb_bottleneck_ratio": args.bb_bottleneck_ratio,
            "bb_convolution_backend": args.bb_convolution_backend,
            "parameterization": "mup" if args.mup_base_hidden_dim is not None else "standard",
            "mup_base_hidden_dim": args.mup_base_hidden_dim,
            "mup_delta_hidden_dim": None
            if args.mup_base_hidden_dim is None
            else 2 * int(args.mup_base_hidden_dim),
            "checkpoint_run_tag": run_tag,
            "bb_factorized_relation_metadata": relation_metadata,
            "raw_detector_feature_dim": _raw_detector_feature_dim(rounds=args.rounds)
            if args.model_input == "raw-detector-mlp"
            else None,
        },
        model_state_dict={
            key: value.detach().cpu() for key, value in checkpoint_model.state_dict().items()
        },
        training_config={
            "training_mode": "step" if args.training_steps is not None else "epoch",
            "epochs": args.epochs,
            "training_steps": args.training_steps,
            "train_samples": args.train_samples,
            "validation_samples": args.validation_samples,
            "batch_size": args.batch_size,
            "learning_rate": args.learning_rate,
            "mixed_precision": args.mixed_precision,
            "lr_warmup_steps": args.lr_warmup_steps,
            "lr_cosine_decay_steps": args.lr_cosine_decay_steps,
            "lr_min_ratio": args.lr_min_ratio,
            "stage1_profile": bool(args.stage1_profile),
            "weight_decay": args.weight_decay,
            "mup_base_hidden_dim": args.mup_base_hidden_dim,
            "ema_decay": args.ema_decay,
            "validate_with_ema": bool(args.validate_with_ema),
            "loss_mode": args.loss_mode,
            "shot_loss_weight": args.shot_loss_weight,
            "shot_loss_warmup_steps": args.shot_loss_warmup_steps,
            "shot_loss_anneal_steps": args.shot_loss_anneal_steps,
            "normalize_shot_loss": bool(args.normalize_shot_loss),
            "best_checkpoint_metric": args.best_checkpoint_metric,
            "physical_error_rate": args.physical_error_rate,
            "curriculum_initial_physical_error_rate": args.curriculum_initial_physical_error_rate,
            "curriculum_warmup_steps": args.curriculum_warmup_steps,
            "curriculum_anneal_steps": args.curriculum_anneal_steps,
            "checkpoint_steps": args.checkpoint_steps,
            "validation_steps": args.validation_steps,
            "train_sample_buffer_size": args.train_sample_buffer_size,
            "train_cache_path": None
            if args.train_cache_path is None
            else str(args.train_cache_path),
            "validation_cache_path": None
            if args.validation_cache_path is None
            else str(args.validation_cache_path),
            "validation_refresh_steps": args.validation_refresh_steps,
            "grad_clip_norm": args.grad_clip_norm,
            "gradient_accumulation_steps": args.gradient_accumulation_steps,
            "effective_global_batch_size": (
                args.batch_size * args.gradient_accumulation_steps
            ),
            "bb_contract_checks": not bool(args.skip_bb_contract_checks),
            "run_tag": args.run_tag,
            "resume_from_checkpoint": None
            if args.resume_from_checkpoint is None
            else str(args.resume_from_checkpoint),
            "checkpoint_weight_source": weight_source,
            "cached_train_batch": bool(args.cached_train_batch),
            "fresh_train_samples": bool(args.fresh_train_samples),
            "save_best_checkpoint": bool(args.save_best_checkpoint),
            "ddp": bool(args.ddp),
            "ddp_world_size": int(os.environ.get("WORLD_SIZE", "1")) if args.ddp else 1,
        },
        geometry_config={
            "code_family": "bb",
            "label": "BB144",
            "rounds": args.rounds,
            "num_data_qubits": 144,
            "num_check_nodes": 144,
            "num_observables": 12,
            "a_terms": tuple((int(dx), int(dy)) for dx, dy in geometry.a_terms),
            "b_terms": tuple((int(dx), int(dy)) for dx, dy in geometry.b_terms),
            "bb_matrix_blocks": {"H_Z": ("A", "B"), "H_X": ("B^T", "A^T")},
        },
        data_config={
            "input_format": args.model_input,
            "detector_history": args.model_input == "spacetime-factorized-conv",
            "detector_history_format": "B,T,check_basis,m,n",
            "check_basis_axis": ("Z", "X"),
            "check_basis_coord_values": {"Z": 2.0, "X": 3.0},
            "check_node_order": ("Z checks", "X checks"),
            "data_node_order": ("A data block", "B data block"),
            "factorized_relations": args.model_input == "spacetime-factorized-conv",
            "raw_detector_bits_preserved": True,
        },
        task_config={
            "task": "bb144_memory_z_observable_diagnostic",
        },
        threshold_config={
            "threshold": args.threshold,
        },
        dependency_versions={
            "torch": str(torch.__version__),
        },
        random_seed_info={
            "seed": args.seed,
            "epoch": epoch,
        },
        notes=(
            f"Diagnostic BB Tanner-graph checkpoint using {weight_source} weights. "
            "No benchmark or paper-level claim."
        ),
    )
    payload["epoch"] = epoch
    if step is not None:
        payload["step"] = step
    payload["metric_snapshot"] = dict(metric_snapshot)
    if weight_source == "raw" and optimizer is not None:
        payload["optimizer_state_dict"] = optimizer.state_dict()
        payload["scheduler_state_dict"] = (
            {} if lr_scheduler is None else lr_scheduler.state_dict()
        )
        if ema_model is not None:
            payload["ema_model_state_dict"] = {
                key: value.detach().cpu()
                for key, value in _unwrap_model(ema_model).state_dict().items()
            }
        payload["rng_state_dict"] = {
            "torch_cpu": torch.get_rng_state(),
            "training_generator": None if generator is None else generator.get_state(),
            "torch_cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else [],
        }
    save_checkpoint_payload(payload, full_path)
    return {
        "epoch": epoch,
        "step": step,
        "checkpoint_path": str(path),
        "checkpoint_name": checkpoint_file,
        "validation_loss": metric_snapshot["validation_loss"],
        "validation_accuracy": metric_snapshot["validation_accuracy"],
        "balanced_accuracy": metric_snapshot["balanced_accuracy"],
        "observed_failure_rate": metric_snapshot.get("observed_failure_rate", ""),
        "weight_source": weight_source,
    }


def _load_checkpoint(path: Path, *, device: torch.device) -> tuple[dict[str, Any], torch.nn.Module]:
    payload = load_checkpoint_payload(_resolve(path))
    model_config = payload["model_config"]
    parameterization = str(model_config.get("parameterization", "standard"))
    model = _model_from_config(
        model_input=str(model_config.get("model_input", "spacetime-factorized-conv")),
        hidden_dim=int(model_config["hidden_dim"]),
        num_message_passing_layers=int(model_config["num_message_passing_layers"]),
        rounds=int(model_config.get("rounds", 3)),
        bb_bottleneck_ratio=int(model_config.get("bb_bottleneck_ratio", 4)),
        bb_convolution_backend=str(model_config.get("bb_convolution_backend", "pytorch")),
        parameterization=parameterization,
    )
    if parameterization == "mup":
        base_width = model_config.get("mup_base_hidden_dim")
        if base_width is None:
            raise ValueError("MuP checkpoint is missing mup_base_hidden_dim")
        _set_mup_base_shapes(
            model,
            model_input=str(model_config["model_input"]),
            base_width=int(base_width),
            num_message_passing_layers=int(model_config["num_message_passing_layers"]),
            rounds=int(model_config.get("rounds", 3)),
            bb_bottleneck_ratio=int(model_config.get("bb_bottleneck_ratio", 4)),
        )
    model.load_state_dict(payload["model_state_dict"])
    model.to(device)
    model.eval()
    return payload, model


def _load_resume_state(
    *,
    model: torch.nn.Module,
    path: Path,
    args: argparse.Namespace,
    progress: ProgressLogger,
) -> dict[str, Any]:
    payload = load_checkpoint_payload(_resolve(path))
    model_config = payload["model_config"]
    checkpoint_model_input = str(model_config.get("model_input", "spacetime-factorized-conv"))
    if checkpoint_model_input != str(args.model_input):
        raise ValueError(
            "resume checkpoint model_input does not match current --model-input: "
            f"{checkpoint_model_input} != {args.model_input}"
        )
    checkpoint_hidden_dim = int(model_config["hidden_dim"])
    checkpoint_layers = int(model_config["num_message_passing_layers"])
    checkpoint_parameterization = str(model_config.get("parameterization", "standard"))
    requested_parameterization = "mup" if args.mup_base_hidden_dim is not None else "standard"
    if checkpoint_parameterization != requested_parameterization:
        raise ValueError("resume checkpoint parameterization does not match current MuP setting")
    if checkpoint_parameterization == "mup" and int(
        model_config.get("mup_base_hidden_dim", -1)
    ) != int(args.mup_base_hidden_dim):
        raise ValueError("resume checkpoint MuP base width does not match current setting")
    if checkpoint_hidden_dim != int(args.hidden_dim):
        raise ValueError(
            "resume checkpoint hidden_dim does not match current --hidden-dim: "
            f"{checkpoint_hidden_dim} != {args.hidden_dim}"
        )
    if checkpoint_layers != int(args.num_message_passing_layers):
        raise ValueError(
            "resume checkpoint num_message_passing_layers does not match current "
            f"--num-message-passing-layers: {checkpoint_layers} != {args.num_message_passing_layers}"
        )
    model.load_state_dict(payload["model_state_dict"])
    summary = {
        "checkpoint_path": str(path),
        "checkpoint_epoch": payload.get("epoch"),
        "checkpoint_model_config": dict(model_config),
        "checkpoint_training_config": dict(payload.get("training_config", {})),
        "checkpoint_geometry_config": dict(payload.get("geometry_config", {})),
    }
    progress(
        (
            "bb resume loaded "
            f"path={path} checkpoint_epoch={summary['checkpoint_epoch']} "
            f"source_noise_p={summary['checkpoint_training_config'].get('physical_error_rate')}"
        )
    )
    return summary


def _restore_resume_training_state(
    *,
    path: Path,
    optimizer: torch.optim.Optimizer,
    lr_scheduler: torch.optim.lr_scheduler.LRScheduler | None,
    ema_model: torch.nn.Module | None,
) -> tuple[int, dict[str, Any]]:
    """Restore optimizer, scheduler, EMA, and return the completed optimizer step."""

    payload = load_checkpoint_payload(_resolve(path))
    if "optimizer_state_dict" not in payload:
        raise ValueError("resume checkpoint is missing optimizer_state_dict")
    optimizer.load_state_dict(payload["optimizer_state_dict"])
    scheduler_state = payload.get("scheduler_state_dict")
    if lr_scheduler is not None:
        if not scheduler_state:
            raise ValueError("resume checkpoint is missing scheduler_state_dict")
        lr_scheduler.load_state_dict(scheduler_state)
    if ema_model is not None:
        ema_state = payload.get("ema_model_state_dict")
        if ema_state is None:
            raise ValueError("resume checkpoint is missing ema_model_state_dict")
        _unwrap_model(ema_model).load_state_dict(ema_state)
    completed_step = payload.get("step")
    if completed_step is None:
        raise ValueError("step-mode resume checkpoint is missing step")
    rng_state = payload.get("rng_state_dict")
    if not isinstance(rng_state, dict):
        raise ValueError("resume checkpoint is missing rng_state_dict")
    torch.set_rng_state(rng_state["torch_cpu"])
    if torch.cuda.is_available() and rng_state.get("torch_cuda"):
        torch.cuda.set_rng_state_all(rng_state["torch_cuda"])
    return int(completed_step), rng_state


def _make_ema_model(model: torch.nn.Module, *, decay: float) -> torch.nn.Module | None:
    if float(decay) <= 0:
        return None
    ema_model = copy.deepcopy(_unwrap_model(model))
    source_parameters = dict(_unwrap_model(model).named_parameters())
    for name, ema_parameter in ema_model.named_parameters():
        source_parameter = source_parameters[name]
        if hasattr(source_parameter, "infshape"):
            ema_parameter.infshape = copy.deepcopy(source_parameter.infshape)
    ema_model.eval()
    for parameter in ema_model.parameters():
        parameter.requires_grad_(False)
    return ema_model


@torch.no_grad()
def _update_ema_model(
    ema_model: torch.nn.Module,
    model: torch.nn.Module,
    *,
    decay: float,
) -> None:
    source_state = _unwrap_model(model).state_dict()
    ema_state = _unwrap_model(ema_model).state_dict()
    for key, ema_value in ema_state.items():
        source_value = source_state[key].detach()
        if torch.is_floating_point(ema_value) or torch.is_complex(ema_value):
            ema_value.mul_(float(decay)).add_(source_value, alpha=1.0 - float(decay))
        else:
            ema_value.copy_(source_value)


def run_training(
    args: argparse.Namespace,
    *,
    progress: ProgressLogger,
    distributed: DistributedContext | None = None,
) -> dict[str, Any]:
    context = distributed or DistributedContext(
        enabled=False,
        rank=0,
        local_rank=0,
        world_size=1,
        device=_resolve_device(args.device),
        backend=None,
    )
    if args.epochs <= 0:
        raise ValueError("epochs must be positive")
    if args.training_steps is not None and args.training_steps <= 0:
        raise ValueError("training_steps must be positive when provided")
    if args.validation_steps <= 0:
        raise ValueError("validation_steps must be positive")
    if args.batch_size <= 0:
        raise ValueError("batch_size must be positive")
    if args.gradient_accumulation_steps <= 0:
        raise ValueError("gradient_accumulation_steps must be positive")
    if args.mup_base_hidden_dim is not None:
        if args.model_input != "spacetime-factorized-conv":
            raise ValueError("MuP is currently supported only for spacetime-factorized-conv")
        if int(args.mup_base_hidden_dim) <= 0:
            raise ValueError("mup_base_hidden_dim must be positive")
        if int(args.mup_base_hidden_dim) % int(args.bb_bottleneck_ratio) != 0:
            raise ValueError("mup base width must be divisible by bb_bottleneck_ratio")
        if (2 * int(args.mup_base_hidden_dim)) % int(args.bb_bottleneck_ratio) != 0:
            raise ValueError("mup delta width must be divisible by bb_bottleneck_ratio")
    if args.lr_warmup_steps < 0:
        raise ValueError("lr_warmup_steps must be non-negative")
    if args.lr_cosine_decay_steps < 0:
        raise ValueError("lr_cosine_decay_steps must be non-negative")
    if not 0.0 < float(args.lr_min_ratio) <= 1.0:
        raise ValueError("lr_min_ratio must be in (0, 1]")
    if args.training_steps is None and (
        args.lr_warmup_steps != 0 or args.lr_cosine_decay_steps != 0
    ):
        raise ValueError("learning-rate scheduling is supported only with --training-steps")
    if not 0.0 <= float(args.ema_decay) < 1.0:
        raise ValueError("ema_decay must be in [0, 1)")
    if args.validate_with_ema and float(args.ema_decay) <= 0:
        raise ValueError("--validate-with-ema requires a positive --ema-decay")
    if args.skip_training_validation and args.save_best_checkpoint:
        raise ValueError("--skip-training-validation cannot be combined with --save-best-checkpoint")
    if args.training_steps is None and args.gradient_accumulation_steps != 1:
        raise ValueError("gradient accumulation is supported only with --training-steps")
    if args.training_steps is None and float(args.ema_decay) > 0:
        raise ValueError("EMA is supported only with --training-steps")
    if args.grad_clip_norm is not None and args.grad_clip_norm <= 0:
        raise ValueError("grad_clip_norm must be positive when provided")
    if args.shot_loss_weight < 0:
        raise ValueError("shot_loss_weight must be non-negative")
    if args.shot_loss_warmup_steps < 0:
        raise ValueError("shot_loss_warmup_steps must be non-negative")
    if args.shot_loss_anneal_steps < 0:
        raise ValueError("shot_loss_anneal_steps must be non-negative")
    if args.checkpoint_steps is not None and any(step <= 0 for step in args.checkpoint_steps):
        raise ValueError("checkpoint_steps must be positive")
    if args.train_sample_buffer_size < 0:
        raise ValueError("train_sample_buffer_size must be non-negative")
    if args.train_cache_path is not None and args.cached_train_batch:
        raise ValueError("--train-cache-path and --cached-train-batch are mutually exclusive")
    if (args.train_cache_path is not None or args.validation_cache_path is not None) and args.training_steps is None:
        raise ValueError("sample cache paths are supported only with --training-steps mode")
    if args.train_cache_path is not None or args.validation_cache_path is not None:
        _validate_fixed_noise_cache_args(args)
    if context.enabled and args.training_steps is None:
        raise ValueError("DDP is supported only with --training-steps")
    local_batch_size = _local_count(args.batch_size, name="batch_size", context=context)
    local_validation_samples = (
        0
        if args.skip_training_validation
        else _local_count(
            args.validation_samples,
            name="validation_samples",
            context=context,
        )
    )
    local_train_samples = (
        _local_count(args.train_samples, name="train_samples", context=context)
        if args.training_steps is None or args.cached_train_batch
        else int(args.train_samples)
    )
    local_train_buffer_size = (
        0
        if int(args.train_sample_buffer_size) == 0
        else _local_count(
            args.train_sample_buffer_size,
            name="train_sample_buffer_size",
            context=context,
        )
    )
    device = context.device
    data_context = _make_data_context()
    geometry = data_context.geometry
    torch.manual_seed(int(args.seed))
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(int(args.seed))
    if args.deterministic:
        torch.use_deterministic_algorithms(True)
        if torch.backends.cudnn.is_available():
            torch.backends.cudnn.benchmark = False
            torch.backends.cudnn.deterministic = True
    sampler_cache = BBCompiledSamplerCache(
        context=data_context,
        rounds=args.rounds,
        seed=args.seed + 25000 + context.rank * 1_000_000,
    )
    model = _model_from_config(
        model_input=args.model_input,
        hidden_dim=args.hidden_dim,
        num_message_passing_layers=args.num_message_passing_layers,
        rounds=args.rounds,
        bb_bottleneck_ratio=args.bb_bottleneck_ratio,
        bb_convolution_backend=args.bb_convolution_backend,
        parameterization="mup" if args.mup_base_hidden_dim is not None else "standard",
    )
    _configure_mup_model(model, args=args)
    model = model.to(device)
    resume_summary = None
    if args.resume_from_checkpoint is not None:
        resume_summary = _load_resume_state(
            model=model,
            path=args.resume_from_checkpoint,
            args=args,
            progress=progress,
        )
    ema_model = _make_ema_model(model, decay=float(args.ema_decay))
    if context.enabled:
        if device.type == "cuda":
            model = DistributedDataParallel(
                model,
                device_ids=[context.local_rank],
                output_device=context.local_rank,
            )
        else:
            model = DistributedDataParallel(model)
    if args.compile_model:
        model = torch.compile(model, backend="inductor", mode=args.compile_mode)
    if args.mup_base_hidden_dim is not None:
        import mup

        optimizer = mup.MuAdamW(
            model.parameters(),
            lr=args.learning_rate,
            weight_decay=args.weight_decay,
        )
    else:
        optimizer = torch.optim.AdamW(
            model.parameters(),
            lr=args.learning_rate,
            weight_decay=args.weight_decay,
        )
    lr_scheduler = _make_lr_scheduler(optimizer, args)
    completed_resume_steps = 0
    resume_rng_state: dict[str, Any] | None = None
    if args.resume_from_checkpoint is not None:
        completed_resume_steps, resume_rng_state = _restore_resume_training_state(
            path=args.resume_from_checkpoint,
            optimizer=optimizer,
            lr_scheduler=lr_scheduler,
            ema_model=ema_model,
        )
        if resume_summary is not None:
            resume_summary["checkpoint_step"] = completed_resume_steps
    metrics: list[dict[str, Any]] = []
    checkpoints: list[dict[str, Any]] = []
    best_checkpoint: dict[str, Any] | None = None
    best_checkpoint_score: float | None = None
    cached_train_batch = None
    cached_val_batch = None
    generator = torch.Generator(device="cpu").manual_seed(
        args.seed + 4242 + context.rank * 1_000_000
    )
    if resume_rng_state is not None:
        training_generator_state = resume_rng_state.get("training_generator")
        if training_generator_state is None:
            raise ValueError("resume checkpoint is missing training generator state")
        generator.set_state(training_generator_state)
    if args.cached_train_batch:
        cached_train_batch = _to_device(
            _make_batch(
                shots=local_train_samples,
                seed=args.seed + 1 + context.rank * 1_000_000,
                rounds=args.rounds,
                physical_error_rate=args.physical_error_rate,
                data_context=data_context,
                sampler_cache=sampler_cache,
                check_contract=not args.skip_bb_contract_checks,
            ),
            device,
        )
        cached_val_batch = _to_device(
            _make_batch(
                shots=local_validation_samples,
                seed=args.seed + 10001 + context.rank * 1_000_000,
                rounds=args.rounds,
                physical_error_rate=args.physical_error_rate,
                data_context=data_context,
                sampler_cache=sampler_cache,
                check_contract=not args.skip_bb_contract_checks,
            ),
            device,
        )
    if args.training_steps is not None:
        checkpoint_steps = set(args.checkpoint_steps or [])
        train_disk_cache = (
            BBDiskSampleCache(
                path=args.train_cache_path,
                model_input=args.model_input,
                rounds=args.rounds,
                physical_error_rate=args.physical_error_rate,
                batch_size=local_batch_size,
                device=device,
                generator=torch.Generator(device="cpu").manual_seed(args.seed + 4242),
                distributed_rank=context.rank,
                distributed_world_size=context.world_size,
            )
            if args.train_cache_path is not None
            else None
        )
        validation_disk_cache = (
            BBDiskSampleCache(
                path=args.validation_cache_path,
                model_input=args.model_input,
                rounds=args.rounds,
                physical_error_rate=args.physical_error_rate,
                batch_size=local_validation_samples,
                device=device,
                generator=torch.Generator(device="cpu").manual_seed(args.seed + 5151),
                distributed_rank=context.rank,
                distributed_world_size=context.world_size,
            )
            if args.validation_cache_path is not None
            else None
        )
        fresh_train_samples = bool(
            args.fresh_train_samples
            or (not args.cached_train_batch and train_disk_cache is None)
        )
        step_buffer = BBStepSampleBuffer(
            data_context=data_context,
            sampler_cache=sampler_cache,
            device=device,
            buffer_size=local_train_buffer_size,
            batch_size=local_batch_size,
            rounds=args.rounds,
            generator=generator,
            check_contract=not args.skip_bb_contract_checks,
        )
        validation_cache: dict[str, Any] = {
            "batch": cached_val_batch,
            "step": 0 if cached_val_batch is not None else None,
            "noise_p": float(args.physical_error_rate) if cached_val_batch is not None else None,
            "refresh_count": 1 if cached_val_batch is not None else 0,
        }
        progress(
            (
                "bb train start "
                f"label={geometry.label} steps={args.training_steps} train_samples={args.train_samples} "
                f"validation_samples={args.validation_samples} batch_size={args.batch_size} "
                f"gradient_accumulation_steps={args.gradient_accumulation_steps} "
                f"effective_global_batch_size={args.batch_size * args.gradient_accumulation_steps} "
                f"ema_decay={args.ema_decay} validate_with_ema={args.validate_with_ema} "
                f"mixed_precision={args.mixed_precision} lr_warmup_steps={args.lr_warmup_steps} "
                f"lr_cosine_decay_steps={args.lr_cosine_decay_steps} lr_min_ratio={args.lr_min_ratio} "
                f"rounds={args.rounds} "
                f"device={device} model_input={args.model_input} cached_train_batch={args.cached_train_batch} "
                f"fresh_train_samples={fresh_train_samples} train_sample_buffer_size={args.train_sample_buffer_size} "
                f"train_cache_path={args.train_cache_path} validation_cache_path={args.validation_cache_path} "
                f"validation_refresh_steps={args.validation_refresh_steps} resume_from_checkpoint={args.resume_from_checkpoint}"
                f" ddp={context.enabled} rank={context.rank}/{context.world_size} "
                f"local_batch_size={local_batch_size} local_validation_samples={local_validation_samples}"
            )
        )
        for step in range(completed_resume_steps + 1, int(args.training_steps) + 1):
            noise_p = _noise_p_for_step(args, step)
            step_learning_rate = float(optimizer.param_groups[0]["lr"])
            effective_shot_loss_weight = _effective_shot_loss_weight(args, step)
            should_validate = not args.skip_training_validation and (
                step == 1
                or step == int(args.training_steps)
                or step % int(args.validation_steps) == 0
                or step in checkpoint_steps
            )
            model.train()
            optimizer.zero_grad(set_to_none=True)
            metric_batches: list[dict[str, torch.Tensor]] = []
            accumulated_loss = torch.zeros((), device=device)
            accumulation_steps = int(args.gradient_accumulation_steps)
            for accumulation_index in range(accumulation_steps):
                if train_disk_cache is not None:
                    mini_batch = train_disk_cache.next_batch()
                elif cached_train_batch is None:
                    mini_batch = step_buffer.next_batch(noise_p=noise_p)
                else:
                    pool_size = int(cached_train_batch["gt_obs"].shape[0])
                    indices = torch.randint(
                        low=0,
                        high=pool_size,
                        size=(local_batch_size,),
                        generator=generator,
                        device="cpu",
                    ).to(device)
                    mini_batch = _slice_batch(cached_train_batch, indices)
                if should_validate:
                    metric_batches.append(mini_batch)
                sync_context = (
                    model.no_sync()
                    if context.enabled and accumulation_index < accumulation_steps - 1
                    else nullcontext()
                )
                with sync_context:
                    with _autocast_context(args, device):
                        mini_logits = _forward_model(
                            model,
                            mini_batch,
                            model_input=args.model_input,
                        )
                        mini_loss = _training_loss(
                            mini_logits,
                            mini_batch["gt_obs"],
                            loss_mode=args.loss_mode,
                            shot_loss_weight=effective_shot_loss_weight,
                            normalize_shot_loss=args.normalize_shot_loss,
                        )
                    (mini_loss / accumulation_steps).backward()
                accumulated_loss += mini_loss.detach() / accumulation_steps
            if args.grad_clip_norm is not None:
                torch.nn.utils.clip_grad_norm_(model.parameters(), float(args.grad_clip_norm))
            optimizer.step()
            if lr_scheduler is not None:
                lr_scheduler.step()
            if ema_model is not None:
                _update_ema_model(
                    ema_model,
                    model,
                    decay=float(args.ema_decay),
                )
            if args.skip_training_validation:
                should_report = (
                    step == 1
                    or step == int(args.training_steps)
                    or step in checkpoint_steps
                )
                if not should_report:
                    continue
                global_batch_loss = _distributed_mean(accumulated_loss, context)
                row = {column: "" for column in TRAINING_CSV_COLUMNS}
                row.update(
                    {
                        "training_mode": "step",
                        "step": step,
                        "epoch": "",
                        "label": geometry.label,
                        "rounds": args.rounds,
                        "noise_p": _round(noise_p),
                        "samples_seen": step * args.batch_size * args.gradient_accumulation_steps,
                        "train_loss": _round(float(global_batch_loss.cpu())),
                        "batch_loss_mean": _round(float(global_batch_loss.cpu())),
                        "optimizer_step_count": step,
                        "learning_rate": _round(step_learning_rate),
                        "validation_weight_source": "disabled",
                    }
                )
                if step in checkpoint_steps and context.is_main:
                    checkpoint_name = (
                        f"{_checkpoint_stem(args.model_input)}_"
                        f"{_checkpoint_run_tag(args)}_step_{step:06d}"
                    )
                    checkpoint = _save_checkpoint(
                        model=model,
                        optimizer=optimizer,
                        lr_scheduler=lr_scheduler,
                        ema_model=ema_model,
                        generator=generator,
                        epoch=step,
                        step=step,
                        args=args,
                        metric_snapshot=row,
                        checkpoint_name=checkpoint_name,
                    )
                    if ema_model is not None:
                        ema_checkpoint = _save_checkpoint(
                            model=ema_model,
                            epoch=step,
                            step=step,
                            args=args,
                            metric_snapshot=row,
                            checkpoint_name=f"{checkpoint_name}_ema",
                            weight_source="ema",
                        )
                        checkpoint["ema_checkpoint_path"] = ema_checkpoint["checkpoint_path"]
                    checkpoints.append(checkpoint)
                    row["checkpoint_path"] = checkpoint["checkpoint_path"]
                    progress(f"bb checkpoint saved step={step} path={checkpoint['checkpoint_path']}")
                if context.is_main:
                    metrics.append(row)
                    progress(
                        f"bb train step step={step}/{args.training_steps} "
                        f"noise_p={row['noise_p']} batch_loss_mean={row['batch_loss_mean']} "
                        f"optimizer_steps={step} learning_rate={row['learning_rate']} validation=disabled"
                    )
                if context.enabled:
                    dist.barrier()
                continue
            if not should_validate:
                continue

            if validation_disk_cache is not None:
                refresh_policy = int(args.validation_refresh_steps)
                val_batch = validation_cache["batch"]
                val_step = validation_cache["step"]
                needs_val_refresh = (
                    val_batch is None
                    or refresh_policy == 0
                    or (
                        refresh_policy > 0
                        and val_step is not None
                        and step - int(val_step) >= refresh_policy
                    )
                )
                if needs_val_refresh:
                    val_batch = validation_disk_cache.next_batch()
                    validation_cache = {
                        "batch": val_batch,
                        "step": step,
                        "noise_p": float(noise_p),
                        "refresh_count": int(validation_cache["refresh_count"]) + 1,
                    }
            elif cached_val_batch is None:
                refresh_policy = int(args.validation_refresh_steps)
                val_batch = validation_cache["batch"]
                val_step = validation_cache["step"]
                val_noise_p = validation_cache["noise_p"]
                needs_val_refresh = (
                    val_batch is None
                    or val_noise_p != float(noise_p)
                    or refresh_policy == 0
                    or (refresh_policy > 0 and val_step is not None and step - int(val_step) >= refresh_policy)
                )
                if needs_val_refresh:
                    val_batch = _to_device(
                        _make_batch(
                            shots=local_validation_samples,
                            seed=args.seed + 10000 + step + context.rank * 1_000_000,
                            rounds=args.rounds,
                            physical_error_rate=noise_p,
                            data_context=data_context,
                            sampler_cache=sampler_cache,
                            check_contract=not args.skip_bb_contract_checks,
                        ),
                        device,
                    )
                    validation_cache = {
                        "batch": val_batch,
                        "step": step,
                        "noise_p": float(noise_p),
                        "refresh_count": int(validation_cache["refresh_count"]) + 1,
                    }
            else:
                val_batch = cached_val_batch
            validation_model = ema_model if args.validate_with_ema else model
            assert validation_model is not None
            validation_model.eval()
            with torch.no_grad():
                with _autocast_context(args, device):
                    train_logits = torch.cat(
                        [
                            _forward_model(
                                validation_model,
                                metric_batch,
                                model_input=args.model_input,
                            )
                            for metric_batch in metric_batches
                        ],
                        dim=0,
                    )
                    train_targets = torch.cat(
                        [metric_batch["gt_obs"] for metric_batch in metric_batches],
                        dim=0,
                    )
                    train_loss = _training_loss(
                        train_logits,
                        train_targets,
                        loss_mode=args.loss_mode,
                        shot_loss_weight=effective_shot_loss_weight,
                        normalize_shot_loss=args.normalize_shot_loss,
                    )
                    val_logits = _forward_model(
                        validation_model,
                        val_batch,
                        model_input=args.model_input,
                    )
                    validation_loss = _training_loss(
                        val_logits,
                        val_batch["gt_obs"],
                        loss_mode=args.loss_mode,
                        shot_loss_weight=effective_shot_loss_weight,
                        normalize_shot_loss=args.normalize_shot_loss,
                    )
            global_train_loss = _distributed_mean(train_loss, context)
            global_validation_loss = _distributed_mean(validation_loss, context)
            global_batch_loss = _distributed_mean(accumulated_loss, context)
            global_train_logits = _distributed_concat(train_logits, context)
            global_train_targets = _distributed_concat(train_targets, context)
            global_val_logits = _distributed_concat(val_logits, context)
            global_val_targets = _distributed_concat(val_batch["gt_obs"], context)
            row = _make_metric_row(
                training_mode="step",
                step=step,
                epoch=None,
                geometry_label=geometry.label,
                rounds=args.rounds,
                noise_p=noise_p,
                samples_seen=step * args.batch_size * args.gradient_accumulation_steps,
                train_loss=global_train_loss,
                validation_loss=global_validation_loss,
                batch_loss_mean=float(global_batch_loss.cpu()),
                optimizer_step_count=step,
                learning_rate=step_learning_rate,
                train_logits=global_train_logits,
                train_targets=global_train_targets,
                validation_logits=global_val_logits,
                validation_targets=global_val_targets,
                threshold=args.threshold,
            )
            row["validation_weight_source"] = "ema" if args.validate_with_ema else "raw"
            checkpoint_score = _checkpoint_score(row, args.best_checkpoint_metric)
            is_new_best = args.save_best_checkpoint and _checkpoint_is_better(
                candidate=checkpoint_score,
                best=best_checkpoint_score,
                metric=args.best_checkpoint_metric,
            )
            if is_new_best:
                best_checkpoint_score = checkpoint_score

            checkpoint: dict[str, Any] | None = None
            if step in checkpoint_steps:
                checkpoint_name = (
                    f"{_checkpoint_stem(args.model_input)}_"
                    f"{_checkpoint_run_tag(args)}_step_{step:06d}"
                )
                if context.is_main:
                    checkpoint = _save_checkpoint(
                        model=model,
                        optimizer=optimizer,
                        lr_scheduler=lr_scheduler,
                        ema_model=ema_model,
                        generator=generator,
                        epoch=step,
                        step=step,
                        args=args,
                        metric_snapshot=row,
                        checkpoint_name=checkpoint_name,
                    )
                    if ema_model is not None:
                        ema_checkpoint = _save_checkpoint(
                            model=ema_model,
                            epoch=step,
                            step=step,
                            args=args,
                            metric_snapshot=row,
                            checkpoint_name=f"{checkpoint_name}_ema",
                            weight_source="ema",
                        )
                        checkpoint["ema_checkpoint_path"] = ema_checkpoint["checkpoint_path"]
                    checkpoints.append(checkpoint)
                    row["checkpoint_path"] = checkpoint["checkpoint_path"]
                    progress(
                        f"bb checkpoint saved step={step} path={checkpoint['checkpoint_path']}"
                    )
            elif context.is_main:
                row["checkpoint_path"] = ""

            if is_new_best:
                best_checkpoint_name = (
                    f"{_checkpoint_stem(args.model_input)}_"
                    f"{_checkpoint_run_tag(args)}_best_validation"
                )
                if context.is_main:
                    best_checkpoint = _save_checkpoint(
                        model=model,
                        optimizer=optimizer,
                        lr_scheduler=lr_scheduler,
                        ema_model=ema_model,
                        generator=generator,
                        epoch=step,
                        step=step,
                        args=args,
                        metric_snapshot=row,
                        checkpoint_name=best_checkpoint_name,
                    )
                    if ema_model is not None:
                        best_ema_checkpoint = _save_checkpoint(
                            model=ema_model,
                            epoch=step,
                            step=step,
                            args=args,
                            metric_snapshot=row,
                            checkpoint_name=f"{best_checkpoint_name}_ema",
                            weight_source="ema",
                        )
                        best_checkpoint["ema_checkpoint_path"] = best_ema_checkpoint[
                            "checkpoint_path"
                        ]
                    row["best_checkpoint_path"] = best_checkpoint["checkpoint_path"]
                    progress(
                        (
                            "bb best checkpoint saved "
                            f"step={step} path={best_checkpoint['checkpoint_path']} "
                            f"best_metric={args.best_checkpoint_metric} "
                            f"best_score={checkpoint_score} "
                            f"validation_loss={best_checkpoint['validation_loss']} "
                            f"balanced_accuracy={best_checkpoint['balanced_accuracy']} "
                            f"observed_failure_rate={best_checkpoint.get('observed_failure_rate', '')}"
                        )
                    )
            elif context.is_main:
                row["best_checkpoint_path"] = ""

            if context.is_main:
                metrics.append(row)
                progress(
                    (
                        f"bb train step step={step}/{args.training_steps} "
                        f"noise_p={row['noise_p']} "
                        f"train_loss={row['train_loss']} validation_loss={row['validation_loss']} "
                        f"batch_loss_mean={row['batch_loss_mean']} optimizer_steps={row['optimizer_step_count']} "
                        f"learning_rate={row['learning_rate']} "
                        f"train_accuracy={row['train_accuracy']} validation_accuracy={row['validation_accuracy']} "
                        f"balanced_accuracy={row['balanced_accuracy']} "
                        f"observed_failure_rate={row['observed_failure_rate']} "
                        f"train_target_positive_rate={row['train_target_positive_rate']} "
                        f"train_predicted_positive_rate={row['train_predicted_positive_rate']} "
                        f"validation_target_positive_rate={row['validation_target_positive_rate']} "
                        f"validation_predicted_positive_rate={row['validation_predicted_positive_rate']} "
                        f"validation_logit_std={row['validation_logit_std']} "
                        f"effective_shot_loss_weight={_round(effective_shot_loss_weight)} "
                        f"sample_buffer_refreshes={step_buffer.refresh_count} "
                        f"train_cache_refreshes={0 if train_disk_cache is None else train_disk_cache.refresh_count} "
                        f"validation_cache_refreshes={0 if validation_disk_cache is None else validation_disk_cache.refresh_count} "
                        f"validation_refreshes={validation_cache['refresh_count']} "
                        f"compiled_sampler_count={sampler_cache.cached_noise_count}"
                    )
                )
            if context.enabled:
                dist.barrier()
        artifact = {
            "schema_version": "bb_tanner_training_metrics_v0",
            "pipeline": "bb_tanner_graph_decoder",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "current_head": _git_head(),
            "claim_scope": "diagnostic only",
            "paper_level_claim": False,
            "benchmark_claim": False,
            "baseline_comparison_claim": False,
            "general_ler_claim": False,
            "distributed": {
                "enabled": context.enabled,
                "backend": context.backend,
                "world_size": context.world_size,
                "global_batch_size": int(args.batch_size),
                "local_batch_size": local_batch_size,
                "gradient_accumulation_steps": int(args.gradient_accumulation_steps),
                "effective_global_batch_size": int(
                    args.batch_size * args.gradient_accumulation_steps
                ),
                "global_validation_samples": int(args.validation_samples),
                "local_validation_samples": local_validation_samples,
                "global_train_sample_buffer_size": int(args.train_sample_buffer_size),
                "local_train_sample_buffer_size": local_train_buffer_size,
            },
            "config": {
                **_args_config(args),
                "resume_from_checkpoint": None
                if args.resume_from_checkpoint is None
                else str(args.resume_from_checkpoint),
            },
            "resume": resume_summary,
            "metrics": metrics,
            "checkpoints": checkpoints,
            "best_checkpoint": best_checkpoint,
            "paths": {
                "training_json": str(TRAINING_JSON_PATH),
                "training_csv": str(TRAINING_CSV_PATH),
            },
        }
        if context.is_main:
            _write_json(TRAINING_JSON_PATH, artifact)
            _write_csv(
                TRAINING_CSV_PATH,
                metrics,
                TRAINING_CSV_COLUMNS,
            )
            progress(f"bb train saved json={TRAINING_JSON_PATH} csv={TRAINING_CSV_PATH}")
        if context.enabled:
            dist.barrier()
        return artifact

    progress(
        (
            "bb train start "
            f"label={geometry.label} epochs={args.epochs} train_samples={args.train_samples} "
            f"validation_samples={args.validation_samples} batch_size={args.batch_size} rounds={args.rounds} "
            f"device={device} model_input={args.model_input} cached_train_batch={args.cached_train_batch} "
            f"resume_from_checkpoint={args.resume_from_checkpoint}"
        )
    )
    for epoch in range(1, args.epochs + 1):
        effective_shot_loss_weight = _effective_shot_loss_weight(args, epoch)
        if cached_train_batch is None:
            train_batch = _to_device(
                _make_batch(
                    shots=args.train_samples,
                    seed=args.seed + epoch,
                    rounds=args.rounds,
                    physical_error_rate=args.physical_error_rate,
                    data_context=data_context,
                    sampler_cache=sampler_cache,
                    check_contract=not args.skip_bb_contract_checks,
                ),
                device,
            )
        else:
            train_batch = cached_train_batch
        model.train()
        permutation = torch.randperm(
            int(train_batch["gt_obs"].shape[0]),
            generator=generator,
            device="cpu",
        )
        batch_losses: list[float] = []
        optimizer_step_count = 0
        for start in range(0, int(train_batch["gt_obs"].shape[0]), args.batch_size):
            indices = permutation[start : start + args.batch_size].to(device)
            mini_batch = _slice_batch(train_batch, indices)
            optimizer.zero_grad(set_to_none=True)
            with _autocast_context(args, device):
                mini_logits = _forward_model(
                    model,
                    mini_batch,
                    model_input=args.model_input,
                )
                mini_loss = _training_loss(
                    mini_logits,
                    mini_batch["gt_obs"],
                    loss_mode=args.loss_mode,
                    shot_loss_weight=effective_shot_loss_weight,
                    normalize_shot_loss=args.normalize_shot_loss,
                )
            mini_loss.backward()
            optimizer.step()
            optimizer_step_count += 1
            batch_losses.append(float(mini_loss.detach().cpu()))

        if cached_val_batch is None:
            val_batch = _to_device(
                _make_batch(
                    shots=args.validation_samples,
                    seed=args.seed + 10000 + epoch,
                    rounds=args.rounds,
                    physical_error_rate=args.physical_error_rate,
                    data_context=data_context,
                    sampler_cache=sampler_cache,
                    check_contract=not args.skip_bb_contract_checks,
                ),
                device,
            )
        else:
            val_batch = cached_val_batch
        model.eval()
        with torch.no_grad():
            with _autocast_context(args, device):
                train_logits = _forward_model(
                    model,
                    train_batch,
                    model_input=args.model_input,
                )
                train_loss = _training_loss(
                    train_logits,
                    train_batch["gt_obs"],
                    loss_mode=args.loss_mode,
                    shot_loss_weight=effective_shot_loss_weight,
                    normalize_shot_loss=args.normalize_shot_loss,
                )
                val_logits = _forward_model(
                    model,
                    val_batch,
                    model_input=args.model_input,
                )
                validation_loss = _training_loss(
                    val_logits,
                    val_batch["gt_obs"],
                    loss_mode=args.loss_mode,
                    shot_loss_weight=effective_shot_loss_weight,
                    normalize_shot_loss=args.normalize_shot_loss,
                )
        train_metrics = _binary_metrics(train_logits.detach(), train_batch["gt_obs"], threshold=args.threshold)
        val_metrics = _binary_metrics(val_logits, val_batch["gt_obs"], threshold=args.threshold)
        train_failure = _failure_metrics(train_logits.detach(), train_batch["gt_obs"], threshold=args.threshold)
        val_failure = _failure_metrics(val_logits.detach(), val_batch["gt_obs"], threshold=args.threshold)
        train_logit_stats = _logit_stats(train_logits)
        val_logit_stats = _logit_stats(val_logits)
        row = {
            "training_mode": "epoch",
            "step": "",
            "epoch": epoch,
            "label": geometry.label,
            "rounds": args.rounds,
            "noise_p": args.physical_error_rate,
            "samples_seen": epoch * args.train_samples,
            "train_loss": _round(float(train_loss.detach().cpu())),
            "validation_loss": _round(float(validation_loss.detach().cpu())),
            "batch_loss_mean": _round(sum(batch_losses) / len(batch_losses)),
            "optimizer_step_count": optimizer_step_count,
            "learning_rate": _round(float(optimizer.param_groups[0]["lr"])),
            "validation_weight_source": "raw",
            "train_accuracy": train_metrics["accuracy"],
            "validation_accuracy": val_metrics["accuracy"],
            "balanced_accuracy": val_metrics["balanced_accuracy"],
            "train_success_count": train_failure["success_count"],
            "train_failure_count": train_failure["failure_count"],
            "train_observed_failure_rate": train_failure["observed_failure_rate"],
            "validation_success_count": val_failure["success_count"],
            "validation_failure_count": val_failure["failure_count"],
            "observed_failure_rate": val_failure["observed_failure_rate"],
            "train_target_positive_rate": train_metrics["target_positive_rate"],
            "train_predicted_positive_rate": train_metrics["predicted_positive_rate"],
            "validation_target_positive_rate": val_metrics["target_positive_rate"],
            "validation_predicted_positive_rate": val_metrics["predicted_positive_rate"],
            "target_positive_rate": val_metrics["target_positive_rate"],
            "predicted_positive_rate": val_metrics["predicted_positive_rate"],
            "train_logit_mean": train_logit_stats["logit_mean"],
            "train_logit_std": train_logit_stats["logit_std"],
            "train_logit_min": train_logit_stats["logit_min"],
            "train_logit_max": train_logit_stats["logit_max"],
            "validation_logit_mean": val_logit_stats["logit_mean"],
            "validation_logit_std": val_logit_stats["logit_std"],
            "validation_logit_min": val_logit_stats["logit_min"],
            "validation_logit_max": val_logit_stats["logit_max"],
            "tp": val_metrics["tp"],
            "tn": val_metrics["tn"],
            "fp": val_metrics["fp"],
            "fn": val_metrics["fn"],
        }
        if epoch in set(args.checkpoint_epochs):
            checkpoint = _save_checkpoint(
                model=model,
                optimizer=optimizer,
                lr_scheduler=lr_scheduler,
                ema_model=ema_model,
                generator=generator,
                epoch=epoch,
                args=args,
                metric_snapshot=row,
            )
            checkpoints.append(checkpoint)
            row["checkpoint_path"] = checkpoint["checkpoint_path"]
            progress(f"bb checkpoint saved epoch={epoch} path={checkpoint['checkpoint_path']}")
        else:
            row["checkpoint_path"] = ""
        checkpoint_score = _checkpoint_score(row, args.best_checkpoint_metric)
        if args.save_best_checkpoint and _checkpoint_is_better(
            candidate=checkpoint_score,
            best=best_checkpoint_score,
            metric=args.best_checkpoint_metric,
        ):
            best_checkpoint_score = checkpoint_score
            best_checkpoint = _save_checkpoint(
                model=model,
                optimizer=optimizer,
                lr_scheduler=lr_scheduler,
                ema_model=ema_model,
                generator=generator,
                epoch=epoch,
                args=args,
                metric_snapshot=row,
                checkpoint_name=(
                    f"{_checkpoint_stem(args.model_input)}_"
                    f"{_checkpoint_run_tag(args)}_best_validation"
                ),
            )
            row["best_checkpoint_path"] = best_checkpoint["checkpoint_path"]
            progress(
                (
                    "bb best checkpoint saved "
                    f"epoch={epoch} path={best_checkpoint['checkpoint_path']} "
                    f"best_metric={args.best_checkpoint_metric} "
                    f"best_score={checkpoint_score} "
                    f"validation_loss={best_checkpoint['validation_loss']} "
                    f"balanced_accuracy={best_checkpoint['balanced_accuracy']} "
                    f"observed_failure_rate={best_checkpoint.get('observed_failure_rate', '')}"
                )
            )
        else:
            row["best_checkpoint_path"] = ""
        metrics.append(row)
        progress(
            (
                f"bb train epoch epoch={epoch}/{args.epochs} noise_p={args.physical_error_rate} "
                f"train_loss={row['train_loss']} validation_loss={row['validation_loss']} "
                f"batch_loss_mean={row['batch_loss_mean']} optimizer_steps={row['optimizer_step_count']} "
                f"train_accuracy={row['train_accuracy']} validation_accuracy={row['validation_accuracy']} "
                f"balanced_accuracy={row['balanced_accuracy']} "
                f"observed_failure_rate={row['observed_failure_rate']} "
                f"train_target_positive_rate={row['train_target_positive_rate']} "
                f"train_predicted_positive_rate={row['train_predicted_positive_rate']} "
                f"validation_target_positive_rate={row['validation_target_positive_rate']} "
                f"validation_predicted_positive_rate={row['validation_predicted_positive_rate']} "
                f"validation_logit_std={row['validation_logit_std']} "
                f"effective_shot_loss_weight={_round(effective_shot_loss_weight)}"
            )
        )
    artifact = {
        "schema_version": "bb_tanner_training_metrics_v0",
        "pipeline": "bb_tanner_graph_decoder",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "current_head": _git_head(),
        "claim_scope": "diagnostic only",
        "paper_level_claim": False,
        "benchmark_claim": False,
        "baseline_comparison_claim": False,
        "general_ler_claim": False,
        "config": {
            **_args_config(args),
            "resume_from_checkpoint": None
            if args.resume_from_checkpoint is None
            else str(args.resume_from_checkpoint),
        },
        "resume": resume_summary,
        "metrics": metrics,
        "checkpoints": checkpoints,
        "best_checkpoint": best_checkpoint,
        "paths": {
            "training_json": str(TRAINING_JSON_PATH),
            "training_csv": str(TRAINING_CSV_PATH),
        },
    }
    _write_json(TRAINING_JSON_PATH, artifact)
    _write_csv(
        TRAINING_CSV_PATH,
        metrics,
        TRAINING_CSV_COLUMNS,
    )
    progress(f"bb train saved json={TRAINING_JSON_PATH} csv={TRAINING_CSV_PATH}")
    return artifact


def run_evaluation(
    args: argparse.Namespace,
    training_artifact: dict[str, Any],
    *,
    progress: ProgressLogger,
    distributed: DistributedContext | None = None,
) -> dict[str, Any]:
    context = distributed or DistributedContext(
        enabled=False,
        rank=0,
        local_rank=0,
        world_size=1,
        device=_resolve_device(args.device),
        backend=None,
    )
    device = context.device
    data_context = _make_data_context()
    local_ler_samples = _local_count(args.ler_samples, name="ler_samples", context=context)
    sampler_seed_stride = 1_000_003
    rank_sampler_seed = args.seed + 35000 + context.rank * sampler_seed_stride
    sampler_cache = BBCompiledSamplerCache(
        context=data_context,
        rounds=args.rounds,
        seed=rank_sampler_seed,
    )
    sweep_thresholds = _threshold_sweep_values(args) if args.threshold_sweep else ()
    rows: list[dict[str, Any]] = []
    checkpoint_specs = list(training_artifact["checkpoints"])
    best_checkpoint = training_artifact.get("best_checkpoint")
    if best_checkpoint is not None:
        existing_paths = {str(checkpoint["checkpoint_path"]) for checkpoint in checkpoint_specs}
        if str(best_checkpoint["checkpoint_path"]) not in existing_paths:
            checkpoint_specs.append(dict(best_checkpoint))
    progress(
        (
            f"bb eval start checkpoints={len(checkpoint_specs)} "
            f"samples={args.ler_samples} local_samples={local_ler_samples} "
            f"threshold={args.threshold} device={device} "
            f"ddp={context.enabled} rank={context.rank}/{context.world_size}"
        )
    )
    eval_batch_seed = args.seed + 7000
    rank_eval_batch_seed = eval_batch_seed + context.rank * sampler_seed_stride
    eval_batch = _to_device(
        _make_batch(
            shots=local_ler_samples,
            seed=rank_eval_batch_seed,
            rounds=args.rounds,
            physical_error_rate=args.physical_error_rate,
            data_context=data_context,
            sampler_cache=sampler_cache,
            check_contract=not args.skip_bb_contract_checks,
        ),
        device,
    )
    for checkpoint in checkpoint_specs:
        payload, model = _load_checkpoint(Path(str(checkpoint["checkpoint_path"])), device=device)
        checkpoint_rounds = int(payload["geometry_config"]["rounds"])
        if checkpoint_rounds != int(args.rounds):
            raise ValueError(
                "eval checkpoint rounds do not match --rounds: "
                f"{checkpoint_rounds} != {args.rounds}"
            )
        with torch.no_grad():
            local_logits = _forward_model(
                model,
                eval_batch,
                model_input=str(payload["model_config"].get("model_input", "spacetime-factorized-conv")),
            )
        logits = _distributed_concat(local_logits, context)
        targets = _distributed_concat(eval_batch["gt_obs"], context)
        failure_metrics = _failure_metrics(logits, targets, threshold=args.threshold)
        binary_metrics = _binary_metrics(logits.detach(), targets, threshold=args.threshold)
        sweep = (
            _threshold_sweep_metrics(logits, targets, thresholds=sweep_thresholds)
            if sweep_thresholds
            else None
        )
        sweep_best = {} if sweep is None else dict(sweep["best"])
        row = {
            "label": "BB144",
            "checkpoint_epoch": int(checkpoint["epoch"]),
            "checkpoint_step": checkpoint.get("step"),
            "checkpoint_path": str(checkpoint["checkpoint_path"]),
            "threshold": args.threshold,
            **failure_metrics,
            **binary_metrics,
            "threshold_sweep_enabled": bool(sweep_thresholds),
            "threshold_sweep_best_threshold": sweep_best.get("threshold", ""),
            "threshold_sweep_best_accuracy": sweep_best.get("accuracy", ""),
            "threshold_sweep_best_balanced_accuracy": sweep_best.get("balanced_accuracy", ""),
            "threshold_sweep_best_observed_failure_rate": sweep_best.get(
                "observed_failure_rate",
                "",
            ),
            "threshold_sweep": sweep,
            "diagnostic_config": {
                "rounds": int(payload["geometry_config"]["rounds"]),
                "seed": eval_batch_seed,
                "cli_seed": int(args.seed),
                "rank_sampler_seeds": tuple(
                    int(args.seed + 35000 + rank * sampler_seed_stride)
                    for rank in range(context.world_size)
                ),
                "rank_batch_seeds": tuple(
                    int(eval_batch_seed + rank * sampler_seed_stride)
                    for rank in range(context.world_size)
                ),
                "same_sample_checkpoint_comparison": True,
                "physical_error_rate": args.physical_error_rate,
                "device": str(device),
                "ddp": bool(context.enabled),
                "ddp_world_size": int(context.world_size),
                "global_ler_samples": int(args.ler_samples),
                "local_ler_samples": int(local_ler_samples),
                "threshold_sweep_min": args.threshold_sweep_min,
                "threshold_sweep_max": args.threshold_sweep_max,
                "threshold_sweep_steps": args.threshold_sweep_steps,
                "threshold_sweep_values": None
                if args.threshold_sweep_values is None
                else tuple(float(value) for value in args.threshold_sweep_values),
            },
        }
        rows.append(row)
        progress(
            (
                "bb eval checkpoint "
                f"epoch={row['checkpoint_epoch']} failures={row['failure_count']} "
                f"shots={row['sample_count']} observed_failure_rate={row['observed_failure_rate']} "
                f"balanced_accuracy={row['balanced_accuracy']} "
                f"threshold_sweep_best_threshold={row['threshold_sweep_best_threshold']} "
                f"threshold_sweep_best_balanced_accuracy={row['threshold_sweep_best_balanced_accuracy']}"
            )
        )
    artifact = {
        "schema_version": "bb_tanner_checkpoint_ler_v0",
        "pipeline": "bb_tanner_graph_decoder",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "current_head": _git_head(),
        "claim_scope": "diagnostic only",
        "paper_level_claim": False,
        "benchmark_claim": False,
        "baseline_comparison_claim": False,
        "general_ler_claim": False,
        "sample_count_per_checkpoint": args.ler_samples,
        "distributed": {
            "enabled": bool(context.enabled),
            "world_size": int(context.world_size),
            "global_ler_samples": int(args.ler_samples),
            "local_ler_samples": int(local_ler_samples),
        },
        "threshold_sweep_enabled": bool(sweep_thresholds),
        "threshold_sweep_values": tuple(_round(value) for value in sweep_thresholds),
        "checkpoint_ler": rows,
        "paths": {
            "checkpoint_ler_json": str(CHECKPOINT_LER_JSON_PATH),
            "checkpoint_ler_csv": str(CHECKPOINT_LER_CSV_PATH),
        },
    }
    if context.is_main:
        _write_json(CHECKPOINT_LER_JSON_PATH, artifact)
        _write_csv(
            CHECKPOINT_LER_CSV_PATH,
            rows,
            CHECKPOINT_LER_CSV_COLUMNS,
        )
        progress(f"bb eval saved json={CHECKPOINT_LER_JSON_PATH} csv={CHECKPOINT_LER_CSV_PATH}")
    return artifact


def _write_report(
    *,
    training_artifact: dict[str, Any],
    evaluation_artifact: dict[str, Any] | None,
) -> None:
    eval_rows = 0 if evaluation_artifact is None else len(evaluation_artifact["checkpoint_ler"])
    lines = [
        "# BB Tanner Graph Training Diagnostic Report",
        "",
        "## Scope",
        "Diagnostic BB144 Tanner-graph decoder training/evaluation.",
        "",
        "## Training rows",
        str(len(training_artifact["metrics"])),
        "",
        "## Checkpoints saved",
        str(len(training_artifact["checkpoints"])),
        "",
        "## Checkpoint evaluation rows",
        str(eval_rows),
        "",
        "## Artifacts",
        f"- `{TRAINING_JSON_PATH}`",
        f"- `{TRAINING_CSV_PATH}`",
        f"- `{CHECKPOINT_LER_JSON_PATH}`",
        f"- `{CHECKPOINT_LER_CSV_PATH}`",
        "",
        "## Claim boundary",
        "Diagnostic-only output. No paper-level claim, benchmark claim, baseline-comparison claim, or general LER claim is made.",
    ]
    full_path = _resolve(REPORT_PATH)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _archive_run_outputs(
    *,
    args: argparse.Namespace,
    training_artifact: dict[str, Any],
    evaluation_artifact: dict[str, Any] | None,
    summary: dict[str, Any],
    train_log: ProgressLogger,
    eval_log: ProgressLogger,
) -> dict[str, str]:
    run_root = CURRENT_BB_ROOT / "runs" / _checkpoint_run_tag(args)
    metrics_dir = run_root / "metrics"
    logs_dir = run_root / "logs"
    reports_dir = run_root / "reports"
    training_json = metrics_dir / "bb_training_metrics.json"
    training_csv = metrics_dir / "bb_training_metrics.csv"
    checkpoint_ler_json = metrics_dir / "bb_checkpoint_ler.json"
    checkpoint_ler_csv = metrics_dir / "bb_checkpoint_ler.csv"
    summary_json = metrics_dir / "bb_training_diagnostic_run.json"
    report_path = reports_dir / "bb_training_diagnostic_report.md"
    train_log_path = logs_dir / "bb_training_progress.log"
    eval_log_path = logs_dir / "bb_evaluation_progress.log"

    archive_summary = {
        **summary,
        "current_paths": dict(summary.get("progress_log_paths", {})),
        "archive_run_tag": _checkpoint_run_tag(args),
        "archive_root": str(run_root),
    }
    _write_json(training_json, training_artifact)
    _write_csv(training_csv, training_artifact["metrics"], TRAINING_CSV_COLUMNS)
    if evaluation_artifact is not None:
        _write_json(checkpoint_ler_json, evaluation_artifact)
        _write_csv(checkpoint_ler_csv, evaluation_artifact["checkpoint_ler"], CHECKPOINT_LER_CSV_COLUMNS)
    _write_json(summary_json, archive_summary)
    train_log_path_full = _resolve(train_log_path)
    train_log_path_full.parent.mkdir(parents=True, exist_ok=True)
    train_log_path_full.write_text(
        "\n".join(train_log.lines) + ("\n" if train_log.lines else ""),
        encoding="utf-8",
    )
    eval_log_path_full = _resolve(eval_log_path)
    eval_log_path_full.parent.mkdir(parents=True, exist_ok=True)
    eval_log_path_full.write_text(
        "\n".join(eval_log.lines) + ("\n" if eval_log.lines else ""),
        encoding="utf-8",
    )
    source_report = _resolve(REPORT_PATH)
    if source_report.exists():
        report_path_full = _resolve(report_path)
        report_path_full.parent.mkdir(parents=True, exist_ok=True)
        report_path_full.write_text(source_report.read_text(encoding="utf-8"), encoding="utf-8")
    return {
        "archive_root": str(run_root),
        "training_json": str(training_json),
        "training_csv": str(training_csv),
        "summary_json": str(summary_json),
        "training_log": str(train_log_path),
        "evaluation_log": str(eval_log_path),
        "report": str(report_path),
    }


def _make_eval_only_training_artifact(
    args: argparse.Namespace,
    *,
    progress: ProgressLogger,
    write_artifacts: bool = True,
) -> dict[str, Any]:
    if not args.eval_checkpoints:
        raise ValueError("--eval-only requires at least one --eval-checkpoints path")
    checkpoints: list[dict[str, Any]] = []
    for checkpoint_path in args.eval_checkpoints:
        payload = load_checkpoint_payload(_resolve(checkpoint_path))
        checkpoint_epoch = payload.get("epoch")
        checkpoint_step = payload.get("step")
        if checkpoint_epoch is None:
            checkpoint_epoch = 0 if checkpoint_step is None else int(checkpoint_step)
        checkpoints.append(
            {
                "epoch": int(checkpoint_epoch),
                "step": checkpoint_step,
                "checkpoint_path": str(checkpoint_path),
                "checkpoint_name": Path(checkpoint_path).stem,
                "validation_loss": "",
                "validation_accuracy": "",
                "balanced_accuracy": "",
            }
        )
    progress(
        (
            "bb eval-only start "
            f"checkpoints={len(checkpoints)} samples={args.ler_samples} "
            f"threshold_sweep={args.threshold_sweep}"
        )
    )
    artifact = {
        "schema_version": "bb_tanner_training_metrics_v0",
        "pipeline": "bb_tanner_graph_decoder",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "current_head": _git_head(),
        "claim_scope": "diagnostic only",
        "paper_level_claim": False,
        "benchmark_claim": False,
        "baseline_comparison_claim": False,
        "general_ler_claim": False,
        "config": {
            **_args_config(args),
            "resume_from_checkpoint": None
            if args.resume_from_checkpoint is None
            else str(args.resume_from_checkpoint),
            "eval_checkpoints": tuple(str(path) for path in args.eval_checkpoints),
        },
        "resume": None,
        "metrics": [],
        "checkpoints": checkpoints,
        "best_checkpoint": None,
        "paths": {
            "training_json": str(TRAINING_JSON_PATH),
            "training_csv": str(TRAINING_CSV_PATH),
        },
    }
    if write_artifacts:
        _write_json(TRAINING_JSON_PATH, artifact)
        _write_csv(TRAINING_CSV_PATH, [], TRAINING_CSV_COLUMNS)
        progress(
            f"bb eval-only training stub saved json={TRAINING_JSON_PATH} csv={TRAINING_CSV_PATH}"
        )
    return artifact


def run_from_args(args: argparse.Namespace) -> dict[str, Any] | None:
    distributed: DistributedContext | None = None
    try:
        distributed = _initialize_distributed(args)
        echo = not bool(args.quiet) and distributed.is_main
        train_log = ProgressLogger(TRAINING_PROGRESS_LOG_PATH, echo=echo)
        eval_log = ProgressLogger(EVALUATION_PROGRESS_LOG_PATH, echo=echo)
        if args.generate_cache_only:
            if args.eval_only:
                raise ValueError("--generate-cache-only cannot be combined with --eval-only")
            cache_artifact = generate_sample_cache(args, progress=train_log)
            train_log.save()
            eval_log("bb eval skipped for sample cache generation")
            eval_log.save()
            summary = {
                "schema_version": "bb_sample_cache_generation_summary_v0",
                "sample_cache_path": cache_artifact["cache_path"],
                "sample_cache_manifest_path": cache_artifact["manifest_path"],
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
            _write_json(SUMMARY_PATH, summary)
            return summary
        evaluation_artifact = None
        if args.eval_only:
            training_artifact = _make_eval_only_training_artifact(
                args,
                progress=train_log,
                write_artifacts=distributed.is_main,
            )
            evaluation_artifact = run_evaluation(
                args,
                training_artifact,
                progress=eval_log,
                distributed=distributed,
            )
        else:
            training_artifact = run_training(
                args,
                progress=train_log,
                distributed=distributed,
            )
        if not distributed.is_main:
            return None
        train_log.save()
        if not args.eval_only and not args.skip_evaluation:
            evaluation_artifact = run_evaluation(
                args,
                training_artifact,
                progress=eval_log,
                distributed=distributed,
            )
        else:
            if not args.eval_only:
                eval_log("bb eval skipped")
        eval_log.save()
        _write_report(training_artifact=training_artifact, evaluation_artifact=evaluation_artifact)
        summary = {
            "schema_version": "bb_training_diagnostic_run_v0",
            "training_metrics_path": str(TRAINING_JSON_PATH),
            "checkpoint_ler_path": None
            if evaluation_artifact is None
            else str(CHECKPOINT_LER_JSON_PATH),
            "report_path": str(REPORT_PATH),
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
        summary["archive_paths"] = _archive_run_outputs(
            args=args,
            training_artifact=training_artifact,
            evaluation_artifact=evaluation_artifact,
            summary=summary,
            train_log=train_log,
            eval_log=eval_log,
        )
        _write_json(SUMMARY_PATH, summary)
        return summary
    finally:
        _destroy_distributed(distributed)


def main() -> None:
    summary = run_from_args(_parse_args())
    if summary is not None:
        print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
