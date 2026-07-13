"""Code-family-neutral geometry protocols and aliases."""

from __future__ import annotations

from typing import Any, Mapping, Protocol


QubitIndex = int
CheckIndex = int
BinarySupport = tuple[int, ...]
Coordinate = tuple[float, ...]


class CodeGeometry(Protocol):
    """Small common shape shared by concrete code-family geometries."""

    num_data_qubits: int
    num_obs: int
    metadata: Mapping[str, Any] | None


__all__ = [
    "BinarySupport",
    "CheckIndex",
    "CodeGeometry",
    "Coordinate",
    "QubitIndex",
]
