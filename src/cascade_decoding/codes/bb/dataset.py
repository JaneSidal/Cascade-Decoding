"""Tanner-graph model batches for bivariate-bicycle samples."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.codes.bb.geometry import BivariateBicycleCodeGeometry
from cascade_decoding.codes.bb.logical import BBLogicalSupportSet
from cascade_decoding.codes.bb.sample_adapter import BBDetectorSampleBatch


@dataclass(frozen=True)
class BBTannerGraphBatch:
    """Torch-ready BB Tanner-graph batch.

    ``edge_index`` stores ``(check_node, data_node)`` pairs. Check nodes use the
    concatenated order ``Z checks`` then ``X checks``. Data nodes use the BB data
    qubit order from the check matrices.
    """

    check_features: object
    data_features: object
    edge_index: object
    edge_basis: object
    logical_support_index: object
    logical_support_obs_index: object
    raw_detector_bits: object
    detector_history: object
    detector_mask: object
    gt_obs: object
    metadata: dict[str, object]


def _matrix_edges(matrix, *, check_offset: int) -> tuple[tuple[int, int], ...]:
    return tuple(
        (check_offset + check_index, data_index)
        for check_index, row in enumerate(matrix)
        for data_index, value in enumerate(row)
        if value
    )


def bb_tanner_edges(geometry: BivariateBicycleCodeGeometry):
    """Return Tanner edges and basis ids from H_Z and H_X."""

    z_edges = _matrix_edges(geometry.hz_matrix, check_offset=0)
    x_edges = _matrix_edges(geometry.hx_matrix, check_offset=geometry.num_z_checks)
    return z_edges + x_edges, (0,) * len(z_edges) + (1,) * len(x_edges)


def _logical_support_pairs(logical_supports: BBLogicalSupportSet):
    pairs: list[tuple[int, int]] = []
    obs_indices: list[int] = []
    # Z logicals match the default Z-basis observable wiring used in current BB
    # sampling smoke tests. X logicals can be selected later by caller policy.
    for logical in logical_supports.z_logicals:
        for data_index in logical.data_qubit_indices:
            pairs.append((int(logical.obs_index), int(data_index)))
            obs_indices.append(int(logical.obs_index))
    return tuple(pairs), tuple(obs_indices)


def _check_feature_tensor(detector_bits, *, geometry: BivariateBicycleCodeGeometry, rounds: int):
    import torch

    bits = torch.as_tensor(detector_bits, dtype=torch.float32)
    if bits.ndim != 2:
        raise ValueError("detector_bits must have shape (shots, num_detectors)")

    batch_size = int(bits.shape[0])
    z_count = int(geometry.num_z_checks)
    x_count = int(geometry.num_x_checks)
    core_blocks = max(0, int(rounds) - 1)
    core_detector_count = core_blocks * (z_count + x_count)
    if int(bits.shape[1]) < core_detector_count:
        raise ValueError("detector_bits has fewer columns than the BB core detector count")

    z_parts: list[torch.Tensor] = []
    x_parts: list[torch.Tensor] = []
    offset = 0
    for _ in range(core_blocks):
        z_parts.append(bits[:, offset : offset + z_count])
        offset += z_count
        x_parts.append(bits[:, offset : offset + x_count])
        offset += x_count

    remaining = int(bits.shape[1]) - core_detector_count
    if remaining:
        # Current BB builder appends selected-basis boundary detectors after
        # core detector blocks. Add them to the matching family when the count
        # identifies Z or X boundary pairs.
        boundary = bits[:, core_detector_count:]
        if remaining == 2 * z_count:
            z_parts.append(boundary[:, :z_count])
            z_parts.append(boundary[:, z_count:])
        elif remaining == 2 * x_count:
            x_parts.append(boundary[:, :x_count])
            x_parts.append(boundary[:, x_count:])

    def _feature_channels(parts: list[torch.Tensor], width: int) -> torch.Tensor:
        if not parts:
            zeros = torch.zeros((batch_size, width), dtype=torch.float32)
            return torch.stack([zeros, zeros, zeros], dim=-1)
        stacked = torch.stack(parts, dim=1)
        return torch.stack(
            [
                stacked.mean(dim=1),
                stacked.amax(dim=1),
                stacked[:, -1, :],
            ],
            dim=-1,
        )

    z_features = _feature_channels(z_parts, z_count)
    x_features = _feature_channels(x_parts, x_count)
    return torch.cat([z_features, x_features], dim=1)


def _detector_history_tensor(
    sample_batch: BBDetectorSampleBatch,
    *,
    geometry: BivariateBicycleCodeGeometry,
):
    import torch

    bits = torch.as_tensor(sample_batch.detector_bits, dtype=torch.float32)
    if bits.ndim != 2:
        raise ValueError("detector_bits must have shape (shots, num_detectors)")
    if not sample_batch.detector_coords:
        raise ValueError("BB detector_history requires detector coordinates")
    if len(sample_batch.detector_coords) != int(bits.shape[1]):
        raise ValueError("detector coordinate count must match detector bits")

    time_values = sorted({float(coord[3]) for coord in sample_batch.detector_coords})
    time_to_index = {value: index for index, value in enumerate(time_values)}
    history = torch.zeros(
        (
            int(bits.shape[0]),
            len(time_values),
            2,
            int(geometry.m),
            int(geometry.n),
        ),
        dtype=torch.float32,
    )
    mask = torch.zeros(
        (
            len(time_values),
            2,
            int(geometry.m),
            int(geometry.n),
        ),
        dtype=torch.bool,
    )
    for detector_index, coord in enumerate(sample_batch.detector_coords):
        if len(coord) != 4:
            raise ValueError("BB detector coordinate must have rank 4")
        x_coord, y_coord, check_type_coord, time_coord = coord
        x_index = int(x_coord)
        y_index = int(y_coord)
        if not 0 <= x_index < geometry.m:
            raise ValueError("BB detector x coordinate out of range")
        if not 0 <= y_index < geometry.n:
            raise ValueError("BB detector y coordinate out of range")
        if check_type_coord == 2.0:
            basis_index = 0
        elif check_type_coord == 3.0:
            basis_index = 1
        else:
            raise ValueError("BB detector check type coordinate must be 2.0 or 3.0")
        time_index = time_to_index[float(time_coord)]
        if mask[time_index, basis_index, x_index, y_index]:
            raise ValueError("BB detector coordinates collide in detector_history")
        history[:, time_index, basis_index, x_index, y_index] = bits[:, detector_index]
        mask[time_index, basis_index, x_index, y_index] = True
    return history, mask, tuple(time_values)


def make_bb_tanner_graph_batch(
    sample_batch: BBDetectorSampleBatch,
    *,
    geometry: BivariateBicycleCodeGeometry,
    logical_supports: BBLogicalSupportSet,
) -> BBTannerGraphBatch:
    """Convert split BB samples into a Tanner-graph model batch."""

    import torch

    raw_detector_bits = torch.as_tensor(sample_batch.detector_bits, dtype=torch.float32)
    detector_history, detector_mask, detector_time_values = _detector_history_tensor(
        sample_batch,
        geometry=geometry,
    )
    check_features = _check_feature_tensor(
        sample_batch.detector_bits,
        geometry=geometry,
        rounds=sample_batch.rounds,
    )
    data_features = torch.zeros(
        (sample_batch.shots, geometry.num_data_qubits, 1),
        dtype=torch.float32,
    )
    edge_pairs, edge_basis = bb_tanner_edges(geometry)
    support_pairs, support_obs = _logical_support_pairs(logical_supports)
    return BBTannerGraphBatch(
        check_features=check_features,
        data_features=data_features,
        edge_index=torch.as_tensor(edge_pairs, dtype=torch.long).t().contiguous(),
        edge_basis=torch.as_tensor(edge_basis, dtype=torch.long),
        logical_support_index=torch.as_tensor(support_pairs, dtype=torch.long).t().contiguous(),
        logical_support_obs_index=torch.as_tensor(support_obs, dtype=torch.long),
        raw_detector_bits=raw_detector_bits,
        detector_history=detector_history,
        detector_mask=detector_mask,
        gt_obs=torch.as_tensor(sample_batch.gt_obs, dtype=torch.float32),
        metadata={
            "code_family": "bb",
            "label": geometry.label,
            "input_format": "bb_detector_history_and_tanner_graph_v0",
            "check_feature_channels": ("mean", "max", "last"),
            "raw_detector_bits_preserved": True,
            "raw_detector_feature_dim": int(raw_detector_bits.shape[1]),
            "detector_history_created": True,
            "detector_history_format": "B,T,check_basis,m,n",
            "detector_history_shape": tuple(int(dim) for dim in detector_history.shape),
            "detector_mask_shape": tuple(int(dim) for dim in detector_mask.shape),
            "detector_time_values": detector_time_values,
            "detector_time_axis_policy": "sorted_unique_stim_detector_coord_3_values",
            "detector_time_axis_note": (
                "Stim detector coordinate time values are compressed into contiguous T indices."
            ),
            "check_basis_axis": ("Z", "X"),
            "check_basis_coord_values": {"Z": 2.0, "X": 3.0},
            "check_node_order": ("Z checks", "X checks"),
            "data_node_order": ("A data block", "B data block"),
            "a_terms": tuple((int(dx), int(dy)) for dx, dy in geometry.a_terms),
            "b_terms": tuple((int(dx), int(dy)) for dx, dy in geometry.b_terms),
            "bb_matrix_blocks": {"H_Z": ("A", "B"), "H_X": ("B^T", "A^T")},
            "num_check_nodes": geometry.num_z_checks + geometry.num_x_checks,
            "num_data_nodes": geometry.num_data_qubits,
            "num_edges": len(edge_pairs),
            "num_logical_support_edges": len(support_pairs),
            "surface_lattice_projection": False,
            "graph_tensor_created": True,
        },
    )


__all__ = [
    "BBTannerGraphBatch",
    "bb_tanner_edges",
    "make_bb_tanner_graph_batch",
]
