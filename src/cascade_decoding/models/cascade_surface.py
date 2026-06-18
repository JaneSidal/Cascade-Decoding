"""Cascade surface shape stubs."""

from dataclasses import dataclass

from cascade_decoding.models.embedding import (
    DetectorEmbeddingShapeConfig,
    detector_embedding_output_shape,
)
from cascade_decoding.models.pooling import (
    LogicalSupportPoolingShapeConfig,
    logical_support_pooling_output_shape,
)
from cascade_decoding.models.scatter import (
    CheckToDataScatterShapeConfig,
    check_to_data_scatter_output_shape,
)
from cascade_decoding.models.surface_conv import (
    SurfaceConvShapeConfig,
    surface_conv_output_shape,
)


@dataclass(frozen=True)
class CascadeSurfaceShapeConfig:
    """Configuration for Cascade surface logits shape helper."""

    hidden_dim: int
    num_obs: int
    num_layers: int


def cascade_surface_logits_shape(
    *,
    detector_lattice_shape: tuple[int, int, int, int],
    config: CascadeSurfaceShapeConfig,
) -> tuple[int, int]:
    """Return conceptual logits shape ``(B, num_obs)``."""

    if len(detector_lattice_shape) != 4:
        raise ValueError("detector_lattice_shape must have length 4")
    if any(dim <= 0 for dim in detector_lattice_shape):
        raise ValueError("detector_lattice_shape dimensions must be positive")
    if config.hidden_dim <= 0:
        raise ValueError("hidden_dim must be positive")
    if config.num_obs <= 0:
        raise ValueError("num_obs must be positive")
    if config.num_layers <= 0:
        raise ValueError("num_layers must be positive")

    _, _, sx_size, sy_size = detector_lattice_shape
    embedding_shape = detector_embedding_output_shape(
        detector_lattice_shape=detector_lattice_shape,
        config=DetectorEmbeddingShapeConfig(hidden_dim=config.hidden_dim),
    )
    conv_shape = surface_conv_output_shape(
        hidden_shape=embedding_shape,
        config=SurfaceConvShapeConfig(
            hidden_dim=config.hidden_dim,
            num_layers=config.num_layers,
        ),
    )
    # Shape smoke placeholder only; not the geometry generator data-qubit rule.
    num_data_qubits = sx_size * sy_size
    data_shape = check_to_data_scatter_output_shape(
        check_hidden_shape=conv_shape,
        num_data_qubits=num_data_qubits,
        config=CheckToDataScatterShapeConfig(),
    )
    pooled_shape = logical_support_pooling_output_shape(
        data_hidden_shape=data_shape,
        num_obs=config.num_obs,
        config=LogicalSupportPoolingShapeConfig(),
    )
    batch_size, num_obs, _ = pooled_shape
    return (batch_size, num_obs)


__all__ = [
    "CascadeSurfaceShapeConfig",
    "cascade_surface_logits_shape",
]
