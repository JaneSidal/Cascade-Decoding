"""CPU numerical and gradient smoke for learned Surface check-to-data scatter."""

from __future__ import annotations

from pathlib import Path
import sys

import torch


sys.dont_write_bytecode = True
REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.geometry import (  # noqa: E402
    MemoryBasis,
    make_rotated_surface_code_geometry,
)
from cascade_decoding.models.surface.scatter import Scatter, ScatterConfig  # noqa: E402


def _reference_scatter(
    hidden: torch.Tensor,
    *,
    geometry,
    relation_weight: torch.Tensor,
) -> torch.Tensor:
    relation_to_index = {
        relation: relation_index
        for relation_index, relation in enumerate(Scatter.RELATIONS)
    }
    outputs = torch.zeros(
        hidden.shape[0],
        hidden.shape[2],
        geometry.num_data_qubits,
        hidden.shape[1],
        dtype=hidden.dtype,
        device=hidden.device,
    )
    for check_coord, data_ids, relations in zip(
        geometry.check_coords,
        geometry.check_to_data_map,
        geometry.check_to_data_relations,
        strict=True,
    ):
        ix_coord = check_coord[0] // 2
        iy_coord = check_coord[1] // 2
        check_hidden = hidden[:, :, :, ix_coord, iy_coord].permute(0, 2, 1)
        for data_id, relation in zip(data_ids, relations, strict=True):
            relation_index = relation_to_index[tuple(relation)]
            outputs[:, :, data_id, :] += check_hidden @ relation_weight[relation_index]
    return outputs


def main() -> None:
    torch.manual_seed(2816)
    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=MemoryBasis.Z_MEMORY,
    )
    hidden_dim = 8
    scatter = Scatter(
        geometry=geometry,
        config=ScatterConfig(hidden_dim=hidden_dim),
    )
    assert scatter.relation_weight.shape == (4, hidden_dim, hidden_dim)

    used_relations = {
        tuple(relation)
        for relations in geometry.check_to_data_relations
        for relation in relations
    }
    assert used_relations == set(Scatter.RELATIONS)
    data_degrees = [0] * geometry.num_data_qubits
    for data_ids in geometry.check_to_data_map:
        for data_id in data_ids:
            data_degrees[data_id] += 1
    assert 2 in data_degrees
    assert 4 in data_degrees

    hidden = torch.randn(
        2,
        hidden_dim,
        *geometry.detector_lattice_shape,
        requires_grad=True,
    )
    output = scatter(hidden)
    reference = _reference_scatter(
        hidden,
        geometry=geometry,
        relation_weight=scatter.relation_weight,
    )
    assert output.shape == (
        2,
        geometry.detector_lattice_shape[0],
        geometry.num_data_qubits,
        hidden_dim,
    )
    torch.testing.assert_close(output, reference, rtol=1e-6, atol=1e-6)

    output.square().mean().backward()
    assert hidden.grad is not None
    assert torch.isfinite(hidden.grad).all()
    assert torch.count_nonzero(hidden.grad).item() > 0
    assert scatter.relation_weight.grad is not None
    assert torch.isfinite(scatter.relation_weight.grad).all()
    for relation_grad in scatter.relation_weight.grad:
        assert torch.count_nonzero(relation_grad).item() > 0

    print("surface learned scatter smoke ok")


if __name__ == "__main__":
    main()
