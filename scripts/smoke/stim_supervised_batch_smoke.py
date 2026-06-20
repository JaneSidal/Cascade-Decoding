"""Smoke check for composing Stim supervised detector batches."""

import stim

from cascade_decoding.adapters.stim_lattice import (
    extract_valid_detector_bits,
    invalid_sites_are_zero,
)
from cascade_decoding.adapters.stim_supervised import (
    StimSupervisedBatch,
    dets_and_obs_to_supervised_batch,
)
from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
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


def _flat_values(value) -> set:
    return set(value.reshape(-1).tolist())


def _assert_value_error(func) -> None:
    try:
        func()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _run_case(*, task: str, memory_basis: MemoryBasis) -> None:
    shots = 4
    seed = 0
    circuit = _make_circuit(task)
    sampler = circuit.compile_detector_sampler(seed=seed)
    dets_and_obs = sampler.sample(shots=shots, append_observables=True)

    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=memory_basis,
    )
    detector_lattice_coords = _detector_lattice_coords(circuit)

    batch = dets_and_obs_to_supervised_batch(
        dets_and_obs,
        num_detectors=circuit.num_detectors,
        num_observables=circuit.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=detector_lattice_coords,
    )

    assert isinstance(batch, StimSupervisedBatch)
    assert batch.detector_bits.shape == (shots, circuit.num_detectors)
    assert batch.observable_bits.shape == (shots, circuit.num_observables)
    assert batch.detector_lattice.shape == (shots, *geometry.detector_lattice_shape)
    assert batch.gt_obs.shape == (shots, geometry.num_obs)
    assert circuit.num_observables == geometry.num_obs
    assert len(detector_lattice_coords) == circuit.num_detectors
    assert invalid_sites_are_zero(batch.detector_lattice, detector_lattice_coords)

    gathered = extract_valid_detector_bits(
        batch.detector_lattice,
        detector_lattice_coords,
    )
    assert gathered.shape == batch.detector_bits.shape
    assert bool((gathered == batch.detector_bits).all())
    assert _flat_values(batch.gt_obs).issubset({0.0, 1.0})

    _assert_value_error(
        lambda: dets_and_obs_to_supervised_batch(
            dets_and_obs,
            num_detectors=circuit.num_detectors - 1,
            num_observables=circuit.num_observables,
            detector_lattice_shape=geometry.detector_lattice_shape,
            detector_lattice_coords=detector_lattice_coords,
        )
    )
    _assert_value_error(
        lambda: dets_and_obs_to_supervised_batch(
            dets_and_obs,
            num_detectors=circuit.num_detectors,
            num_observables=circuit.num_observables,
            detector_lattice_shape=geometry.detector_lattice_shape,
            detector_lattice_coords=detector_lattice_coords[:-1],
        )
    )
    _assert_value_error(
        lambda: dets_and_obs_to_supervised_batch(
            dets_and_obs,
            num_detectors=circuit.num_detectors,
            num_observables=circuit.num_observables,
            detector_lattice_shape=geometry.detector_lattice_shape,
            detector_lattice_coords=((4, 0, 0),),
        )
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
    print("stim supervised batch smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
