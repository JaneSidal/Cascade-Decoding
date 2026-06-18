"""Optional PyTorch detector-event embedding module."""

from dataclasses import dataclass

import torch
from torch import nn


@dataclass(frozen=True)
class TorchDetectorEmbeddingConfig:
    """Configuration for detector-event embedding."""

    hidden_dim: int
    num_detector_values: int = 2


class TorchDetectorEmbedding(nn.Module):
    """Embed detector-event values into channel-first hidden tensors."""

    config: TorchDetectorEmbeddingConfig

    def __init__(self, config: TorchDetectorEmbeddingConfig) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.num_detector_values < 2:
            raise ValueError("num_detector_values must be at least 2")

        self.config = config
        self.embedding = nn.Embedding(config.num_detector_values, config.hidden_dim)

    def forward(self, detector_lattice: torch.Tensor) -> torch.Tensor:
        """Embed detector lattice values from ``(B, R, Sx, Sy)`` to ``(B, H, R, Sx, Sy)``."""

        if not isinstance(detector_lattice, torch.Tensor):
            raise TypeError("detector_lattice must be a torch.Tensor")
        if detector_lattice.ndim != 4:
            raise ValueError("detector_lattice must have rank 4")
        if any(dim <= 0 for dim in detector_lattice.shape):
            raise ValueError("detector_lattice dimensions must be positive")

        detector_indices = detector_lattice.to(dtype=torch.long)
        if torch.any(detector_indices < 0).item():
            raise ValueError("detector_lattice values must be non-negative")
        if torch.any(detector_indices >= self.config.num_detector_values).item():
            raise ValueError("detector_lattice values exceed num_detector_values")

        embedded = self.embedding(detector_indices)
        return embedded.permute(0, 4, 1, 2, 3).contiguous()


__all__ = [
    "TorchDetectorEmbeddingConfig",
    "TorchDetectorEmbedding",
]
