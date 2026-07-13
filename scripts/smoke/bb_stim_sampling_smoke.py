"""Smoke test for BB144 custom Stim noise and dets_and_obs sampling."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb import (  # noqa: E402
    BBStimNoiseConfig,
    bb_logical_supports_to_observable_specs,
    extract_bb_logical_supports,
    make_bb144_code_geometry,
    make_bb_memory_circuit,
    sample_bb_dets_and_obs,
)


def main() -> None:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    rounds = 3
    expected_cols = ((rounds - 1) * (geometry.num_z_checks + geometry.num_x_checks)) + (
        2 * geometry.num_z_checks
    ) + geometry.num_obs

    zero_batch = sample_bb_dets_and_obs(
        geometry=geometry,
        rounds=rounds,
        shots=8,
        seed=17,
        logical_observables=z_specs,
    )
    assert zero_batch.num_observables == geometry.num_obs
    assert zero_batch.num_detectors + zero_batch.num_observables == expected_cols
    assert tuple(zero_batch.dets_and_obs.shape) == (8, expected_cols)
    assert int(zero_batch.dets_and_obs.sum()) == 0

    noise = BBStimNoiseConfig(
        after_clifford_depolarization=0.125,
        before_round_data_depolarization=0.125,
        before_measure_flip_probability=0.125,
        after_reset_flip_probability=0.125,
    )
    noisy_result = make_bb_memory_circuit(
        geometry=geometry,
        rounds=rounds,
        logical_observables=z_specs,
        noise=noise,
    )
    noisy_text = str(noisy_result.circuit)
    assert "DEPOLARIZE1(0.125)" in noisy_text
    assert "DEPOLARIZE2(0.125)" in noisy_text
    assert "X_ERROR(0.125)" in noisy_text
    noisy_batch = sample_bb_dets_and_obs(
        geometry=geometry,
        rounds=rounds,
        shots=8,
        seed=19,
        logical_observables=z_specs,
        noise=noise,
    )
    assert tuple(noisy_batch.dets_and_obs.shape) == (8, expected_cols)
    assert noisy_batch.noise_config == noise
    print("bb stim sampling smoke ok")


if __name__ == "__main__":
    main()
