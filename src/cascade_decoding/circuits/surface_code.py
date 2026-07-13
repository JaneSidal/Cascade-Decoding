"""Surface-code memory circuit generation."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.data.stim_generator import make_rotated_memory_circuit
from cascade_decoding.noise import DEFAULT_NOISE, NoiseConfig


@dataclass(frozen=True)
class CircuitConfig:
    """Standard surface-code memory circuit parameters."""

    distance: int
    rounds: int | None = None
    memory_basis: str = "x"
    task_prefix: str = "surface_code:rotated_memory"

    def __post_init__(self) -> None:
        if self.distance < 2:
            raise ValueError("distance must be >= 2")
        rounds = self.distance if self.rounds is None else self.rounds
        if rounds < 1:
            raise ValueError("rounds must be >= 1")
        if self.memory_basis not in {"x", "z"}:
            raise ValueError('memory_basis must be "x" or "z"')

    @property
    def resolved_rounds(self) -> int:
        """Return explicit rounds, defaulting to distance."""

        return self.distance if self.rounds is None else self.rounds

    @property
    def stim_task(self) -> str:
        """Return the Stim generated-circuit task name."""

        return f"{self.task_prefix}_{self.memory_basis}"


def make_surface_code_memory_circuit(
    config: CircuitConfig,
    noise: NoiseConfig = DEFAULT_NOISE,
):
    """Create a rotated surface-code memory circuit."""

    return make_rotated_memory_circuit(
        task=config.stim_task,
        distance=config.distance,
        rounds=config.resolved_rounds,
        **noise.to_stim_kwargs(),
    )


__all__ = [
    "CircuitConfig",
    "make_surface_code_memory_circuit",
]
