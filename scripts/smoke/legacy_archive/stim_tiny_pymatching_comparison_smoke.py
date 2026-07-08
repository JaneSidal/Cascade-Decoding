"""Tiny smoke check for model and matching paths on shared samples."""

import math

import pymatching
import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.adapters.torch_prediction import torch_logits_to_pred_obs
from cascade_decoding.data.stim_generator import (
    make_rotated_memory_circuit,
    sample_dets_and_obs,
)
from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.metrics.logical_error_rate import logical_error_rate_from_obs
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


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


def _bool_rows_from_tensor(value: torch.Tensor) -> list[list[bool]]:
    return [[bool(bit) for bit in row] for row in value.detach().cpu().tolist()]


def _bool_rows_from_array(value) -> list[list[bool]]:
    return [[bool(bit) for bit in row] for row in value.tolist()]


def _normalize_matching_obs(value, *, shots: int, num_obs: int):
    shape = getattr(value, "shape", None)
    if shape == (shots,) and num_obs == 1:
        value = value.reshape((shots, 1))
    assert value.shape == (shots, num_obs)
    assert _flat_values(value).issubset({0, 1, False, True})
    return value


def _run_case(*, task: str, memory_basis: MemoryBasis) -> None:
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
    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )

    with torch.no_grad():
        logits = model(detector_lattice)

    assert logits.shape == supervised.gt_obs.shape
    assert torch.isfinite(logits).all().item()

    model_pred_obs = torch_logits_to_pred_obs(logits=logits)
    assert model_pred_obs.shape == logits.shape
    assert model_pred_obs.dtype == torch.bool

    model_path_ler = logical_error_rate_from_obs(
        pred_obs=_bool_rows_from_tensor(model_pred_obs),
        gt_obs=_bool_rows_from_array(supervised.gt_obs),
    )
    assert math.isfinite(model_path_ler)
    assert 0.0 <= model_path_ler <= 1.0

    dem = circuit.detector_error_model(decompose_errors=True)
    matching = pymatching.Matching.from_detector_error_model(dem)
    matching_pred_obs = matching.decode_batch(supervised.detector_bits)
    matching_pred_obs = _normalize_matching_obs(
        matching_pred_obs,
        shots=_SHOTS,
        num_obs=geometry.num_obs,
    )

    matching_path_ler = logical_error_rate_from_obs(
        pred_obs=_bool_rows_from_array(matching_pred_obs),
        gt_obs=_bool_rows_from_array(supervised.gt_obs),
    )
    assert math.isfinite(matching_path_ler)
    assert 0.0 <= matching_path_ler <= 1.0


def main() -> int:
    torch.manual_seed(0)
    for task, memory_basis in _CASES:
        _run_case(task=task, memory_basis=memory_basis)
    print("stim tiny pymatching comparison smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
