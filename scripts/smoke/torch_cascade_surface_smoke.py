"""Smoke check for optional Torch CascadeSurface shape-only module."""

import torch

from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade_surface import (
    TorchCascadeSurfaceModuleConfig,
    TorchCascadeSurfaceShapeOnly,
)


def main() -> int:
    for distance in (3, 5):
        geometry = make_rotated_surface_code_geometry(
            distance=distance,
            rounds=distance,
            memory_basis=MemoryBasis.X_MEMORY,
        )
        detector_lattice = torch.zeros((2, *geometry.detector_lattice_shape))
        module = TorchCascadeSurfaceShapeOnly(
            geometry=geometry,
            config=TorchCascadeSurfaceModuleConfig(
                hidden_dim=16,
                num_layers=3,
            ),
        )

        assert sum(parameter.numel() for parameter in module.parameters()) == 0
        logits = module(detector_lattice)
        assert tuple(logits.shape) == (2, geometry.num_obs)
        assert logits.dtype is torch.float32
        assert logits.device == detector_lattice.device

    print("torch CascadeSurface module shape smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
