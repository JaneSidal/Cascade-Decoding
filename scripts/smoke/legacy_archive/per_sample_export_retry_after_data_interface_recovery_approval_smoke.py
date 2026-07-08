"""Smoke check for B110PSX per-sample export retry approval metadata."""

from __future__ import annotations

import importlib
from pathlib import Path


RECOVERY_ARTIFACTS = (
    Path("artifacts/data_interface/controlled_data_interface_recovery_implementation.json"),
    Path("artifacts/reports/data_interface_recovery_implementation_report.md"),
)
FUTURE_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json"),
    Path("artifacts/tables/per_sample_export_retry_availability_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_after_recovery_report.md"),
)
OPTIONAL_DEBUG_CHECKPOINT = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(
        evaluation,
        "per_sample_export_retry_after_data_interface_recovery_approval",
    ):
        raise AssertionError("B110PSX module unexpectedly exported")

    module = importlib.import_module(
        "cascade_decoding.evaluation.per_sample_export_retry_after_data_interface_recovery_approval"
    )
    metadata = (
        module.get_per_sample_export_retry_after_data_interface_recovery_approval_metadata()
    )
    module.validate_per_sample_export_retry_after_data_interface_recovery_approval_metadata(
        metadata
    )
    for artifact in RECOVERY_ARTIFACTS:
        if not artifact.is_file():
            raise AssertionError("missing B109DII recovery artifact")
    for artifact in FUTURE_ARTIFACTS:
        if artifact.exists():
            raise AssertionError("future B111PSXI artifact already exists")
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")
    if _artifact_count() != 71:
        raise AssertionError("unexpected artifact inventory count")

    print("per-sample export retry after data-interface recovery approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
