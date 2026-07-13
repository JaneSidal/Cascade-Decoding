"""Bivariate-bicycle CSS code matrix factories."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


Matrix = tuple[tuple[int, ...], ...]
Term = tuple[int, int]
CnotPair = tuple[int, int]


@dataclass
class BivariateBicycleCodeGeometry:
    """Structural bivariate-bicycle CSS code container.

    This geometry describes the algebraic check matrices only. It does not
    define a syndrome-extraction circuit, detector model, or logical operators.
    """

    label: str
    m: int
    n: int
    alpha: int
    num_base_sites: int
    num_data_qubits: int
    num_x_checks: int
    num_z_checks: int
    num_obs: int
    code_distance: int | None
    a_terms: Sequence[Term]
    b_terms: Sequence[Term]
    a_matrix: Sequence[Sequence[int]]
    b_matrix: Sequence[Sequence[int]]
    hx_matrix: Sequence[Sequence[int]]
    hz_matrix: Sequence[Sequence[int]]
    metadata: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class BBTermLayer:
    """A deterministic one-term CNOT layer for a BB check family."""

    name: str
    check_basis: str
    data_block: str
    term: Term
    cnot_pairs: tuple[CnotPair, ...]


@dataclass(frozen=True)
class BBTermLayerSchedule:
    """Term-layer CNOT schedule derived from BB polynomial terms."""

    label: str
    layers: tuple[BBTermLayer, ...]
    z_edge_count: int
    x_edge_count: int
    metadata: dict[str, object]


def _site_index(x_coord: int, y_coord: int, *, n: int) -> int:
    return x_coord * n + y_coord


def _zero_matrix(rows: int, cols: int) -> list[list[int]]:
    return [[0 for _ in range(cols)] for _ in range(rows)]


def _cyclic_shift_matrix(*, m: int, n: int, dx: int, dy: int) -> Matrix:
    site_count = m * n
    matrix = _zero_matrix(site_count, site_count)
    for x_coord in range(m):
        for y_coord in range(n):
            source = _site_index(x_coord, y_coord, n=n)
            target = _site_index((x_coord + dx) % m, (y_coord + dy) % n, n=n)
            matrix[target][source] ^= 1
    return tuple(tuple(row) for row in matrix)


def _polynomial_matrix(*, m: int, n: int, terms: tuple[Term, ...]) -> Matrix:
    site_count = m * n
    matrix = _zero_matrix(site_count, site_count)
    for dx, dy in terms:
        shift = _cyclic_shift_matrix(m=m, n=n, dx=dx, dy=dy)
        for row_index, row in enumerate(shift):
            for col_index, value in enumerate(row):
                if value:
                    matrix[row_index][col_index] ^= 1
    return tuple(tuple(row) for row in matrix)


def _transpose(matrix: Matrix) -> Matrix:
    if not matrix:
        return ()
    return tuple(tuple(row[col] for row in matrix) for col in range(len(matrix[0])))


def _concat_rows(left: Matrix, right: Matrix) -> Matrix:
    if len(left) != len(right):
        raise ValueError("left and right matrices must have the same row count")
    return tuple(tuple(left_row) + tuple(right_row) for left_row, right_row in zip(left, right))


def _matmul_mod2(left: Matrix, right: Matrix) -> Matrix:
    if not left or not right:
        return ()
    if len(left[0]) != len(right):
        raise ValueError("matrix dimensions do not align")
    rows = len(left)
    cols = len(right[0])
    shared = len(right)
    product = _zero_matrix(rows, cols)
    for row_index in range(rows):
        for col_index in range(cols):
            value = 0
            for shared_index in range(shared):
                value ^= left[row_index][shared_index] & right[shared_index][col_index]
            product[row_index][col_index] = value
    return tuple(tuple(row) for row in product)


def check_css_commutation(hx_matrix: Matrix, hz_matrix: Matrix) -> bool:
    """Return whether H_X H_Z^T is zero over GF(2)."""

    product = _matmul_mod2(hx_matrix, _transpose(hz_matrix))
    return all(value == 0 for row in product for value in row)


def row_weights(matrix: Matrix) -> tuple[int, ...]:
    """Return binary row weights for a dense 0/1 matrix."""

    return tuple(sum(row) for row in matrix)


def _layer_pairs_from_matrix(
    matrix: Matrix,
    *,
    data_offset: int,
) -> tuple[CnotPair, ...]:
    pairs = []
    for check_index, row in enumerate(matrix):
        data_indices = tuple(
            data_offset + data_index
            for data_index, value in enumerate(row)
            if value
        )
        if len(data_indices) != 1:
            raise ValueError("term layer must connect each check to exactly one data qubit")
        pairs.append((check_index, data_indices[0]))
    return tuple(pairs)


def _validate_layer(layer: BBTermLayer, *, check_count: int, data_count: int) -> None:
    check_indices = [check_index for check_index, _ in layer.cnot_pairs]
    data_indices = [data_index for _, data_index in layer.cnot_pairs]
    if len(layer.cnot_pairs) != check_count:
        raise ValueError("term layer must include one edge per check")
    if len(set(check_indices)) != len(check_indices):
        raise ValueError("term layer repeats a check ancilla")
    if len(set(data_indices)) != len(data_indices):
        raise ValueError("term layer repeats a data qubit")
    if any(check_index < 0 or check_index >= check_count for check_index in check_indices):
        raise ValueError("term layer check index out of range")
    if any(data_index < 0 or data_index >= data_count for data_index in data_indices):
        raise ValueError("term layer data index out of range")


def _support_edges(matrix: Matrix, *, basis: str) -> set[tuple[str, int, int]]:
    return {
        (basis, check_index, data_index)
        for check_index, row in enumerate(matrix)
        for data_index, value in enumerate(row)
        if value
    }


def _schedule_edges(layers: tuple[BBTermLayer, ...]) -> set[tuple[str, int, int]]:
    edges = set()
    for layer in layers:
        for check_index, data_index in layer.cnot_pairs:
            edge = (layer.check_basis, check_index, data_index)
            if edge in edges:
                raise ValueError("term schedule contains a duplicate support edge")
            edges.add(edge)
    return edges


def make_bb_term_layer_schedule(
    geometry: BivariateBicycleCodeGeometry,
) -> BBTermLayerSchedule:
    """Build a deterministic BB term-layer CNOT schedule.

    The schedule covers the support of H_Z and H_X exactly once. Each layer is
    collision-free: one edge per check, no repeated data qubit, and no repeated
    check ancilla.
    """

    base = geometry.num_base_sites
    data_count = geometry.num_data_qubits
    layers = []

    for term in geometry.a_terms:
        matrix = _cyclic_shift_matrix(m=geometry.m, n=geometry.n, dx=term[0], dy=term[1])
        layer = BBTermLayer(
            name=f"z_a_{term[0]}_{term[1]}",
            check_basis="Z",
            data_block="A",
            term=term,
            cnot_pairs=_layer_pairs_from_matrix(matrix, data_offset=0),
        )
        _validate_layer(layer, check_count=geometry.num_z_checks, data_count=data_count)
        layers.append(layer)

    for term in geometry.b_terms:
        matrix = _cyclic_shift_matrix(m=geometry.m, n=geometry.n, dx=term[0], dy=term[1])
        layer = BBTermLayer(
            name=f"z_b_{term[0]}_{term[1]}",
            check_basis="Z",
            data_block="B",
            term=term,
            cnot_pairs=_layer_pairs_from_matrix(matrix, data_offset=base),
        )
        _validate_layer(layer, check_count=geometry.num_z_checks, data_count=data_count)
        layers.append(layer)

    for term in geometry.b_terms:
        matrix = _transpose(
            _cyclic_shift_matrix(m=geometry.m, n=geometry.n, dx=term[0], dy=term[1])
        )
        layer = BBTermLayer(
            name=f"x_a_{term[0]}_{term[1]}",
            check_basis="X",
            data_block="A",
            term=term,
            cnot_pairs=_layer_pairs_from_matrix(matrix, data_offset=0),
        )
        _validate_layer(layer, check_count=geometry.num_x_checks, data_count=data_count)
        layers.append(layer)

    for term in geometry.a_terms:
        matrix = _transpose(
            _cyclic_shift_matrix(m=geometry.m, n=geometry.n, dx=term[0], dy=term[1])
        )
        layer = BBTermLayer(
            name=f"x_b_{term[0]}_{term[1]}",
            check_basis="X",
            data_block="B",
            term=term,
            cnot_pairs=_layer_pairs_from_matrix(matrix, data_offset=base),
        )
        _validate_layer(layer, check_count=geometry.num_x_checks, data_count=data_count)
        layers.append(layer)

    layer_tuple = tuple(layers)
    expected_edges = (
        _support_edges(geometry.hz_matrix, basis="Z")
        | _support_edges(geometry.hx_matrix, basis="X")
    )
    actual_edges = _schedule_edges(layer_tuple)
    if actual_edges != expected_edges:
        raise ValueError("term schedule does not exactly cover H_X/H_Z support")

    return BBTermLayerSchedule(
        label=geometry.label,
        layers=layer_tuple,
        z_edge_count=len(_support_edges(geometry.hz_matrix, basis="Z")),
        x_edge_count=len(_support_edges(geometry.hx_matrix, basis="X")),
        metadata={
            "schedule_scope": "term_layer_cnot_schedule_only",
            "stim_circuit_created": False,
            "layer_count": len(layer_tuple),
            "same_layer_collision_free": True,
            "support_coverage": "exact",
        },
    )


def make_bivariate_bicycle_code_geometry(
    *,
    label: str,
    m: int,
    n: int,
    a_terms: tuple[Term, ...],
    b_terms: tuple[Term, ...],
    num_obs: int,
    code_distance: int | None,
    alpha: int = 0,
) -> BivariateBicycleCodeGeometry:
    """Build BB-code structural matrices from polynomial shift terms.

    The current convention follows the standard CSS block form:

    H_Z = [A | B]
    H_X = [B^T | A^T]

    where A and B are binary cyclic-shift polynomial matrices over an m by n
    torus. This function validates commutation but does not derive logical
    operators or a Stim memory circuit.
    """

    if m <= 0:
        raise ValueError("m must be positive")
    if n <= 0:
        raise ValueError("n must be positive")
    if not a_terms:
        raise ValueError("a_terms must be non-empty")
    if not b_terms:
        raise ValueError("b_terms must be non-empty")
    if num_obs < 0:
        raise ValueError("num_obs must be non-negative")
    if code_distance is not None and code_distance <= 0:
        raise ValueError("code_distance must be positive when provided")

    a_matrix = _polynomial_matrix(m=m, n=n, terms=a_terms)
    b_matrix = _polynomial_matrix(m=m, n=n, terms=b_terms)
    hz_matrix = _concat_rows(a_matrix, b_matrix)
    hx_matrix = _concat_rows(_transpose(b_matrix), _transpose(a_matrix))
    if not check_css_commutation(hx_matrix, hz_matrix):
        raise ValueError("constructed CSS checks do not commute")

    num_base_sites = m * n
    return BivariateBicycleCodeGeometry(
        label=label,
        m=m,
        n=n,
        alpha=alpha,
        num_base_sites=num_base_sites,
        num_data_qubits=2 * num_base_sites,
        num_x_checks=num_base_sites,
        num_z_checks=num_base_sites,
        num_obs=num_obs,
        code_distance=code_distance,
        a_terms=a_terms,
        b_terms=b_terms,
        a_matrix=a_matrix,
        b_matrix=b_matrix,
        hx_matrix=hx_matrix,
        hz_matrix=hz_matrix,
        metadata={
            "code_family": "bivariate_bicycle",
            "scope": "structural_check_matrix_only",
            "stim_circuit_available": False,
            "logical_operator_derivation": "not_implemented",
            "css_form": "hz=[A|B], hx=[B^T|A^T]",
        },
    )


def make_bb144_code_geometry() -> BivariateBicycleCodeGeometry:
    """Create the common [[144, 12, 12]] bivariate-bicycle code matrices."""

    return make_bivariate_bicycle_code_geometry(
        label="BB144",
        m=12,
        n=6,
        alpha=0,
        a_terms=((0, 0), (1, 0), (-1, 3)),
        b_terms=((0, 0), (0, 1), (3, -1)),
        num_obs=12,
        code_distance=12,
    )


__all__ = [
    "BBTermLayer",
    "BBTermLayerSchedule",
    "BivariateBicycleCodeGeometry",
    "check_css_commutation",
    "make_bb144_code_geometry",
    "make_bb_term_layer_schedule",
    "make_bivariate_bicycle_code_geometry",
    "row_weights",
]
