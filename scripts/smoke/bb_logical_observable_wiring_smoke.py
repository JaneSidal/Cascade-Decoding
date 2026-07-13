"""Smoke test wiring extracted BB144 logical supports into Stim observables."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb import (  # noqa: E402
    bb_logical_supports_to_observable_specs,
    extract_bb_logical_supports,
    make_bb144_code_geometry,
    make_bb_memory_circuit,
)


def _check_wired_circuit(*, geometry, rounds: int, specs) -> None:
    result = make_bb_memory_circuit(
        geometry=geometry,
        rounds=rounds,
        logical_observables=specs,
    )
    expected_detectors = (rounds - 1) * (
        geometry.num_z_checks + geometry.num_x_checks
    ) + (2 * geometry.num_z_checks)
    if specs[0].basis == "X":
        expected_detectors = (rounds - 1) * (
            geometry.num_z_checks + geometry.num_x_checks
        ) + (2 * geometry.num_x_checks)
    assert result.detector_count == expected_detectors
    assert result.num_observables == geometry.num_obs
    assert result.circuit.num_observables == geometry.num_obs
    assert result.logical_observable_status == "available_from_explicit_caller_support"
    assert result.boundary_detector_status == "selected_basis_initial_and_final"
    assert result.metadata["logical_observables_created"] is True
    assert result.metadata["boundary_detectors_created"] is True
    assert result.metadata["initial_boundary_detector_count"] == (
        geometry.num_z_checks if specs[0].basis == "Z" else geometry.num_x_checks
    )
    assert result.metadata["final_boundary_detector_count"] == (
        geometry.num_z_checks if specs[0].basis == "Z" else geometry.num_x_checks
    )
    assert result.metadata["ler_ready"] is False

    samples = result.circuit.compile_detector_sampler(seed=789).sample(
        shots=4,
        append_observables=True,
    )
    assert tuple(samples.shape) == (4, expected_detectors + geometry.num_obs)
    assert int(samples.sum()) == 0
    text = str(result.circuit)
    assert text.count("OBSERVABLE_INCLUDE") == geometry.num_obs


def main() -> None:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    rounds = 3

    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    x_specs = bb_logical_supports_to_observable_specs(supports.x_logicals)
    assert len(z_specs) == geometry.num_obs
    assert len(x_specs) == geometry.num_obs
    assert {spec.basis for spec in z_specs} == {"Z"}
    assert {spec.basis for spec in x_specs} == {"X"}
    assert tuple(spec.obs_index for spec in z_specs) == tuple(range(geometry.num_obs))
    assert tuple(spec.obs_index for spec in x_specs) == tuple(range(geometry.num_obs))

    _check_wired_circuit(geometry=geometry, rounds=rounds, specs=z_specs)
    _check_wired_circuit(geometry=geometry, rounds=rounds, specs=x_specs)
    print("bb logical observable wiring smoke ok")


if __name__ == "__main__":
    main()
