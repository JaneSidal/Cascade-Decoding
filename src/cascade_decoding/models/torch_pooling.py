"""Optional PyTorch logical-support pooling module."""

from dataclasses import dataclass

import torch
from torch import nn

from cascade_decoding.geometry import SurfaceCodeGeometry


@dataclass(frozen=True)
class TorchLogicalSupportPoolingConfig:
    """Configuration for logical-support pooling."""

    hidden_dim: int
    aggregation: str = "mean"


class TorchLogicalSupportPooling(nn.Module):
    """Pool data-qubit hidden features over logical observable supports."""

    geometry: SurfaceCodeGeometry
    config: TorchLogicalSupportPoolingConfig

    def __init__(
        self,
        *,
        geometry: SurfaceCodeGeometry,
        config: TorchLogicalSupportPoolingConfig,
    ) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.aggregation not in {"mean", "sum"}:
            raise ValueError('aggregation must be "mean" or "sum"')
        if geometry.num_data_qubits <= 0:
            raise ValueError("geometry num_data_qubits must be positive")
        if geometry.num_obs <= 0:
            raise ValueError("geometry num_obs must be positive")
        if not geometry.logical_supports:
            raise ValueError("geometry logical_supports must be populated")
        if len(geometry.logical_supports) != geometry.num_obs:
            raise ValueError("logical_supports length must equal num_obs")

        seen_obs_ids = set()
        for support in geometry.logical_supports:
            if not 0 <= support.obs_id < geometry.num_obs:
                raise ValueError("logical support obs_id is out of range")
            if support.obs_id in seen_obs_ids:
                raise ValueError("logical support obs_id values must be unique")
            seen_obs_ids.add(support.obs_id)
            if not support.data_qubit_indices:
                raise ValueError("logical support data_qubit_indices must be non-empty")
            for data_id in support.data_qubit_indices:
                if not 0 <= data_id < geometry.num_data_qubits:
                    raise ValueError("logical support contains invalid data id")

        self.geometry = geometry
        self.config = config

    def forward(self, data_hidden: torch.Tensor) -> torch.Tensor:
        """Pool ``(B, R, D, H)`` data features into ``(B, R, num_obs, H)``."""

        if not isinstance(data_hidden, torch.Tensor):
            raise TypeError("data_hidden must be a torch.Tensor")
        if data_hidden.ndim != 4:
            raise ValueError("data_hidden must have rank 4")
        if any(dim <= 0 for dim in data_hidden.shape):
            raise ValueError("data_hidden dimensions must be positive")
        if int(data_hidden.shape[2]) != self.geometry.num_data_qubits:
            raise ValueError("data_hidden data dimension must equal num_data_qubits")
        if int(data_hidden.shape[3]) != self.config.hidden_dim:
            raise ValueError("data_hidden hidden dimension must equal hidden_dim")

        pooled = []
        for support in sorted(self.geometry.logical_supports, key=lambda item: item.obs_id):
            support_hidden = data_hidden[:, :, tuple(support.data_qubit_indices), :]
            if self.config.aggregation == "mean":
                pooled.append(support_hidden.mean(dim=2))
            elif self.config.aggregation == "sum":
                pooled.append(support_hidden.sum(dim=2))
            else:
                raise AssertionError("unreachable")

        return torch.stack(pooled, dim=2).contiguous()


__all__ = [
    "TorchLogicalSupportPoolingConfig",
    "TorchLogicalSupportPooling",
]
