"""CPU numerical and gradient smoke for Surface logical pooling and MLP head."""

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
from cascade_decoding.models.surface.head import Head, HeadConfig  # noqa: E402
from cascade_decoding.models.surface.pooling import Pooling, PoolingConfig  # noqa: E402


def main() -> None:
    torch.manual_seed(2916)
    deployment_head = Head(HeadConfig(hidden_dim=128))
    assert sum(parameter.numel() for parameter in deployment_head.parameters()) == 33_281
    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=MemoryBasis.Z_MEMORY,
    )
    hidden_dim = 16
    data_hidden = torch.randn(
        2,
        geometry.detector_lattice_shape[0],
        geometry.num_data_qubits,
        hidden_dim,
        requires_grad=True,
    )
    pooling = Pooling(
        geometry=geometry,
        config=PoolingConfig(hidden_dim=hidden_dim, aggregation="mean"),
    )
    pooled = pooling(data_hidden)
    support = geometry.logical_supports[0]
    reference_pooled = data_hidden[:, :, tuple(support.data_qubit_indices), :].mean(dim=2)
    assert pooled.shape == (
        2,
        geometry.detector_lattice_shape[0],
        geometry.num_obs,
        hidden_dim,
    )
    torch.testing.assert_close(pooled[:, :, 0, :], reference_pooled)

    last_head = Head(HeadConfig(hidden_dim=hidden_dim, temporal_aggregation="last"))
    assert last_head.mlp[0].in_features == hidden_dim
    assert last_head.mlp[0].out_features == 2 * hidden_dim
    assert last_head.mlp[2].in_features == 2 * hidden_dim
    assert last_head.mlp[2].out_features == 1
    expected_parameter_count = hidden_dim * (2 * hidden_dim) + 2 * hidden_dim
    expected_parameter_count += 2 * hidden_dim + 1
    assert sum(parameter.numel() for parameter in last_head.parameters()) == (
        expected_parameter_count
    )
    last_logits = last_head(pooled)
    reference_last = last_head.mlp(pooled[:, -1, :, :]).squeeze(-1)
    assert last_logits.shape == (2, geometry.num_obs)
    torch.testing.assert_close(last_logits, reference_last)

    mean_head = Head(HeadConfig(hidden_dim=hidden_dim, temporal_aggregation="mean"))
    mean_logits = mean_head(pooled)
    reference_mean = mean_head.mlp(pooled.mean(dim=1)).squeeze(-1)
    assert mean_logits.shape == (2, geometry.num_obs)
    torch.testing.assert_close(mean_logits, reference_mean)

    (last_logits.square().mean() + mean_logits.square().mean()).backward()
    assert data_hidden.grad is not None
    assert torch.isfinite(data_hidden.grad).all()
    assert torch.count_nonzero(data_hidden.grad).item() > 0
    for head in (last_head, mean_head):
        for layer_index in (0, 2):
            gradient = head.mlp[layer_index].weight.grad
            assert gradient is not None
            assert torch.isfinite(gradient).all()
            assert torch.count_nonzero(gradient).item() > 0

    print("surface logical readout smoke ok")


if __name__ == "__main__":
    main()
