"""Smoke check for optional Torch Surface Conv3D backbone."""

import torch

from cascade_decoding.models.torch_embedding import (
    TorchDetectorEmbedding,
    TorchDetectorEmbeddingConfig,
)
from cascade_decoding.models.torch_surface_conv import (
    TorchSurfaceConv3DBackbone,
    TorchSurfaceConv3DBackboneConfig,
)


def main() -> int:
    for distance in (3, 5):
        detector_lattice = torch.zeros((2, distance + 1, distance + 1, distance + 1))
        embedding = TorchDetectorEmbedding(
            TorchDetectorEmbeddingConfig(
                hidden_dim=16,
            )
        )
        hidden = embedding(detector_lattice)
        backbone = TorchSurfaceConv3DBackbone(
            TorchSurfaceConv3DBackboneConfig(
                hidden_dim=16,
                num_layers=2,
                kernel_size=3,
            )
        )
        out = backbone(hidden)

        expected_shape = (2, 16, distance + 1, distance + 1, distance + 1)
        assert tuple(hidden.shape) == expected_shape
        assert tuple(out.shape) == tuple(hidden.shape)
        assert out.device == hidden.device
        assert any(parameter.requires_grad for parameter in backbone.parameters())
        assert sum(parameter.numel() for parameter in backbone.parameters()) > 0

    print("torch surface Conv3D backbone smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
