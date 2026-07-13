"""Smoke check for optional Torch CascadeSurface full forward module."""

import torch

from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


def _full_forward_smoke() -> None:
    for distance in (3, 5):
        for memory_basis in (MemoryBasis.X_MEMORY, MemoryBasis.Z_MEMORY):
            geometry = make_rotated_surface_code_geometry(
                distance=distance,
                rounds=distance,
                memory_basis=memory_basis,
            )
            detector_lattice = torch.zeros(
                (2, *geometry.detector_lattice_shape),
                dtype=torch.float32,
            )
            model = TorchCascadeSurface(
                geometry=geometry,
                config=TorchCascadeSurfaceConfig(
                    hidden_dim=16,
                    num_conv_layers=2,
                    conv_kernel_size=3,
                    temporal_aggregation="last",
                ),
            )
            logits = model(detector_lattice)

            assert tuple(logits.shape) == (2, geometry.num_obs)
            assert logits.device == detector_lattice.device
            assert logits.dtype == torch.float32
            assert logits.is_floating_point()
            assert any(parameter.requires_grad for parameter in model.parameters())
            assert sum(parameter.numel() for parameter in model.parameters()) > 0


def _one_valued_lattice_smoke() -> None:
    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    detector_lattice = torch.ones(
        (2, *geometry.detector_lattice_shape),
        dtype=torch.float32,
    )
    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )
    logits = model(detector_lattice)

    assert tuple(logits.shape) == (2, geometry.num_obs)
    assert logits.is_floating_point()


def main() -> int:
    _full_forward_smoke()
    _one_valued_lattice_smoke()
    print("torch CascadeSurface full forward smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
