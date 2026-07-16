"""BB torus relation schemas and edge construction."""

from dataclasses import dataclass
import torch
from cascade_decoding.codes.bb.geometry import BivariateBicycleCodeGeometry

BB_CHECK_TO_DATA_TEMPORAL_OFFSETS = (0, 1)
BB_DATA_TO_CHECK_TEMPORAL_OFFSETS = (-1, 0)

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
    *,
    hop: str = "check_to_data",
) -> tuple[dict[str, object], ...]:
    """Return the public 12-relation spacetime schema for one BB hop."""

    if hop == "check_to_data":
        temporal_offsets = BB_CHECK_TO_DATA_TEMPORAL_OFFSETS
    elif hop == "data_to_check":
        temporal_offsets = BB_DATA_TO_CHECK_TEMPORAL_OFFSETS
    else:
        raise ValueError("hop must be check_to_data or data_to_check")

    a_terms = tuple((int(dx), int(dy)) for dx, dy in geometry.a_terms)
    b_terms = tuple((int(dx), int(dy)) for dx, dy in geometry.b_terms)
    spatial_entries: list[dict[str, object]] = []
    source_type = "check" if hop == "check_to_data" else "data"
    target_type = "data" if hop == "check_to_data" else "check"
    entries: list[dict[str, object]] = []
    for spatial_relation_id, term in enumerate(a_terms):
        spatial_entries.append(
            {
                "spatial_relation_id": spatial_relation_id,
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
        spatial_entries.append(
            {
                "spatial_relation_id": 3 + term_index,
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
    spatial_count = len(spatial_entries)
    for temporal_slot, temporal_offset in enumerate(temporal_offsets):
        for spatial_entry in spatial_entries:
            usage_entries = []
            for usage in spatial_entry["used_by"]:
                common_usage = {
                    "matrix_block": usage["matrix_block"],
                    "spatial_orientation": usage["check_to_data_offset"],
                }
                if hop == "check_to_data":
                    common_usage.update(
                        {
                            "source_check_type": usage["check_basis"],
                            "target_data_branch": usage["data_block"],
                        }
                    )
                else:
                    common_usage.update(
                        {
                            "source_data_branch": usage["data_block"],
                            "target_check_type": usage["check_basis"],
                        }
                    )
                usage_entries.append(common_usage)
            entries.append(
                {
                    "relation_id": temporal_slot * spatial_count
                    + int(spatial_entry["spatial_relation_id"]),
                    "hop": hop,
                    "source_node_type": source_type,
                    "target_node_type": target_type,
                    "temporal_slot": temporal_slot,
                    "temporal_offset": temporal_offset,
                    "spatial_relation_id": spatial_entry["spatial_relation_id"],
                    "term_family": spatial_entry["term_family"],
                    "term": spatial_entry["term"],
                    "used_by": tuple(usage_entries),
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
        "schema_version": "bb_factorized_spacetime_check_data_check_v1",
        "update_mode": "check_to_data_to_check",
        "edge_source": "H_Z=[A|B], H_X=[B^T|A^T]",
        "relation_axis": "temporal_offset_then_A_terms_then_B_terms",
        "spatial_relation_count": int(relation_counts.shape[0]),
        "relation_count_per_hop": 2 * int(relation_counts.shape[0]),
        "check_to_data_temporal_offsets": BB_CHECK_TO_DATA_TEMPORAL_OFFSETS,
        "data_to_check_temporal_offsets": BB_DATA_TO_CHECK_TEMPORAL_OFFSETS,
        "check_to_data_relation_schema": bb_factorized_relation_schema(
            geometry, hop="check_to_data"
        ),
        "data_to_check_relation_schema": bb_factorized_relation_schema(
            geometry, hop="data_to_check"
        ),
        "edge_count": int(edges.relation_index.numel()),
        "spatial_relation_edge_counts": tuple(int(value) for value in relation_counts.tolist()),
        "check_node_order": ("Z checks", "X checks"),
        "data_node_order": ("A data block", "B data block"),
        "check_degree_min": int(edges.check_degrees.min().item()),
        "check_degree_max": int(edges.check_degrees.max().item()),
        "data_degree_min": int(edges.data_degrees.min().item()),
        "data_degree_max": int(edges.data_degrees.max().item()),
        "temporal_update": "joint relation-dependent temporal weights inside each bipartite hop",
        "temporal_boundary": "zero_padding",
        "aggregation": "sum",
        "self_relation": "independent learned bottleneck-width matrix per paper block",
        "triton_spacetime_input": "compact source/destination/relation/time-offset indices",
        "embedding": "shared syndrome-bit plus X/Z-basis embedding; no absolute site/time embedding",
        "final_check_to_data": "12 typed spatial relations (X/Z source, A/B target, term) with sum aggregation",
        "data_state_policy": "data hidden is recomputed inside each factorized layer",
        "readout_time_aggregation": "mean_over_time",
    }
