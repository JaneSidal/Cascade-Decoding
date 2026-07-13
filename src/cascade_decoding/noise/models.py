"""Surface-code phenomenological/depolarizing noise configuration helpers."""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class NoiseConfig:
    """Stim-compatible surface-code memory noise probabilities."""

    after_clifford_depolarization: float = 0.001
    after_reset_flip_probability: float = 0.001
    before_measure_flip_probability: float = 0.001
    before_round_data_depolarization: float = 0.001

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if value < 0.0:
                raise ValueError(f"{name} must be non-negative")

    def to_stim_kwargs(self) -> dict[str, float]:
        """Return keyword arguments accepted by ``stim.Circuit.generated``."""

        return asdict(self)


DEFAULT_NOISE = NoiseConfig()


def make_noise_config(*, physical_error_rate: float) -> NoiseConfig:
    """Use one physical error rate for all current Stim memory-circuit channels."""

    if physical_error_rate < 0.0:
        raise ValueError("physical_error_rate must be non-negative")
    return NoiseConfig(
        after_clifford_depolarization=physical_error_rate,
        after_reset_flip_probability=physical_error_rate,
        before_measure_flip_probability=physical_error_rate,
        before_round_data_depolarization=physical_error_rate,
    )


__all__ = [
    "DEFAULT_NOISE",
    "NoiseConfig",
    "make_noise_config",
]
