"""Geometry schema and enum stubs."""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence


class MemoryBasis(Enum):
    """Memory experiment basis stub."""

    X_MEMORY = "X_MEMORY"
    Z_MEMORY = "Z_MEMORY"
    UNKNOWN = "UNKNOWN"


class CheckType(Enum):
    """Surface-code check type stub."""

    INVALID = 0
    X_CHECK = 1
    Z_CHECK = 2
    UNKNOWN = -1


class DetectorType(Enum):
    """Detector type stub."""

    INVALID = 0
    X_DETECTOR = 1
    Z_DETECTOR = 2
    UNKNOWN = -1


class LogicalBasis(Enum):
    """Logical observable basis stub."""

    X_LOGICAL = "X_LOGICAL"
    Z_LOGICAL = "Z_LOGICAL"
    UNKNOWN = "UNKNOWN"


class CheckParity(Enum):
    """Structural check parity stub."""

    CHECK_PARITY_A = "CHECK_PARITY_A"
    CHECK_PARITY_B = "CHECK_PARITY_B"
    UNKNOWN = "UNKNOWN"


@dataclass
class LogicalSupport:
    """Logical observable support container."""

    obs_id: int
    obs_basis: LogicalBasis
    data_qubit_indices: Sequence[int]
    data_qubit_coords: Any | None = None
    dense_data_grid_mask: Any | None = None
    metadata: Mapping[str, Any] | None = None


@dataclass
class SurfaceCodeGeometry:
    """Surface-code geometry container."""

    distance: int
    rounds: int
    memory_basis: MemoryBasis
    num_data_qubits: int
    num_check_sites: int
    num_detectors: int
    num_obs: int
    detector_lattice_shape: tuple[int, int, int]
    data_qubit_ids: Sequence[int] | None = None
    check_site_ids: Sequence[int] | None = None
    data_qubit_coords: Any | None = None
    check_coords: Any | None = None
    stim_qubit_id_aliases: Any | None = None
    stim_detector_coords: Any | None = None
    detector_lattice_coords: Any | None = None
    valid_site_mask: Any | None = None
    spatial_boundary_mask: Any | None = None
    temporal_boundary_mask: Any | None = None
    check_type: Any | None = None
    detector_type: Any | None = None
    check_to_data_map: Any | None = None
    check_to_data_relations: Any | None = None
    logical_supports: Sequence[LogicalSupport] | None = None
    metadata: Mapping[str, Any] | None = None


__all__ = [
    "CheckParity",
    "CheckType",
    "DetectorType",
    "LogicalBasis",
    "LogicalSupport",
    "MemoryBasis",
    "SurfaceCodeGeometry",
]
