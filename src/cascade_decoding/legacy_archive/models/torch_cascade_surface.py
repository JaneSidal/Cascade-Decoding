"""Optional PyTorch CascadeSurface shape-only module."""

from dataclasses import dataclass
from typing import Any

import torch
from torch import nn

from cascade_decoding.geometry import SurfaceCodeGeometry
from cascade_decoding.models.torch_surface import (
    TorchCascadeSurfaceShapeConfig,
    torch_cascade_surface_shape_trace,
)


@dataclass(frozen=True)
class TorchCascadeSurfaceModuleConfig:
    """Configuration for the optional shape-only Torch module."""

    hidden_dim: int
    num_layers: int


class TorchCascadeSurfaceShapeOnly(nn.Module):
    """Shape-only Torch module returning dummy logits of the expected shape."""

    geometry: SurfaceCodeGeometry
    config: TorchCascadeSurfaceModuleConfig

    def __init__(
        self,
        *,
        geometry: SurfaceCodeGeometry,
        config: TorchCascadeSurfaceModuleConfig,
    ) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.num_layers <= 0:
            raise ValueError("num_layers must be positive")
        if geometry.num_obs <= 0:
            raise ValueError("geometry num_obs must be positive")
        if geometry.num_data_qubits <= 0:
            raise ValueError("geometry num_data_qubits must be positive")

        self.geometry = geometry
        self.config = config

    def forward(self, detector_lattice: torch.Tensor) -> torch.Tensor:
        """Return dummy logits for forward shape smoke only."""

        trace = torch_cascade_surface_shape_trace(
            detector_lattice=detector_lattice,
            geometry=self.geometry,
            config=TorchCascadeSurfaceShapeConfig(
                hidden_dim=self.config.hidden_dim,
                num_layers=self.config.num_layers,
            ),
        )
        return torch.zeros(
            trace.model_shape_trace.logits_shape,
            dtype=torch.float32,
            device=detector_lattice.device,
        )


__all__ = [
    "TorchCascadeSurfaceModuleConfig",
    "TorchCascadeSurfaceShapeOnly",
]
