"""Smoke check for splitting Stim detector samples with appended observables."""

import stim

from cascade_decoding.adapters.stim_batch import (
    observable_bits_to_float_labels,
    split_dets_and_obs,
)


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


def _as_set(value) -> set:
    return set(value.reshape(-1).tolist())


def _assert_bool_like(value) -> None:
    dtype = getattr(value, "dtype", None)
    assert dtype is not None
    assert str(dtype) in {"bool", "bool_"} or getattr(dtype, "kind", None) == "b"


def _assert_float_labels(labels, observable_bits) -> None:
    assert labels.shape == observable_bits.shape
    assert _as_set(labels).issubset({0.0, 1.0})


def _assert_invalid_cases(dets_and_obs, num_detectors: int, num_observables: int) -> None:
    try:
        split_dets_and_obs(dets_and_obs, -1, num_observables)
    except ValueError:
        pass
    else:
        raise AssertionError("negative num_detectors should raise ValueError")

    try:
        split_dets_and_obs(dets_and_obs, num_detectors, -1)
    except ValueError:
        pass
    else:
        raise AssertionError("negative num_observables should raise ValueError")

    try:
        split_dets_and_obs(dets_and_obs[:, :-1], num_detectors, num_observables)
    except ValueError:
        pass
    else:
        raise AssertionError("wrong total column count should raise ValueError")


def _run_case(task: str) -> None:
    shots = 4
    seed = 0
    circuit = _make_circuit(task)
    sampler_a = circuit.compile_detector_sampler(seed=seed)
    sampler_b = circuit.compile_detector_sampler(seed=seed)

    det_only = sampler_a.sample(shots=shots, append_observables=False)
    dets_and_obs = sampler_b.sample(shots=shots, append_observables=True)

    detector_bits, observable_bits = split_dets_and_obs(
        dets_and_obs,
        circuit.num_detectors,
        circuit.num_observables,
    )

    assert detector_bits.shape == det_only.shape
    assert observable_bits.shape == (shots, circuit.num_observables)
    _assert_bool_like(detector_bits)
    _assert_bool_like(observable_bits)
    assert bool((detector_bits == det_only).all())
    assert _as_set(observable_bits).issubset({False, True, 0, 1})

    labels = observable_bits_to_float_labels(observable_bits)
    _assert_float_labels(labels, observable_bits)
    _assert_invalid_cases(dets_and_obs, circuit.num_detectors, circuit.num_observables)


def main() -> int:
    for task in (
        "surface_code:rotated_memory_x",
        "surface_code:rotated_memory_z",
    ):
        _run_case(task)
    print("stim dets_and_obs parse smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
