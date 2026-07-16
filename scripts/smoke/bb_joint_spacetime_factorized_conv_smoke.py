"""CPU semantic smoke for the joint BB spacetime factorized convolution."""

from __future__ import annotations

from pathlib import Path
import sys

import torch


sys.dont_write_bytecode = True
REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb.geometry import make_bb144_code_geometry  # noqa: E402
from cascade_decoding.models.bb.bottleneck import BBBottleneckConvLayer  # noqa: E402
from cascade_decoding.models.bb.relations import (  # noqa: E402
    BB_CHECK_TO_DATA_TEMPORAL_OFFSETS,
    BB_DATA_TO_CHECK_TEMPORAL_OFFSETS,
    _build_factorized_relation_edges,
    make_bb_factorized_relation_metadata,
)


def _manual_scatter(
    source: torch.Tensor,
    *,
    temporal_offsets: tuple[int, int],
    relation_index: torch.Tensor,
    destination_index: torch.Tensor,
    weights: torch.Tensor,
    destination_count: int,
) -> torch.Tensor:
    output = source.new_zeros(
        source.shape[0], source.shape[1], destination_count, weights.shape[-1]
    )
    spatial_relation_count = int(relation_index.max().item()) + 1
    for output_time in range(source.shape[1]):
        for temporal_slot, temporal_offset in enumerate(temporal_offsets):
            source_time = output_time + temporal_offset
            if not 0 <= source_time < source.shape[1]:
                continue
            for edge_index in range(source.shape[2]):
                relation_id = temporal_slot * spatial_relation_count + int(
                    relation_index[edge_index]
                )
                destination = int(destination_index[edge_index])
                output[:, output_time, destination] += (
                    source[:, source_time, edge_index] @ weights[relation_id]
                )
    return output


def main() -> None:
    torch.manual_seed(430)
    geometry = make_bb144_code_geometry()
    edges = _build_factorized_relation_edges(geometry)
    layer = BBBottleneckConvLayer(
        hidden_dim=8,
        relation_count=6,
        activation="silu",
        bottleneck_ratio=2,
        num_layers=1,
        convolution_backend="pytorch",
    )
    assert tuple(layer.check_to_data_weight.shape) == (12, 4, 4)
    assert tuple(layer.data_to_check_weight.shape) == (12, 4, 4)
    assert not hasattr(layer, "temporal")

    relation_index = torch.tensor([0, 5, 2], dtype=torch.long)
    destination_index = torch.tensor([0, 1, 0], dtype=torch.long)
    source = torch.randn(2, 3, 3, 4)
    weights = torch.randn(12, 4, 4)
    for temporal_offsets in (
        BB_CHECK_TO_DATA_TEMPORAL_OFFSETS,
        BB_DATA_TO_CHECK_TEMPORAL_OFFSETS,
    ):
        actual = layer._spacetime_relation_scatter(
            source,
            source_index=torch.arange(3),
            temporal_offsets=temporal_offsets,
            relation_index=relation_index,
            destination_index=destination_index,
            weights=weights,
            destination_count=2,
        )
        expected = _manual_scatter(
            source,
            temporal_offsets=temporal_offsets,
            relation_index=relation_index,
            destination_index=destination_index,
            weights=weights,
            destination_count=2,
        )
        torch.testing.assert_close(actual, expected)

    check_hidden = torch.randn(
        2,
        3,
        geometry.num_z_checks + geometry.num_x_checks,
        8,
        requires_grad=True,
    )
    output = layer(
        check_hidden,
        edge_check_index=edges.check_index,
        edge_data_index=edges.data_index,
        edge_relation_index=edges.relation_index,
        check_degrees=edges.check_degrees,
        data_degrees=edges.data_degrees,
    )
    assert output.shape == check_hidden.shape
    output.square().mean().backward()
    assert torch.isfinite(check_hidden.grad).all()
    for relation_weight in (
        layer.check_to_data_weight,
        layer.data_to_check_weight,
    ):
        assert relation_weight.grad is not None
        assert torch.isfinite(relation_weight.grad).all()
        assert torch.count_nonzero(relation_weight.grad.reshape(12, -1).norm(dim=1)) == 12
    assert layer.self_weight.grad is not None
    assert torch.isfinite(layer.self_weight.grad).all()
    assert torch.count_nonzero(layer.self_weight.grad) > 0

    metadata = make_bb_factorized_relation_metadata(geometry)
    assert metadata["relation_count_per_hop"] == 12
    assert len(metadata["check_to_data_relation_schema"]) == 12
    assert len(metadata["data_to_check_relation_schema"]) == 12
    assert metadata["aggregation"] == "sum"
    print("bb joint spacetime factorized conv smoke ok")


if __name__ == "__main__":
    main()
