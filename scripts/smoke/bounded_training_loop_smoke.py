"""Smoke check for the bounded Torch training loop skeleton."""

import math

import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.data.stim_generator import (
    make_rotated_memory_circuit,
    sample_dets_and_obs,
)
from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)
from cascade_decoding.training import TorchTrainingConfig
from cascade_decoding.training.torch_loop import run_bounded_torch_training_loop


_CASES = (
    ("surface_code:rotated_memory_x", MemoryBasis.X_MEMORY),
    ("surface_code:rotated_memory_z", MemoryBasis.Z_MEMORY),
)
_DISTANCE = 3
_ROUNDS = 3
_SHOTS = 4
_SEED = 0
_NOISE = {
    "after_clifford_depolarization": 0.001,
    "after_reset_flip_probability": 0.001,
    "before_measure_flip_probability": 0.001,
    "before_round_data_depolarization": 0.001,
}


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _trainable_snapshots(model):
    return [
        parameter.detach().clone()
        for parameter in model.parameters()
        if parameter.requires_grad
    ]


def _any_parameter_changed(before, model) -> bool:
    after = [
        parameter.detach()
        for parameter in model.parameters()
        if parameter.requires_grad
    ]
    assert len(before) == len(after)
    return any(not torch.equal(old, new) for old, new in zip(before, after))


def _make_tiny_batch(*, task: str, memory_basis: MemoryBasis):
    sample = sample_dets_and_obs(
        task=task,
        distance=_DISTANCE,
        rounds=_ROUNDS,
        shots=_SHOTS,
        seed=_SEED,
        **_NOISE,
    )
    circuit = make_rotated_memory_circuit(
        task=task,
        distance=_DISTANCE,
        rounds=_ROUNDS,
        **_NOISE,
    )
    detector_lattice_coords = _detector_lattice_coords(circuit)
    geometry = make_rotated_surface_code_geometry(
        distance=_DISTANCE,
        rounds=_ROUNDS,
        memory_basis=memory_basis,
    )
    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=detector_lattice_coords,
    )
    detector_lattice = torch.as_tensor(
        supervised.detector_lattice,
        dtype=torch.float32,
    )
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.float32)
    assert detector_lattice.shape == (_SHOTS, *geometry.detector_lattice_shape)
    assert gt_obs.shape == (_SHOTS, geometry.num_obs)
    return geometry, (detector_lattice, gt_obs)


def _run_case(*, task: str, memory_basis: MemoryBasis) -> None:
    torch.manual_seed(_SEED)
    geometry, batch = _make_tiny_batch(task=task, memory_basis=memory_basis)
    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )
    config = TorchTrainingConfig(
        loss_name="bce_with_logits",
        optimizer_name="sgd",
        learning_rate=1e-3,
        max_steps=2,
        seed=_SEED,
        check_finite=True,
    )
    optimizer = torch.optim.SGD(model.parameters(), lr=config.learning_rate)
    before = _trainable_snapshots(model)
    assert before

    result = run_bounded_torch_training_loop(
        model=model,
        optimizer=optimizer,
        batches=(batch, batch),
        config=config,
    )

    assert result.steps_run == 2
    assert result.stopped_reason == "max_steps_reached"
    assert len(result.losses) == 2
    assert len(result.grad_norms) == 2
    assert all(math.isfinite(loss) for loss in result.losses)
    assert all(math.isfinite(grad_norm) for grad_norm in result.grad_norms)
    assert result.parameters_finite is True
    assert result.gradients_finite is True
    assert _any_parameter_changed(before, model)


def _check_failures() -> None:
    geometry, batch = _make_tiny_batch(
        task="surface_code:rotated_memory_x",
        memory_basis=MemoryBasis.X_MEMORY,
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
    optimizer = torch.optim.SGD(model.parameters(), lr=1e-3)

    _expect_value_error(
        lambda: TorchTrainingConfig(
            loss_name="bce_with_logits",
            optimizer_name="sgd",
            learning_rate=1e-3,
            max_steps=0,
            seed=_SEED,
            check_finite=True,
        )
    )
    too_many_steps = TorchTrainingConfig(
        loss_name="bce_with_logits",
        optimizer_name="sgd",
        learning_rate=1e-3,
        max_steps=3,
        seed=_SEED,
        check_finite=True,
    )
    _expect_value_error(
        lambda: run_bounded_torch_training_loop(
            model=model,
            optimizer=optimizer,
            batches=(batch, batch, batch),
            config=too_many_steps,
        )
    )
    bounded_config = TorchTrainingConfig(
        loss_name="bce_with_logits",
        optimizer_name="sgd",
        learning_rate=1e-3,
        max_steps=2,
        seed=_SEED,
        check_finite=True,
    )
    _expect_value_error(
        lambda: run_bounded_torch_training_loop(
            model=model,
            optimizer=optimizer,
            batches=(),
            config=bounded_config,
        )
    )
    _expect_value_error(
        lambda: run_bounded_torch_training_loop(
            model=model,
            optimizer=optimizer,
            batches=(batch,),
            config=bounded_config,
        )
    )


def main() -> int:
    for task, memory_basis in _CASES:
        _run_case(task=task, memory_basis=memory_basis)
    _check_failures()
    print("bounded training loop smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
