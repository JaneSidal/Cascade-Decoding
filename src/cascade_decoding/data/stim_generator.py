"""Controlled Stim sample generation helpers for smoke-level use."""

from dataclasses import dataclass

import stim


_ALLOWED_TASKS = {
    "surface_code:rotated_memory_x",
    "surface_code:rotated_memory_z",
}


@dataclass(frozen=True)
class StimSampleBatch:
    """Container for raw Stim samples and minimal metadata."""

    dets_and_obs: object
    num_detectors: int
    num_observables: int
    task: str
    distance: int
    rounds: int
    shots: int
    seed: int


def _validate_task(task: str) -> None:
    if task not in _ALLOWED_TASKS:
        raise ValueError("task must be a supported rotated surface-code memory task")


def _validate_positive_int(name: str, value: int, *, minimum: int) -> None:
    if not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value < minimum:
        raise ValueError(f"{name} must be >= {minimum}")


def _validate_noise_probability(name: str, value: float) -> None:
    if value < 0:
        raise ValueError(f"{name} must be non-negative")


def _validate_common(
    *,
    task: str,
    distance: int,
    rounds: int,
    after_clifford_depolarization: float,
    after_reset_flip_probability: float,
    before_measure_flip_probability: float,
    before_round_data_depolarization: float,
) -> None:
    _validate_task(task)
    _validate_positive_int("distance", distance, minimum=2)
    _validate_positive_int("rounds", rounds, minimum=1)
    _validate_noise_probability(
        "after_clifford_depolarization",
        after_clifford_depolarization,
    )
    _validate_noise_probability(
        "after_reset_flip_probability",
        after_reset_flip_probability,
    )
    _validate_noise_probability(
        "before_measure_flip_probability",
        before_measure_flip_probability,
    )
    _validate_noise_probability(
        "before_round_data_depolarization",
        before_round_data_depolarization,
    )


def make_rotated_memory_circuit(
    *,
    task: str,
    distance: int,
    rounds: int,
    after_clifford_depolarization: float = 0.001,
    after_reset_flip_probability: float = 0.001,
    before_measure_flip_probability: float = 0.001,
    before_round_data_depolarization: float = 0.001,
):
    """Create an approved rotated surface-code memory circuit."""

    _validate_common(
        task=task,
        distance=distance,
        rounds=rounds,
        after_clifford_depolarization=after_clifford_depolarization,
        after_reset_flip_probability=after_reset_flip_probability,
        before_measure_flip_probability=before_measure_flip_probability,
        before_round_data_depolarization=before_round_data_depolarization,
    )
    return stim.Circuit.generated(
        task,
        distance=distance,
        rounds=rounds,
        after_clifford_depolarization=after_clifford_depolarization,
        after_reset_flip_probability=after_reset_flip_probability,
        before_measure_flip_probability=before_measure_flip_probability,
        before_round_data_depolarization=before_round_data_depolarization,
    )


def sample_dets_and_obs(
    *,
    task: str,
    distance: int,
    rounds: int,
    shots: int,
    seed: int,
    after_clifford_depolarization: float = 0.001,
    after_reset_flip_probability: float = 0.001,
    before_measure_flip_probability: float = 0.001,
    before_round_data_depolarization: float = 0.001,
) -> StimSampleBatch:
    """Sample raw detector and observable bits from an approved Stim circuit."""

    _validate_positive_int("shots", shots, minimum=1)
    _validate_positive_int("seed", seed, minimum=0)
    circuit = make_rotated_memory_circuit(
        task=task,
        distance=distance,
        rounds=rounds,
        after_clifford_depolarization=after_clifford_depolarization,
        after_reset_flip_probability=after_reset_flip_probability,
        before_measure_flip_probability=before_measure_flip_probability,
        before_round_data_depolarization=before_round_data_depolarization,
    )
    sampler = circuit.compile_detector_sampler(seed=seed)
    dets_and_obs = sampler.sample(shots=shots, append_observables=True)
    return StimSampleBatch(
        dets_and_obs=dets_and_obs,
        num_detectors=circuit.num_detectors,
        num_observables=circuit.num_observables,
        task=task,
        distance=distance,
        rounds=rounds,
        shots=shots,
        seed=seed,
    )


__all__ = [
    "StimSampleBatch",
    "make_rotated_memory_circuit",
    "sample_dets_and_obs",
]
