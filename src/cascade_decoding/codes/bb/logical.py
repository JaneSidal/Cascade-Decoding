"""Logical-support extraction helpers for bivariate-bicycle CSS matrices."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.codes.common.gf2 import (
    Matrix,
    Vector,
    mat_vec_product,
    nullspace_basis,
    quotient_basis,
    rank,
    support,
)
from cascade_decoding.codes.bb.geometry import BivariateBicycleCodeGeometry


@dataclass(frozen=True)
class BBLogicalSupport:
    """A quotient-basis representative for a BB logical operator."""

    obs_index: int
    basis: str
    vector: Vector
    data_qubit_indices: tuple[int, ...]
    support_source: str


@dataclass(frozen=True)
class BBLogicalSupportSet:
    """Extracted X/Z logical support representatives."""

    label: str
    logical_count: int
    x_logicals: tuple[BBLogicalSupport, ...]
    z_logicals: tuple[BBLogicalSupport, ...]
    hx_rank: int
    hz_rank: int
    metadata: dict[str, object]


def _zero_syndrome(matrix: Matrix, vector: Vector) -> bool:
    return all(value == 0 for value in mat_vec_product(matrix, vector))


def extract_bb_logical_supports(
    geometry: BivariateBicycleCodeGeometry,
) -> BBLogicalSupportSet:
    """Extract CSS logical representatives from H_X and H_Z.

    Z logicals are representatives of null(H_X) / rowspace(H_Z).
    X logicals are representatives of null(H_Z) / rowspace(H_X).

    The representatives are algebraic quotient-basis vectors, not minimum-weight
    logical operators and not paper-performance claims.
    """

    hx_rank = rank(geometry.hx_matrix)
    hz_rank = rank(geometry.hz_matrix)
    logical_count = geometry.num_data_qubits - hx_rank - hz_rank
    if logical_count < 0:
        raise ValueError("CSS rank relation produced a negative logical count")

    z_basis = quotient_basis(
        candidate_basis=nullspace_basis(geometry.hx_matrix),
        subspace_basis=geometry.hz_matrix,
    )
    x_basis = quotient_basis(
        candidate_basis=nullspace_basis(geometry.hz_matrix),
        subspace_basis=geometry.hx_matrix,
    )
    if len(z_basis) != logical_count:
        raise ValueError("Z logical representative count mismatch")
    if len(x_basis) != logical_count:
        raise ValueError("X logical representative count mismatch")

    z_logicals = tuple(
        BBLogicalSupport(
            obs_index=index,
            basis="Z",
            vector=vector,
            data_qubit_indices=support(vector),
            support_source="gf2_nullspace_quotient_basis_not_minimum_weight",
        )
        for index, vector in enumerate(z_basis)
    )
    x_logicals = tuple(
        BBLogicalSupport(
            obs_index=index,
            basis="X",
            vector=vector,
            data_qubit_indices=support(vector),
            support_source="gf2_nullspace_quotient_basis_not_minimum_weight",
        )
        for index, vector in enumerate(x_basis)
    )

    for logical in z_logicals:
        if not _zero_syndrome(geometry.hx_matrix, logical.vector):
            raise ValueError("Z logical does not commute with H_X")
    for logical in x_logicals:
        if not _zero_syndrome(geometry.hz_matrix, logical.vector):
            raise ValueError("X logical does not commute with H_Z")

    return BBLogicalSupportSet(
        label=geometry.label,
        logical_count=logical_count,
        x_logicals=x_logicals,
        z_logicals=z_logicals,
        hx_rank=hx_rank,
        hz_rank=hz_rank,
        metadata={
            "support_scope": "algebraic_css_quotient_basis",
            "minimum_weight_logicals": False,
            "paper_logical_basis_claim": False,
            "stim_observable_ready": True,
        },
    )


__all__ = [
    "BBLogicalSupport",
    "BBLogicalSupportSet",
    "extract_bb_logical_supports",
]
