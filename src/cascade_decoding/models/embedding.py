"""Detector embedding shape stubs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DetectorEmbeddingShapeConfig:
    """Configuration for detector embedding shape helpers."""

    hidden_dim: int


def _require_positive_shape(shape: tuple[int, ...], *, name: str) -> None:
    if any(dim <= 0 for dim in shape):
        raise ValueError(f"{name} dimensions must be positive")


def detector_embedding_output_shape(
    *,
    detector_lattice_shape: tuple[int, int, int, int],
    config: DetectorEmbeddingShapeConfig,
) -> tuple[int, int, int, int, int]:
    """Return conceptual embedding output shape ``(B, H, R, Sx, Sy)``."""

    if len(detector_lattice_shape) != 4:
        raise ValueError("detector_lattice_shape must have length 4")
    _require_positive_shape(detector_lattice_shape, name="detector_lattice_shape")
    if config.hidden_dim <= 0:
        raise ValueError("hidden_dim must be positive")

    batch_size, rounds, sx_size, sy_size = detector_lattice_shape
    return (batch_size, config.hidden_dim, rounds, sx_size, sy_size)


__all__ = [
    "DetectorEmbeddingShapeConfig",
    "detector_embedding_output_shape",
]
