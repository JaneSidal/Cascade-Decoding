"""Smoke check for optional Torch logical-support pooling."""

import torch

from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_embedding import (
    TorchDetectorEmbedding,
    TorchDetectorEmbeddingConfig,
)
from cascade_decoding.models.torch_pooling import (
    TorchLogicalSupportPooling,
    TorchLogicalSupportPoolingConfig,
)
from cascade_decoding.models.torch_scatter import (
    TorchCheckToDataScatter,
    TorchCheckToDataScatterConfig,
)
from cascade_decoding.models.torch_surface_conv import (
    TorchSurfaceConv3DBackbone,
    TorchSurfaceConv3DBackboneConfig,
)


def _deterministic_pooling_sanity() -> None:
    expected_supports = {
        MemoryBasis.X_MEMORY: lambda distance: tuple(range(distance)),
        MemoryBasis.Z_MEMORY: lambda distance: tuple(
            row * distance for row in range(distance)
        ),
    }
    for distance in (3, 5):
        for memory_basis in (MemoryBasis.X_MEMORY, MemoryBasis.Z_MEMORY):
            geometry = make_rotated_surface_code_geometry(
                distance=distance,
                rounds=distance,
                memory_basis=memory_basis,
            )
            data_hidden = torch.zeros((2, distance + 1, distance * distance, 16))
            support_ids = geometry.logical_supports[0].data_qubit_indices
            data_hidden[:, :, support_ids, :] = 1.0

            pooling = TorchLogicalSupportPooling(
                geometry=geometry,
                config=TorchLogicalSupportPoolingConfig(
                    hidden_dim=16,
                    aggregation="mean",
                ),
            )
            pooled = pooling(data_hidden)

            assert sum(parameter.numel() for parameter in pooling.parameters()) == 0
            assert tuple(pooled.shape) == (2, distance + 1, geometry.num_obs, 16)
            assert pooled.device == data_hidden.device
            assert pooled.dtype == data_hidden.dtype
            assert torch.all(pooled == 1.0)
            assert support_ids == expected_supports[memory_basis](distance)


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
        pooling = TorchLogicalSupportPooling(
            geometry=geometry,
            config=TorchLogicalSupportPoolingConfig(
                hidden_dim=16,
                aggregation="mean",
            ),
        )

        embedded = embedding(detector_lattice)
        conv_hidden = backbone(embedded)
        data_hidden = scatter(conv_hidden)
        pooled = pooling(data_hidden)

        expected_hidden_shape = (2, 16, distance + 1, distance + 1, distance + 1)
        assert tuple(embedded.shape) == expected_hidden_shape
        assert tuple(conv_hidden.shape) == tuple(embedded.shape)
        assert tuple(data_hidden.shape) == (2, distance + 1, distance * distance, 16)
        assert tuple(pooled.shape) == (2, distance + 1, geometry.num_obs, 16)


def main() -> int:
    _deterministic_pooling_sanity()
    _composition_smoke()
    print("torch logical support pooling smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
