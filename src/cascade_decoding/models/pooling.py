"""Logical-support pooling shape stubs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LogicalSupportPoolingShapeConfig:
    """Configuration for logical-support pooling shape helpers."""

    temporal_aggregation: str = "deferred"


def logical_support_pooling_output_shape(
    *,
    data_hidden_shape: tuple[int, int, int, int],
    num_obs: int,
    config: LogicalSupportPoolingShapeConfig | None = None,
) -> tuple[int, int, int]:
    """Return conceptual pooled logical shape ``(B, num_obs, H)``."""

    if len(data_hidden_shape) != 4:
        raise ValueError("data_hidden_shape must have length 4")
    if any(dim <= 0 for dim in data_hidden_shape):
        raise ValueError("data_hidden_shape dimensions must be positive")
    if num_obs <= 0:
        raise ValueError("num_obs must be positive")
    if config is None:
        config = LogicalSupportPoolingShapeConfig()

    batch_size, _, _, hidden_dim = data_hidden_shape
    return (batch_size, num_obs, hidden_dim)


__all__ = [
    "LogicalSupportPoolingShapeConfig",
    "logical_support_pooling_output_shape",
]
