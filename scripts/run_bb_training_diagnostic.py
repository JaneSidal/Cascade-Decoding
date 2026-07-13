"""Run BB Tanner-graph decoder training/evaluation diagnostics."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import io
import json
import math
from pathlib import Path
import subprocess
import sys
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import torch  # noqa: E402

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
from cascade_decoding.models.cascade_bb_decoder import (  # noqa: E402
    CascadeBBDecoder,
    CascadeBBDecoderConfig,
)
from cascade_decoding.models.cascade_bb_spacetime_decoder import (  # noqa: E402
    CascadeBBSpacetimeDecoder,
    CascadeBBSpacetimeDecoderConfig,
    make_bb_factorized_relation_metadata,
)


CURRENT_BB_ROOT = Path("artifacts/current_bb")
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
    parser.add_argument(
        "--model-input",
        choices=("tanner-graph", "raw-detector-mlp", "spacetime-factorized-conv"),
        default="tanner-graph",
        help=(
            "Use the current Tanner-graph decoder, a raw-detector-bit MLP baseline, "
            "or the BB detector-history factorized convolution decoder."
        ),
    )
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--weight-decay", type=float, default=0.0001)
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
    parser.add_argument("--device", default="auto")
    parser.add_argument(
        "--resume-from-checkpoint",
        type=Path,
        default=None,
        help="Load BB model weights from an existing checkpoint before continuing training.",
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
    elif model_input == "tanner-graph":
        keys = (
            "check_features",
            "data_features",
            "edge_index",
            "edge_basis",
            "logical_support_index",
            "gt_obs",
        )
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
    ) -> None:
        self.path = _cache_path(path)
        self.model_input = str(model_input)
        self.rounds = int(rounds)
        self.physical_error_rate = float(physical_error_rate)
        self.batch_size = int(batch_size)
        self.device = device
        self.generator = generator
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
        if self.batch_size > int(self.manifest["shard_size"]):
            raise ValueError("cache batch_size must be <= cache shard_size")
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
            if candidate_shots >= self.batch_size:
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
            or self._current_cursor + self.batch_size > int(self._current_permutation.shape[0])
        )
        if needs_shard:
            self._load_next_shard()
        assert self._current_batch is not None
        assert self._current_permutation is not None
        indices = self._current_permutation[
            self._current_cursor : self._current_cursor + self.batch_size
        ]
        self._current_cursor += self.batch_size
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
    if model_input != "tanner-graph":
        raise ValueError(f"unsupported model_input: {model_input}")
    return model(
        check_features=batch["check_features"],
        data_features=batch["data_features"],
        edge_index=batch["edge_index"],
        edge_basis=batch["edge_basis"],
        logical_support_index=batch["logical_support_index"],
    )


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
        return CascadeBBSpacetimeDecoder(
            geometry=geometry,
            num_observables=geometry.num_obs,
            config=CascadeBBSpacetimeDecoderConfig(
                hidden_dim=hidden_dim,
                num_conv_layers=num_message_passing_layers,
            ),
        )
    if model_input != "tanner-graph":
        raise ValueError(f"unsupported model_input: {model_input}")
    return CascadeBBDecoder(
        num_check_nodes=geometry.num_z_checks + geometry.num_x_checks,
        num_data_nodes=geometry.num_data_qubits,
        num_observables=geometry.num_obs,
        config=CascadeBBDecoderConfig(
            hidden_dim=hidden_dim,
            num_message_passing_layers=num_message_passing_layers,
        ),
    )


def _checkpoint_stem(model_input: str) -> str:
    return {
        "raw-detector-mlp": "bb144_raw_detector_mlp",
        "spacetime-factorized-conv": "bb144_spacetime_factorized_conv",
        "tanner-graph": "bb144",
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
) -> dict[str, Any]:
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
            "spacetime-factorized-conv": "CascadeBBSpacetimeDecoder",
            "tanner-graph": "CascadeBBDecoder",
        }[args.model_input],
        model_config={
            "model_input": args.model_input,
            "hidden_dim": args.hidden_dim,
            "num_message_passing_layers": args.num_message_passing_layers,
            "rounds": args.rounds,
            "checkpoint_run_tag": run_tag,
            "bb_factorized_relation_metadata": relation_metadata,
            "raw_detector_feature_dim": _raw_detector_feature_dim(rounds=args.rounds)
            if args.model_input == "raw-detector-mlp"
            else None,
        },
        model_state_dict={key: value.detach().cpu() for key, value in model.state_dict().items()},
        training_config={
            "training_mode": "step" if args.training_steps is not None else "epoch",
            "epochs": args.epochs,
            "training_steps": args.training_steps,
            "train_samples": args.train_samples,
            "validation_samples": args.validation_samples,
            "batch_size": args.batch_size,
            "learning_rate": args.learning_rate,
            "weight_decay": args.weight_decay,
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
            "bb_contract_checks": not bool(args.skip_bb_contract_checks),
            "run_tag": args.run_tag,
            "resume_from_checkpoint": None
            if args.resume_from_checkpoint is None
            else str(args.resume_from_checkpoint),
            "cached_train_batch": bool(args.cached_train_batch),
            "fresh_train_samples": bool(args.fresh_train_samples),
            "save_best_checkpoint": bool(args.save_best_checkpoint),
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
            "graph_batch": args.model_input == "tanner-graph",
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
        notes="Diagnostic BB Tanner-graph checkpoint. No benchmark or paper-level claim.",
    )
    payload["epoch"] = epoch
    if step is not None:
        payload["step"] = step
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
    }


def _load_checkpoint(path: Path, *, device: torch.device) -> tuple[dict[str, Any], torch.nn.Module]:
    payload = load_checkpoint_payload(_resolve(path))
    model_config = payload["model_config"]
    model = _model_from_config(
        model_input=str(model_config.get("model_input", "tanner-graph")),
        hidden_dim=int(model_config["hidden_dim"]),
        num_message_passing_layers=int(model_config["num_message_passing_layers"]),
        rounds=int(model_config.get("rounds", 3)),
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
    checkpoint_model_input = str(model_config.get("model_input", "tanner-graph"))
    if checkpoint_model_input != str(args.model_input):
        raise ValueError(
            "resume checkpoint model_input does not match current --model-input: "
            f"{checkpoint_model_input} != {args.model_input}"
        )
    checkpoint_hidden_dim = int(model_config["hidden_dim"])
    checkpoint_layers = int(model_config["num_message_passing_layers"])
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


def run_training(args: argparse.Namespace, *, progress: ProgressLogger) -> dict[str, Any]:
    if args.epochs <= 0:
        raise ValueError("epochs must be positive")
    if args.training_steps is not None and args.training_steps <= 0:
        raise ValueError("training_steps must be positive when provided")
    if args.validation_steps <= 0:
        raise ValueError("validation_steps must be positive")
    if args.batch_size <= 0:
        raise ValueError("batch_size must be positive")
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
    device = _resolve_device(args.device)
    data_context = _make_data_context()
    geometry = data_context.geometry
    sampler_cache = BBCompiledSamplerCache(
        context=data_context,
        rounds=args.rounds,
        seed=args.seed + 25000,
    )
    model = _model_from_config(
        model_input=args.model_input,
        hidden_dim=args.hidden_dim,
        num_message_passing_layers=args.num_message_passing_layers,
        rounds=args.rounds,
    ).to(device)
    resume_summary = None
    if args.resume_from_checkpoint is not None:
        resume_summary = _load_resume_state(
            model=model,
            path=args.resume_from_checkpoint,
            args=args,
            progress=progress,
        )
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=args.learning_rate,
        weight_decay=args.weight_decay,
    )
    metrics: list[dict[str, Any]] = []
    checkpoints: list[dict[str, Any]] = []
    best_checkpoint: dict[str, Any] | None = None
    best_checkpoint_score: float | None = None
    cached_train_batch = None
    cached_val_batch = None
    generator = torch.Generator(device="cpu").manual_seed(args.seed + 4242)
    if args.cached_train_batch:
        cached_train_batch = _to_device(
            _make_batch(
                shots=args.train_samples,
                seed=args.seed + 1,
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
                shots=args.validation_samples,
                seed=args.seed + 10001,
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
                batch_size=args.batch_size,
                device=device,
                generator=generator,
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
                batch_size=args.validation_samples,
                device=device,
                generator=torch.Generator(device="cpu").manual_seed(args.seed + 5151),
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
            buffer_size=args.train_sample_buffer_size,
            batch_size=args.batch_size,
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
                f"validation_samples={args.validation_samples} batch_size={args.batch_size} rounds={args.rounds} "
                f"device={device} model_input={args.model_input} cached_train_batch={args.cached_train_batch} "
                f"fresh_train_samples={fresh_train_samples} train_sample_buffer_size={args.train_sample_buffer_size} "
                f"train_cache_path={args.train_cache_path} validation_cache_path={args.validation_cache_path} "
                f"validation_refresh_steps={args.validation_refresh_steps} resume_from_checkpoint={args.resume_from_checkpoint}"
            )
        )
        for step in range(1, int(args.training_steps) + 1):
            noise_p = _noise_p_for_step(args, step)
            effective_shot_loss_weight = _effective_shot_loss_weight(args, step)
            if train_disk_cache is not None:
                mini_batch = train_disk_cache.next_batch()
            elif cached_train_batch is None:
                mini_batch = step_buffer.next_batch(noise_p=noise_p)
            else:
                pool_size = int(cached_train_batch["gt_obs"].shape[0])
                indices = torch.randint(
                    low=0,
                    high=pool_size,
                    size=(args.batch_size,),
                    generator=generator,
                    device="cpu",
                ).to(device)
                mini_batch = _slice_batch(cached_train_batch, indices)

            model.train()
            optimizer.zero_grad(set_to_none=True)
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
            if args.grad_clip_norm is not None:
                torch.nn.utils.clip_grad_norm_(model.parameters(), float(args.grad_clip_norm))
            optimizer.step()

            should_validate = (
                step == 1
                or step == int(args.training_steps)
                or step % int(args.validation_steps) == 0
                or step in checkpoint_steps
            )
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
                            shots=args.validation_samples,
                            seed=args.seed + 10000 + step,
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
            model.eval()
            with torch.no_grad():
                train_logits = _forward_model(
                    model,
                    mini_batch,
                    model_input=args.model_input,
                )
                train_loss = _training_loss(
                    train_logits,
                    mini_batch["gt_obs"],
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
            row = _make_metric_row(
                training_mode="step",
                step=step,
                epoch=None,
                geometry_label=geometry.label,
                rounds=args.rounds,
                noise_p=noise_p,
                samples_seen=step * args.batch_size,
                train_loss=train_loss,
                validation_loss=validation_loss,
                batch_loss_mean=float(mini_loss.detach().cpu()),
                optimizer_step_count=step,
                train_logits=train_logits,
                train_targets=mini_batch["gt_obs"],
                validation_logits=val_logits,
                validation_targets=val_batch["gt_obs"],
                threshold=args.threshold,
            )
            if step in checkpoint_steps:
                checkpoint = _save_checkpoint(
                    model=model,
                    epoch=step,
                    step=step,
                    args=args,
                    metric_snapshot=row,
                    checkpoint_name=(
                        f"{_checkpoint_stem(args.model_input)}_"
                        f"{_checkpoint_run_tag(args)}_step_{step:06d}"
                    ),
                )
                checkpoints.append(checkpoint)
                row["checkpoint_path"] = checkpoint["checkpoint_path"]
                progress(f"bb checkpoint saved step={step} path={checkpoint['checkpoint_path']}")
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
                    epoch=step,
                    step=step,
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
                        f"step={step} path={best_checkpoint['checkpoint_path']} "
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
                    f"bb train step step={step}/{args.training_steps} noise_p={row['noise_p']} "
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
                    f"effective_shot_loss_weight={_round(effective_shot_loss_weight)} "
                    f"sample_buffer_refreshes={step_buffer.refresh_count} "
                    f"train_cache_refreshes={0 if train_disk_cache is None else train_disk_cache.refresh_count} "
                    f"validation_cache_refreshes={0 if validation_disk_cache is None else validation_disk_cache.refresh_count} "
                    f"validation_refreshes={validation_cache['refresh_count']} "
                    f"compiled_sampler_count={sampler_cache.cached_noise_count}"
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


def run_evaluation(args: argparse.Namespace, training_artifact: dict[str, Any], *, progress: ProgressLogger) -> dict[str, Any]:
    device = _resolve_device(args.device)
    data_context = _make_data_context()
    sampler_cache = BBCompiledSamplerCache(
        context=data_context,
        rounds=args.rounds,
        seed=args.seed + 35000,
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
            f"samples={args.ler_samples} threshold={args.threshold} device={device}"
        )
    )
    for checkpoint in checkpoint_specs:
        payload, model = _load_checkpoint(Path(str(checkpoint["checkpoint_path"])), device=device)
        eval_batch = _to_device(
            _make_batch(
                shots=args.ler_samples,
                seed=args.seed + 7000 + int(checkpoint["epoch"]),
                rounds=int(payload["geometry_config"]["rounds"]),
                physical_error_rate=args.physical_error_rate,
                data_context=data_context,
                sampler_cache=sampler_cache,
                check_contract=not args.skip_bb_contract_checks,
            ),
            device,
        )
        with torch.no_grad():
            logits = _forward_model(
                model,
                eval_batch,
                model_input=str(payload["model_config"].get("model_input", "tanner-graph")),
            )
        failure_metrics = _failure_metrics(logits, eval_batch["gt_obs"], threshold=args.threshold)
        binary_metrics = _binary_metrics(logits.detach(), eval_batch["gt_obs"], threshold=args.threshold)
        sweep = (
            _threshold_sweep_metrics(logits, eval_batch["gt_obs"], thresholds=sweep_thresholds)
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
                "seed": args.seed + 7000 + int(checkpoint["epoch"]),
                "physical_error_rate": args.physical_error_rate,
                "device": str(device),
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
        "threshold_sweep_enabled": bool(sweep_thresholds),
        "threshold_sweep_values": tuple(_round(value) for value in sweep_thresholds),
        "checkpoint_ler": rows,
        "paths": {
            "checkpoint_ler_json": str(CHECKPOINT_LER_JSON_PATH),
            "checkpoint_ler_csv": str(CHECKPOINT_LER_CSV_PATH),
        },
    }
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
    _write_json(TRAINING_JSON_PATH, artifact)
    _write_csv(TRAINING_CSV_PATH, [], TRAINING_CSV_COLUMNS)
    progress(f"bb eval-only training stub saved json={TRAINING_JSON_PATH} csv={TRAINING_CSV_PATH}")
    return artifact


def run_from_args(args: argparse.Namespace) -> dict[str, Any]:
    echo = not bool(args.quiet)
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
    if args.eval_only:
        training_artifact = _make_eval_only_training_artifact(args, progress=train_log)
    else:
        training_artifact = run_training(args, progress=train_log)
    train_log.save()
    evaluation_artifact = None
    if args.eval_only or not args.skip_evaluation:
        evaluation_artifact = run_evaluation(args, training_artifact, progress=eval_log)
    else:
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


def main() -> None:
    summary = run_from_args(_parse_args())
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
