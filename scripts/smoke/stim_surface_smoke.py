"""Stim-dependent L1 smoke checks for generated Surface Code circuits."""

from pathlib import Path


def _nested_sum(value) -> int:
    if isinstance(value, tuple):
        return sum(_nested_sum(item) for item in value)
    return int(value)


def _true_count(value) -> int:
    if isinstance(value, tuple):
        return sum(_true_count(item) for item in value)
    return int(bool(value))


def _assert_repo_context() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    expected = repo_root / "src" / "cascade_decoding"
    assert expected.exists(), f"expected package path missing: {expected}"


def _check_stim_surface() -> None:
    from cascade_decoding.data.stim_surface_adapter import (
        map_stim_detector_samples_to_lattice,
        validate_stim_generated_surface_code,
    )
    from cascade_decoding.geometry.types import MemoryBasis

    for distance in (3, 5):
        for memory_basis in (MemoryBasis.X_MEMORY, MemoryBasis.Z_MEMORY):
            validation = validate_stim_generated_surface_code(
                distance=distance,
                rounds=distance,
                memory_basis=memory_basis,
            )
            assert validation.passed, validation.failures
            assert validation.expected_detector_lattice_shape == (
                distance + 1,
                distance + 1,
                distance + 1,
            )
            assert validation.normalized_detector_time_slices == tuple(
                range(distance + 1)
            )

            zero_row = tuple(0 for _ in range(validation.num_detectors))
            one_row = tuple(1 for _ in range(validation.num_detectors))
            mapping = map_stim_detector_samples_to_lattice(
                dets=(zero_row, one_row),
                distance=distance,
                rounds=distance,
                memory_basis=memory_basis,
            )

            assert mapping.detector_lattice_shape == (
                distance + 1,
                distance + 1,
                distance + 1,
            )
            assert mapping.num_shots == 2
            assert mapping.num_detectors == validation.num_detectors
            assert mapping.detector_coordinate_collision_count == 0
            assert mapping.normalized_detector_time_slices == tuple(
                range(distance + 1)
            )
            assert _true_count(mapping.valid_site_mask) == validation.num_detectors
            assert _nested_sum(mapping.detector_lattice[0]) == 0
            assert _nested_sum(mapping.detector_lattice[1]) == validation.num_detectors


def main() -> int:
    _assert_repo_context()
    _check_stim_surface()
    print("stim surface smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
