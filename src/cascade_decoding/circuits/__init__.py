"""Circuit-generator exports for QEC simulation."""

from cascade_decoding.circuits.surface_code import (
    CircuitConfig,
    make_surface_code_memory_circuit,
)

__all__ = [
    "CircuitConfig",
    "make_surface_code_memory_circuit",
]
