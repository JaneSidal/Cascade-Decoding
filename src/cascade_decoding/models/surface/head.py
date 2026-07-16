"""Surface observable-logit head module."""

from dataclasses import dataclass

import torch
from torch import nn


@dataclass(frozen=True)
class HeadConfig:
    """Configuration for observable logit head."""

    hidden_dim: int
    temporal_aggregation: str = "last"


class Head(nn.Module):
    """Convert pooled logical-support hidden states into observable logits."""

    config: HeadConfig

    def __init__(self, config: HeadConfig) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.temporal_aggregation not in {"last", "mean"}:
            raise ValueError('temporal_aggregation must be "last" or "mean"')

        self.config = config
        self.mlp = nn.Sequential(
            nn.Linear(config.hidden_dim, 2 * config.hidden_dim),
            nn.SiLU(),
            nn.Linear(2 * config.hidden_dim, 1),
        )

    def forward(self, pooled: torch.Tensor) -> torch.Tensor:
        """Return logits with shape ``(B, num_obs)`` from ``(B, R, num_obs, H)``."""

        if not isinstance(pooled, torch.Tensor):
            raise TypeError("pooled must be a torch.Tensor")
        if pooled.ndim != 4:
            raise ValueError("pooled must have rank 4")
        if any(dim <= 0 for dim in pooled.shape):
            raise ValueError("pooled dimensions must be positive")
        if int(pooled.shape[3]) != self.config.hidden_dim:
            raise ValueError("pooled hidden dimension must equal hidden_dim")

        if self.config.temporal_aggregation == "last":
            obs_hidden = pooled[:, -1, :, :]
        elif self.config.temporal_aggregation == "mean":
            obs_hidden = pooled.mean(dim=1)
        else:
            raise AssertionError("unreachable")

        return self.mlp(obs_hidden).squeeze(-1)


__all__ = [
    "HeadConfig",
    "Head",
]
