"""Optional PyTorch CascadeSurface forward module."""

from dataclasses import dataclass

import torch
from torch import nn

from cascade_decoding.geometry import SurfaceCodeGeometry
from cascade_decoding.models.torch_embedding import (
    TorchDetectorEmbedding,
    TorchDetectorEmbeddingConfig,
)
from cascade_decoding.models.torch_head import (
    TorchObservableHead,
    TorchObservableHeadConfig,
)
from cascade_decoding.models.torch_pooling import (
    TorchLogicalSupportPooling,
    TorchLogicalSupportPoolingConfig,
)
from cascade_decoding.models.torch_scatter import (
    TorchCheckToDataScatter,
    TorchCheckToDataScatterConfig,
)
from cascade_decoding.models.torch_surface_conv import (
    TorchSurfaceConv3DBackbone,
    TorchSurfaceConv3DBackboneConfig,
)


@dataclass(frozen=True)
class TorchCascadeSurfaceConfig:
    """Configuration for the integrated CascadeSurface forward module."""

    hidden_dim: int
    num_conv_layers: int
    conv_kernel_size: int = 3
    num_detector_values: int = 2
    activation: str = "relu"
    check_to_data_aggregation: str = "mean"
    logical_support_aggregation: str = "mean"
    temporal_aggregation: str = "last"


class TorchCascadeSurface(nn.Module):
    """Compose optional PyTorch CascadeSurface components and return logits."""

    geometry: SurfaceCodeGeometry
    config: TorchCascadeSurfaceConfig

    def __init__(
        self,
        *,
        geometry: SurfaceCodeGeometry,
        config: TorchCascadeSurfaceConfig,
    ) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.num_conv_layers <= 0:
            raise ValueError("num_conv_layers must be positive")
        if config.conv_kernel_size <= 0:
            raise ValueError("conv_kernel_size must be positive")
        if config.num_detector_values < 2:
            raise ValueError("num_detector_values must be at least 2")
        if geometry.num_obs <= 0:
            raise ValueError("geometry num_obs must be positive")
        if geometry.num_data_qubits <= 0:
            raise ValueError("geometry num_data_qubits must be positive")
        if len(geometry.detector_lattice_shape) != 3:
            raise ValueError("geometry detector_lattice_shape must have rank 3")
        if any(dim <= 0 for dim in geometry.detector_lattice_shape):
            raise ValueError("geometry detector_lattice_shape dimensions must be positive")
        if geometry.check_coords is None:
            raise ValueError("geometry check_coords must be populated")
        if geometry.check_to_data_map is None:
            raise ValueError("geometry check_to_data_map must be populated")
        if not geometry.logical_supports:
            raise ValueError("geometry logical_supports must be populated")

        self.geometry = geometry
        self.config = config
        self.embedding = TorchDetectorEmbedding(
            TorchDetectorEmbeddingConfig(
                hidden_dim=config.hidden_dim,
                num_detector_values=config.num_detector_values,
            )
        )
        self.backbone = TorchSurfaceConv3DBackbone(
            TorchSurfaceConv3DBackboneConfig(
                hidden_dim=config.hidden_dim,
                num_layers=config.num_conv_layers,
                kernel_size=config.conv_kernel_size,
                activation=config.activation,
            )
        )
        self.scatter = TorchCheckToDataScatter(
            geometry=geometry,
            config=TorchCheckToDataScatterConfig(
                hidden_dim=config.hidden_dim,
                aggregation=config.check_to_data_aggregation,
            ),
        )
        self.pooling = TorchLogicalSupportPooling(
            geometry=geometry,
            config=TorchLogicalSupportPoolingConfig(
                hidden_dim=config.hidden_dim,
                aggregation=config.logical_support_aggregation,
            ),
        )
        self.head = TorchObservableHead(
            TorchObservableHeadConfig(
                hidden_dim=config.hidden_dim,
                temporal_aggregation=config.temporal_aggregation,
            )
        )

    def forward(self, detector_lattice: torch.Tensor) -> torch.Tensor:
        """Return logits with shape ``(B, num_obs)`` from ``(B, R, Sx, Sy)``."""

        if not isinstance(detector_lattice, torch.Tensor):
            raise TypeError("detector_lattice must be a torch.Tensor")
        if detector_lattice.ndim != 4:
            raise ValueError("detector_lattice must have rank 4")
        if any(dim <= 0 for dim in detector_lattice.shape):
            raise ValueError("detector_lattice dimensions must be positive")
        if tuple(int(dim) for dim in detector_lattice.shape[1:]) != (
            self.geometry.detector_lattice_shape
        ):
            raise ValueError("detector_lattice shape must match geometry")

        embedded = self.embedding(detector_lattice)
        conv_hidden = self.backbone(embedded)
        data_hidden = self.scatter(conv_hidden)
        pooled = self.pooling(data_hidden)
        return self.head(pooled)


__all__ = [
    "TorchCascadeSurfaceConfig",
    "TorchCascadeSurface",
]
