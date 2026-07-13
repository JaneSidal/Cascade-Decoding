"""Cascade-style observable readout for surface-code detector features."""

from dataclasses import dataclass

import torch
from torch import nn

from cascade_decoding.codes.common.types import SurfaceCodeGeometry


@dataclass(frozen=True)
class ReadoutConfig:
    """Configuration for learned time-space readout and logical projection."""

    hidden_dim: int
    rounds: int
    conv_kernel_size: int = 3
    check_to_data_aggregation: str = "mean"
    logical_support_aggregation: str = "mean"
    mlp_hidden_dim: int | None = None


class Readout(nn.Module):
    """Collapse spacetime features, scatter to data qubits, and emit logits."""

    geometry: SurfaceCodeGeometry
    config: ReadoutConfig

    def __init__(self, *, geometry: SurfaceCodeGeometry, config: ReadoutConfig) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.rounds <= 0:
            raise ValueError("rounds must be positive")
        if config.conv_kernel_size <= 0 or config.conv_kernel_size % 2 == 0:
            raise ValueError("conv_kernel_size must be a positive odd integer")
        if config.check_to_data_aggregation not in {"mean", "sum"}:
            raise ValueError('check_to_data_aggregation must be "mean" or "sum"')
        if config.logical_support_aggregation not in {"mean", "sum"}:
            raise ValueError('logical_support_aggregation must be "mean" or "sum"')
        if geometry.num_obs <= 0:
            raise ValueError("geometry num_obs must be positive")
        if geometry.num_data_qubits <= 0:
            raise ValueError("geometry num_data_qubits must be positive")
        if geometry.check_coords is None:
            raise ValueError("geometry check_coords must be populated")
        if geometry.check_to_data_map is None:
            raise ValueError("geometry check_to_data_map must be populated")
        if len(geometry.check_coords) != len(geometry.check_to_data_map):
            raise ValueError("check_coords and check_to_data_map lengths must match")
        if not geometry.logical_supports:
            raise ValueError("geometry logical_supports must be populated")
        if len(geometry.logical_supports) != geometry.num_obs:
            raise ValueError("logical_supports length must equal num_obs")

        self.geometry = geometry
        self.config = config
        spatial_padding = config.conv_kernel_size // 2
        self.pre_norm = nn.BatchNorm3d(config.hidden_dim)
        self.activation = nn.SiLU()
        self.time_space_conv = nn.Conv3d(
            config.hidden_dim,
            config.hidden_dim,
            kernel_size=(config.rounds, config.conv_kernel_size, config.conv_kernel_size),
            padding=(0, spatial_padding, spatial_padding),
            padding_mode="zeros",
            bias=False,
        )

        check_x = []
        check_y = []
        check_to_data = torch.zeros(
            len(geometry.check_coords),
            geometry.num_data_qubits,
            dtype=torch.float32,
        )
        for check_id, (check_coord, data_ids) in enumerate(
            zip(geometry.check_coords, geometry.check_to_data_map, strict=True)
        ):
            cx_coord, cy_coord = check_coord
            check_x.append(cx_coord // 2)
            check_y.append(cy_coord // 2)
            if len(data_ids) not in (2, 4):
                raise ValueError("check-to-data degree must be 2 or 4")
            for data_id in data_ids:
                if not 0 <= data_id < geometry.num_data_qubits:
                    raise ValueError("check_to_data_map contains invalid data id")
                check_to_data[check_id, int(data_id)] = 1.0
        data_degree = check_to_data.sum(dim=0, keepdim=True).clamp_min(1.0)
        if config.check_to_data_aggregation == "mean":
            check_to_data = check_to_data / data_degree

        logical_weights = torch.zeros(
            geometry.num_obs,
            geometry.num_data_qubits,
            dtype=torch.float32,
        )
        seen_obs_ids = set()
        for support in sorted(geometry.logical_supports, key=lambda item: item.obs_id):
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
                logical_weights[int(support.obs_id), int(data_id)] = 1.0
        support_size = logical_weights.sum(dim=1, keepdim=True).clamp_min(1.0)
        if config.logical_support_aggregation == "mean":
            logical_weights = logical_weights / support_size

        self.register_buffer("check_x", torch.tensor(check_x, dtype=torch.long))
        self.register_buffer("check_y", torch.tensor(check_y, dtype=torch.long))
        self.register_buffer("check_to_data_weights", check_to_data)
        self.register_buffer("logical_pool_weights", logical_weights)

        mlp_hidden_dim = int(config.mlp_hidden_dim or 2 * config.hidden_dim)
        if mlp_hidden_dim <= 0:
            raise ValueError("mlp_hidden_dim must be positive")
        self.head = nn.Sequential(
            nn.Linear(config.hidden_dim, mlp_hidden_dim),
            nn.SiLU(),
            nn.Linear(mlp_hidden_dim, 1),
        )

    def forward(self, hidden: torch.Tensor) -> torch.Tensor:
        """Return logits with shape ``(B, num_obs)`` from ``(B, H, R, Sx, Sy)``."""

        if not isinstance(hidden, torch.Tensor):
            raise TypeError("hidden must be a torch.Tensor")
        if hidden.ndim != 5:
            raise ValueError("hidden must have rank 5")
        if any(dim <= 0 for dim in hidden.shape):
            raise ValueError("hidden dimensions must be positive")
        if int(hidden.shape[1]) != self.config.hidden_dim:
            raise ValueError("hidden channel dimension must equal hidden_dim")
        if int(hidden.shape[2]) != self.config.rounds:
            raise ValueError("hidden temporal dimension must match configured rounds")
        if tuple(int(dim) for dim in hidden.shape[2:]) != self.geometry.detector_lattice_shape:
            raise ValueError("hidden spatial-temporal shape must match geometry")

        collapsed = self.time_space_conv(self.activation(self.pre_norm(hidden)))
        check_hidden = collapsed[:, :, :, self.check_x, self.check_y].permute(0, 2, 3, 1).contiguous()
        data_hidden = torch.einsum("btch,cd->btdh", check_hidden, self.check_to_data_weights)
        pooled = torch.einsum("btdh,od->btoh", data_hidden, self.logical_pool_weights)
        obs_hidden = pooled.squeeze(1)
        return self.head(obs_hidden).squeeze(-1)


__all__ = [
    "ReadoutConfig",
    "Readout",
]
