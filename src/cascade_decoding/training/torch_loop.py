"""Optional bounded Torch training loop skeleton."""

from __future__ import annotations

from dataclasses import dataclass
import importlib
from math import isfinite

from torch import nn

from cascade_decoding.training.torch_config import TorchTrainingConfig


_TRAIN_PRIMITIVE = importlib.import_module(
    "cascade_decoding.training.torch_step"
).torch_train_step


@dataclass(frozen=True)
class BoundedTorchTrainingLoopResult:
    """Detached summary of a bounded smoke-only training loop."""

    steps_run: int
    losses: tuple[float, ...]
    grad_norms: tuple[float, ...]
    parameters_finite: bool
    gradients_finite: bool
    stopped_reason: str
    smoke_only: bool = True


def _validate_config(config) -> None:
    if not isinstance(config, TorchTrainingConfig):
        raise ValueError("config must be a TorchTrainingConfig")
    config.validate()
    if config.max_steps < 1:
        raise ValueError("max_steps must be at least 1")
    if config.max_steps > 2:
        raise ValueError("max_steps must be at most 2 for B42")


def run_bounded_torch_training_loop(
    *,
    model,
    optimizer,
    batches,
    config,
) -> BoundedTorchTrainingLoopResult:
    """Run a bounded smoke-only loop around the existing train-step primitive."""

    _validate_config(config)
    if model is None:
        raise ValueError("model is required")
    if optimizer is None:
        raise ValueError("optimizer is required")

    batch_items = tuple(batches)
    if not batch_items:
        raise ValueError("batches must be non-empty")
    if len(batch_items) < config.max_steps:
        raise ValueError("batches exhausted before max_steps")

    criterion = nn.BCEWithLogitsLoss()
    losses = []
    grad_norms = []
    parameters_finite = True
    gradients_finite = True

    for step_index in range(config.max_steps):
        batch = batch_items[step_index]
        if not isinstance(batch, tuple) or len(batch) != 2:
            raise ValueError("each batch must be a detector_lattice, gt_obs pair")
        detector_lattice, gt_obs = batch
        result = _TRAIN_PRIMITIVE(
            model,
            detector_lattice,
            gt_obs,
            optimizer,
            criterion,
            check_finite=config.check_finite,
        )
        if result.grad_norm is None:
            raise ValueError("grad_norm must be populated")
        if not isfinite(result.loss):
            raise FloatingPointError("loss must be finite")
        if not isfinite(result.grad_norm):
            raise FloatingPointError("grad_norm must be finite")
        losses.append(float(result.loss))
        grad_norms.append(float(result.grad_norm))
        parameters_finite = parameters_finite and result.parameters_finite
        gradients_finite = gradients_finite and result.gradients_finite

    return BoundedTorchTrainingLoopResult(
        steps_run=config.max_steps,
        losses=tuple(losses),
        grad_norms=tuple(grad_norms),
        parameters_finite=parameters_finite,
        gradients_finite=gradients_finite,
        stopped_reason="max_steps_reached",
    )


__all__ = [
    "BoundedTorchTrainingLoopResult",
    "run_bounded_torch_training_loop",
]
