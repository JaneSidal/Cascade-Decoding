"""Metadata helpers for custom BB Stim circuits."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class BBStimCircuitMetadata:
    """Serializable metadata contract for a built BB Stim circuit."""

    builder_scope: str
    stim_circuit_created: bool
    logical_observables_created: bool
    logical_observable_support_source: tuple[str, ...]
    boundary_detectors_created: bool
    initial_boundary_detector_count: int
    final_boundary_detector_count: int
    noise_config: dict[str, float]
    ler_ready: bool

    def to_dict(self) -> dict[str, object]:
        """Return a plain dict for existing artifact and smoke-test callers."""

        return {
            "builder_scope": self.builder_scope,
            "stim_circuit_created": self.stim_circuit_created,
            "logical_observables_created": self.logical_observables_created,
            "logical_observable_support_source": self.logical_observable_support_source,
            "boundary_detectors_created": self.boundary_detectors_created,
            "initial_boundary_detector_count": self.initial_boundary_detector_count,
            "final_boundary_detector_count": self.final_boundary_detector_count,
            "noise_config": self.noise_config,
            "ler_ready": self.ler_ready,
        }


def _noise_config_dict(noise_config: Any) -> dict[str, float]:
    return {
        "after_clifford_depolarization": float(noise_config.after_clifford_depolarization),
        "before_round_data_depolarization": float(noise_config.before_round_data_depolarization),
        "before_measure_flip_probability": float(noise_config.before_measure_flip_probability),
        "after_reset_flip_probability": float(noise_config.after_reset_flip_probability),
    }


def make_bb_stim_circuit_metadata(
    *,
    logical_observables: tuple[Any, ...],
    initial_boundary_detector_count: int,
    final_boundary_detector_count: int,
    noise_config: Any,
) -> dict[str, object]:
    """Build the metadata dict emitted by ``make_bb_memory_circuit``."""

    return BBStimCircuitMetadata(
        builder_scope="bb_structural_inter_round_detector_circuit_only",
        stim_circuit_created=True,
        logical_observables_created=bool(logical_observables),
        logical_observable_support_source=(
            tuple(str(spec.support_source) for spec in logical_observables)
            if logical_observables
            else ()
        ),
        boundary_detectors_created=bool(logical_observables),
        initial_boundary_detector_count=initial_boundary_detector_count,
        final_boundary_detector_count=final_boundary_detector_count,
        noise_config=_noise_config_dict(noise_config),
        ler_ready=False,
    ).to_dict()


__all__ = [
    "BBStimCircuitMetadata",
    "make_bb_stim_circuit_metadata",
]
