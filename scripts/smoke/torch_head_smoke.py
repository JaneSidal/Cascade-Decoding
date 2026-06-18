"""Smoke check for optional Torch observable head."""

import torch

from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_embedding import (
    TorchDetectorEmbedding,
    TorchDetectorEmbeddingConfig,
)
from cascade_decoding.models.torch_head import (
    TorchObservableHead,
    TorchObservableHeadConfig,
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


def _direct_head_sanity() -> None:
    for temporal_aggregation in ("last", "mean"):
        pooled = torch.zeros((2, 4, 1, 16), dtype=torch.float32)
        head = TorchObservableHead(
            TorchObservableHeadConfig(
                hidden_dim=16,
                temporal_aggregation=temporal_aggregation,
            )
        )
        logits = head(pooled)

        assert tuple(logits.shape) == (2, 1)
        assert logits.device == pooled.device
        assert logits.dtype == pooled.dtype
        assert any(parameter.requires_grad for parameter in head.parameters())
        assert sum(parameter.numel() for parameter in head.parameters()) == 16 + 1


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
        head = TorchObservableHead(
            TorchObservableHeadConfig(
                hidden_dim=16,
                temporal_aggregation="last",
            )
        )

        embedded = embedding(detector_lattice)
        conv_hidden = backbone(embedded)
        data_hidden = scatter(conv_hidden)
        pooled = pooling(data_hidden)
        logits = head(pooled)

        expected_hidden_shape = (2, 16, distance + 1, distance + 1, distance + 1)
        assert tuple(embedded.shape) == expected_hidden_shape
        assert tuple(conv_hidden.shape) == tuple(embedded.shape)
        assert tuple(data_hidden.shape) == (2, distance + 1, distance * distance, 16)
        assert tuple(pooled.shape) == (2, distance + 1, geometry.num_obs, 16)
        assert tuple(logits.shape) == (2, geometry.num_obs)


def main() -> int:
    _direct_head_sanity()
    _composition_smoke()
    print("torch observable head smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
