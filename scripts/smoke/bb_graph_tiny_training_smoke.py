"""Tiny training smoke for the BB Tanner-graph decoder."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import torch  # noqa: E402

from cascade_decoding.codes.bb import (  # noqa: E402
    BBStimNoiseConfig,
    bb_logical_supports_to_observable_specs,
    extract_bb_logical_supports,
    make_bb_detector_sample_batch,
    make_bb_tanner_graph_batch,
    make_bb144_code_geometry,
)
from cascade_decoding.models.cascade_bb_decoder import (  # noqa: E402
    CascadeBBDecoder,
    CascadeBBDecoderConfig,
)


def main() -> None:
    torch.manual_seed(123)
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    samples = make_bb_detector_sample_batch(
        geometry=geometry,
        rounds=3,
        shots=8,
        seed=41,
        logical_observables=z_specs,
        noise=BBStimNoiseConfig(after_clifford_depolarization=0.05),
    )
    batch = make_bb_tanner_graph_batch(
        samples,
        geometry=geometry,
        logical_supports=supports,
    )
    model = CascadeBBDecoder(
        num_check_nodes=batch.metadata["num_check_nodes"],
        num_data_nodes=batch.metadata["num_data_nodes"],
        num_observables=geometry.num_obs,
        config=CascadeBBDecoderConfig(hidden_dim=16, num_message_passing_layers=2),
    )
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
    losses = []
    for _ in range(2):
        optimizer.zero_grad(set_to_none=True)
        logits = model(
            check_features=batch.check_features,
            data_features=batch.data_features,
            edge_index=batch.edge_index,
            edge_basis=batch.edge_basis,
            logical_support_index=batch.logical_support_index,
        )
        loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, batch.gt_obs)
        loss.backward()
        optimizer.step()
        losses.append(float(loss.detach()))
    assert len(losses) == 2
    assert all(loss >= 0 for loss in losses)
    print("bb graph tiny training smoke ok")


if __name__ == "__main__":
    main()
