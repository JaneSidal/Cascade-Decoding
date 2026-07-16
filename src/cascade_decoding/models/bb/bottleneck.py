"""BB bottleneck joint-spacetime convolution."""

import torch
from torch import nn
from cascade_decoding.models.bb.relations import BB_CHECK_TO_DATA_TEMPORAL_OFFSETS, BB_DATA_TO_CHECK_TEMPORAL_OFFSETS
from cascade_decoding.models.bb.triton import triton_spacetime_relation_scatter

class BBBottleneckConvLayer(nn.Module):
    """Pre-activation H->H/b->H factorized residual block."""

    def __init__(
        self,
        *,
        hidden_dim: int,
        relation_count: int,
        activation: str,
        bottleneck_ratio: int,
        num_layers: int,
        convolution_backend: str,
    ) -> None:
        super().__init__()
        if bottleneck_ratio <= 0 or hidden_dim % bottleneck_ratio != 0:
            raise ValueError("hidden_dim must be divisible by bottleneck_ratio")
        if convolution_backend not in ("pytorch", "triton"):
            raise ValueError("convolution_backend must be pytorch or triton")
        bottleneck_dim = hidden_dim // bottleneck_ratio
        self.hidden_dim = int(hidden_dim)
        self.bottleneck_dim = int(bottleneck_dim)
        self.convolution_backend = convolution_backend
        self.residual_scale = float(2 * num_layers) ** -0.5
        self.input_norm = nn.BatchNorm1d(hidden_dim)
        self.project_down = nn.Linear(hidden_dim, bottleneck_dim)
        self.spatial_norm = nn.BatchNorm1d(bottleneck_dim)
        self.check_to_data_weight = nn.Parameter(
            torch.empty(2 * relation_count, bottleneck_dim, bottleneck_dim)
        )
        self.data_to_check_weight = nn.Parameter(
            torch.empty(2 * relation_count, bottleneck_dim, bottleneck_dim)
        )
        self.self_weight = nn.Parameter(torch.empty(bottleneck_dim, bottleneck_dim))
        nn.init.xavier_uniform_(self.check_to_data_weight)
        nn.init.xavier_uniform_(self.data_to_check_weight)
        nn.init.xavier_uniform_(self.self_weight)
        self.output_norm = nn.BatchNorm1d(bottleneck_dim)
        self.project_up = nn.Linear(bottleneck_dim, hidden_dim)
        self.activation = nn.SiLU() if activation == "silu" else nn.ReLU()

    @staticmethod
    def _batch_norm(hidden: torch.Tensor, norm: nn.BatchNorm1d) -> torch.Tensor:
        shape = hidden.shape
        flat = hidden.reshape(-1, shape[-1])
        return norm(flat).view(shape)

    @staticmethod
    def _relation_scatter(
        source_edges: torch.Tensor,
        *,
        relation_index: torch.Tensor,
        destination_index: torch.Tensor,
        weights: torch.Tensor,
        destination_count: int,
    ) -> torch.Tensor:
        batch_size, time_slices, edge_count, hidden_dim = source_edges.shape
        flat_source = source_edges.reshape(batch_size * time_slices, edge_count, hidden_dim)
        edge_weights = weights[relation_index.long()]
        messages = torch.einsum("neh,eho->neo", flat_source, edge_weights)
        flat_output = torch.zeros(
            (flat_source.shape[0], destination_count, weights.shape[-1]),
            device=source_edges.device,
            dtype=messages.dtype,
        )
        flat_output.index_add_(1, destination_index.long(), messages)
        return flat_output.view(batch_size, time_slices, destination_count, hidden_dim)

    @staticmethod
    def _shift_source_time(source: torch.Tensor, temporal_offset: int) -> torch.Tensor:
        """Return source[t + offset] with zero padding at history boundaries."""

        if temporal_offset == 0:
            return source
        time_slices = int(source.shape[1])
        offset = int(temporal_offset)
        if abs(offset) >= time_slices:
            return torch.zeros_like(source)
        padding_shape = (source.shape[0], abs(offset), *source.shape[2:])
        padding = source.new_zeros(padding_shape)
        if offset > 0:
            return torch.cat((source[:, offset:], padding), dim=1)
        return torch.cat((padding, source[:, : time_slices + offset]), dim=1)

    def _spacetime_relation_scatter(
        self,
        source: torch.Tensor,
        *,
        source_index: torch.Tensor,
        temporal_offsets: tuple[int, int],
        relation_index: torch.Tensor,
        destination_index: torch.Tensor,
        weights: torch.Tensor,
        destination_count: int,
    ) -> torch.Tensor:
        if self.convolution_backend == "triton":
            offsets = torch.as_tensor(
                temporal_offsets, device=source.device, dtype=torch.int32
            )
            return triton_spacetime_relation_scatter(
                source,
                source_index,
                relation_index,
                destination_index,
                offsets,
                weights,
                destination_count,
            )
        spatial_relation_count = int(weights.shape[0]) // len(temporal_offsets)
        if int(weights.shape[0]) != len(temporal_offsets) * spatial_relation_count:
            raise ValueError("weights must contain one spatial bank per temporal offset")
        output = None
        for temporal_slot, temporal_offset in enumerate(temporal_offsets):
            shifted = self._shift_source_time(source, temporal_offset)
            weight_bank = weights[
                temporal_slot * spatial_relation_count : (temporal_slot + 1)
                * spatial_relation_count
            ]
            contribution = self._relation_scatter(
                shifted[:, :, source_index.long(), :],
                relation_index=relation_index,
                destination_index=destination_index,
                weights=weight_bank,
                destination_count=destination_count,
            )
            output = contribution if output is None else output + contribution
        if output is None:
            raise ValueError("temporal_offsets must not be empty")
        return output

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
        residual = check_hidden
        reduced = self.project_down(
            self.activation(self._batch_norm(check_hidden, self.input_norm))
        )
        reduced = self.activation(self._batch_norm(reduced, self.spatial_norm))
        data_hidden = self._spacetime_relation_scatter(
            reduced,
            source_index=edge_check_index,
            temporal_offsets=BB_CHECK_TO_DATA_TEMPORAL_OFFSETS,
            relation_index=edge_relation_index,
            destination_index=edge_data_index,
            weights=self.check_to_data_weight,
            destination_count=int(data_degrees.shape[0]),
        )
        check_update = self._spacetime_relation_scatter(
            data_hidden,
            source_index=edge_data_index,
            temporal_offsets=BB_DATA_TO_CHECK_TEMPORAL_OFFSETS,
            relation_index=edge_relation_index,
            destination_index=edge_check_index,
            weights=self.data_to_check_weight,
            destination_count=int(check_degrees.shape[0]),
        )
        check_update = check_update + torch.einsum(
            "btch,ho->btco", reduced, self.self_weight
        )
        restored = self.project_up(
            self.activation(self._batch_norm(check_update, self.output_norm))
        )
        return residual + restored.to(dtype=residual.dtype) * self.residual_scale

__all__ = ["BBBottleneckConvLayer"]
