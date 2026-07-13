"""Smoke test for BB144 GF(2) logical support extraction."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb import (  # noqa: E402
    extract_bb_logical_supports,
    make_bb144_code_geometry,
)
from cascade_decoding.codes.common.gf2 import dot, mat_vec_product, rank  # noqa: E402


def _all_zero(values) -> bool:
    return all(value == 0 for value in values)


def main() -> None:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)

    assert supports.label == "BB144"
    assert supports.hx_rank == 66
    assert supports.hz_rank == 66
    assert supports.logical_count == 12
    assert len(supports.z_logicals) == 12
    assert len(supports.x_logicals) == 12
    assert supports.metadata["minimum_weight_logicals"] is False
    assert supports.metadata["paper_logical_basis_claim"] is False

    assert rank(geometry.hz_matrix + tuple(item.vector for item in supports.z_logicals)) == 78
    assert rank(geometry.hx_matrix + tuple(item.vector for item in supports.x_logicals)) == 78

    for logical in supports.z_logicals:
        assert logical.basis == "Z"
        assert logical.data_qubit_indices
        assert _all_zero(mat_vec_product(geometry.hx_matrix, logical.vector))
    for logical in supports.x_logicals:
        assert logical.basis == "X"
        assert logical.data_qubit_indices
        assert _all_zero(mat_vec_product(geometry.hz_matrix, logical.vector))

    pairing_rows = []
    for x_logical in supports.x_logicals:
        pairing_rows.append(
            tuple(dot(x_logical.vector, z_logical.vector) for z_logical in supports.z_logicals)
        )
    assert rank(tuple(pairing_rows)) == 12
    print("bb logical support smoke ok")


if __name__ == "__main__":
    main()
