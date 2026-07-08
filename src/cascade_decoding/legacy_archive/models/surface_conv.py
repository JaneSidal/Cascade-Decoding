"""Surface convolution shape stubs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SurfaceConvShapeConfig:
    """Configuration for Surface Conv3D shape helpers."""

    hidden_dim: int
    num_layers: int
    kernel_size: int = 3


def surface_conv_output_shape(
    *,
    hidden_shape: tuple[int, int, int, int, int],
    config: SurfaceConvShapeConfig,
) -> tuple[int, int, int, int, int]:
    """Return unchanged conceptual hidden shape ``(B, H, R, Sx, Sy)``."""

    if len(hidden_shape) != 5:
        raise ValueError("hidden_shape must have length 5")
    if any(dim <= 0 for dim in hidden_shape):
        raise ValueError("hidden_shape dimensions must be positive")
    if config.hidden_dim <= 0:
        raise ValueError("hidden_dim must be positive")
    if config.num_layers <= 0:
        raise ValueError("num_layers must be positive")
    if config.kernel_size <= 0:
        raise ValueError("kernel_size must be positive")
    if hidden_shape[1] != config.hidden_dim:
        raise ValueError("hidden_shape channel dimension must equal hidden_dim")

    return hidden_shape


__all__ = [
    "SurfaceConvShapeConfig",
    "surface_conv_output_shape",
]
