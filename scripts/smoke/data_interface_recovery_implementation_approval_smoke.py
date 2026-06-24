"""Smoke check for B108DIF data-interface recovery implementation approval."""

from __future__ import annotations

from pathlib import Path
import sys


EXPECTED_ARTIFACT_COUNT = 69
FUTURE_ARTIFACTS = (
    Path("artifacts/data_interface/controlled_data_interface_recovery_implementation.json"),
    Path("artifacts/reports/data_interface_recovery_implementation_report.md"),
)
OPTIONAL_DEBUG_CHECKPOINT = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
)


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _assert_no_future_artifacts() -> None:
    for path in FUTURE_ARTIFACTS:
        if path.exists():
            raise AssertionError("future recovery implementation artifact exists")


def main() -> int:
    before_count = _artifact_inventory_count()
    if before_count != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")
    _assert_no_future_artifacts()
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    import cascade_decoding.evaluation as evaluation

    if hasattr(evaluation, "data_interface_recovery_implementation_approval"):
        raise AssertionError("B108DIF module unexpectedly exported")

    from cascade_decoding.evaluation.data_interface_recovery_implementation_approval import (
        get_data_interface_recovery_implementation_approval_metadata,
        validate_data_interface_recovery_implementation_approval_metadata,
    )

    metadata = get_data_interface_recovery_implementation_approval_metadata()
    validate_data_interface_recovery_implementation_approval_metadata(metadata)

    _assert_no_future_artifacts()
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")
    if _artifact_inventory_count() != before_count:
        raise AssertionError("artifact inventory changed")
    if any(name in sys.modules for name in HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    print("data interface recovery implementation approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
