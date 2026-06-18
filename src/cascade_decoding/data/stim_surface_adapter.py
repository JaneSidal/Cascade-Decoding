"""Stim generated Surface Code validation smoke."""

from dataclasses import dataclass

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

    if memory_basis is MemoryBasis.X_MEMORY:
        circuit_name = "surface_code:rotated_memory_x"
    elif memory_basis is MemoryBasis.Z_MEMORY:
        circuit_name = "surface_code:rotated_memory_z"
    else:
        raise ValueError("memory_basis must be X_MEMORY or Z_MEMORY")

    try:
        import stim
    except ImportError as exc:
        raise RuntimeError(
            "stim is required to validate generated surface-code circuits"
        ) from exc

    # Deterministic zero-noise generation; validation does not sample shots.
    circuit = stim.Circuit.generated(
        circuit_name,
        distance=distance,
        rounds=rounds,
        after_clifford_depolarization=0,
        before_round_data_depolarization=0,
        before_measure_flip_probability=0,
        after_reset_flip_probability=0,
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


__all__ = [
    "StimSurfaceValidationResult",
    "validate_stim_generated_surface_code",
]
