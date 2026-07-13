"""Adapters for BB Stim samples before model-input design."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.adapters.stim_batch import split_dets_and_obs
from cascade_decoding.codes.bb.geometry import BivariateBicycleCodeGeometry
from cascade_decoding.codes.bb.stim_builder import (
    BBLogicalObservableSpec,
    BBStimNoiseConfig,
    BBStimSampleBatch,
    make_bb_memory_circuit,
)


@dataclass(frozen=True)
class BBDetectorSampleBatch:
    """Split BB detector/observable samples with detector coordinates."""

    detector_bits: object
    gt_obs: object
    detector_coords: tuple[tuple[float, ...], ...]
    label: str
    rounds: int
    shots: int
    num_detectors: int
    num_observables: int
    detector_feature_shape: tuple[int, int]
    detector_coord_dim: int
    input_format: str
    metadata: dict[str, object]


def _shape_of(value):
    return getattr(value, "shape", None)


def detector_coords_from_circuit(
    circuit,
    *,
    expected_num_detectors: int,
) -> tuple[tuple[float, ...], ...]:
    """Return Stim detector coordinates in detector-index order."""

    if expected_num_detectors < 0:
        raise ValueError("expected_num_detectors must be non-negative")
    detector_coordinates = circuit.get_detector_coordinates()
    coords = []
    for detector_index in range(expected_num_detectors):
        coord = detector_coordinates.get(detector_index)
        if coord is None:
            raise ValueError(f"missing detector coordinate for detector {detector_index}")
        coords.append(tuple(float(value) for value in coord))
    return tuple(coords)


def split_bb_sample_batch(
    batch: BBStimSampleBatch,
    *,
    circuit=None,
) -> BBDetectorSampleBatch:
    """Split raw BB dets_and_obs samples into detector bits and gt_obs."""

    detector_bits, gt_obs = split_dets_and_obs(
        batch.dets_and_obs,
        batch.num_detectors,
        batch.num_observables,
    )
    shape = _shape_of(detector_bits)
    if shape is None:
        detector_rows = tuple(tuple(row) for row in detector_bits)
        shots = len(detector_rows)
    else:
        shots = int(shape[0])
    if shots != batch.shots:
        raise ValueError("detector bit row count must match batch shots")

    detector_coords = ()
    if circuit is not None:
        detector_coords = detector_coords_from_circuit(
            circuit,
            expected_num_detectors=batch.num_detectors,
        )

    detector_coord_dim = len(detector_coords[0]) if detector_coords else 0
    return BBDetectorSampleBatch(
        detector_bits=detector_bits,
        gt_obs=gt_obs,
        detector_coords=detector_coords,
        label=batch.label,
        rounds=batch.rounds,
        shots=batch.shots,
        num_detectors=batch.num_detectors,
        num_observables=batch.num_observables,
        detector_feature_shape=(batch.shots, batch.num_detectors),
        detector_coord_dim=detector_coord_dim,
        input_format="flat_bb_detector_bits_with_optional_detector_coords",
        metadata={
            "adapter_scope": "bb_dets_and_obs_split_only",
            "surface_lattice_projection": False,
            "graph_tensor_created": False,
            "gt_obs_available": batch.num_observables > 0,
            "logical_observable_status": batch.logical_observable_status,
            "boundary_detector_status": batch.boundary_detector_status,
        },
    )


def make_bb_detector_sample_batch(
    *,
    geometry: BivariateBicycleCodeGeometry,
    rounds: int,
    shots: int,
    seed: int,
    logical_observables: tuple[BBLogicalObservableSpec, ...] = (),
    noise: BBStimNoiseConfig | None = None,
) -> BBDetectorSampleBatch:
    """Build, sample, and split a custom BB Stim circuit."""

    result = make_bb_memory_circuit(
        geometry=geometry,
        rounds=rounds,
        logical_observables=logical_observables,
        noise=noise,
    )
    sampler = result.circuit.compile_detector_sampler(seed=seed)
    dets_and_obs = sampler.sample(shots=shots, append_observables=True)
    raw_batch = BBStimSampleBatch(
        dets_and_obs=dets_and_obs,
        num_detectors=result.circuit.num_detectors,
        num_observables=result.circuit.num_observables,
        label=geometry.label,
        rounds=rounds,
        shots=shots,
        seed=seed,
        logical_observable_status=result.logical_observable_status,
        boundary_detector_status=result.boundary_detector_status,
        noise_config=BBStimNoiseConfig() if noise is None else noise,
    )
    return split_bb_sample_batch(raw_batch, circuit=result.circuit)


__all__ = [
    "BBDetectorSampleBatch",
    "detector_coords_from_circuit",
    "make_bb_detector_sample_batch",
    "split_bb_sample_batch",
]
