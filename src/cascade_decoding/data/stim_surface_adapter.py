"""Stim generated Surface Code validation smoke."""

from dataclasses import dataclass
from typing import Sequence

from cascade_decoding.geometry.types import MemoryBasis


@dataclass(frozen=True)
class StimSurfaceValidationResult:
    """Result from lightweight Stim generated circuit validation."""

    circuit_name: str
    distance: int
    rounds: int
    memory_basis: MemoryBasis
    num_detectors: int
    num_observables: int
    expected_num_detectors: int
    expected_num_observables: int
    num_data_measurement_qubits: int
    expected_num_data_qubits: int
    num_check_measurement_qubits: int
    expected_num_check_sites: int
    detector_coordinate_count: int
    detector_coordinate_collision_count: int
    normalized_detector_time_slices: tuple[int, ...]
    expected_detector_lattice_shape: tuple[int, int, int]
    passed: bool
    failures: tuple[str, ...]


@dataclass(frozen=True)
class StimDetectorLatticeMappingResult:
    """Result from flat detector samples to detector-lattice mapping."""

    circuit_name: str
    distance: int
    rounds: int
    memory_basis: MemoryBasis
    detector_lattice_shape: tuple[int, int, int]
    num_shots: int
    num_detectors: int
    detector_lattice: tuple
    valid_site_mask: tuple
    detector_lattice_coords: tuple[tuple[int, int, int], ...]
    normalized_detector_time_slices: tuple[int, ...]
    detector_coordinate_collision_count: int


def _circuit_name_for_memory_basis(memory_basis: MemoryBasis) -> str:
    if memory_basis is MemoryBasis.X_MEMORY:
        return "surface_code:rotated_memory_x"
    if memory_basis is MemoryBasis.Z_MEMORY:
        return "surface_code:rotated_memory_z"
    raise ValueError("memory_basis must be X_MEMORY or Z_MEMORY")


def _generated_surface_code_circuit(
    *,
    distance: int,
    rounds: int,
    memory_basis: MemoryBasis,
):
    try:
        import stim
    except ImportError as exc:
        raise RuntimeError(
            "stim is required to validate generated surface-code circuits"
        ) from exc

    circuit_name = _circuit_name_for_memory_basis(memory_basis)
    # Deterministic zero-noise generation; validation/mapping does not sample.
    return circuit_name, stim.Circuit.generated(
        circuit_name,
        distance=distance,
        rounds=rounds,
        after_clifford_depolarization=0,
        before_round_data_depolarization=0,
        before_measure_flip_probability=0,
        after_reset_flip_probability=0,
    )


def _parse_int_targets(line: str) -> tuple[int, ...]:
    targets = []
    for token in line.split()[1:]:
        if token.startswith("#"):
            break
        token = token.lstrip("!")
        if token.isdecimal():
            targets.append(int(token))
    return tuple(targets)


def _count_measurement_qubits(circuit_text: str) -> tuple[int, int]:
    final_data_targets: tuple[int, ...] = ()
    check_targets = set()

    for line in circuit_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("MR "):
            check_targets.update(_parse_int_targets(stripped))
        elif stripped.startswith(("M ", "MX ")):
            final_data_targets = _parse_int_targets(stripped)

    return len(set(final_data_targets)), len(check_targets)


def validate_stim_generated_surface_code(
    *,
    distance: int,
    rounds: int,
    memory_basis: MemoryBasis,
) -> StimSurfaceValidationResult:
    """Validate Stim generated rotated-memory circuits at count level only."""

    circuit_name, circuit = _generated_surface_code_circuit(
        distance=distance,
        rounds=rounds,
        memory_basis=memory_basis,
    )

    expected_num_data_qubits = distance * distance
    expected_num_check_sites = distance * distance - 1
    expected_num_detectors = rounds * expected_num_check_sites
    expected_num_observables = 1
    expected_detector_lattice_shape = (rounds + 1, distance + 1, distance + 1)

    num_data_measurement_qubits, num_check_measurement_qubits = (
        _count_measurement_qubits(str(circuit.flattened()))
    )

    detector_coords = circuit.get_detector_coordinates()
    normalized_coords = []
    failures = []

    for detector_index in range(circuit.num_detectors):
        coords = detector_coords.get(detector_index)
        if coords is None:
            failures.append(f"missing detector coordinates for {detector_index}")
            continue
        if len(coords) < 3:
            failures.append(f"detector {detector_index} has fewer than 3 coords")
            continue
        x, y, t = coords[:3]
        normalized_coords.append((int(t), int(x / 2), int(y / 2)))

    detector_coordinate_count = len(detector_coords)
    detector_coordinate_collision_count = len(normalized_coords) - len(
        set(normalized_coords)
    )
    normalized_detector_time_slices = tuple(
        sorted({coord[0] for coord in normalized_coords})
    )

    if circuit.num_detectors != expected_num_detectors:
        failures.append("num_detectors mismatch")
    if circuit.num_observables != expected_num_observables:
        failures.append("num_observables mismatch")
    if num_data_measurement_qubits != expected_num_data_qubits:
        failures.append("num_data_measurement_qubits mismatch")
    if num_check_measurement_qubits != expected_num_check_sites:
        failures.append("num_check_measurement_qubits mismatch")
    if detector_coordinate_count != circuit.num_detectors:
        failures.append("detector_coordinate_count mismatch")
    if detector_coordinate_collision_count != 0:
        failures.append("detector coordinate collision")
    if normalized_detector_time_slices != tuple(range(rounds + 1)):
        failures.append("normalized detector time slices mismatch")

    return StimSurfaceValidationResult(
        circuit_name=circuit_name,
        distance=distance,
        rounds=rounds,
        memory_basis=memory_basis,
        num_detectors=circuit.num_detectors,
        num_observables=circuit.num_observables,
        expected_num_detectors=expected_num_detectors,
        expected_num_observables=expected_num_observables,
        num_data_measurement_qubits=num_data_measurement_qubits,
        expected_num_data_qubits=expected_num_data_qubits,
        num_check_measurement_qubits=num_check_measurement_qubits,
        expected_num_check_sites=expected_num_check_sites,
        detector_coordinate_count=detector_coordinate_count,
        detector_coordinate_collision_count=detector_coordinate_collision_count,
        normalized_detector_time_slices=normalized_detector_time_slices,
        expected_detector_lattice_shape=expected_detector_lattice_shape,
        passed=not failures,
        failures=tuple(failures),
    )


def _detector_lattice_coords(circuit) -> tuple[tuple[int, int, int], ...]:
    detector_coords = circuit.get_detector_coordinates()
    lattice_coords = []

    for detector_index in range(circuit.num_detectors):
        coords = detector_coords.get(detector_index)
        if coords is None:
            raise ValueError(f"missing detector coordinates for {detector_index}")
        if len(coords) < 3:
            raise ValueError(f"detector {detector_index} has fewer than 3 coords")
        x, y, t = coords[:3]
        lattice_coords.append((int(t), int(x / 2), int(y / 2)))

    return tuple(lattice_coords)


def detector_lattice_coords(circuit) -> tuple[tuple[int, int, int], ...]:
    """Return normalized detector-lattice coordinates for a Stim circuit."""

    return _detector_lattice_coords(circuit)


def _freeze_nested(value):
    if isinstance(value, list):
        return tuple(_freeze_nested(item) for item in value)
    return value


def map_stim_detector_samples_to_lattice(
    *,
    dets: Sequence[Sequence[int]],
    distance: int,
    rounds: int,
    memory_basis: MemoryBasis,
) -> StimDetectorLatticeMappingResult:
    """Map flat Stim detector samples to nested detector-lattice tuples."""

    if distance <= 0:
        raise ValueError("distance must be positive")
    if rounds <= 0:
        raise ValueError("rounds must be positive")
    if not dets:
        raise ValueError("dets must be non-empty")

    circuit_name, circuit = _generated_surface_code_circuit(
        distance=distance,
        rounds=rounds,
        memory_basis=memory_basis,
    )

    for row in dets:
        if len(row) != circuit.num_detectors:
            raise ValueError("every dets row must match circuit.num_detectors")

    r_size = rounds + 1
    sx_size = distance + 1
    sy_size = distance + 1
    detector_lattice_shape = (r_size, sx_size, sy_size)
    detector_lattice_coords = _detector_lattice_coords(circuit)
    detector_coordinate_collision_count = len(detector_lattice_coords) - len(
        set(detector_lattice_coords)
    )
    normalized_detector_time_slices = tuple(
        sorted({coord[0] for coord in detector_lattice_coords})
    )

    detector_lattice = [
        [
            [[0 for _ in range(sy_size)] for _ in range(sx_size)]
            for _ in range(r_size)
        ]
        for _ in range(len(dets))
    ]
    valid_site_mask = [
        [[False for _ in range(sy_size)] for _ in range(sx_size)]
        for _ in range(r_size)
    ]

    for detector_index, (r_coord, ix_coord, iy_coord) in enumerate(
        detector_lattice_coords
    ):
        valid_site_mask[r_coord][ix_coord][iy_coord] = True
        for shot_index, row in enumerate(dets):
            detector_lattice[shot_index][r_coord][ix_coord][iy_coord] = int(
                row[detector_index]
            )

    return StimDetectorLatticeMappingResult(
        circuit_name=circuit_name,
        distance=distance,
        rounds=rounds,
        memory_basis=memory_basis,
        detector_lattice_shape=detector_lattice_shape,
        num_shots=len(dets),
        num_detectors=circuit.num_detectors,
        detector_lattice=_freeze_nested(detector_lattice),
        valid_site_mask=_freeze_nested(valid_site_mask),
        detector_lattice_coords=detector_lattice_coords,
        normalized_detector_time_slices=normalized_detector_time_slices,
        detector_coordinate_collision_count=detector_coordinate_collision_count,
    )


__all__ = [
    "StimDetectorLatticeMappingResult",
    "StimSurfaceValidationResult",
    "detector_lattice_coords",
    "map_stim_detector_samples_to_lattice",
    "validate_stim_generated_surface_code",
]
