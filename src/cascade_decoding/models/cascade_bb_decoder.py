"""Tanner-graph Cascade decoder for bivariate-bicycle codes."""

from __future__ import annotations

from dataclasses import dataclass

import torch
from torch import nn


@dataclass(frozen=True)
class CascadeBBDecoderConfig:
    """Configuration for the minimal BB Tanner-graph decoder."""

    hidden_dim: int = 64
    num_message_passing_layers: int = 3
    input_dim: int = 3
    edge_basis_count: int = 2
    activation: str = "silu"
    readout_hidden_dim: int | None = None


class CascadeBBDecoder(nn.Module):
    """Message-pass from BB check nodes to data nodes and read out observables."""

    def __init__(
        self,
        *,
        num_check_nodes: int,
        num_data_nodes: int,
        num_observables: int,
        config: CascadeBBDecoderConfig,
    ) -> None:
        super().__init__()
        if num_check_nodes <= 0:
            raise ValueError("num_check_nodes must be positive")
        if num_data_nodes <= 0:
            raise ValueError("num_data_nodes must be positive")
        if num_observables <= 0:
            raise ValueError("num_observables must be positive")
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.num_message_passing_layers <= 0:
            raise ValueError("num_message_passing_layers must be positive")

        self.num_check_nodes = int(num_check_nodes)
        self.num_data_nodes = int(num_data_nodes)
        self.num_observables = int(num_observables)
        self.config = config
        self.check_embedding = nn.Linear(config.input_dim, config.hidden_dim)
        self.data_embedding = nn.Linear(1, config.hidden_dim)
        self.check_node_embedding = nn.Embedding(self.num_check_nodes, config.hidden_dim)
        self.data_node_embedding = nn.Embedding(self.num_data_nodes, config.hidden_dim)
        self.check_family_embedding = nn.Embedding(2, config.hidden_dim)
        self.observable_embedding = nn.Embedding(self.num_observables, config.hidden_dim)
        self.edge_basis_embedding = nn.Embedding(config.edge_basis_count, config.hidden_dim)
        self.check_to_data_layers = nn.ModuleList(
            nn.Linear(config.hidden_dim, config.hidden_dim)
            for _ in range(config.num_message_passing_layers)
        )
        self.data_update_layers = nn.ModuleList(
            nn.Linear(2 * config.hidden_dim, config.hidden_dim)
            for _ in range(config.num_message_passing_layers)
        )
        self.data_to_check_layers = nn.ModuleList(
            nn.Linear(config.hidden_dim, config.hidden_dim)
            for _ in range(config.num_message_passing_layers)
        )
        self.check_update_layers = nn.ModuleList(
            nn.Linear(2 * config.hidden_dim, config.hidden_dim)
            for _ in range(config.num_message_passing_layers)
        )
        self.data_norm_layers = nn.ModuleList(
            nn.LayerNorm(config.hidden_dim)
            for _ in range(config.num_message_passing_layers)
        )
        self.check_norm_layers = nn.ModuleList(
            nn.LayerNorm(config.hidden_dim)
            for _ in range(config.num_message_passing_layers)
        )
        self.activation = nn.SiLU() if config.activation == "silu" else nn.ReLU()
        readout_hidden_dim = config.readout_hidden_dim or config.hidden_dim
        self.readout = nn.Sequential(
            nn.Linear(5 * config.hidden_dim, readout_hidden_dim),
            self.activation,
            nn.Linear(readout_hidden_dim, 1),
        )

    def forward(
        self,
        *,
        check_features: torch.Tensor,
        data_features: torch.Tensor,
        edge_index: torch.Tensor,
        edge_basis: torch.Tensor,
        logical_support_index: torch.Tensor,
    ) -> torch.Tensor:
        """Return observable logits with shape ``(batch, num_observables)``."""

        if check_features.ndim != 3:
            raise ValueError("check_features must have shape (B, C, F)")
        if data_features.ndim != 3:
            raise ValueError("data_features must have shape (B, D, F)")
        if int(check_features.shape[1]) != self.num_check_nodes:
            raise ValueError("check_features node count mismatch")
        if int(data_features.shape[1]) != self.num_data_nodes:
            raise ValueError("data_features node count mismatch")
        if tuple(edge_index.shape)[0] != 2:
            raise ValueError("edge_index must have shape (2, E)")
        if tuple(logical_support_index.shape)[0] != 2:
            raise ValueError("logical_support_index must have shape (2, S)")

        check_node_ids = torch.arange(self.num_check_nodes, device=check_features.device)
        data_node_ids = torch.arange(self.num_data_nodes, device=data_features.device)
        half_checks = max(1, self.num_check_nodes // 2)
        check_family_ids = (check_node_ids >= half_checks).long().clamp(max=1)
        check_hidden = self.activation(
            self.check_embedding(check_features)
            + self.check_node_embedding(check_node_ids).unsqueeze(0)
            + self.check_family_embedding(check_family_ids).unsqueeze(0)
        )
        data_hidden = self.activation(
            self.data_embedding(data_features) + self.data_node_embedding(data_node_ids).unsqueeze(0)
        )
        check_nodes = edge_index[0].long()
        data_nodes = edge_index[1].long()
        edge_basis = edge_basis.long()
        data_degrees = torch.bincount(data_nodes, minlength=self.num_data_nodes).clamp_min(1)
        check_degrees = torch.bincount(check_nodes, minlength=self.num_check_nodes).clamp_min(1)
        edge_basis_hidden = self.edge_basis_embedding(edge_basis).unsqueeze(0)
        for check_to_data, data_update, data_to_check, check_update, data_norm, check_norm in zip(
            self.check_to_data_layers,
            self.data_update_layers,
            self.data_to_check_layers,
            self.check_update_layers,
            self.data_norm_layers,
            self.check_norm_layers,
        ):
            data_messages = check_to_data(check_hidden[:, check_nodes, :]) + edge_basis_hidden
            data_aggregated = torch.zeros_like(data_hidden)
            data_aggregated.index_add_(1, data_nodes, data_messages)
            data_aggregated = data_aggregated / data_degrees.to(data_hidden.device).view(1, -1, 1)
            data_delta = self.activation(data_update(torch.cat([data_hidden, data_aggregated], dim=-1)))
            data_hidden = data_norm(data_hidden + data_delta)

            check_messages = data_to_check(data_hidden[:, data_nodes, :]) + edge_basis_hidden
            check_aggregated = torch.zeros_like(check_hidden)
            check_aggregated.index_add_(1, check_nodes, check_messages)
            check_aggregated = check_aggregated / check_degrees.to(check_hidden.device).view(1, -1, 1)
            check_delta = self.activation(check_update(torch.cat([check_hidden, check_aggregated], dim=-1)))
            check_hidden = check_norm(check_hidden + check_delta)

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
        global_check = check_hidden.mean(dim=1, keepdim=True).expand_as(pooled_mean)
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
    "CascadeBBDecoder",
    "CascadeBBDecoderConfig",
]
