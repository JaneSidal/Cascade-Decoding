"""Optional PyTorch shape bridge for Cascade surface traces."""

from dataclasses import dataclass

import torch

from cascade_decoding.geometry.types import SurfaceCodeGeometry
from cascade_decoding.models.cascade_surface import (
    CascadeSurfaceShapeConfig,
    CascadeSurfaceShapeTrace,
    cascade_surface_shape_trace,
)


@dataclass(frozen=True)
class TorchCascadeSurfaceShapeConfig:
    """Configuration for optional PyTorch shape bridge checks."""

    hidden_dim: int
    num_layers: int


@dataclass(frozen=True)
class TorchCascadeSurfaceShapeTrace:
    """Shape bridge trace from a PyTorch tensor to pure-Python model trace."""

    tensor_shape: tuple[int, int, int, int]
    model_shape_trace: CascadeSurfaceShapeTrace


def torch_detector_lattice_shape(detector_lattice: torch.Tensor) -> tuple[int, int, int, int]:
    """Return ``detector_lattice`` shape after validating tensor rank only."""

    if not isinstance(detector_lattice, torch.Tensor):
        raise TypeError("detector_lattice must be a torch.Tensor")
    if detector_lattice.ndim != 4:
        raise ValueError("detector_lattice must have rank 4")
    if any(dim <= 0 for dim in detector_lattice.shape):
        raise ValueError("detector_lattice dimensions must be positive")

    return tuple(int(dim) for dim in detector_lattice.shape)


def torch_cascade_surface_shape_trace(
    *,
    detector_lattice: torch.Tensor,
    geometry: SurfaceCodeGeometry,
    config: TorchCascadeSurfaceShapeConfig,
) -> TorchCascadeSurfaceShapeTrace:
    """Trace optional PyTorch tensor shape through the pure-Python shape path."""

    detector_lattice_shape = torch_detector_lattice_shape(detector_lattice)
    if geometry.detector_lattice_shape != detector_lattice_shape[1:]:
        raise ValueError("geometry detector_lattice_shape must match tensor shape")
    if config.hidden_dim <= 0:
        raise ValueError("hidden_dim must be positive")
    if config.num_layers <= 0:
        raise ValueError("num_layers must be positive")

    model_shape_trace = cascade_surface_shape_trace(
        detector_lattice_shape=detector_lattice_shape,
        geometry=geometry,
        config=CascadeSurfaceShapeConfig(
            hidden_dim=config.hidden_dim,
            num_obs=geometry.num_obs,
            num_layers=config.num_layers,
        ),
    )

    return TorchCascadeSurfaceShapeTrace(
        tensor_shape=detector_lattice_shape,
        model_shape_trace=model_shape_trace,
    )


__all__ = [
    "TorchCascadeSurfaceShapeConfig",
    "TorchCascadeSurfaceShapeTrace",
    "torch_detector_lattice_shape",
    "torch_cascade_surface_shape_trace",
]
