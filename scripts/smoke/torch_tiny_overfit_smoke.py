"""Smoke check for tiny fixed-batch Torch CascadeSurface overfit mechanics."""

import torch

from cascade_decoding.geometry import (
    MemoryBasis,
    make_rotated_surface_code_geometry,
)
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


def _make_detector_lattice(geometry) -> torch.Tensor:
    detector_lattice = torch.zeros((4, *geometry.detector_lattice_shape))
    _, rounds, sx, sy = detector_lattice.shape

    detector_lattice[1, 0, 0, 0] = 1.0
    detector_lattice[2, min(1, rounds - 1), min(1, sx - 1), min(1, sy - 1)] = 1.0
    detector_lattice[3, 0, 0, 0] = 1.0
    detector_lattice[3, min(1, rounds - 1), min(1, sx - 1), min(1, sy - 1)] = 1.0
    return detector_lattice


def _assert_finite_grads(model: TorchCascadeSurface) -> None:
    for name, param in model.named_parameters():
        if param.requires_grad and param.grad is not None:
            assert torch.isfinite(param.grad).all().item(), name


def _assert_finite_params(model: TorchCascadeSurface) -> None:
    for name, param in model.named_parameters():
        if param.requires_grad:
            assert torch.isfinite(param).all().item(), name


def _run_tiny_overfit(
    *,
    distance: int,
    memory_basis: MemoryBasis,
) -> tuple[float, float]:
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
    detector_lattice = _make_detector_lattice(geometry)
    gt_obs = torch.tensor(
        [[0.0], [1.0], [1.0], [0.0]],
        dtype=torch.float32,
    )
    assert tuple(gt_obs.shape) == (4, geometry.num_obs)

    criterion = torch.nn.BCEWithLogitsLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-2)

    initial_logits = model(detector_lattice)
    assert tuple(initial_logits.shape) == tuple(gt_obs.shape)
    initial_loss = criterion(initial_logits, gt_obs)
    assert initial_loss.ndim == 0
    assert torch.isfinite(initial_loss).item()
    initial_value = float(initial_loss.detach().item())

    for _ in range(80):
        optimizer.zero_grad()
        logits = model(detector_lattice)
        loss = criterion(logits, gt_obs)
        assert loss.ndim == 0
        assert torch.isfinite(loss).item()
        loss.backward()
        _assert_finite_grads(model)
        optimizer.step()
        _assert_finite_params(model)

    final_logits = model(detector_lattice)
    assert tuple(final_logits.shape) == tuple(gt_obs.shape)
    final_loss = criterion(final_logits, gt_obs)
    assert final_loss.ndim == 0
    assert torch.isfinite(final_loss).item()
    final_value = float(final_loss.detach().item())

    # Smoke-level check only: the tiny fixed batch must move loss downward.
    assert final_value < initial_value
    return initial_value, final_value


def main() -> int:
    torch.manual_seed(0)
    x_initial, x_final = _run_tiny_overfit(
        distance=3,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    z_initial, z_final = _run_tiny_overfit(
        distance=3,
        memory_basis=MemoryBasis.Z_MEMORY,
    )
    print(f"X_MEMORY loss: {x_initial:.6f} -> {x_final:.6f}")
    print(f"Z_MEMORY loss: {z_initial:.6f} -> {z_final:.6f}")
    print("torch tiny overfit smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
