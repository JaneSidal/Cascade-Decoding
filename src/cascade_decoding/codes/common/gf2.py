"""Small dense GF(2) linear algebra helpers."""

from __future__ import annotations


Matrix = tuple[tuple[int, ...], ...]
Vector = tuple[int, ...]


def _validate_matrix(matrix: Matrix) -> int:
    if not matrix:
        raise ValueError("matrix must be non-empty")
    width = len(matrix[0])
    if width <= 0:
        raise ValueError("matrix rows must be non-empty")
    for row in matrix:
        if len(row) != width:
            raise ValueError("matrix rows must have equal width")
        if any(value not in (0, 1) for value in row):
            raise ValueError("matrix values must be binary")
    return width


def _row_to_int(row: Vector) -> int:
    value = 0
    for bit_index, bit in enumerate(row):
        if bit:
            value |= 1 << bit_index
    return value


def _int_to_row(value: int, width: int) -> Vector:
    return tuple((value >> bit_index) & 1 for bit_index in range(width))


def _pivot(value: int) -> int:
    return value.bit_length() - 1


def _rref_int_basis(values: tuple[int, ...]) -> dict[int, int]:
    basis: dict[int, int] = {}
    for original in values:
        value = original
        while value:
            pivot = _pivot(value)
            existing = basis.get(pivot)
            if existing is None:
                basis[pivot] = value
                break
            value ^= existing
    for pivot in sorted(basis):
        row = basis[pivot]
        for other_pivot in sorted(basis, reverse=True):
            if other_pivot != pivot and ((basis[other_pivot] >> pivot) & 1):
                basis[other_pivot] ^= row
    return basis


def rank(matrix: Matrix) -> int:
    """Return the row rank over GF(2)."""

    _validate_matrix(matrix)
    return len(_rref_int_basis(tuple(_row_to_int(row) for row in matrix)))


def nullspace_basis(matrix: Matrix) -> tuple[Vector, ...]:
    """Return a basis for vectors x where matrix * x = 0 over GF(2)."""

    width = _validate_matrix(matrix)
    basis = _rref_int_basis(tuple(_row_to_int(row) for row in matrix))
    pivot_cols = set(basis)
    free_cols = [col for col in range(width) if col not in pivot_cols]
    null_vectors = []
    for free_col in free_cols:
        value = 1 << free_col
        for pivot_col, row in basis.items():
            if (row >> free_col) & 1:
                value |= 1 << pivot_col
        null_vectors.append(_int_to_row(value, width))
    return tuple(null_vectors)


def reduce_by_rowspace(vector: Vector, rowspace: Matrix) -> Vector:
    """Reduce a vector by the rowspace basis and return the remainder."""

    width = _validate_matrix(rowspace)
    if len(vector) != width:
        raise ValueError("vector width must match rowspace width")
    basis = _rref_int_basis(tuple(_row_to_int(row) for row in rowspace))
    value = _row_to_int(vector)
    while value:
        pivot = _pivot(value)
        existing = basis.get(pivot)
        if existing is None:
            break
        value ^= existing
    return _int_to_row(value, width)


def quotient_basis(
    *,
    candidate_basis: Matrix,
    subspace_basis: Matrix,
) -> tuple[Vector, ...]:
    """Return representatives spanning candidate/subspace over GF(2)."""

    width = _validate_matrix(candidate_basis)
    if _validate_matrix(subspace_basis) != width:
        raise ValueError("candidate and subspace widths must match")
    reducer = _rref_int_basis(tuple(_row_to_int(row) for row in subspace_basis))
    representatives = []
    for candidate in candidate_basis:
        value = _row_to_int(candidate)
        while value:
            pivot = _pivot(value)
            existing = reducer.get(pivot)
            if existing is None:
                reducer[pivot] = value
                representatives.append(_int_to_row(value, width))
                break
            value ^= existing
    return tuple(representatives)


def mat_vec_product(matrix: Matrix, vector: Vector) -> Vector:
    """Return matrix * vector over GF(2)."""

    width = _validate_matrix(matrix)
    if len(vector) != width:
        raise ValueError("vector width must match matrix width")
    vector_int = _row_to_int(vector)
    return tuple(((_row_to_int(row) & vector_int).bit_count() & 1) for row in matrix)


def dot(left: Vector, right: Vector) -> int:
    """Return the GF(2) dot product of two binary vectors."""

    if len(left) != len(right):
        raise ValueError("vector lengths must match")
    if any(value not in (0, 1) for value in left):
        raise ValueError("left vector values must be binary")
    if any(value not in (0, 1) for value in right):
        raise ValueError("right vector values must be binary")
    return (_row_to_int(left) & _row_to_int(right)).bit_count() & 1


def support(vector: Vector) -> tuple[int, ...]:
    """Return the nonzero index support of a binary vector."""

    if any(value not in (0, 1) for value in vector):
        raise ValueError("vector values must be binary")
    return tuple(index for index, value in enumerate(vector) if value)


__all__ = [
    "dot",
    "mat_vec_product",
    "nullspace_basis",
    "quotient_basis",
    "rank",
    "reduce_by_rowspace",
    "support",
]
