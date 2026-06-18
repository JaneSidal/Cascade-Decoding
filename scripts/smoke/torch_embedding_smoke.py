"""Smoke check for optional Torch detector embedding."""

import torch

from cascade_decoding.models.torch_embedding import (
    TorchDetectorEmbedding,
    TorchDetectorEmbeddingConfig,
)


def main() -> int:
    for distance in (3, 5):
        detector_lattice = torch.zeros((2, distance + 1, distance + 1, distance + 1))
        module = TorchDetectorEmbedding(
            TorchDetectorEmbeddingConfig(
                hidden_dim=16,
            )
        )
        output = module(detector_lattice)
        assert tuple(output.shape) == (2, 16, distance + 1, distance + 1, distance + 1)
        assert output.device == detector_lattice.device
        assert sum(parameter.numel() for parameter in module.parameters()) == 2 * 16
        assert any(parameter.requires_grad for parameter in module.parameters())

        ones = torch.ones((2, distance + 1, distance + 1, distance + 1))
        ones_output = module(ones)
        assert tuple(ones_output.shape) == (
            2,
            16,
            distance + 1,
            distance + 1,
            distance + 1,
        )
        assert ones_output.device == ones.device

    print("torch detector embedding smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
