"""Check-to-data scatter shape stubs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CheckToDataScatterShapeConfig:
    """Configuration for check-to-data scatter shape helpers."""

    aggregation: str = "deferred"


def check_to_data_scatter_output_shape(
    *,
    check_hidden_shape: tuple[int, int, int, int, int],
    num_data_qubits: int,
    config: CheckToDataScatterShapeConfig | None = None,
) -> tuple[int, int, int, int]:
    """Return conceptual data-hidden shape ``(B, R, num_data_qubits, H)``."""

    if len(check_hidden_shape) != 5:
        raise ValueError("check_hidden_shape must have length 5")
    if any(dim <= 0 for dim in check_hidden_shape):
        raise ValueError("check_hidden_shape dimensions must be positive")
    if num_data_qubits <= 0:
        raise ValueError("num_data_qubits must be positive")
    if config is None:
        config = CheckToDataScatterShapeConfig()

    batch_size, hidden_dim, rounds, _, _ = check_hidden_shape
    return (batch_size, rounds, num_data_qubits, hidden_dim)


__all__ = [
    "CheckToDataScatterShapeConfig",
    "check_to_data_scatter_output_shape",
]
