"""Smoke test for structural bivariate-bicycle code matrices."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb import (  # noqa: E402
    check_css_commutation,
    make_bb144_code_geometry,
    row_weights,
)


def main() -> None:
    geometry = make_bb144_code_geometry()
    assert geometry.label == "BB144"
    assert geometry.m == 12
    assert geometry.n == 6
    assert geometry.num_base_sites == 72
    assert geometry.num_data_qubits == 144
    assert geometry.num_x_checks == 72
    assert geometry.num_z_checks == 72
    assert geometry.num_obs == 12
    assert geometry.code_distance == 12
    assert len(geometry.hx_matrix) == geometry.num_x_checks
    assert len(geometry.hz_matrix) == geometry.num_z_checks
    assert all(len(row) == geometry.num_data_qubits for row in geometry.hx_matrix)
    assert all(len(row) == geometry.num_data_qubits for row in geometry.hz_matrix)
    assert set(row_weights(geometry.a_matrix)) == {3}
    assert set(row_weights(geometry.b_matrix)) == {3}
    assert set(row_weights(geometry.hx_matrix)) == {6}
    assert set(row_weights(geometry.hz_matrix)) == {6}
    assert check_css_commutation(geometry.hx_matrix, geometry.hz_matrix)
    assert geometry.metadata["stim_circuit_available"] is False
    print("bb code geometry smoke ok")


if __name__ == "__main__":
    main()
