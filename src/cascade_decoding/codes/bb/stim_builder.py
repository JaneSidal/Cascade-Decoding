"""Minimal custom Stim circuit builder for bivariate-bicycle codes."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.codes.bb.geometry import (
    BivariateBicycleCodeGeometry,
)
from cascade_decoding.codes.bb.metadata import make_bb_stim_circuit_metadata
from cascade_decoding.codes.bb.schedule import (
    BBTermLayerSchedule,
    make_bb_term_layer_schedule,
)


@dataclass(frozen=True)
class BBLogicalObservableSpec:
    """Caller-supplied observable support for a BB memory circuit.

    The builder does not derive or validate that this support is a true logical
    operator. It only wires explicitly supplied data-qubit support into Stim.
    """

    obs_index: int
    basis: str
    data_qubit_indices: tuple[int, ...]
    support_source: str


@dataclass(frozen=True)
class BBStimNoiseConfig:
    """Circuit-level noise knobs for the custom BB Stim builder."""

    after_clifford_depolarization: float = 0.0
    before_round_data_depolarization: float = 0.0
    before_measure_flip_probability: float = 0.0
    after_reset_flip_probability: float = 0.0


@dataclass(frozen=True)
class BBStimCircuitBuildResult:
    """Result from building a structural BB stabilizer-memory circuit."""

    circuit: object
    geometry: BivariateBicycleCodeGeometry
    schedule: BBTermLayerSchedule
    rounds: int
    num_data_qubits: int
    num_z_ancillas: int
    num_x_ancillas: int
    num_observables: int
    detector_count: int
    measurement_count: int
    logical_observable_status: str
    boundary_detector_status: str
    metadata: dict[str, object]


@dataclass(frozen=True)
class BBStimSampleBatch:
    """Raw BB detector and observable samples with minimal metadata."""

    dets_and_obs: object
    num_detectors: int
    num_observables: int
    label: str
    rounds: int
    shots: int
    seed: int
    logical_observable_status: str
    boundary_detector_status: str
    noise_config: BBStimNoiseConfig


def _validate_rounds(rounds: int) -> None:
    if not isinstance(rounds, int):
        raise ValueError("rounds must be an integer")
    if rounds <= 0:
        raise ValueError("rounds must be positive")


def _validate_probability(name: str, value: float) -> None:
    if value < 0 or value > 1:
        raise ValueError(f"{name} must be between 0 and 1")


def _validate_noise(noise: BBStimNoiseConfig) -> None:
    _validate_probability(
        "after_clifford_depolarization",
        noise.after_clifford_depolarization,
    )
    _validate_probability(
        "before_round_data_depolarization",
        noise.before_round_data_depolarization,
    )
    _validate_probability(
        "before_measure_flip_probability",
        noise.before_measure_flip_probability,
    )
    _validate_probability(
        "after_reset_flip_probability",
        noise.after_reset_flip_probability,
    )


def _validate_sample_request(*, shots: int, seed: int) -> None:
    if not isinstance(shots, int):
        raise ValueError("shots must be an integer")
    if shots <= 0:
        raise ValueError("shots must be positive")
    if not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    if seed < 0:
        raise ValueError("seed must be non-negative")


def _validate_logical_observables(
    logical_observables: tuple[BBLogicalObservableSpec, ...],
    *,
    geometry: BivariateBicycleCodeGeometry,
) -> str | None:
    if not logical_observables:
        return None
    obs_indices = [spec.obs_index for spec in logical_observables]
    if len(set(obs_indices)) != len(obs_indices):
        raise ValueError("logical observable indices must be unique")
    bases = {spec.basis for spec in logical_observables}
    if not bases <= {"X", "Z"}:
        raise ValueError("logical observable basis must be X or Z")
    if len(bases) != 1:
        raise ValueError("minimal BB builder supports one final measurement basis")
    for spec in logical_observables:
        if spec.obs_index < 0:
            raise ValueError("logical observable index must be non-negative")
        if not spec.data_qubit_indices:
            raise ValueError("logical observable support must be non-empty")
        if not spec.support_source:
            raise ValueError("logical observable support_source must be non-empty")
        if len(set(spec.data_qubit_indices)) != len(spec.data_qubit_indices):
            raise ValueError("logical observable support must not repeat data qubits")
        for data_index in spec.data_qubit_indices:
            if data_index < 0 or data_index >= geometry.num_data_qubits:
                raise ValueError("logical observable data qubit index out of range")
    return next(iter(bases))


def bb_logical_supports_to_observable_specs(
    logical_supports,
) -> tuple[BBLogicalObservableSpec, ...]:
    """Convert extracted BB logical supports into circuit-builder specs.

    The conversion is intentionally mechanical. It does not rederive or certify
    logical operators; it preserves the support and source from the extractor.
    """

    specs = []
    for logical in logical_supports:
        specs.append(
            BBLogicalObservableSpec(
                obs_index=int(logical.obs_index),
                basis=str(logical.basis),
                data_qubit_indices=tuple(int(index) for index in logical.data_qubit_indices),
                support_source=str(logical.support_source),
            )
        )
    return tuple(specs)


def _rec_target(stim_module, measurement_count: int, measurement_index: int):
    return stim_module.target_rec(-(measurement_count - measurement_index))


def _append_qubit_coords(circuit, *, geometry: BivariateBicycleCodeGeometry) -> None:
    base = geometry.num_base_sites
    for site in range(base):
        x_coord = site // geometry.n
        y_coord = site % geometry.n
        circuit.append("QUBIT_COORDS", [site], [float(x_coord), float(y_coord), 0.0])
        circuit.append(
            "QUBIT_COORDS",
            [base + site],
            [float(x_coord), float(y_coord), 1.0],
        )

    z_offset = geometry.num_data_qubits
    x_offset = z_offset + geometry.num_z_checks
    for check_index in range(geometry.num_z_checks):
        x_coord = check_index // geometry.n
        y_coord = check_index % geometry.n
        circuit.append(
            "QUBIT_COORDS",
            [z_offset + check_index],
            [float(x_coord), float(y_coord), 2.0],
        )
    for check_index in range(geometry.num_x_checks):
        x_coord = check_index // geometry.n
        y_coord = check_index % geometry.n
        circuit.append(
            "QUBIT_COORDS",
            [x_offset + check_index],
            [float(x_coord), float(y_coord), 3.0],
        )


def _append_data_initialization(
    circuit,
    *,
    geometry: BivariateBicycleCodeGeometry,
    basis: str | None,
    noise: BBStimNoiseConfig,
) -> None:
    if basis is None:
        return
    data_qubits = list(range(geometry.num_data_qubits))
    if basis == "Z":
        circuit.append("R", data_qubits)
        if noise.after_reset_flip_probability:
            circuit.append(
                "X_ERROR",
                data_qubits,
                noise.after_reset_flip_probability,
            )
    elif basis == "X":
        circuit.append("RX", data_qubits)
        if noise.after_reset_flip_probability:
            circuit.append(
                "Z_ERROR",
                data_qubits,
                noise.after_reset_flip_probability,
            )
    else:
        raise ValueError("initialization basis must be X or Z")
    circuit.append("TICK")


def _append_z_measurement_round(
    circuit,
    *,
    schedule: BBTermLayerSchedule,
    geometry: BivariateBicycleCodeGeometry,
    z_ancillas: list[int],
    noise: BBStimNoiseConfig,
) -> None:
    circuit.append("R", z_ancillas)
    if noise.after_reset_flip_probability:
        circuit.append("X_ERROR", z_ancillas, noise.after_reset_flip_probability)
    circuit.append("TICK")
    for layer in schedule.layers:
        if layer.check_basis != "Z":
            continue
        targets = []
        for check_index, data_index in layer.cnot_pairs:
            targets.extend([data_index, z_ancillas[check_index]])
        circuit.append("CX", targets)
        if noise.after_clifford_depolarization:
            circuit.append("DEPOLARIZE2", targets, noise.after_clifford_depolarization)
        circuit.append("TICK")
    if noise.before_measure_flip_probability:
        circuit.append("X_ERROR", z_ancillas, noise.before_measure_flip_probability)
    circuit.append("M", z_ancillas)
    circuit.append("TICK")


def _append_x_measurement_round(
    circuit,
    *,
    schedule: BBTermLayerSchedule,
    geometry: BivariateBicycleCodeGeometry,
    x_ancillas: list[int],
    noise: BBStimNoiseConfig,
) -> None:
    circuit.append("RX", x_ancillas)
    if noise.after_reset_flip_probability:
        circuit.append("Z_ERROR", x_ancillas, noise.after_reset_flip_probability)
    circuit.append("TICK")
    for layer in schedule.layers:
        if layer.check_basis != "X":
            continue
        targets = []
        for check_index, data_index in layer.cnot_pairs:
            targets.extend([x_ancillas[check_index], data_index])
        circuit.append("CX", targets)
        if noise.after_clifford_depolarization:
            circuit.append("DEPOLARIZE2", targets, noise.after_clifford_depolarization)
        circuit.append("TICK")
    if noise.before_measure_flip_probability:
        circuit.append("Z_ERROR", x_ancillas, noise.before_measure_flip_probability)
    circuit.append("MX", x_ancillas)
    circuit.append("TICK")


def _append_known_initial_boundary_detectors(
    circuit,
    *,
    stim_module,
    geometry: BivariateBicycleCodeGeometry,
    measurement_count: int,
    basis: str | None,
    z_measurements: tuple[int, ...],
    x_measurements: tuple[int, ...],
) -> int:
    if basis is None:
        return 0
    if basis == "Z":
        check_type_coord = 2.0
        measurements = z_measurements
    elif basis == "X":
        check_type_coord = 3.0
        measurements = x_measurements
    else:
        raise ValueError("boundary basis must be X or Z")

    detector_count = 0
    for check_index, measurement_index in enumerate(measurements):
        circuit.append(
            "DETECTOR",
            [_rec_target(stim_module, measurement_count, measurement_index)],
            [
                float(check_index // geometry.n),
                float(check_index % geometry.n),
                check_type_coord,
                0.0,
            ],
        )
        detector_count += 1
    return detector_count


def _append_explicit_logical_observables(
    circuit,
    *,
    stim_module,
    geometry: BivariateBicycleCodeGeometry,
    measurement_count: int,
    final_measurement_basis: str,
    logical_observables: tuple[BBLogicalObservableSpec, ...],
    noise: BBStimNoiseConfig,
) -> int:
    data_qubits = list(range(geometry.num_data_qubits))
    if final_measurement_basis == "Z":
        if noise.before_measure_flip_probability:
            circuit.append("X_ERROR", data_qubits, noise.before_measure_flip_probability)
        circuit.append("M", data_qubits)
    elif final_measurement_basis == "X":
        if noise.before_measure_flip_probability:
            circuit.append("Z_ERROR", data_qubits, noise.before_measure_flip_probability)
        circuit.append("MX", data_qubits)
    else:
        raise ValueError("final_measurement_basis must be X or Z")
    circuit.append("TICK")

    final_measurements = tuple(
        range(measurement_count, measurement_count + geometry.num_data_qubits)
    )
    measurement_count += geometry.num_data_qubits
    for spec in sorted(logical_observables, key=lambda item: item.obs_index):
        targets = [
            _rec_target(stim_module, measurement_count, final_measurements[data_index])
            for data_index in spec.data_qubit_indices
        ]
        circuit.append("OBSERVABLE_INCLUDE", targets, spec.obs_index)
    return measurement_count


def _append_final_boundary_detectors(
    circuit,
    *,
    stim_module,
    geometry: BivariateBicycleCodeGeometry,
    measurement_count: int,
    final_measurement_basis: str | None,
    final_data_measurements: tuple[int, ...] | None,
    previous_z_measurements: tuple[int, ...] | None,
    previous_x_measurements: tuple[int, ...] | None,
) -> int:
    if final_measurement_basis is None:
        return 0
    if final_data_measurements is None:
        raise ValueError("final data measurements are required for boundary detectors")
    if final_measurement_basis == "Z":
        check_type_coord = 2.0
        check_matrix = geometry.hz_matrix
        previous_measurements = previous_z_measurements
    elif final_measurement_basis == "X":
        check_type_coord = 3.0
        check_matrix = geometry.hx_matrix
        previous_measurements = previous_x_measurements
    else:
        raise ValueError("final measurement basis must be X or Z")
    if previous_measurements is None:
        raise ValueError("previous check measurements are required for boundary detectors")

    detector_count = 0
    for check_index, row in enumerate(check_matrix):
        targets = [
            _rec_target(stim_module, measurement_count, previous_measurements[check_index])
        ]
        targets.extend(
            _rec_target(stim_module, measurement_count, final_data_measurements[data_index])
            for data_index, value in enumerate(row)
            if value
        )
        circuit.append(
            "DETECTOR",
            targets,
            [
                float(check_index // geometry.n),
                float(check_index % geometry.n),
                check_type_coord,
                float(geometry.num_base_sites),
            ],
        )
        detector_count += 1
    return detector_count


def make_bb_memory_circuit(
    *,
    geometry: BivariateBicycleCodeGeometry,
    rounds: int,
    logical_observables: tuple[BBLogicalObservableSpec, ...] = (),
    noise: BBStimNoiseConfig | None = None,
) -> BBStimCircuitBuildResult:
    """Build a minimal repeated BB stabilizer measurement circuit.

    This builder derives no BB logical operators. It only wires caller-supplied
    observable supports, when present. Boundary detectors remain out of scope,
    so the circuit is not treated as a complete LER-ready memory experiment.
    """

    _validate_rounds(rounds)
    noise_config = BBStimNoiseConfig() if noise is None else noise
    _validate_noise(noise_config)
    final_measurement_basis = _validate_logical_observables(
        logical_observables,
        geometry=geometry,
    )
    try:
        import stim
    except ImportError as exc:
        raise RuntimeError("stim is required to build BB memory circuits") from exc

    schedule = make_bb_term_layer_schedule(geometry)
    circuit = stim.Circuit()
    _append_qubit_coords(circuit, geometry=geometry)
    _append_data_initialization(
        circuit,
        geometry=geometry,
        basis=final_measurement_basis,
        noise=noise_config,
    )

    z_ancillas = list(
        range(
            geometry.num_data_qubits,
            geometry.num_data_qubits + geometry.num_z_checks,
        )
    )
    x_ancillas = list(
        range(
            geometry.num_data_qubits + geometry.num_z_checks,
            geometry.num_data_qubits + geometry.num_z_checks + geometry.num_x_checks,
        )
    )

    measurement_count = 0
    previous_z_measurements: tuple[int, ...] | None = None
    previous_x_measurements: tuple[int, ...] | None = None
    detector_count = 0
    initial_boundary_detector_count = 0
    final_boundary_detector_count = 0

    for round_index in range(rounds):
        data_qubits = list(range(geometry.num_data_qubits))
        if noise_config.before_round_data_depolarization:
            circuit.append(
                "DEPOLARIZE1",
                data_qubits,
                noise_config.before_round_data_depolarization,
            )
            circuit.append("TICK")

        _append_z_measurement_round(
            circuit,
            schedule=schedule,
            geometry=geometry,
            z_ancillas=z_ancillas,
            noise=noise_config,
        )
        z_measurements = tuple(
            range(measurement_count, measurement_count + geometry.num_z_checks)
        )
        measurement_count += geometry.num_z_checks
        if previous_z_measurements is not None:
            for check_index, previous_measurement in enumerate(previous_z_measurements):
                current_measurement = z_measurements[check_index]
                circuit.append(
                    "DETECTOR",
                    [
                        _rec_target(stim, measurement_count, current_measurement),
                        _rec_target(stim, measurement_count, previous_measurement),
                    ],
                    [
                        float(check_index // geometry.n),
                        float(check_index % geometry.n),
                        2.0,
                        float(round_index),
                    ],
                )
                detector_count += 1
        previous_z_measurements = z_measurements

        _append_x_measurement_round(
            circuit,
            schedule=schedule,
            geometry=geometry,
            x_ancillas=x_ancillas,
            noise=noise_config,
        )
        x_measurements = tuple(
            range(measurement_count, measurement_count + geometry.num_x_checks)
        )
        measurement_count += geometry.num_x_checks
        if previous_x_measurements is not None:
            for check_index, previous_measurement in enumerate(previous_x_measurements):
                current_measurement = x_measurements[check_index]
                circuit.append(
                    "DETECTOR",
                    [
                        _rec_target(stim, measurement_count, current_measurement),
                        _rec_target(stim, measurement_count, previous_measurement),
                    ],
                    [
                        float(check_index // geometry.n),
                        float(check_index % geometry.n),
                        3.0,
                        float(round_index),
                    ],
                )
                detector_count += 1

        if round_index == 0 and final_measurement_basis is not None:
            initial_boundary_detector_count = _append_known_initial_boundary_detectors(
                circuit,
                stim_module=stim,
                geometry=geometry,
                measurement_count=measurement_count,
                basis=final_measurement_basis,
                z_measurements=z_measurements,
                x_measurements=x_measurements,
            )
            detector_count += initial_boundary_detector_count
        previous_x_measurements = x_measurements

    if final_measurement_basis is not None:
        data_measurement_start = measurement_count
        measurement_count = _append_explicit_logical_observables(
            circuit,
            stim_module=stim,
            geometry=geometry,
            measurement_count=measurement_count,
            final_measurement_basis=final_measurement_basis,
            logical_observables=logical_observables,
            noise=noise_config,
        )
        final_data_measurements = tuple(
            range(data_measurement_start, data_measurement_start + geometry.num_data_qubits)
        )
        final_boundary_detector_count = _append_final_boundary_detectors(
            circuit,
            stim_module=stim,
            geometry=geometry,
            measurement_count=measurement_count,
            final_measurement_basis=final_measurement_basis,
            final_data_measurements=final_data_measurements,
            previous_z_measurements=previous_z_measurements,
            previous_x_measurements=previous_x_measurements,
        )
        detector_count += final_boundary_detector_count

    logical_status = (
        "available_from_explicit_caller_support"
        if logical_observables
        else "unavailable"
    )
    boundary_status = (
        "selected_basis_initial_and_final"
        if logical_observables
        else "not_implemented"
    )

    return BBStimCircuitBuildResult(
        circuit=circuit,
        geometry=geometry,
        schedule=schedule,
        rounds=rounds,
        num_data_qubits=geometry.num_data_qubits,
        num_z_ancillas=geometry.num_z_checks,
        num_x_ancillas=geometry.num_x_checks,
        num_observables=circuit.num_observables,
        detector_count=detector_count,
        measurement_count=measurement_count,
        logical_observable_status=logical_status,
        boundary_detector_status=boundary_status,
        metadata=make_bb_stim_circuit_metadata(
            logical_observables=logical_observables,
            initial_boundary_detector_count=initial_boundary_detector_count,
            final_boundary_detector_count=final_boundary_detector_count,
            noise_config=noise_config,
        ),
    )


def sample_bb_dets_and_obs(
    *,
    geometry: BivariateBicycleCodeGeometry,
    rounds: int,
    shots: int,
    seed: int,
    logical_observables: tuple[BBLogicalObservableSpec, ...] = (),
    noise: BBStimNoiseConfig | None = None,
) -> BBStimSampleBatch:
    """Sample raw detector and observable bits from a custom BB Stim circuit."""

    _validate_sample_request(shots=shots, seed=seed)
    noise_config = BBStimNoiseConfig() if noise is None else noise
    result = make_bb_memory_circuit(
        geometry=geometry,
        rounds=rounds,
        logical_observables=logical_observables,
        noise=noise_config,
    )
    sampler = result.circuit.compile_detector_sampler(seed=seed)
    dets_and_obs = sampler.sample(shots=shots, append_observables=True)
    return BBStimSampleBatch(
        dets_and_obs=dets_and_obs,
        num_detectors=result.circuit.num_detectors,
        num_observables=result.circuit.num_observables,
        label=geometry.label,
        rounds=rounds,
        shots=shots,
        seed=seed,
        logical_observable_status=result.logical_observable_status,
        boundary_detector_status=result.boundary_detector_status,
        noise_config=noise_config,
    )


__all__ = [
    "BBLogicalObservableSpec",
    "BBStimNoiseConfig",
    "BBStimCircuitBuildResult",
    "BBStimSampleBatch",
    "bb_logical_supports_to_observable_specs",
    "make_bb_memory_circuit",
    "sample_bb_dets_and_obs",
]
