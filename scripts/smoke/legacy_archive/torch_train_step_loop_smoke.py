"""Smoke check for a bounded toy loop around the controlled Torch train step."""

import math

import torch

from cascade_decoding.geometry import (
    MemoryBasis,
    make_rotated_surface_code_geometry,
)
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)
from cascade_decoding.training import TorchTrainingConfig
from cascade_decoding.training.torch_step import torch_train_step


def _make_detector_lattice(geometry) -> torch.Tensor:
    detector_lattice = torch.zeros((4, *geometry.detector_lattice_shape))
    _, rounds, sx, sy = detector_lattice.shape

    first = (0, 0, 0)
    second = (min(1, rounds - 1), min(1, sx - 1), min(1, sy - 1))

    detector_lattice[1, *first] = 1.0
    detector_lattice[2, *second] = 1.0
    detector_lattice[3, *first] = 1.0
    detector_lattice[3, *second] = 1.0
    return detector_lattice


def _run_case(*, memory_basis: MemoryBasis) -> tuple[float, float]:
    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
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
    config = TorchTrainingConfig(
        optimizer_name="adam",
        learning_rate=1e-2,
        max_steps=80,
        seed=0,
        check_finite=True,
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=config.learning_rate)

    initial_logits = model(detector_lattice)
    assert tuple(initial_logits.shape) == tuple(gt_obs.shape)
    initial_loss = criterion(initial_logits, gt_obs)
    assert initial_loss.ndim == 0
    assert torch.isfinite(initial_loss).item()
    initial_value = float(initial_loss.detach().item())

    for _ in range(config.max_steps):
        result = torch_train_step(
            model,
            detector_lattice,
            gt_obs,
            optimizer,
            criterion,
            check_finite=config.check_finite,
        )
        assert math.isfinite(result.loss)
        assert result.gradients_finite is True
        assert result.parameters_finite is True

    final_logits = model(detector_lattice)
    assert tuple(final_logits.shape) == tuple(gt_obs.shape)
    final_loss = criterion(final_logits, gt_obs)
    assert final_loss.ndim == 0
    assert torch.isfinite(final_loss).item()
    final_value = float(final_loss.detach().item())

    # Smoke-level fixed-batch check only; this is not a training result.
    assert final_value < initial_value
    return initial_value, final_value


def main() -> int:
    torch.manual_seed(0)
    x_initial, x_final = _run_case(memory_basis=MemoryBasis.X_MEMORY)
    z_initial, z_final = _run_case(memory_basis=MemoryBasis.Z_MEMORY)
    print(f"X_MEMORY loss: {x_initial:.6f} -> {x_final:.6f}")
    print(f"Z_MEMORY loss: {z_initial:.6f} -> {z_final:.6f}")
    print("torch train step loop smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
