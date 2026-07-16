"""Smoke test for the BB detector-history factorized convolution decoder."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import torch  # noqa: E402

from cascade_decoding.codes.bb import (  # noqa: E402
    bb_logical_supports_to_observable_specs,
    extract_bb_logical_supports,
    make_bb_detector_sample_batch,
    make_bb_tanner_graph_batch,
    make_bb144_code_geometry,
)
from cascade_decoding.models.bb.cascade_bb_decoder import (  # noqa: E402
    CascadeBBDecoder,
    CascadeBBDecoderConfig,
    make_bb_factorized_relation_metadata,
)


def main() -> None:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    samples = make_bb_detector_sample_batch(
        geometry=geometry,
        rounds=3,
        shots=4,
        seed=57,
        logical_observables=z_specs,
    )
    batch = make_bb_tanner_graph_batch(
        samples,
        geometry=geometry,
        logical_supports=supports,
    )
    model = CascadeBBDecoder(
        geometry=geometry,
        num_observables=geometry.num_obs,
        config=CascadeBBDecoderConfig(hidden_dim=16, num_conv_layers=1),
    )
    relation_metadata = make_bb_factorized_relation_metadata(geometry)
    assert relation_metadata["schema_version"] == "bb_factorized_spacetime_check_data_check_v1"
    assert relation_metadata["update_mode"] == "check_to_data_to_check"
    assert relation_metadata["spatial_relation_count"] == 6
    assert relation_metadata["relation_count_per_hop"] == 12
    assert relation_metadata["edge_count"] == 864
    assert relation_metadata["spatial_relation_edge_counts"] == (
        144,
        144,
        144,
        144,
        144,
        144,
    )
    assert relation_metadata["check_degree_min"] == 6
    assert relation_metadata["check_degree_max"] == 6
    assert relation_metadata["data_degree_min"] == 6
    assert relation_metadata["data_degree_max"] == 6
    assert relation_metadata["data_state_policy"] == (
        "data hidden is recomputed inside each factorized layer"
    )
    assert tuple(int(value) for value in model.edge_relation_index.unique().tolist()) == (
        0,
        1,
        2,
        3,
        4,
        5,
    )
    first_layer = model.conv_layers[0]
    assert first_layer.bottleneck_dim == 4
    assert tuple(first_layer.check_to_data_weight.shape) == (12, 4, 4)
    assert tuple(first_layer.data_to_check_weight.shape) == (12, 4, 4)
    logits = model(
        detector_history=batch.detector_history,
        detector_mask=batch.detector_mask,
        logical_support_index=batch.logical_support_index,
    )
    assert tuple(logits.shape) == (4, 12)
    loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, batch.gt_obs)
    loss.backward()
    grad_norm = 0.0
    for parameter in model.parameters():
        if parameter.grad is not None:
            grad_norm += float(parameter.grad.detach().abs().sum())
    assert grad_norm > 0.0
    assert tuple(batch.detector_history.shape)[2:] == (2, geometry.m, geometry.n)
    print("bb decoder smoke ok")


if __name__ == "__main__":
    main()
