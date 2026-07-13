"""Smoke test for BB paper-style baseline setup metadata."""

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
    build_bb_paper_baseline_setup,
    dependency_status,
    extract_bb_logical_supports,
    make_bb144_code_geometry,
)


def main() -> None:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    setup = build_bb_paper_baseline_setup(
        geometry=geometry,
        rounds=3,
        logical_observables=z_specs,
        noise=BBStimNoiseConfig(
            after_clifford_depolarization=0.004,
            before_round_data_depolarization=0.004,
            before_measure_flip_probability=0.004,
            after_reset_flip_probability=0.004,
        ),
    )
    metadata = setup.metadata
    assert metadata["schema_version"] == "bb_paper_baseline_setup_v0"
    assert metadata["label"] == "BB144"
    assert metadata["num_detectors"] == 432
    assert metadata["num_observables"] == 12
    assert metadata["detector_matrix_shape"][0] == 432
    assert metadata["logical_matrix_shape"][0] == 12
    assert metadata["num_fault_mechanisms"] > 0
    assert metadata["detector_matrix_nnz"] > 0
    assert metadata["max_detector_error_weight"] >= 2
    assert metadata["paper_level_claim"] is False
    assert dependency_status()["stim"] is True
    print("bb paper baseline setup smoke ok")


if __name__ == "__main__":
    main()
