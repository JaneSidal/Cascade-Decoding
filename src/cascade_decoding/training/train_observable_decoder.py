"""Core observable-decoder training pipeline."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import subprocess
from typing import Any, Callable, Final

import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.checkpoints.schema import make_minimal_checkpoint_payload
from cascade_decoding.checkpoints.torch_io import save_checkpoint_payload
from cascade_decoding.data.stim_generator import make_rotated_memory_circuit, sample_dets_and_obs
from cascade_decoding.data.stim_surface_adapter import detector_lattice_coords
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.surface.cascade_surface_decoder import (
    CascadeSurfaceDecoder,
    CascadeSurfaceDecoderConfig,
)


TASK: Final[str] = "surface_code:rotated_memory_x"
DEFAULT_NOISE: Final[dict[str, float]] = {
    "after_clifford_depolarization": 0.05,
    "after_reset_flip_probability": 0.05,
    "before_measure_flip_probability": 0.05,
    "before_round_data_depolarization": 0.05,
}
CURRENT_ROOT: Final[Path] = Path(os.environ.get("CASCADE_SURFACE_OUTPUT_ROOT", "artifacts/current"))
TRAINING_JSON_PATH: Final[Path] = CURRENT_ROOT / "metrics/training_metrics.json"
TRAINING_CSV_PATH: Final[Path] = CURRENT_ROOT / "metrics/training_metrics.csv"
CHECKPOINT_DIR: Final[Path] = CURRENT_ROOT / "checkpoints"


@dataclass(frozen=True)
class ObservableTrainingConfig:
    """Configuration for the compact core training path."""

    distances: tuple[int, ...] = (3,)
    rounds: int | None = None
    hidden_dim: int = 8
    num_conv_layers: int = 1
    conv_kernel_size: int = 3
    bottleneck_ratio: int = 4
    temporal_aggregation: str = "last"
    train_samples: int = 64
    validation_samples: int = 32
    epochs: int = 2
    batch_size: int = 16
    optimizer: str = "adamw"
    learning_rate: float = 0.001
    weight_decay: float = 0.0001
    checkpoint_epochs: tuple[int, ...] = (1, 2)
    seed: int = 1780
    task: str = TASK
    noise: dict[str, float] | None = None
    output_root: Path = CURRENT_ROOT
    device: str = "cpu"


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _resolve(path: Path) -> Path:
    return _repo_root() / path


def _round(value: float) -> float:
    return round(float(value), 8)


def _git_head() -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=_repo_root(),
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return "unknown"
    return result.stdout.strip() or "unknown"


def _safe_ratio(numerator: int, denominator: int) -> float:
    if denominator == 0:
        return 0.0
    return numerator / denominator


def binary_observable_metrics(logits: torch.Tensor, targets: torch.Tensor, *, threshold: float = 0.0) -> dict[str, Any]:
    """Return scalar binary metrics for observable logits and labels."""

    predictions = (logits >= threshold).to(dtype=torch.int64)
    target_bits = targets.to(dtype=torch.int64)
    total = int(target_bits.numel())
    correct = int((predictions == target_bits).sum().detach().cpu().item())
    tp = int(((predictions == 1) & (target_bits == 1)).sum().detach().cpu().item())
    tn = int(((predictions == 0) & (target_bits == 0)).sum().detach().cpu().item())
    fp = int(((predictions == 1) & (target_bits == 0)).sum().detach().cpu().item())
    fn = int(((predictions == 0) & (target_bits == 1)).sum().detach().cpu().item())
    precision = _safe_ratio(tp, tp + fp)
    recall = _safe_ratio(tp, tp + fn)
    f1 = 0.0 if precision + recall == 0.0 else 2.0 * precision * recall / (precision + recall)
    tpr = _safe_ratio(tp, tp + fn)
    tnr = _safe_ratio(tn, tn + fp)
    return {
        "accuracy": _round(correct / total),
        "positive_precision": _round(precision),
        "positive_recall": _round(recall),
        "positive_f1": _round(f1),
        "balanced_accuracy": _round((tpr + tnr) / 2.0),
        "predicted_positive_rate": _round(_safe_ratio(tp + fp, total)),
        "target_positive_rate": _round(_safe_ratio(tp + fn, total)),
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
    }


def make_supervised_tensors(
    *,
    distance: int,
    rounds: int,
    shots: int,
    seed: int,
    task: str = TASK,
    noise: dict[str, float] | None = None,
) -> tuple[Any, torch.Tensor, torch.Tensor]:
    """Generate detector-lattice and observable-label tensors using the Stim path."""

    noise_config = dict(DEFAULT_NOISE if noise is None else noise)
    geometry = make_rotated_surface_code_geometry(
        distance=distance,
        rounds=rounds,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    circuit = make_rotated_memory_circuit(
        task=task,
        distance=distance,
        rounds=rounds,
        **noise_config,
    )
    sample = sample_dets_and_obs(
        task=task,
        distance=distance,
        rounds=rounds,
        shots=shots,
        seed=seed,
        **noise_config,
    )
    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=detector_lattice_coords(circuit),
    )
    return (
        geometry,
        torch.as_tensor(supervised.detector_lattice, dtype=torch.float32),
        torch.as_tensor(supervised.gt_obs, dtype=torch.float32),
    )


def build_observable_decoder(config: ObservableTrainingConfig, geometry: Any) -> CascadeSurfaceDecoder:
    """Build the current Cascade surface-code observable decoder."""

    return CascadeSurfaceDecoder(
        geometry=geometry,
        config=CascadeSurfaceDecoderConfig(
            hidden_dim=config.hidden_dim,
            num_conv_layers=config.num_conv_layers,
            conv_kernel_size=config.conv_kernel_size,
            bottleneck_ratio=config.bottleneck_ratio,
            temporal_aggregation=config.temporal_aggregation,
        ),
    )


def _validate_config(config: ObservableTrainingConfig) -> None:
    if not config.distances:
        raise ValueError("distances must be non-empty")
    if any(distance < 2 for distance in config.distances):
        raise ValueError("distances must be >= 2")
    if config.epochs < 1:
        raise ValueError("epochs must be >= 1")
    if config.train_samples < 1 or config.validation_samples < 1:
        raise ValueError("sample counts must be positive")
    if config.batch_size < 1:
        raise ValueError("batch_size must be positive")
    if config.optimizer != "adamw":
        raise ValueError("only adamw optimizer is supported")
    if config.bottleneck_ratio <= 0:
        raise ValueError("bottleneck_ratio must be positive")
    if config.hidden_dim % config.bottleneck_ratio != 0:
        raise ValueError("hidden_dim must be divisible by bottleneck_ratio")
    if any(epoch < 1 or epoch > config.epochs for epoch in config.checkpoint_epochs):
        raise ValueError("checkpoint epochs must be within the training epoch range")


def _checkpoint_payload(
    *,
    config: ObservableTrainingConfig,
    geometry: Any,
    model: CascadeSurfaceDecoder,
    distance: int,
    epoch_row: dict[str, Any],
    git_head: str,
) -> dict[str, Any]:
    model_config = {
        "hidden_dim": config.hidden_dim,
        "num_conv_layers": config.num_conv_layers,
        "conv_kernel_size": config.conv_kernel_size,
        "bottleneck_ratio": config.bottleneck_ratio,
        "temporal_aggregation": config.temporal_aggregation,
    }
    return make_minimal_checkpoint_payload(
        git_commit=git_head,
        model_class="CascadeSurfaceDecoder",
        model_config=model_config,
        model_state_dict=model.state_dict(),
        training_config={
            "pipeline": "core_observable_decoder",
            "distance": distance,
            "epochs": config.epochs,
            "batch_size": config.batch_size,
            "optimizer": config.optimizer,
            "learning_rate": config.learning_rate,
            "weight_decay": config.weight_decay,
            "train_samples": config.train_samples,
            "validation_samples": config.validation_samples,
            "final_epoch": epoch_row,
        },
        geometry_config={
            "distance": geometry.distance,
            "rounds": geometry.rounds,
            "memory_basis": geometry.memory_basis.value,
            "detector_lattice_shape": geometry.detector_lattice_shape,
            "num_obs": geometry.num_obs,
        },
        data_config={"task": config.task, "noise": dict(DEFAULT_NOISE if config.noise is None else config.noise)},
        task_config={"task": config.task},
        threshold_config={"threshold": 0.0, "logit_threshold_rule": "logits >= threshold"},
        dependency_versions={
            "torch": str(torch.__version__),
            "model_backend": "torch",
            "implementation": "pytorch_nn_module",
        },
        random_seed_info={"seed": config.seed},
        notes="Core observable-decoder checkpoint; diagnostic only; no paper-level claim.",
    )


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    columns = (
        "distance",
        "epoch",
        "train_loss",
        "validation_loss",
        "train_accuracy",
        "validation_accuracy",
        "positive_precision",
        "positive_recall",
        "positive_f1",
        "balanced_accuracy",
        "predicted_positive_rate",
        "target_positive_rate",
        "tp",
        "tn",
        "fp",
        "fn",
        "checkpoint_path",
    )
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: row.get(key, "") for key in columns})
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(output.getvalue(), encoding="utf-8")


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _emit(progress: Callable[[str], None] | None, message: str) -> None:
    if progress is not None:
        progress(message)


def run_observable_decoder_training(
    config: ObservableTrainingConfig,
    *,
    progress: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Run compact AdamW training and write current metrics/checkpoints."""

    _validate_config(config)
    git_head = _git_head()
    rows: list[dict[str, Any]] = []
    checkpoints: list[dict[str, Any]] = []
    noise_config = dict(DEFAULT_NOISE if config.noise is None else config.noise)
    device = torch.device(config.device)
    _emit(
        progress,
        (
            "train start "
            f"distances={list(config.distances)} epochs={config.epochs} "
            f"train_samples={config.train_samples} validation_samples={config.validation_samples}"
        ),
    )
    for distance in config.distances:
        rounds = distance if config.rounds is None else config.rounds
        _emit(progress, f"train distance start d={distance} rounds={rounds}")
        torch.manual_seed(config.seed + distance)
        geometry, train_x, train_y = make_supervised_tensors(
            distance=distance,
            rounds=rounds,
            shots=config.train_samples,
            seed=config.seed + distance * 1000,
            task=config.task,
            noise=noise_config,
        )
        _, val_x, val_y = make_supervised_tensors(
            distance=distance,
            rounds=rounds,
            shots=config.validation_samples,
            seed=config.seed + distance * 1000 + 500,
            task=config.task,
            noise=noise_config,
        )
        train_x, train_y = train_x.to(device), train_y.to(device)
        val_x, val_y = val_x.to(device), val_y.to(device)
        model = build_observable_decoder(config, geometry).to(device)
        optimizer = torch.optim.AdamW(
            model.parameters(),
            lr=config.learning_rate,
            weight_decay=config.weight_decay,
        )
        criterion = torch.nn.BCEWithLogitsLoss()
        generator = torch.Generator().manual_seed(config.seed + distance * 2000)
        for epoch in range(1, config.epochs + 1):
            model.train()
            permutation = torch.randperm(train_x.shape[0], generator=generator)
            batch_losses = []
            for start in range(0, train_x.shape[0], config.batch_size):
                indices = permutation[start : start + config.batch_size].to(device)
                optimizer.zero_grad()
                logits = model(train_x[indices])
                loss = criterion(logits, train_y[indices])
                loss.backward()
                optimizer.step()
                batch_losses.append(float(loss.detach().cpu().item()))
            model.eval()
            with torch.no_grad():
                train_logits = model(train_x)
                val_logits = model(val_x)
                train_loss = criterion(train_logits, train_y)
                validation_loss = criterion(val_logits, val_y)
            train_metrics = binary_observable_metrics(train_logits, train_y)
            validation_metrics = binary_observable_metrics(val_logits, val_y)
            checkpoint_path = ""
            row = {
                "distance": distance,
                "epoch": epoch,
                "train_loss": _round(float(train_loss.detach().cpu().item())),
                "validation_loss": _round(float(validation_loss.detach().cpu().item())),
                "train_accuracy": train_metrics["accuracy"],
                "validation_accuracy": validation_metrics["accuracy"],
                "positive_precision": validation_metrics["positive_precision"],
                "positive_recall": validation_metrics["positive_recall"],
                "positive_f1": validation_metrics["positive_f1"],
                "balanced_accuracy": validation_metrics["balanced_accuracy"],
                "predicted_positive_rate": validation_metrics["predicted_positive_rate"],
                "target_positive_rate": validation_metrics["target_positive_rate"],
                "tp": validation_metrics["tp"],
                "tn": validation_metrics["tn"],
                "fp": validation_metrics["fp"],
                "fn": validation_metrics["fn"],
                "batch_loss_mean": _round(sum(batch_losses) / len(batch_losses)),
            }
            if epoch in config.checkpoint_epochs:
                checkpoint_path = str(config.output_root / f"checkpoints/d{distance}_epoch_{epoch:03d}.pt")
                full_checkpoint_path = _resolve(Path(checkpoint_path))
                full_checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
                save_checkpoint_payload(
                    _checkpoint_payload(
                        config=config,
                        geometry=geometry,
                        model=model,
                        distance=distance,
                        epoch_row=row,
                        git_head=git_head,
                    ),
                    full_checkpoint_path,
                )
                checkpoints.append(
                    {
                        "distance": distance,
                        "epoch": epoch,
                        "checkpoint_path": checkpoint_path,
                        "validation_loss": row["validation_loss"],
                        "balanced_accuracy": row["balanced_accuracy"],
                    }
                )
                _emit(progress, f"checkpoint saved d={distance} epoch={epoch} path={checkpoint_path}")
            row["checkpoint_path"] = checkpoint_path
            rows.append(row)
            _emit(
                progress,
                (
                    "train epoch "
                    f"d={distance} epoch={epoch}/{config.epochs} "
                    f"train_loss={row['train_loss']} validation_loss={row['validation_loss']} "
                    f"train_accuracy={row['train_accuracy']} validation_accuracy={row['validation_accuracy']} "
                    f"balanced_accuracy={row['balanced_accuracy']}"
                ),
            )

    artifact = {
        "schema_version": "core_training_metrics_v0",
        "pipeline": "core_observable_decoder",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "current_head": git_head,
        "claim_scope": "diagnostic only",
        "paper_level_claim": False,
        "benchmark_claim": False,
        "baseline_comparison_claim": False,
        "general_ler_claim": False,
        "config": {
            "distances": list(config.distances),
            "rounds": config.rounds,
            "hidden_dim": config.hidden_dim,
            "num_conv_layers": config.num_conv_layers,
            "conv_kernel_size": config.conv_kernel_size,
            "temporal_aggregation": config.temporal_aggregation,
            "train_samples": config.train_samples,
            "validation_samples": config.validation_samples,
            "epochs": config.epochs,
            "batch_size": config.batch_size,
            "optimizer": config.optimizer,
            "learning_rate": config.learning_rate,
            "weight_decay": config.weight_decay,
            "checkpoint_epochs": list(config.checkpoint_epochs),
            "seed": config.seed,
            "task": config.task,
            "noise": noise_config,
            "device": str(device),
        },
        "metrics": rows,
        "checkpoints": checkpoints,
        "paths": {
            "training_json": str(config.output_root / "metrics/training_metrics.json"),
            "training_csv": str(config.output_root / "metrics/training_metrics.csv"),
        },
    }
    validate_training_metrics_artifact(artifact)
    training_json_path = config.output_root / "metrics/training_metrics.json"
    training_csv_path = config.output_root / "metrics/training_metrics.csv"
    _write_json(training_json_path, artifact)
    _write_csv(training_csv_path, rows)
    _emit(progress, f"train saved json={training_json_path} csv={training_csv_path}")
    return artifact


def validate_training_metrics_artifact(artifact: dict[str, Any]) -> None:
    """Validate the compact training artifact schema."""

    required = {"schema_version", "pipeline", "claim_scope", "config", "metrics", "checkpoints"}
    if not required <= set(artifact):
        raise ValueError("training metrics artifact schema mismatch")
    if artifact["schema_version"] != "core_training_metrics_v0":
        raise ValueError("unsupported training metrics schema")
    if any(
        artifact[key] is not False
        for key in ("paper_level_claim", "benchmark_claim", "baseline_comparison_claim", "general_ler_claim")
    ):
        raise ValueError("claim flags must be false")
    for row in artifact["metrics"]:
        for key in (
            "train_accuracy",
            "validation_accuracy",
            "positive_precision",
            "positive_recall",
            "positive_f1",
            "balanced_accuracy",
            "predicted_positive_rate",
            "target_positive_rate",
        ):
            if not 0.0 <= float(row[key]) <= 1.0:
                raise ValueError(f"metric out of range: {key}")
        for key in ("tp", "tn", "fp", "fn"):
            if int(row[key]) < 0:
                raise ValueError(f"invalid confusion count: {key}")


__all__ = [
    "CHECKPOINT_DIR",
    "CURRENT_ROOT",
    "DEFAULT_NOISE",
    "TASK",
    "TRAINING_CSV_PATH",
    "TRAINING_JSON_PATH",
    "ObservableTrainingConfig",
    "binary_observable_metrics",
    "build_observable_decoder",
    "make_supervised_tensors",
    "run_observable_decoder_training",
    "validate_training_metrics_artifact",
]
