"""CUDA numerical smoke for the BB Triton relation-scatter primitive."""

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
from cascade_decoding.models.bb.triton import (  # noqa: E402
    _reference_relation_scatter,
    _reference_spacetime_relation_scatter,
    triton_relation_scatter,
    triton_spacetime_relation_scatter,
)
from cascade_decoding.models.bb.relations import (  # noqa: E402
    _build_factorized_relation_edges,
)


def main() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required")
    torch.manual_seed(321)
    device = torch.device("cuda")
    edges = _build_factorized_relation_edges(make_bb144_code_geometry())
    relation = edges.relation_index.to(device)
    destination = edges.data_index.to(device)
    edge_count = int(relation.numel())
    hidden_dim = 32
    source_reference = torch.randn(2, edge_count, hidden_dim, device=device, requires_grad=True)
    weight_reference = torch.randn(6, hidden_dim, hidden_dim, device=device, requires_grad=True)
    source_triton = source_reference.detach().clone().requires_grad_(True)
    weight_triton = weight_reference.detach().clone().requires_grad_(True)
    reference = _reference_relation_scatter(
        source_reference,
        relation,
        destination,
        weight_reference,
        144,
    )
    accelerated = triton_relation_scatter(
        source_triton,
        relation,
        destination,
        weight_triton,
        144,
    )
    torch.testing.assert_close(accelerated, reference, rtol=2e-4, atol=2e-4)
    output_grad = torch.randn_like(reference)
    reference.backward(output_grad)
    accelerated.backward(output_grad)
    torch.testing.assert_close(source_triton.grad, source_reference.grad, rtol=1e-5, atol=1e-5)
    torch.testing.assert_close(weight_triton.grad, weight_reference.grad, rtol=1e-5, atol=1e-5)

    source_index = edges.check_index.to(device)
    destination_index = edges.data_index.to(device)
    temporal_offsets = torch.tensor((0, 1), device=device, dtype=torch.int32)
    node_reference = torch.randn(2, 3, 144, hidden_dim, device=device, requires_grad=True)
    spacetime_weight_reference = torch.randn(
        12, hidden_dim, hidden_dim, device=device, requires_grad=True
    )
    node_triton = node_reference.detach().clone().requires_grad_(True)
    spacetime_weight_triton = (
        spacetime_weight_reference.detach().clone().requires_grad_(True)
    )
    spacetime_reference = _reference_spacetime_relation_scatter(
        node_reference,
        source_index,
        relation,
        destination_index,
        temporal_offsets,
        spacetime_weight_reference,
        144,
    )
    spacetime_accelerated = triton_spacetime_relation_scatter(
        node_triton,
        source_index,
        relation,
        destination_index,
        temporal_offsets,
        spacetime_weight_triton,
        144,
    )
    torch.testing.assert_close(spacetime_accelerated, spacetime_reference, rtol=2e-4, atol=2e-4)
    spacetime_output_grad = torch.randn_like(spacetime_reference)
    spacetime_reference.backward(spacetime_output_grad)
    spacetime_accelerated.backward(spacetime_output_grad)
    torch.testing.assert_close(node_triton.grad, node_reference.grad, rtol=2e-4, atol=2e-4)
    torch.testing.assert_close(
        spacetime_weight_triton.grad,
        spacetime_weight_reference.grad,
        rtol=2e-4,
        atol=2e-4,
    )
    print("bb triton factorized conv smoke ok")


if __name__ == "__main__":
    main()
