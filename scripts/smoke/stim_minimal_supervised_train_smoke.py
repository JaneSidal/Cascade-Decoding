"""Smoke check connecting controlled Stim samples to one Torch step."""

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
from cascade_decoding.training.torch_step import TorchTrainStepResult, torch_train_step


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


def _flat_values(value) -> set:
    return set(value.reshape(-1).tolist())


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


def _all_trainable_parameters_finite(model) -> bool:
    return all(
        torch.isfinite(parameter.detach()).all().item()
        for parameter in model.parameters()
        if parameter.requires_grad
    )


def _run_case(*, task: str, memory_basis: MemoryBasis) -> None:
    sample = sample_dets_and_obs(
        task=task,
        distance=_DISTANCE,
        rounds=_ROUNDS,
        shots=_SHOTS,
        seed=_SEED,
        **_NOISE,
    )
    assert sample.dets_and_obs.shape == (
        _SHOTS,
        sample.num_detectors + sample.num_observables,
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
    assert supervised.detector_lattice.shape == (
        _SHOTS,
        *geometry.detector_lattice_shape,
    )
    assert supervised.gt_obs.shape == (_SHOTS, geometry.num_obs)
    assert supervised.detector_bits.shape == (_SHOTS, sample.num_detectors)
    assert supervised.observable_bits.shape == (_SHOTS, sample.num_observables)
    assert _flat_values(supervised.gt_obs).issubset({0.0, 1.0})

    detector_lattice = torch.as_tensor(
        supervised.detector_lattice,
        dtype=torch.float32,
    )
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.float32)

    config = TorchCascadeSurfaceConfig(
        hidden_dim=16,
        num_conv_layers=2,
        conv_kernel_size=3,
        temporal_aggregation="last",
    )
    model = TorchCascadeSurface(geometry=geometry, config=config)
    criterion = torch.nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=1e-3)

    logits = model(detector_lattice)
    assert logits.shape == gt_obs.shape
    initial_loss = criterion(logits, gt_obs)
    assert initial_loss.ndim == 0
    assert torch.isfinite(initial_loss).item()

    before = _trainable_snapshots(model)
    result = torch_train_step(
        model,
        detector_lattice,
        gt_obs,
        optimizer,
        criterion,
        check_finite=True,
    )

    assert isinstance(result, TorchTrainStepResult)
    assert math.isfinite(result.loss)
    assert result.gradients_finite is True
    assert result.parameters_finite is True
    assert _any_parameter_changed(before, model)
    assert _all_trainable_parameters_finite(model)


def main() -> int:
    torch.manual_seed(0)
    for task, memory_basis in _CASES:
        _run_case(task=task, memory_basis=memory_basis)
    print("stim minimal supervised train smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
