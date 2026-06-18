"""Smoke check for the controlled Torch training step primitive."""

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
from cascade_decoding.training.torch_step import (
    TorchTrainStepResult,
    torch_train_step,
)


def _make_model(*, memory_basis: MemoryBasis) -> tuple[object, object]:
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
    return geometry, model


def _assert_shape_mismatch_raises() -> None:
    geometry, model = _make_model(memory_basis=MemoryBasis.X_MEMORY)
    detector_lattice = torch.zeros((2, *geometry.detector_lattice_shape))
    wrong_gt_obs = torch.zeros((2, geometry.num_obs + 1))
    optimizer = torch.optim.SGD(model.parameters(), lr=1e-3)
    criterion = torch.nn.BCEWithLogitsLoss()

    try:
        torch_train_step(
            model,
            detector_lattice,
            wrong_gt_obs,
            optimizer,
            criterion,
        )
    except ValueError:
        return
    raise AssertionError("expected ValueError for shape mismatch")


def _run_case(*, memory_basis: MemoryBasis) -> None:
    geometry, model = _make_model(memory_basis=memory_basis)
    detector_lattice = torch.zeros((2, *geometry.detector_lattice_shape))
    gt_obs = torch.tensor([[0.0], [1.0]])
    assert tuple(gt_obs.shape) == (2, geometry.num_obs)

    criterion = torch.nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=1e-3)
    trainable_parameters = [
        parameter
        for parameter in model.parameters()
        if parameter.requires_grad
    ]
    before = [parameter.detach().clone() for parameter in trainable_parameters]
    assert before

    result = torch_train_step(
        model,
        detector_lattice,
        gt_obs,
        optimizer,
        criterion,
    )

    assert isinstance(result, TorchTrainStepResult)
    assert math.isfinite(result.loss)
    assert result.grad_norm is not None
    assert math.isfinite(result.grad_norm)
    assert result.gradients_finite is True
    assert result.parameters_finite is True

    changed = False
    for old_parameter, parameter in zip(before, trainable_parameters, strict=True):
        assert torch.isfinite(parameter).all().item()
        if not torch.equal(old_parameter, parameter.detach()):
            changed = True

    assert changed, "no trainable parameter changed after one controlled step"


def main() -> int:
    torch.manual_seed(0)
    _assert_shape_mismatch_raises()
    _run_case(memory_basis=MemoryBasis.X_MEMORY)
    _run_case(memory_basis=MemoryBasis.Z_MEMORY)
    print("torch training step smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
