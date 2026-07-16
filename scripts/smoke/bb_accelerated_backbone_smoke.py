"""CPU smoke for the bottleneck BB backbone."""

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
    torch.manual_seed(123)
    geometry = make_bb144_code_geometry()
    bottleneck = CascadeBBDecoder(
        geometry=geometry,
        num_observables=geometry.num_obs,
        config=CascadeBBDecoderConfig(
            hidden_dim=32,
            num_conv_layers=2,
            bottleneck_ratio=4,
            convolution_backend="pytorch",
        ),
    )
    detector_history = torch.randint(0, 2, (2, 3, 2, geometry.m, geometry.n)).float()
    detector_mask = torch.ones((3, 2, geometry.m, geometry.n))
    supports = []
    for observable in range(geometry.num_obs):
        supports.append((observable, observable % geometry.num_data_qubits))
    logical_support_index = torch.tensor(supports, dtype=torch.long).T.contiguous()
    logits = bottleneck(
        detector_history=detector_history,
        detector_mask=detector_mask,
        logical_support_index=logical_support_index,
    )
    assert logits.shape == (2, geometry.num_obs)
    logits.square().mean().backward()
    assert all(
        parameter.grad is None or torch.isfinite(parameter.grad).all()
        for parameter in bottleneck.parameters()
    )
    first_layer = bottleneck.conv_layers[0]
    assert first_layer.bottleneck_dim == 8
    assert tuple(first_layer.check_to_data_weight.shape) == (12, 8, 8)
    assert tuple(first_layer.data_to_check_weight.shape) == (12, 8, 8)
    assert tuple(first_layer.self_weight.shape) == (8, 8)
    assert not hasattr(first_layer, "temporal")
    print("bb accelerated backbone smoke ok")


if __name__ == "__main__":
    main()
