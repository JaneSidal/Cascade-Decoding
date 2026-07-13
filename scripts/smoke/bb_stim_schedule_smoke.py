"""Smoke test for BB144 term-layer scheduling before Stim circuit building."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb import (  # noqa: E402
    make_bb144_code_geometry,
    make_bb_term_layer_schedule,
)


def _support_count(matrix) -> int:
    return sum(sum(row) for row in matrix)


def main() -> None:
    geometry = make_bb144_code_geometry()
    schedule = make_bb_term_layer_schedule(geometry)

    assert schedule.label == "BB144"
    assert len(schedule.layers) == 12
    assert schedule.z_edge_count == _support_count(geometry.hz_matrix)
    assert schedule.x_edge_count == _support_count(geometry.hx_matrix)
    assert schedule.z_edge_count == 432
    assert schedule.x_edge_count == 432
    assert schedule.metadata["stim_circuit_created"] is False
    assert schedule.metadata["support_coverage"] == "exact"
    assert schedule.metadata["same_layer_collision_free"] is True

    for layer in schedule.layers:
        check_indices = [check_index for check_index, _ in layer.cnot_pairs]
        data_indices = [data_index for _, data_index in layer.cnot_pairs]
        assert len(layer.cnot_pairs) == 72
        assert len(set(check_indices)) == 72
        assert len(set(data_indices)) == 72
        assert set(check_indices) == set(range(72))
        assert all(0 <= data_index < geometry.num_data_qubits for data_index in data_indices)

    z_layers = [layer for layer in schedule.layers if layer.check_basis == "Z"]
    x_layers = [layer for layer in schedule.layers if layer.check_basis == "X"]
    assert len(z_layers) == 6
    assert len(x_layers) == 6
    assert {layer.data_block for layer in z_layers} == {"A", "B"}
    assert {layer.data_block for layer in x_layers} == {"A", "B"}
    print("bb stim schedule smoke ok")


if __name__ == "__main__":
    main()
