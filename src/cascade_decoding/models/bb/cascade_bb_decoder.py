"""Cascade decoder for bivariate-bicycle codes."""

import importlib
import torch
from torch import nn
from cascade_decoding.codes.bb.geometry import BivariateBicycleCodeGeometry
from cascade_decoding.models.bb.bottleneck import BBBottleneckConvLayer
from cascade_decoding.models.bb.config import CascadeBBDecoderConfig
from cascade_decoding.models.bb.embedding import BBDetectorHistoryEmbedding
from cascade_decoding.models.bb.readout import logical_support_mean, scatter_checks_to_data
from cascade_decoding.models.bb.relations import _build_factorized_relation_edges, bb_factorized_relation_schema, make_bb_factorized_relation_metadata

class CascadeBBDecoder(nn.Module):
    """BB decoder using detector history and factorized check-data-check convolutions."""

    def __init__(
        self,
        *,
        geometry: BivariateBicycleCodeGeometry,
        num_observables: int,
        config: CascadeBBDecoderConfig,
    ) -> None:
        super().__init__()
        if num_observables <= 0:
            raise ValueError("num_observables must be positive")
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.num_conv_layers <= 0:
            raise ValueError("num_conv_layers must be positive")
        if config.parameterization not in ("standard", "mup"):
            raise ValueError("parameterization must be standard or mup")
        self.geometry = geometry
        self.num_observables = int(num_observables)
        self.config = config
        edges = _build_factorized_relation_edges(geometry)
        self.register_buffer("edge_check_index", edges.check_index, persistent=False)
        self.register_buffer("edge_data_index", edges.data_index, persistent=False)
        self.register_buffer("edge_relation_index", edges.relation_index, persistent=False)
        final_relation_index = (
            (edges.check_index // int(geometry.num_base_sites)) * 2
            + (edges.data_index // int(geometry.num_base_sites))
        ) * 3 + (edges.relation_index % 3)
        self.register_buffer(
            "readout_relation_index", final_relation_index, persistent=False
        )
        self.register_buffer("check_degrees", edges.check_degrees, persistent=False)
        self.register_buffer("data_degrees", edges.data_degrees, persistent=False)
        self.embedding = BBDetectorHistoryEmbedding(geometry=geometry, config=config)
        self.conv_layers = nn.ModuleList(
            BBBottleneckConvLayer(
                hidden_dim=config.hidden_dim,
                relation_count=config.num_relation_types,
                activation=config.activation,
                bottleneck_ratio=config.bottleneck_ratio,
                num_layers=config.num_conv_layers,
                convolution_backend=config.convolution_backend,
            )
            for _ in range(config.num_conv_layers)
        )
        self.readout_check_to_data_weight = nn.Parameter(
            torch.empty(12, config.hidden_dim, config.hidden_dim)
        )
        nn.init.xavier_uniform_(self.readout_check_to_data_weight)
        self.activation = nn.SiLU() if config.activation == "silu" else nn.ReLU()
        if config.parameterization == "mup":
            try:
                mup = importlib.import_module("mup")
            except ImportError as error:
                raise RuntimeError(
                    "MuP parameterization requested but the optional mup package is unavailable"
                ) from error
            output_projection = mup.MuReadout(2 * config.hidden_dim, 1)
        else:
            output_projection = nn.Linear(2 * config.hidden_dim, 1)
        self.readout = nn.Sequential(
            nn.Linear(config.hidden_dim, 2 * config.hidden_dim),
            self.activation,
            output_projection,
        )

    def _readout_data_hidden(self, check_hidden: torch.Tensor) -> torch.Tensor:
        batch_size, time_slices, _, hidden_dim = check_hidden.shape
        edge_hidden = check_hidden[:, :, self.edge_check_index.long(), :]
        edge_weights = self.readout_check_to_data_weight[
            self.readout_relation_index.long()
        ]
        data_messages = torch.einsum("bteh,eho->bteo", edge_hidden, edge_weights)
        data_hidden = torch.zeros(
            (batch_size, time_slices, int(self.geometry.num_data_qubits), hidden_dim),
            device=check_hidden.device,
            dtype=data_messages.dtype,
        )
        data_hidden.index_add_(2, self.edge_data_index.long(), data_messages)
        return data_hidden.mean(dim=1)

    def forward(
        self,
        *,
        detector_history: torch.Tensor,
        detector_mask: torch.Tensor,
        logical_support_index: torch.Tensor,
    ) -> torch.Tensor:
        if tuple(logical_support_index.shape)[0] != 2:
            raise ValueError("logical_support_index must have shape (2, S)")
        check_hidden = self.embedding(detector_history.float(), detector_mask)
        for layer in self.conv_layers:
            check_hidden = layer(
                check_hidden,
                edge_check_index=self.edge_check_index,
                edge_data_index=self.edge_data_index,
                edge_relation_index=self.edge_relation_index,
                check_degrees=self.check_degrees,
                data_degrees=self.data_degrees,
            )
        data_hidden = scatter_checks_to_data(
            check_hidden,
            edge_check_index=self.edge_check_index,
            edge_data_index=self.edge_data_index,
            relation_index=self.readout_relation_index,
            weights=self.readout_check_to_data_weight,
            num_data_qubits=int(self.geometry.num_data_qubits),
        )
        pooled_mean = logical_support_mean(
            data_hidden,
            logical_support_index=logical_support_index,
            num_observables=self.num_observables,
        )
        return self.readout(pooled_mean).squeeze(-1)

__all__ = ["CascadeBBDecoder", "CascadeBBDecoderConfig", "bb_factorized_relation_schema", "make_bb_factorized_relation_metadata"]
