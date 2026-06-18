"""Minimal Surface Code geometry factory."""

from cascade_decoding.geometry.types import (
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

    This factory is a Batch 3 candidate only. It does not perform Stim
    validation, detector-coordinate mapping, check-to-data generation, or mask
    generation.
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
    check_site_ids = tuple(range(num_check_sites))
    data_qubit_coords = tuple(
        (2 * row + 1, 2 * col + 1)
        for row in range(distance)
        for col in range(distance)
    )

    if memory_basis is MemoryBasis.X_MEMORY:
        obs_basis = LogicalBasis.X_LOGICAL
        data_qubit_indices = tuple(row * distance for row in range(distance))
    elif memory_basis is MemoryBasis.Z_MEMORY:
        obs_basis = LogicalBasis.Z_LOGICAL
        data_qubit_indices = tuple(range(distance))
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
        logical_supports=(logical_support,),
        metadata={
            "code_family": "surface_code",
            "layout": "rotated",
            "scope": "minimal_batch3_geometry_smoke",
            "stim_validated": False,
        },
    )


__all__ = ["make_rotated_surface_code_geometry"]
