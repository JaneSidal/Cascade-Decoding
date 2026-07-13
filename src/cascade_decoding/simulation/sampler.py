"""Stim sampler wrapper for standard QEC simulation flow."""

from __future__ import annotations

from cascade_decoding.circuits import CircuitConfig
from cascade_decoding.data.stim_generator import StimSampleBatch, sample_dets_and_obs
from cascade_decoding.noise import DEFAULT_NOISE, NoiseConfig


def sample_surface_code_memory(
    *,
    circuit: CircuitConfig,
    noise: NoiseConfig = DEFAULT_NOISE,
    shots: int,
    seed: int,
) -> StimSampleBatch:
    """Sample detector events and observable flips from a surface-code memory task."""

    return sample_dets_and_obs(
        task=circuit.stim_task,
        distance=circuit.distance,
        rounds=circuit.resolved_rounds,
        shots=shots,
        seed=seed,
        **noise.to_stim_kwargs(),
    )


__all__ = [
    "sample_surface_code_memory",
]
