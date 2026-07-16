"""CPU MuP base/delta/target and finite coordinate smoke for BB."""

from __future__ import annotations

from pathlib import Path
import sys

import torch
import mup
import copy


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


def _model(width: int) -> CascadeBBDecoder:
    geometry = make_bb144_code_geometry()
    return CascadeBBDecoder(
        geometry=geometry,
        num_observables=geometry.num_obs,
        config=CascadeBBDecoderConfig(
            hidden_dim=width,
            num_conv_layers=1,
            bottleneck_ratio=2,
            parameterization="mup",
        ),
    )


def main() -> None:
    torch.manual_seed(433)
    geometry = make_bb144_code_geometry()
    detector_history = torch.randint(0, 2, (2, 3, 2, geometry.m, geometry.n)).float()
    detector_mask = torch.ones((3, 2, geometry.m, geometry.n))
    logical_support_index = torch.stack(
        (
            torch.arange(geometry.num_obs),
            torch.arange(geometry.num_obs) % geometry.num_data_qubits,
        )
    )
    coordinate_records = []
    for width in (4, 8, 16):
        model = _model(width)
        mup.set_base_shapes(model, _model(4), delta=_model(8))
        assert all(hasattr(parameter, "infshape") for parameter in model.parameters())
        assert isinstance(model.readout[2], mup.MuReadout)
        optimizer = mup.MuAdamW(model.parameters(), lr=3e-5, weight_decay=0.003)
        ema_model = copy.deepcopy(model)
        source_parameters = dict(model.named_parameters())
        for name, ema_parameter in ema_model.named_parameters():
            ema_parameter.infshape = copy.deepcopy(source_parameters[name].infshape)
        learning_rates = sorted({float(group["lr"]) for group in optimizer.param_groups})
        logits = model(
            detector_history=detector_history,
            detector_mask=detector_mask,
            logical_support_index=logical_support_index,
        )
        ema_logits = ema_model(
            detector_history=detector_history,
            detector_mask=detector_mask,
            logical_support_index=logical_support_index,
        )
        loss = logits.square().mean()
        loss.backward()
        optimizer.step()
        assert torch.isfinite(logits).all() and torch.isfinite(ema_logits).all()
        assert torch.isfinite(loss)
        coordinate_records.append(
            (width, float(logits.detach().abs().mean()), learning_rates)
        )
    assert coordinate_records[0][2] != coordinate_records[-1][2]
    print(f"bb mup smoke ok coordinates={coordinate_records}")


if __name__ == "__main__":
    main()
