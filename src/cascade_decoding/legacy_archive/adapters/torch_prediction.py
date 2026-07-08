"""Optional PyTorch logits-to-prediction utilities."""

from dataclasses import dataclass
import math

import torch


@dataclass(frozen=True)
class TorchThresholdPredictionConfig:
    """Configuration for converting logits to predicted observable bits."""

    threshold: float = 0.0


def torch_logits_to_pred_obs(
    *,
    logits: torch.Tensor,
    config: TorchThresholdPredictionConfig | None = None,
) -> torch.Tensor:
    """Convert ``(B, num_obs)`` logits to boolean predicted observable bits."""

    if config is None:
        config = TorchThresholdPredictionConfig()
    if not isinstance(logits, torch.Tensor):
        raise TypeError("logits must be a torch.Tensor")
    if logits.ndim != 2:
        raise ValueError("logits must have rank 2")
    if any(dim <= 0 for dim in logits.shape):
        raise ValueError("logits dimensions must be positive")
    if not logits.is_floating_point():
        raise ValueError("logits must be floating point")
    if not math.isfinite(config.threshold):
        raise ValueError("threshold must be finite")
    if not torch.isfinite(logits).all().item():
        raise ValueError("logits must be finite")

    return logits > config.threshold


__all__ = [
    "TorchThresholdPredictionConfig",
    "torch_logits_to_pred_obs",
]
