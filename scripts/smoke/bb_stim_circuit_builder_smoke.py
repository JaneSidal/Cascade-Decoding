"""Smoke test for the minimal BB144 custom Stim circuit builder."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb import (  # noqa: E402
    BBLogicalObservableSpec,
    make_bb144_code_geometry,
    make_bb_memory_circuit,
)


def main() -> None:
    geometry = make_bb144_code_geometry()
    rounds = 3
    result = make_bb_memory_circuit(geometry=geometry, rounds=rounds)
    circuit = result.circuit

    expected_measurements = rounds * (geometry.num_z_checks + geometry.num_x_checks)
    expected_detectors = (rounds - 1) * (geometry.num_z_checks + geometry.num_x_checks)
    assert result.measurement_count == expected_measurements
    assert result.detector_count == expected_detectors
    assert circuit.num_detectors == expected_detectors
    assert circuit.num_observables == 0
    assert result.num_observables == 0
    assert result.logical_observable_status == "unavailable"
    assert result.boundary_detector_status == "not_implemented"
    assert result.metadata["ler_ready"] is False

    sampler = circuit.compile_detector_sampler(seed=123)
    samples = sampler.sample(shots=4, append_observables=True)
    assert tuple(samples.shape) == (4, expected_detectors)

    circuit_text = str(circuit)
    assert "OBSERVABLE_INCLUDE" not in circuit_text
    assert "DETECTOR" in circuit_text
    assert "RX" in circuit_text
    assert "MX" in circuit_text

    explicit_result = make_bb_memory_circuit(
        geometry=geometry,
        rounds=rounds,
        logical_observables=(
            BBLogicalObservableSpec(
                obs_index=0,
                basis="Z",
                data_qubit_indices=tuple(range(geometry.m)),
                support_source="smoke_explicit_support_not_bb_logical_claim",
            ),
        ),
    )
    explicit_circuit = explicit_result.circuit
    explicit_expected_detectors = expected_detectors + (2 * geometry.num_z_checks)
    assert explicit_circuit.num_observables == 1
    assert explicit_result.num_observables == 1
    assert explicit_result.detector_count == explicit_expected_detectors
    assert explicit_circuit.num_detectors == explicit_expected_detectors
    assert explicit_result.logical_observable_status == (
        "available_from_explicit_caller_support"
    )
    assert explicit_result.boundary_detector_status == "selected_basis_initial_and_final"
    assert explicit_result.metadata["logical_observables_created"] is True
    assert explicit_result.metadata["boundary_detectors_created"] is True
    assert explicit_result.metadata["initial_boundary_detector_count"] == geometry.num_z_checks
    assert explicit_result.metadata["final_boundary_detector_count"] == geometry.num_z_checks
    assert explicit_result.metadata["ler_ready"] is False
    explicit_samples = explicit_circuit.compile_detector_sampler(seed=456).sample(
        shots=4,
        append_observables=True,
    )
    assert tuple(explicit_samples.shape) == (4, explicit_expected_detectors + 1)
    assert "OBSERVABLE_INCLUDE" in str(explicit_circuit)
    print("bb stim circuit builder smoke ok")


if __name__ == "__main__":
    main()
