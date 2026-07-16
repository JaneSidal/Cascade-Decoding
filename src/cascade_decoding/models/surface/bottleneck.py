"""Surface bottleneck and Conv3D backbone module."""

from dataclasses import dataclass

import torch
from torch import nn


@dataclass(frozen=True)
class SurfaceConvConfig:
    """Configuration for a shape-preserving Conv3D backbone."""

    hidden_dim: int
    num_layers: int
    kernel_size: int = 3
    bottleneck_ratio: int = 4


class SurfaceBottleneckBlock(nn.Module):
    """pre-activation bottleneck residual Surface block."""

    def __init__(
        self,
        *,
        hidden_dim: int,
        bottleneck_ratio: int,
        kernel_size: int,
        num_layers: int,
    ) -> None:
        super().__init__()
        if bottleneck_ratio <= 0 or hidden_dim % bottleneck_ratio != 0:
            raise ValueError("hidden_dim must be divisible by bottleneck_ratio")
        bottleneck_dim = hidden_dim // bottleneck_ratio
        padding = kernel_size // 2
        self.hidden_dim = int(hidden_dim)
        self.bottleneck_dim = int(bottleneck_dim)
        self.residual_scale = float(2 * num_layers) ** -0.5
        self.input_norm = nn.BatchNorm3d(hidden_dim)
        self.project_down = nn.Conv3d(hidden_dim, bottleneck_dim, kernel_size=1)
        self.conv_norm = nn.BatchNorm3d(bottleneck_dim)
        self.spatial_temporal_conv = nn.Conv3d(
            bottleneck_dim,
            bottleneck_dim,
            kernel_size=kernel_size,
            padding=padding,
        )
        self.output_norm = nn.BatchNorm3d(bottleneck_dim)
        self.project_up = nn.Conv3d(bottleneck_dim, hidden_dim, kernel_size=1)
        self.activation = nn.SiLU()

    def forward(self, hidden: torch.Tensor) -> torch.Tensor:
        residual = hidden
        update = self.project_down(self.activation(self.input_norm(hidden)))
        update = self.spatial_temporal_conv(self.activation(self.conv_norm(update)))
        update = self.project_up(self.activation(self.output_norm(update)))
        return residual + self.residual_scale * update


class SurfaceConv(nn.Module):
    """Shape-preserving Conv3D backbone for hidden detector-lattice tensors."""

    config: SurfaceConvConfig

    def __init__(self, config: SurfaceConvConfig) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.num_layers <= 0:
            raise ValueError("num_layers must be positive")
        if config.kernel_size <= 0:
            raise ValueError("kernel_size must be positive")
        if config.kernel_size % 2 == 0:
            raise ValueError("kernel_size must be odd")
        if config.bottleneck_ratio <= 0:
            raise ValueError("bottleneck_ratio must be positive")
        if config.hidden_dim % config.bottleneck_ratio != 0:
            raise ValueError("hidden_dim must be divisible by bottleneck_ratio")

        self.config = config
        self.layers = nn.ModuleList(
            [
                SurfaceBottleneckBlock(
                    hidden_dim=config.hidden_dim,
                    bottleneck_ratio=config.bottleneck_ratio,
                    kernel_size=config.kernel_size,
                    num_layers=config.num_layers,
                )
                for _ in range(config.num_layers)
            ]
        )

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

        for layer in self.layers:
            hidden = layer(hidden)
        return hidden


__all__ = [
    "SurfaceConvConfig",
    "SurfaceBottleneckBlock",
    "SurfaceConv",
]
