"""Common code-family types, geometry protocols, and GF(2) helpers."""

from cascade_decoding.codes.common.geometry import (
    BinarySupport,
    CheckIndex,
    CodeGeometry,
    Coordinate,
    QubitIndex,
)
from cascade_decoding.codes.common.gf2 import (
    Matrix,
    Vector,
    dot,
    mat_vec_product,
    nullspace_basis,
    quotient_basis,
    rank,
    reduce_by_rowspace,
    support,
)
from cascade_decoding.codes.common.types import (
    CheckParity,
    CheckType,
    DetectorType,
    LogicalBasis,
    LogicalSupport,
    MemoryBasis,
    SurfaceCodeGeometry,
)

gf2_rank = rank

__all__ = [
    "BinarySupport",
    "CheckIndex",
    "CheckParity",
    "CheckType",
    "CodeGeometry",
    "Coordinate",
    "DetectorType",
    "LogicalBasis",
    "LogicalSupport",
    "Matrix",
    "MemoryBasis",
    "QubitIndex",
    "SurfaceCodeGeometry",
    "Vector",
    "dot",
    "gf2_rank",
    "mat_vec_product",
    "nullspace_basis",
    "quotient_basis",
    "rank",
    "reduce_by_rowspace",
    "support",
]
