"""Optional PyTorch Surface Conv3D backbone module."""

from dataclasses import dataclass

import torch
from torch import nn


@dataclass(frozen=True)
class TorchSurfaceConv3DBackboneConfig:
    """Configuration for a shape-preserving Conv3D backbone."""

    hidden_dim: int
    num_layers: int
    kernel_size: int = 3
    activation: str = "relu"


class TorchSurfaceConv3DBackbone(nn.Module):
    """Shape-preserving Conv3D backbone for hidden detector-lattice tensors."""

    config: TorchSurfaceConv3DBackboneConfig

    def __init__(self, config: TorchSurfaceConv3DBackboneConfig) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.num_layers <= 0:
            raise ValueError("num_layers must be positive")
        if config.kernel_size <= 0:
            raise ValueError("kernel_size must be positive")
        if config.kernel_size % 2 == 0:
            raise ValueError("kernel_size must be odd")
        if config.activation != "relu":
            raise ValueError('activation must be "relu"')

        self.config = config
        padding = config.kernel_size // 2
        layers = []
        for _ in range(config.num_layers):
            layers.append(
                nn.Conv3d(
                    in_channels=config.hidden_dim,
                    out_channels=config.hidden_dim,
                    kernel_size=config.kernel_size,
                    padding=padding,
                )
            )
            layers.append(nn.ReLU())
        self.layers = nn.Sequential(*layers)

    def forward(self, hidden: torch.Tensor) -> torch.Tensor:
        """Apply shape-preserving Conv3D layers to ``(B, H, R, Sx, Sy)``."""

        if not isinstance(hidden, torch.Tensor):
            raise TypeError("hidden must be a torch.Tensor")
        if hidden.ndim != 5:
            raise ValueError("hidden must have rank 5")
        if any(dim <= 0 for dim in hidden.shape):
            raise ValueError("hidden dimensions must be positive")
        if int(hidden.shape[1]) != self.config.hidden_dim:
            raise ValueError("hidden channel dimension must equal hidden_dim")

        return self.layers(hidden)


__all__ = [
    "TorchSurfaceConv3DBackboneConfig",
    "TorchSurfaceConv3DBackbone",
]
