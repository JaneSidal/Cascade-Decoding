"""Spacetime factorized Cascade decoder for bivariate-bicycle codes."""

from __future__ import annotations

from dataclasses import dataclass

import torch
from torch import nn

from cascade_decoding.codes.bb.geometry import BivariateBicycleCodeGeometry


@dataclass(frozen=True)
class CascadeBBSpacetimeDecoderConfig:
    """Configuration for the BB detector-history decoder."""

    hidden_dim: int = 64
    num_conv_layers: int = 3
    max_time_slices: int = 16
    num_relation_types: int = 6
    activation: str = "silu"
    readout_hidden_dim: int | None = None


@dataclass(frozen=True)
class BBFactorizedRelationEdges:
    """Flattened BB check-data edges with six A/B term relation ids."""

    check_index: torch.Tensor
    data_index: torch.Tensor
    relation_index: torch.Tensor
    check_degrees: torch.Tensor
    data_degrees: torch.Tensor


def bb_factorized_relation_schema(
    geometry: BivariateBicycleCodeGeometry,
) -> tuple[dict[str, object], ...]:
    """Return the public six-relation schema used by the BB factorized decoder."""

    a_terms = tuple((int(dx), int(dy)) for dx, dy in geometry.a_terms)
    b_terms = tuple((int(dx), int(dy)) for dx, dy in geometry.b_terms)
    entries: list[dict[str, object]] = []
    for relation_id, term in enumerate(a_terms):
        entries.append(
            {
                "relation_id": relation_id,
                "term_family": "A",
                "term": term,
                "used_by": (
                    {
                        "check_basis": "Z",
                        "data_block": "A",
                        "matrix_block": "A",
                        "check_to_data_offset": "negative_term",
                    },
                    {
                        "check_basis": "X",
                        "data_block": "B",
                        "matrix_block": "A^T",
                        "check_to_data_offset": "positive_term",
                    },
                ),
            }
        )
    for term_index, term in enumerate(b_terms):
        entries.append(
            {
                "relation_id": 3 + term_index,
                "term_family": "B",
                "term": term,
                "used_by": (
                    {
                        "check_basis": "Z",
                        "data_block": "B",
                        "matrix_block": "B",
                        "check_to_data_offset": "negative_term",
                    },
                    {
                        "check_basis": "X",
                        "data_block": "A",
                        "matrix_block": "B^T",
                        "check_to_data_offset": "positive_term",
                    },
                ),
            }
        )
    return tuple(entries)


def _site_xy(site_index: int, *, n: int) -> tuple[int, int]:
    return divmod(int(site_index), int(n))


def _relation_lookup(terms: tuple[tuple[int, int], ...], *, m: int, n: int) -> dict[tuple[int, int], int]:
    return {((int(dx) % m), (int(dy) % n)): index for index, (dx, dy) in enumerate(terms)}


def _build_factorized_relation_edges(
    geometry: BivariateBicycleCodeGeometry,
) -> BBFactorizedRelationEdges:
    base = int(geometry.num_base_sites)
    a_terms = tuple((int(dx), int(dy)) for dx, dy in geometry.a_terms)
    b_terms = tuple((int(dx), int(dy)) for dx, dy in geometry.b_terms)
    if len(a_terms) + len(b_terms) != 6:
        raise ValueError("BB spacetime decoder currently expects three A terms and three B terms")

    a_forward = _relation_lookup(a_terms, m=geometry.m, n=geometry.n)
    b_forward = _relation_lookup(b_terms, m=geometry.m, n=geometry.n)
    a_reverse = _relation_lookup(((-dx, -dy) for dx, dy in a_terms), m=geometry.m, n=geometry.n)
    b_reverse = _relation_lookup(((-dx, -dy) for dx, dy in b_terms), m=geometry.m, n=geometry.n)

    check_indices: list[int] = []
    data_indices: list[int] = []
    relation_indices: list[int] = []
    for check_basis, matrix in enumerate((geometry.hz_matrix, geometry.hx_matrix)):
        check_offset = check_basis * base
        for check_site, row in enumerate(matrix):
            check_x, check_y = _site_xy(check_site, n=geometry.n)
            for data_index, value in enumerate(row):
                if not value:
                    continue
                data_site = int(data_index) % base
                data_block = int(data_index) // base
                data_x, data_y = _site_xy(data_site, n=geometry.n)
                offset = ((data_x - check_x) % geometry.m, (data_y - check_y) % geometry.n)
                if check_basis == 0 and data_block == 0:
                    relation = a_reverse[offset]
                elif check_basis == 0 and data_block == 1:
                    relation = 3 + b_reverse[offset]
                elif check_basis == 1 and data_block == 0:
                    relation = 3 + b_forward[offset]
                elif check_basis == 1 and data_block == 1:
                    relation = a_forward[offset]
                else:
                    raise ValueError("BB data block must be A or B")
                check_indices.append(check_offset + check_site)
                data_indices.append(int(data_index))
                relation_indices.append(int(relation))

    check_index = torch.as_tensor(check_indices, dtype=torch.long)
    data_index = torch.as_tensor(data_indices, dtype=torch.long)
    relation_index = torch.as_tensor(relation_indices, dtype=torch.long)
    check_degrees = torch.bincount(
        check_index,
        minlength=int(geometry.num_z_checks + geometry.num_x_checks),
    ).clamp_min(1)
    data_degrees = torch.bincount(data_index, minlength=int(geometry.num_data_qubits)).clamp_min(1)
    return BBFactorizedRelationEdges(
        check_index=check_index,
        data_index=data_index,
        relation_index=relation_index,
        check_degrees=check_degrees,
        data_degrees=data_degrees,
    )


def make_bb_factorized_relation_metadata(
    geometry: BivariateBicycleCodeGeometry,
) -> dict[str, object]:
    """Return serializable metadata for the BB check-data-check update graph."""

    edges = _build_factorized_relation_edges(geometry)
    relation_counts = torch.bincount(
        edges.relation_index,
        minlength=len(geometry.a_terms) + len(geometry.b_terms),
    )
    return {
        "schema_version": "bb_factorized_check_data_check_v0",
        "update_mode": "check_to_data_to_check",
        "edge_source": "H_Z=[A|B], H_X=[B^T|A^T]",
        "relation_axis": "A_terms_then_B_terms",
        "relation_count": int(relation_counts.shape[0]),
        "relation_schema": bb_factorized_relation_schema(geometry),
        "edge_count": int(edges.relation_index.numel()),
        "relation_edge_counts": tuple(int(value) for value in relation_counts.tolist()),
        "check_node_order": ("Z checks", "X checks"),
        "data_node_order": ("A data block", "B data block"),
        "check_degree_min": int(edges.check_degrees.min().item()),
        "check_degree_max": int(edges.check_degrees.max().item()),
        "data_degree_min": int(edges.data_degrees.min().item()),
        "data_degree_max": int(edges.data_degrees.max().item()),
        "temporal_update": "per-check Conv1d over detector_history time axis after spatial update",
        "data_state_policy": "data hidden is recomputed inside each factorized layer",
        "readout_time_aggregation": "mean_over_time",
    }


class BBDetectorHistoryEmbedding(nn.Module):
    """Embed detector-history bits on the BB check torus."""

    def __init__(self, *, geometry: BivariateBicycleCodeGeometry, config: CascadeBBSpacetimeDecoderConfig):
        super().__init__()
        self.geometry = geometry
        self.config = config
        self.bit_embedding = nn.Embedding(2, config.hidden_dim)
        self.check_basis_embedding = nn.Embedding(2, config.hidden_dim)
        self.site_embedding = nn.Embedding(int(geometry.num_base_sites), config.hidden_dim)
        self.time_embedding = nn.Embedding(config.max_time_slices, config.hidden_dim)
        self.activation = nn.SiLU() if config.activation == "silu" else nn.ReLU()

    def forward(self, detector_history: torch.Tensor, detector_mask: torch.Tensor) -> torch.Tensor:
        if detector_history.ndim != 5:
            raise ValueError("detector_history must have shape (B,T,2,m,n)")
        if detector_mask.ndim != 4:
            raise ValueError("detector_mask must have shape (T,2,m,n)")
        batch_size, time_slices, basis_count, m_size, n_size = detector_history.shape
        expected_shape = (2, int(self.geometry.m), int(self.geometry.n))
        if (int(basis_count), int(m_size), int(n_size)) != expected_shape:
            raise ValueError("detector_history BB shape does not match geometry")
        if tuple(detector_mask.shape) != (int(time_slices), *expected_shape):
            raise ValueError("detector_mask shape must match detector_history without batch")
        if int(time_slices) > int(self.config.max_time_slices):
            raise ValueError("detector_history has more time slices than max_time_slices")

        bits = detector_history.long().clamp(0, 1)
        hidden = self.bit_embedding(bits)
        site_ids = torch.arange(
            int(self.geometry.num_base_sites),
            device=detector_history.device,
        ).view(1, 1, 1, int(self.geometry.m), int(self.geometry.n))
        basis_ids = torch.arange(2, device=detector_history.device).view(1, 1, 2, 1, 1)
        time_ids = torch.arange(int(time_slices), device=detector_history.device).view(
            1, int(time_slices), 1, 1, 1
        )
        hidden = hidden + self.site_embedding(site_ids)
        hidden = hidden + self.check_basis_embedding(basis_ids)
        hidden = hidden + self.time_embedding(time_ids)
        mask = detector_mask.to(device=detector_history.device, dtype=hidden.dtype)
        hidden = hidden * mask.view(1, int(time_slices), 2, int(self.geometry.m), int(self.geometry.n), 1)
        return self.activation(hidden).view(
            int(batch_size),
            int(time_slices),
            int(2 * self.geometry.num_base_sites),
            int(self.config.hidden_dim),
        )


class BBFactorizedCheckConvLayer(nn.Module):
    """One BB generalized convolution layer implemented as check-data-check."""

    def __init__(self, *, hidden_dim: int, relation_count: int, activation: str) -> None:
        super().__init__()
        self.check_to_data_weight = nn.Parameter(torch.empty(relation_count, hidden_dim, hidden_dim))
        self.data_to_check_weight = nn.Parameter(torch.empty(relation_count, hidden_dim, hidden_dim))
        nn.init.xavier_uniform_(self.check_to_data_weight)
        nn.init.xavier_uniform_(self.data_to_check_weight)
        self.check_update = nn.Linear(2 * hidden_dim, hidden_dim)
        self.temporal = nn.Conv1d(hidden_dim, hidden_dim, kernel_size=3, padding=1)
        self.check_norm = nn.LayerNorm(hidden_dim)
        self.temporal_norm = nn.LayerNorm(hidden_dim)
        self.activation = nn.SiLU() if activation == "silu" else nn.ReLU()

    @staticmethod
    def _relation_linear(
        source_hidden: torch.Tensor,
        relation_index: torch.Tensor,
        weights: torch.Tensor,
    ) -> torch.Tensor:
        edge_weights = weights[relation_index.long()]
        return torch.einsum("bteh,eho->bteo", source_hidden, edge_weights)

    def forward(
        self,
        check_hidden: torch.Tensor,
        *,
        edge_check_index: torch.Tensor,
        edge_data_index: torch.Tensor,
        edge_relation_index: torch.Tensor,
        check_degrees: torch.Tensor,
        data_degrees: torch.Tensor,
    ) -> torch.Tensor:
        batch_size, time_slices, _, hidden_dim = check_hidden.shape
        num_data = int(data_degrees.shape[0])
        data_messages = self._relation_linear(
            check_hidden[:, :, edge_check_index.long(), :],
            edge_relation_index,
            self.check_to_data_weight,
        )
        data_hidden = torch.zeros(
            (batch_size, time_slices, num_data, hidden_dim),
            device=check_hidden.device,
            dtype=check_hidden.dtype,
        )
        data_hidden.index_add_(2, edge_data_index.long(), data_messages)
        data_hidden = data_hidden / data_degrees.to(check_hidden.device).view(1, 1, -1, 1)

        check_messages = self._relation_linear(
            data_hidden[:, :, edge_data_index.long(), :],
            edge_relation_index,
            self.data_to_check_weight,
        )
        check_aggregated = torch.zeros_like(check_hidden)
        check_aggregated.index_add_(2, edge_check_index.long(), check_messages)
        check_aggregated = check_aggregated / check_degrees.to(check_hidden.device).view(1, 1, -1, 1)
        check_delta = self.activation(self.check_update(torch.cat([check_hidden, check_aggregated], dim=-1)))
        check_hidden = self.check_norm(check_hidden + check_delta)

        temporal_input = check_hidden.permute(0, 2, 3, 1).reshape(
            batch_size * check_hidden.shape[2],
            hidden_dim,
            time_slices,
        )
        temporal_delta = self.temporal(temporal_input).reshape(
            batch_size,
            check_hidden.shape[2],
            hidden_dim,
            time_slices,
        ).permute(0, 3, 1, 2)
        return self.temporal_norm(check_hidden + self.activation(temporal_delta))


class CascadeBBSpacetimeDecoder(nn.Module):
    """BB decoder using detector history and factorized check-data-check convolutions."""

    def __init__(
        self,
        *,
        geometry: BivariateBicycleCodeGeometry,
        num_observables: int,
        config: CascadeBBSpacetimeDecoderConfig,
    ) -> None:
        super().__init__()
        if num_observables <= 0:
            raise ValueError("num_observables must be positive")
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.num_conv_layers <= 0:
            raise ValueError("num_conv_layers must be positive")
        self.geometry = geometry
        self.num_observables = int(num_observables)
        self.config = config
        edges = _build_factorized_relation_edges(geometry)
        self.register_buffer("edge_check_index", edges.check_index, persistent=False)
        self.register_buffer("edge_data_index", edges.data_index, persistent=False)
        self.register_buffer("edge_relation_index", edges.relation_index, persistent=False)
        self.register_buffer("check_degrees", edges.check_degrees, persistent=False)
        self.register_buffer("data_degrees", edges.data_degrees, persistent=False)
        self.embedding = BBDetectorHistoryEmbedding(geometry=geometry, config=config)
        self.conv_layers = nn.ModuleList(
            BBFactorizedCheckConvLayer(
                hidden_dim=config.hidden_dim,
                relation_count=config.num_relation_types,
                activation=config.activation,
            )
            for _ in range(config.num_conv_layers)
        )
        self.readout_check_to_data = nn.Linear(config.hidden_dim, config.hidden_dim)
        self.observable_embedding = nn.Embedding(self.num_observables, config.hidden_dim)
        self.activation = nn.SiLU() if config.activation == "silu" else nn.ReLU()
        readout_hidden_dim = config.readout_hidden_dim or config.hidden_dim
        self.readout = nn.Sequential(
            nn.Linear(5 * config.hidden_dim, readout_hidden_dim),
            self.activation,
            nn.Linear(readout_hidden_dim, 1),
        )

    def _readout_data_hidden(self, check_hidden: torch.Tensor) -> torch.Tensor:
        batch_size, time_slices, _, hidden_dim = check_hidden.shape
        data_messages = self.readout_check_to_data(check_hidden[:, :, self.edge_check_index.long(), :])
        data_hidden = torch.zeros(
            (batch_size, time_slices, int(self.geometry.num_data_qubits), hidden_dim),
            device=check_hidden.device,
            dtype=check_hidden.dtype,
        )
        data_hidden.index_add_(2, self.edge_data_index.long(), data_messages)
        data_hidden = data_hidden / self.data_degrees.to(check_hidden.device).view(1, 1, -1, 1)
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
        data_hidden = self._readout_data_hidden(check_hidden)

        obs_nodes = logical_support_index[0].long()
        support_data_nodes = logical_support_index[1].long()
        support_hidden = data_hidden[:, support_data_nodes, :]
        pooled_mean = torch.zeros(
            (data_hidden.shape[0], self.num_observables, data_hidden.shape[-1]),
            device=data_hidden.device,
            dtype=data_hidden.dtype,
        )
        pooled_mean.index_add_(1, obs_nodes, support_hidden)
        support_counts = torch.bincount(obs_nodes, minlength=self.num_observables).clamp_min(1)
        pooled_mean = pooled_mean / support_counts.to(data_hidden.device).view(1, -1, 1)
        observable_ids = torch.arange(self.num_observables, device=data_hidden.device)
        observable_hidden = self.observable_embedding(observable_ids).unsqueeze(0)
        pooled_attention = torch.zeros_like(pooled_mean)
        scale = float(data_hidden.shape[-1]) ** -0.5
        for obs_index in range(self.num_observables):
            support_mask = obs_nodes == obs_index
            obs_support_hidden = support_hidden[:, support_mask, :]
            obs_query = observable_hidden[:, obs_index : obs_index + 1, :]
            attention_scores = (obs_support_hidden * obs_query).sum(dim=-1) * scale
            attention_weights = torch.softmax(attention_scores, dim=1).unsqueeze(-1)
            pooled_attention[:, obs_index, :] = (attention_weights * obs_support_hidden).sum(dim=1)
        global_check = check_hidden.mean(dim=(1, 2), keepdim=False).unsqueeze(1).expand_as(pooled_mean)
        global_data = data_hidden.mean(dim=1, keepdim=True).expand_as(pooled_mean)
        readout_features = torch.cat(
            [
                pooled_mean,
                pooled_attention,
                observable_hidden.expand_as(pooled_mean),
                global_check,
                global_data,
            ],
            dim=-1,
        )
        return self.readout(readout_features).squeeze(-1)


__all__ = [
    "CascadeBBSpacetimeDecoder",
    "CascadeBBSpacetimeDecoderConfig",
    "bb_factorized_relation_schema",
    "make_bb_factorized_relation_metadata",
]
