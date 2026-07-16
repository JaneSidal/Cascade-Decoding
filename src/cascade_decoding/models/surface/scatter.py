"""Surface check-to-data scatter module."""

from dataclasses import dataclass

import torch
from torch import nn

from cascade_decoding.geometry import SurfaceCodeGeometry


@dataclass(frozen=True)
class ScatterConfig:
    """Configuration for check-to-data scatter."""

    hidden_dim: int


class Scatter(nn.Module):
    """Learned relation-weighted check-to-data Surface convolution."""

    RELATIONS = (
        (-1, -1),
        (-1, +1),
        (+1, -1),
        (+1, +1),
    )

    geometry: SurfaceCodeGeometry
    config: ScatterConfig

    def __init__(
        self,
        *,
        geometry: SurfaceCodeGeometry,
        config: ScatterConfig,
    ) -> None:
        super().__init__()
        if config.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if geometry.num_data_qubits <= 0:
            raise ValueError("geometry num_data_qubits must be positive")
        if geometry.check_coords is None:
            raise ValueError("geometry check_coords must be populated")
        if geometry.check_to_data_map is None:
            raise ValueError("geometry check_to_data_map must be populated")
        if geometry.check_to_data_relations is None:
            raise ValueError("geometry check_to_data_relations must be populated")
        if len(geometry.check_coords) != len(geometry.check_to_data_map):
            raise ValueError("check_coords and check_to_data_map lengths must match")
        if len(geometry.check_coords) != len(geometry.check_to_data_relations):
            raise ValueError("check_coords and check_to_data_relations lengths must match")

        relation_to_index = {
            relation: relation_index
            for relation_index, relation in enumerate(self.RELATIONS)
        }
        used_relations = set()
        for data_ids, relations in zip(
            geometry.check_to_data_map,
            geometry.check_to_data_relations,
            strict=True,
        ):
            if len(data_ids) not in (2, 4):
                raise ValueError("check-to-data degree must be 2 or 4")
            if len(data_ids) != len(relations):
                raise ValueError("check-to-data ids and relations lengths must match")
            for data_id in data_ids:
                if not 0 <= data_id < geometry.num_data_qubits:
                    raise ValueError("check_to_data_map contains invalid data id")
            for relation in relations:
                relation_tuple = tuple(int(value) for value in relation)
                if relation_tuple not in relation_to_index:
                    raise ValueError("check_to_data_relations contains an unknown offset")
                used_relations.add(relation_tuple)
        if used_relations != set(self.RELATIONS):
            raise ValueError("check_to_data_relations must use all four diagonal offsets")

        self.geometry = geometry
        self.config = config
        self.relation_to_index = relation_to_index
        self.relation_weight = nn.Parameter(
            torch.empty(len(self.RELATIONS), config.hidden_dim, config.hidden_dim)
        )
        for weight in self.relation_weight:
            nn.init.xavier_uniform_(weight)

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
        for check_coord, data_ids, relations in zip(
            self.geometry.check_coords,
            self.geometry.check_to_data_map,
            self.geometry.check_to_data_relations,
            strict=True,
        ):
            cx_coord, cy_coord = check_coord
            ix_coord = cx_coord // 2
            iy_coord = cy_coord // 2
            check_hidden = (
                hidden[:, :, :, ix_coord, iy_coord]
                .permute(0, 2, 1)
                .contiguous()
            )
            for data_id, relation in zip(data_ids, relations, strict=True):
                relation_index = self.relation_to_index[
                    tuple(int(value) for value in relation)
                ]
                message = torch.matmul(
                    check_hidden,
                    self.relation_weight[relation_index],
                )
                per_data_contribs[data_id].append(message)

        data_outputs = []
        for data_id, contribs in enumerate(per_data_contribs):
            if not contribs:
                raise ValueError(f"data qubit {data_id} has no check contributions")
            stacked = torch.stack(contribs, dim=0)
            data_outputs.append(stacked.sum(dim=0))

        return torch.stack(data_outputs, dim=2).contiguous()


__all__ = [
    "ScatterConfig",
    "Scatter",
]
