"""CPU smoke for equivariant BB embedding and final learned data scatter."""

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
from cascade_decoding.models.bb.cascade_bb_decoder import (  # noqa: E402
    CascadeBBDecoder,
    CascadeBBDecoderConfig,
)


def main() -> None:
    torch.manual_seed(432)
    geometry = make_bb144_code_geometry()
    hidden_dim = 8
    model = CascadeBBDecoder(
        geometry=geometry,
        num_observables=geometry.num_obs,
        config=CascadeBBDecoderConfig(
            hidden_dim=hidden_dim,
            num_conv_layers=1,
            bottleneck_ratio=2,
        ),
    )
    embedding = model.embedding
    assert not hasattr(embedding, "site_embedding")
    assert not hasattr(embedding, "time_embedding")
    assert not hasattr(model, "observable_embedding")
    assert model.readout[0].in_features == hidden_dim
    assert model.readout[0].out_features == 2 * hidden_dim
    assert model.readout[2].in_features == 2 * hidden_dim
    assert model.readout[2].out_features == 1

    detector_history = torch.randint(
        0, 2, (2, 3, 2, geometry.m, geometry.n), dtype=torch.float32
    )
    detector_mask = torch.ones((3, 2, geometry.m, geometry.n))
    embedded = embedding(detector_history, detector_mask).view(
        2, 3, 2, geometry.m, geometry.n, hidden_dim
    )
    spatial_shift = (1, -2)
    shifted_history = torch.roll(
        detector_history, shifts=spatial_shift, dims=(3, 4)
    )
    shifted_embedded = embedding(shifted_history, detector_mask).view_as(embedded)
    torch.testing.assert_close(
        shifted_embedded,
        torch.roll(embedded, shifts=spatial_shift, dims=(3, 4)),
    )
    time_shifted_history = torch.roll(detector_history, shifts=1, dims=1)
    time_shifted_embedded = embedding(time_shifted_history, detector_mask).view_as(embedded)
    torch.testing.assert_close(time_shifted_embedded, torch.roll(embedded, shifts=1, dims=1))

    check_hidden = torch.randn(
        2,
        3,
        geometry.num_z_checks + geometry.num_x_checks,
        hidden_dim,
        requires_grad=True,
    )
    actual = model._readout_data_hidden(check_hidden)
    edge_hidden = check_hidden[:, :, model.edge_check_index.long(), :]
    edge_weights = model.readout_check_to_data_weight[
        model.readout_relation_index.long()
    ]
    messages = torch.einsum("bteh,eho->bteo", edge_hidden, edge_weights)
    expected = torch.zeros(
        2, 3, geometry.num_data_qubits, hidden_dim, dtype=messages.dtype
    )
    expected.index_add_(2, model.edge_data_index.long(), messages)
    expected = expected.mean(dim=1)
    torch.testing.assert_close(actual, expected)
    actual.square().mean().backward()
    assert check_hidden.grad is not None and torch.isfinite(check_hidden.grad).all()
    relation_grad = model.readout_check_to_data_weight.grad
    assert relation_grad is not None and torch.isfinite(relation_grad).all()
    assert tuple(relation_grad.shape) == (12, hidden_dim, hidden_dim)
    assert tuple(model.readout_relation_index.unique().tolist()) == tuple(range(12))
    assert torch.count_nonzero(relation_grad.reshape(12, -1).norm(dim=1)) == 12
    print("bb equivariant embedding and final scatter smoke ok")


if __name__ == "__main__":
    main()
