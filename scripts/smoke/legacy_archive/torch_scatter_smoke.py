"""Smoke check for optional Torch check-to-data scatter."""

import torch

from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_embedding import (
    TorchDetectorEmbedding,
    TorchDetectorEmbeddingConfig,
)
from cascade_decoding.models.torch_scatter import (
    TorchCheckToDataScatter,
    TorchCheckToDataScatterConfig,
)
from cascade_decoding.models.torch_surface_conv import (
    TorchSurfaceConv3DBackbone,
    TorchSurfaceConv3DBackboneConfig,
)


def _deterministic_scatter_sanity() -> None:
    for distance in (3, 5):
        geometry = make_rotated_surface_code_geometry(
            distance=distance,
            rounds=distance,
            memory_basis=MemoryBasis.X_MEMORY,
        )
        hidden = torch.zeros((2, 16, distance + 1, distance + 1, distance + 1))
        for cx_coord, cy_coord in geometry.check_coords:
            hidden[:, :, :, cx_coord // 2, cy_coord // 2] = 1.0

        scatter = TorchCheckToDataScatter(
            geometry=geometry,
            config=TorchCheckToDataScatterConfig(
                hidden_dim=16,
                aggregation="mean",
            ),
        )
        assert sum(parameter.numel() for parameter in scatter.parameters()) == 0
        data_hidden = scatter(hidden)

        assert tuple(data_hidden.shape) == (2, distance + 1, distance * distance, 16)
        assert data_hidden.device == hidden.device
        assert data_hidden.dtype == hidden.dtype
        assert torch.all(data_hidden == 1.0)


def _composition_smoke() -> None:
    for distance in (3, 5):
        geometry = make_rotated_surface_code_geometry(
            distance=distance,
            rounds=distance,
            memory_basis=MemoryBasis.X_MEMORY,
        )
        detector_lattice = torch.zeros((2, distance + 1, distance + 1, distance + 1))
        embedding = TorchDetectorEmbedding(
            TorchDetectorEmbeddingConfig(
                hidden_dim=16,
            )
        )
        backbone = TorchSurfaceConv3DBackbone(
            TorchSurfaceConv3DBackboneConfig(
                hidden_dim=16,
                num_layers=2,
                kernel_size=3,
            )
        )
        scatter = TorchCheckToDataScatter(
            geometry=geometry,
            config=TorchCheckToDataScatterConfig(
                hidden_dim=16,
                aggregation="mean",
            ),
        )

        embedded = embedding(detector_lattice)
        conv_hidden = backbone(embedded)
        data_hidden = scatter(conv_hidden)

        expected_hidden_shape = (2, 16, distance + 1, distance + 1, distance + 1)
        assert tuple(embedded.shape) == expected_hidden_shape
        assert tuple(conv_hidden.shape) == tuple(embedded.shape)
        assert tuple(data_hidden.shape) == (2, distance + 1, distance * distance, 16)


def main() -> int:
    _deterministic_scatter_sanity()
    _composition_smoke()
    print("torch check-to-data scatter smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
