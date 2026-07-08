"""Smoke check for sparse valid-site Stim detector lattice mapping."""

import numpy as np
import stim

from cascade_decoding.adapters.stim_batch import split_dets_and_obs
from cascade_decoding.adapters.stim_lattice import (
    detector_bits_to_detector_lattice,
    extract_valid_detector_bits,
    invalid_sites_are_zero,
)
from cascade_decoding.data.stim_surface_adapter import (
    _detector_lattice_coords,
    map_stim_detector_samples_to_lattice,
)
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry


def _make_circuit(task: str):
    return stim.Circuit.generated(
        task,
        distance=3,
        rounds=3,
        after_clifford_depolarization=0.001,
        after_reset_flip_probability=0.001,
        before_measure_flip_probability=0.001,
        before_round_data_depolarization=0.001,
    )


def _assert_bool_like(value) -> None:
    dtype = getattr(value, "dtype", None)
    assert dtype is not None
    assert str(dtype) in {"bool", "bool_"} or getattr(dtype, "kind", None) == "b"


def _assert_invalid_cases(detector_bits, detector_lattice_shape, detector_lattice_coords) -> None:
    try:
        detector_bits_to_detector_lattice(detector_bits, (), detector_lattice_coords)
    except ValueError:
        pass
    else:
        raise AssertionError("empty detector_lattice_shape should raise ValueError")

    try:
        detector_bits_to_detector_lattice(detector_bits, (4, 4, 4), ((4, 0, 0),))
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-bounds coordinate should raise ValueError")

    try:
        detector_bits_to_detector_lattice(detector_bits, (4, 4, 4), ((0, 0),))
    except ValueError:
        pass
    else:
        raise AssertionError("coordinate rank mismatch should raise ValueError")

    try:
        detector_bits_to_detector_lattice(
            detector_bits[:, :-1],
            detector_lattice_shape,
            detector_lattice_coords,
        )
    except ValueError:
        pass
    else:
        raise AssertionError("wrong detector_bits column count should raise ValueError")

    try:
        detector_bits_to_detector_lattice(
            detector_bits.reshape((-1,)),
            detector_lattice_shape,
            detector_lattice_coords,
        )
    except ValueError:
        pass
    else:
        raise AssertionError("non-2D detector_bits should raise ValueError")


def _run_case(*, task: str, memory_basis: MemoryBasis) -> None:
    shots = 4
    seed = 0
    circuit = _make_circuit(task)
    sampler = circuit.compile_detector_sampler(seed=seed)
    dets_and_obs = sampler.sample(shots=shots, append_observables=True)
    detector_bits, _ = split_dets_and_obs(
        dets_and_obs,
        circuit.num_detectors,
        circuit.num_observables,
    )

    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=memory_basis,
    )
    detector_lattice_coords = _detector_lattice_coords(circuit)

    assert circuit.num_detectors == geometry.num_detectors
    assert circuit.num_observables == geometry.num_obs
    assert len(detector_lattice_coords) == circuit.num_detectors
    assert geometry.detector_lattice_shape == (4, 4, 4)

    detector_lattice = detector_bits_to_detector_lattice(
        detector_bits,
        geometry.detector_lattice_shape,
        detector_lattice_coords,
    )
    assert detector_lattice.shape == (shots, *geometry.detector_lattice_shape)
    _assert_bool_like(detector_lattice)
    assert invalid_sites_are_zero(detector_lattice, detector_lattice_coords)

    gathered = extract_valid_detector_bits(detector_lattice, detector_lattice_coords)
    assert gathered.shape == detector_bits.shape
    assert bool((gathered == detector_bits).all())

    existing = map_stim_detector_samples_to_lattice(
        dets=detector_bits.tolist(),
        distance=3,
        rounds=3,
        memory_basis=memory_basis,
    )
    existing_lattice = np.asarray(existing.detector_lattice, dtype=detector_lattice.dtype)
    assert bool((existing_lattice == detector_lattice).all())

    _assert_invalid_cases(
        detector_bits,
        geometry.detector_lattice_shape,
        detector_lattice_coords,
    )


def main() -> int:
    _run_case(
        task="surface_code:rotated_memory_x",
        memory_basis=MemoryBasis.X_MEMORY,
    )
    _run_case(
        task="surface_code:rotated_memory_z",
        memory_basis=MemoryBasis.Z_MEMORY,
    )
    print("stim detector lattice mapping smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
