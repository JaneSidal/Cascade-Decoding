"""Smoke test for BB Tanner-graph batch construction."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb import (  # noqa: E402
    bb_logical_supports_to_observable_specs,
    extract_bb_logical_supports,
    make_bb_detector_sample_batch,
    make_bb_tanner_graph_batch,
    make_bb144_code_geometry,
)


def main() -> None:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    samples = make_bb_detector_sample_batch(
        geometry=geometry,
        rounds=3,
        shots=5,
        seed=31,
        logical_observables=z_specs,
    )
    batch = make_bb_tanner_graph_batch(
        samples,
        geometry=geometry,
        logical_supports=supports,
    )
    assert tuple(batch.check_features.shape) == (5, 144, 3)
    assert tuple(batch.data_features.shape) == (5, 144, 1)
    assert tuple(batch.edge_index.shape) == (2, 864)
    assert tuple(batch.edge_basis.shape) == (864,)
    assert tuple(batch.gt_obs.shape) == (5, 12)
    assert tuple(batch.detector_history.shape) == (
        5,
        len(batch.metadata["detector_time_values"]),
        2,
        geometry.m,
        geometry.n,
    )
    assert tuple(batch.detector_mask.shape) == (
        len(batch.metadata["detector_time_values"]),
        2,
        geometry.m,
        geometry.n,
    )
    assert batch.logical_support_index.shape[0] == 2
    assert batch.logical_support_index.shape[1] > 0
    assert batch.metadata["graph_tensor_created"] is True
    assert batch.metadata["input_format"] == "bb_detector_history_and_tanner_graph_v0"
    assert batch.metadata["check_feature_channels"] == ("mean", "max", "last")
    assert batch.metadata["raw_detector_bits_preserved"] is True
    assert batch.metadata["raw_detector_feature_dim"] == samples.num_detectors
    assert batch.metadata["detector_history_created"] is True
    assert batch.metadata["detector_history_format"] == "B,T,check_basis,m,n"
    assert batch.metadata["detector_time_axis_policy"] == "sorted_unique_stim_detector_coord_3_values"
    assert batch.metadata["check_basis_axis"] == ("Z", "X")
    assert batch.metadata["check_basis_coord_values"] == {"Z": 2.0, "X": 3.0}
    assert batch.metadata["check_node_order"] == ("Z checks", "X checks")
    assert batch.metadata["data_node_order"] == ("A data block", "B data block")
    assert batch.metadata["a_terms"] == ((0, 0), (1, 0), (-1, 3))
    assert batch.metadata["b_terms"] == ((0, 0), (0, 1), (3, -1))
    assert batch.metadata["bb_matrix_blocks"] == {"H_Z": ("A", "B"), "H_X": ("B^T", "A^T")}
    assert batch.metadata["surface_lattice_projection"] is False
    assert tuple(batch.raw_detector_bits.shape) == tuple(samples.detector_bits.shape)
    assert int(batch.detector_mask.sum().item()) == samples.num_detectors
    print("bb tanner graph batch smoke ok")


if __name__ == "__main__":
    main()
