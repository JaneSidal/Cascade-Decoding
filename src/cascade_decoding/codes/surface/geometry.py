"""Minimal Surface Code geometry factory."""

from cascade_decoding.codes.common.types import (
    LogicalBasis,
    LogicalSupport,
    MemoryBasis,
    SurfaceCodeGeometry,
)


def make_rotated_surface_code_geometry(
    *,
    distance: int,
    rounds: int,
    memory_basis: MemoryBasis,
) -> SurfaceCodeGeometry:
    """Create a minimal rotated Surface Code geometry smoke object.

    This factory does not perform Stim validation, detector-coordinate mapping,
    check-type generation, detector-type generation, or mask generation.
    """

    if distance <= 0:
        raise ValueError("distance must be positive")
    if rounds <= 0:
        raise ValueError("rounds must be positive")
    if memory_basis not in (
        MemoryBasis.X_MEMORY,
        MemoryBasis.Z_MEMORY,
        MemoryBasis.UNKNOWN,
    ):
        raise ValueError("memory_basis must be a MemoryBasis value")

    num_data_qubits = distance * distance
    num_check_sites = distance * distance - 1
    num_detectors = rounds * num_check_sites
    data_qubit_ids = tuple(range(num_data_qubits))
    data_qubit_coords = tuple(
        (2 * row + 1, 2 * col + 1)
        for row in range(distance)
        for col in range(distance)
    )
    check_coords = tuple(
        sorted(
            {
                *(
                    (cx, cy)
                    for cx in range(2, 2 * distance, 2)
                    for cy in range(2, 2 * distance, 2)
                ),
                *((0, cy) for cy in range(4, 2 * distance, 4)),
                *((2 * distance, cy) for cy in range(2, 2 * distance - 2, 4)),
                *((cx, 0) for cx in range(2, 2 * distance - 2, 4)),
                *((cx, 2 * distance) for cx in range(4, 2 * distance, 4)),
            }
        )
    )
    if len(check_coords) != num_check_sites:
        raise ValueError(
            "generated check coordinate count does not match distance * distance - 1"
        )

    check_site_ids = tuple(range(len(check_coords)))
    data_coord_to_id = {
        coord: idx
        for idx, coord in enumerate(data_qubit_coords)
    }
    offsets = (
        (-1, -1),
        (-1, +1),
        (+1, -1),
        (+1, +1),
    )
    check_to_data_map = []
    check_to_data_relations = []
    for cx_coord, cy_coord in check_coords:
        data_ids = []
        relations = []
        for dx_coord, dy_coord in offsets:
            data_coord = (cx_coord + dx_coord, cy_coord + dy_coord)
            data_id = data_coord_to_id.get(data_coord)
            if data_id is not None:
                data_ids.append(data_id)
                relations.append((dx_coord, dy_coord))
        if len(data_ids) != len(relations):
            raise ValueError("check-to-data map and relation lengths differ")
        if len(data_ids) not in (2, 4):
            raise ValueError("check-to-data degree must be 2 or 4")
        check_to_data_map.append(tuple(data_ids))
        check_to_data_relations.append(tuple(relations))

    if memory_basis is MemoryBasis.X_MEMORY:
        obs_basis = LogicalBasis.X_LOGICAL
        data_qubit_indices = tuple(range(distance))
    elif memory_basis is MemoryBasis.Z_MEMORY:
        obs_basis = LogicalBasis.Z_LOGICAL
        data_qubit_indices = tuple(row * distance for row in range(distance))
    else:
        obs_basis = LogicalBasis.UNKNOWN
        data_qubit_indices = ()

    logical_support = LogicalSupport(
        obs_id=0,
        obs_basis=obs_basis,
        data_qubit_indices=data_qubit_indices,
    )

    return SurfaceCodeGeometry(
        distance=distance,
        rounds=rounds,
        memory_basis=memory_basis,
        num_data_qubits=num_data_qubits,
        num_check_sites=num_check_sites,
        num_detectors=num_detectors,
        num_obs=1,
        detector_lattice_shape=(rounds + 1, distance + 1, distance + 1),
        data_qubit_ids=data_qubit_ids,
        check_site_ids=check_site_ids,
        data_qubit_coords=data_qubit_coords,
        check_coords=check_coords,
        check_to_data_map=tuple(check_to_data_map),
        check_to_data_relations=tuple(check_to_data_relations),
        logical_supports=(logical_support,),
        metadata={
            "code_family": "surface_code",
            "layout": "rotated",
            "scope": "minimal_batch3_geometry_smoke",
            "stim_validated": False,
            "check_to_data_map_source": "clean_room_diagonal_offsets",
            "check_to_data_relations": "raw_offset_tuples",
            "logical_support_source": "clean_room_stim_observable_orientation",
        },
    )


__all__ = ["make_rotated_surface_code_geometry"]
