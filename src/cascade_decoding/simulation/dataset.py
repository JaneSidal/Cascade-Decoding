"""Detector-event dataset conversion for QEC simulation."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.adapters.stim_batch import split_dets_and_obs
from cascade_decoding.adapters.stim_lattice import detector_bits_to_detector_lattice
from cascade_decoding.data.stim_generator import StimSampleBatch
from cascade_decoding.data.stim_generator import make_rotated_memory_circuit
from cascade_decoding.data.stim_surface_adapter import (
    detector_lattice_coords,
)
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry


@dataclass(frozen=True)
class SimulationDataset:
    """Model-ready detector lattice and held-out observable targets."""

    detector_lattice: object
    observable_flips: object
    detector_bits: object
    metadata: dict[str, object]


def _memory_basis_from_task(task: str) -> MemoryBasis:
    if task.endswith("_x"):
        return MemoryBasis.X_MEMORY
    if task.endswith("_z"):
        return MemoryBasis.Z_MEMORY
    raise ValueError("unsupported surface-code memory task")


def sample_to_dataset(sample: StimSampleBatch) -> SimulationDataset:
    """Convert raw Stim samples into detector lattice plus observable targets."""

    detector_bits, observable_flips = split_dets_and_obs(
        sample.dets_and_obs,
        sample.num_detectors,
        sample.num_observables,
    )
    geometry = make_rotated_surface_code_geometry(
        distance=sample.distance,
        rounds=sample.rounds,
        memory_basis=_memory_basis_from_task(sample.task),
    )
    circuit = make_rotated_memory_circuit(
        task=sample.task,
        distance=sample.distance,
        rounds=sample.rounds,
    )
    coords = detector_lattice_coords(circuit)
    detector_lattice = detector_bits_to_detector_lattice(
        detector_bits,
        geometry.detector_lattice_shape,
        coords,
    )
    return SimulationDataset(
        detector_lattice=detector_lattice,
        observable_flips=observable_flips,
        detector_bits=detector_bits,
        metadata={
            "task": sample.task,
            "distance": sample.distance,
            "rounds": sample.rounds,
            "shots": sample.shots,
            "seed": sample.seed,
            "num_detectors": sample.num_detectors,
            "num_observables": sample.num_observables,
            "detector_lattice_shape": geometry.detector_lattice_shape,
        },
    )


__all__ = [
    "SimulationDataset",
    "sample_to_dataset",
]
