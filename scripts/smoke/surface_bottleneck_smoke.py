"""CPU structure and gradient smoke for the Surface bottleneck."""

from __future__ import annotations

import math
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
from cascade_decoding.models.surface.cascade_surface_decoder import (  # noqa: E402
    CascadeSurfaceDecoder,
    CascadeSurfaceDecoderConfig,
)
from cascade_decoding.models.surface.bottleneck import (  # noqa: E402
    SurfaceBottleneckBlock,
    SurfaceConv,
    SurfaceConvConfig,
)


def main() -> None:
    torch.manual_seed(2718)
    hidden_dim = 128
    num_layers = 3
    ratio = 4
    expected_bottleneck = hidden_dim // ratio

    bottleneck = SurfaceConv(
        SurfaceConvConfig(
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            bottleneck_ratio=ratio,
        )
    )
    blocks = list(bottleneck.layers)
    assert len(blocks) == num_layers
    assert all(isinstance(block, SurfaceBottleneckBlock) for block in blocks)
    assert all(block.bottleneck_dim == expected_bottleneck for block in blocks)
    assert all(
        math.isclose(block.residual_scale, 1.0 / math.sqrt(2 * num_layers))
        for block in blocks
    )
    hidden = torch.randn(2, hidden_dim, 4, 4, 4, requires_grad=True)
    output = bottleneck(hidden)
    assert output.shape == hidden.shape
    output.square().mean().backward()
    assert hidden.grad is not None
    assert torch.isfinite(hidden.grad).all()
    for block in blocks:
        for name in ("project_down", "spatial_temporal_conv", "project_up"):
            parameter = getattr(block, name).weight
            assert parameter.grad is not None
            assert torch.isfinite(parameter.grad).all()
            assert torch.count_nonzero(parameter.grad).item() > 0

    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=MemoryBasis.Z_MEMORY,
    )
    model = CascadeSurfaceDecoder(
        geometry=geometry,
        config=CascadeSurfaceDecoderConfig(
            hidden_dim=hidden_dim,
            num_conv_layers=num_layers,
            bottleneck_ratio=ratio,
        ),
    )
    detector_lattice = torch.randint(
        0,
        2,
        (2, *geometry.detector_lattice_shape),
    )
    logits = model(detector_lattice)
    assert logits.shape == (2, geometry.num_obs)
    logits.square().mean().backward()

    try:
        SurfaceConv(
            SurfaceConvConfig(
                hidden_dim=30,
                num_layers=2,
                bottleneck_ratio=4,
            )
        )
    except ValueError as error:
        assert "divisible" in str(error)
    else:
        raise AssertionError("non-divisible bottleneck width must fail")

    print("surface bottleneck smoke ok")


if __name__ == "__main__":
    main()
