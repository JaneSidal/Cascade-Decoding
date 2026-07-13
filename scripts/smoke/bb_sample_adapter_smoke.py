"""Smoke test for splitting BB dets_and_obs into detector bits and gt_obs."""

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
    make_bb_detector_sample_batch,
    make_bb144_code_geometry,
)


def main() -> None:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    rounds = 3
    shots = 6
    expected_detectors = (rounds - 1) * (
        geometry.num_z_checks + geometry.num_x_checks
    ) + (2 * geometry.num_z_checks)

    batch = make_bb_detector_sample_batch(
        geometry=geometry,
        rounds=rounds,
        shots=shots,
        seed=23,
        logical_observables=z_specs,
    )
    assert batch.label == "BB144"
    assert batch.shots == shots
    assert batch.num_detectors == expected_detectors
    assert batch.num_observables == geometry.num_obs
    assert batch.detector_feature_shape == (shots, expected_detectors)
    assert len(batch.detector_coords) == expected_detectors
    assert batch.detector_coord_dim == 4
    assert tuple(batch.detector_bits.shape) == (shots, expected_detectors)
    assert tuple(batch.gt_obs.shape) == (shots, geometry.num_obs)
    assert int(batch.detector_bits.sum()) == 0
    assert int(batch.gt_obs.sum()) == 0
    assert batch.metadata["surface_lattice_projection"] is False
    assert batch.metadata["graph_tensor_created"] is False
    assert batch.metadata["gt_obs_available"] is True

    noisy_batch = make_bb_detector_sample_batch(
        geometry=geometry,
        rounds=rounds,
        shots=shots,
        seed=29,
        logical_observables=z_specs,
        noise=BBStimNoiseConfig(after_clifford_depolarization=0.125),
    )
    assert tuple(noisy_batch.detector_bits.shape) == (shots, expected_detectors)
    assert tuple(noisy_batch.gt_obs.shape) == (shots, geometry.num_obs)
    print("bb sample adapter smoke ok")


if __name__ == "__main__":
    main()
