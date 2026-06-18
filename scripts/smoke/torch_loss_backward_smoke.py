"""Smoke check for Torch CascadeSurface loss/backward connectivity."""

import torch

from cascade_decoding.geometry import (
    MemoryBasis,
    make_rotated_surface_code_geometry,
)
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


def _assert_finite_loss_and_grads(
    *,
    detector_lattice: torch.Tensor,
    memory_basis: MemoryBasis,
    distance: int,
) -> None:
    geometry = make_rotated_surface_code_geometry(
        distance=distance,
        rounds=distance,
        memory_basis=memory_basis,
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
    gt_obs = torch.zeros((2, geometry.num_obs), dtype=torch.float32)
    loss_fn = torch.nn.BCEWithLogitsLoss()

    logits = model(detector_lattice)
    assert tuple(logits.shape) == tuple(gt_obs.shape)
    assert logits.dtype == torch.float32

    loss = loss_fn(logits, gt_obs)
    assert loss.ndim == 0
    assert torch.isfinite(loss).item()

    loss.backward()

    params = [param for param in model.parameters() if param.requires_grad]
    assert len(params) > 0
    assert any(param.grad is not None for param in params)
    for param in params:
        if param.grad is not None:
            assert torch.isfinite(param.grad).all().item()

    named_grads = {
        name: param.grad
        for name, param in model.named_parameters()
        if param.requires_grad
    }
    assert any(
        name.startswith("embedding.") and grad is not None
        for name, grad in named_grads.items()
    )
    assert any(
        name.startswith("backbone.") and grad is not None
        for name, grad in named_grads.items()
    )
    assert any(
        name.startswith("head.") and grad is not None
        for name, grad in named_grads.items()
    )


def _zero_lattice_cases() -> None:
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
            _assert_finite_loss_and_grads(
                detector_lattice=detector_lattice,
                memory_basis=memory_basis,
                distance=distance,
            )


def _one_lattice_case() -> None:
    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    detector_lattice = torch.ones(
        (2, *geometry.detector_lattice_shape),
        dtype=torch.float32,
    )
    _assert_finite_loss_and_grads(
        detector_lattice=detector_lattice,
        memory_basis=MemoryBasis.X_MEMORY,
        distance=3,
    )


def main() -> int:
    _zero_lattice_cases()
    _one_lattice_case()
    print("torch loss backward smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
