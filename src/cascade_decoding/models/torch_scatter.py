"""Optional PyTorch check-to-data scatter module."""

from dataclasses import dataclass

import torch
from torch import nn

from cascade_decoding.geometry import SurfaceCodeGeometry


@dataclass(frozen=True)
class TorchCheckToDataScatterConfig:
    """Configuration for check-to-data scatter."""

    hidden_dim: int
    aggregation: str = "mean"


class TorchCheckToDataScatter(nn.Module):
    """Scatter check-lattice hidden features to data-qubit hidden features."""

    geometry: SurfaceCodeGeometry
    config: TorchCheckToDataScatterConfig

    def __init__(
        self,
        *,
        geometry: SurfaceCodeGeometry,
        config: TorchCheckToDataScatterConfig,
    ) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if config.aggregation not in {"mean", "sum"}:
            raise ValueError('aggregation must be "mean" or "sum"')
        if geometry.num_data_qubits <= 0:
            raise ValueError("geometry num_data_qubits must be positive")
        if geometry.check_coords is None:
            raise ValueError("geometry check_coords must be populated")
        if geometry.check_to_data_map is None:
            raise ValueError("geometry check_to_data_map must be populated")
        if len(geometry.check_coords) != len(geometry.check_to_data_map):
            raise ValueError("check_coords and check_to_data_map lengths must match")

        for data_ids in geometry.check_to_data_map:
            if len(data_ids) not in (2, 4):
                raise ValueError("check-to-data degree must be 2 or 4")
            for data_id in data_ids:
                if not 0 <= data_id < geometry.num_data_qubits:
                    raise ValueError("check_to_data_map contains invalid data id")

        self.geometry = geometry
        self.config = config

    def forward(self, hidden: torch.Tensor) -> torch.Tensor:
        """Scatter ``(B, H, R, Sx, Sy)`` hidden features to ``(B, R, D, H)``."""

        if not isinstance(hidden, torch.Tensor):
            raise TypeError("hidden must be a torch.Tensor")
        if hidden.ndim != 5:
            raise ValueError("hidden must have rank 5")
        if any(dim <= 0 for dim in hidden.shape):
            raise ValueError("hidden dimensions must be positive")
        if int(hidden.shape[1]) != self.config.hidden_dim:
            raise ValueError("hidden channel dimension must equal hidden_dim")
        if tuple(int(dim) for dim in hidden.shape[2:]) != self.geometry.detector_lattice_shape:
            raise ValueError("hidden spatial-temporal shape must match geometry")

        per_data_contribs: list[list[torch.Tensor]] = [
            [] for _ in range(self.geometry.num_data_qubits)
        ]
        for check_coord, data_ids in zip(
            self.geometry.check_coords,
            self.geometry.check_to_data_map,
            strict=True,
        ):
            cx_coord, cy_coord = check_coord
            ix_coord = cx_coord // 2
            iy_coord = cy_coord // 2
            message = hidden[:, :, :, ix_coord, iy_coord].permute(0, 2, 1).contiguous()
            for data_id in data_ids:
                per_data_contribs[data_id].append(message)

        data_outputs = []
        for data_id, contribs in enumerate(per_data_contribs):
            if not contribs:
                raise ValueError(f"data qubit {data_id} has no check contributions")
            stacked = torch.stack(contribs, dim=0)
            if self.config.aggregation == "mean":
                data_outputs.append(stacked.mean(dim=0))
            elif self.config.aggregation == "sum":
                data_outputs.append(stacked.sum(dim=0))
            else:
                raise AssertionError("unreachable")

        return torch.stack(data_outputs, dim=2).contiguous()


__all__ = [
    "TorchCheckToDataScatterConfig",
    "TorchCheckToDataScatter",
]
