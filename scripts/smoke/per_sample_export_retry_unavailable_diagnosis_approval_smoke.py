"""Smoke check for B112PSXD unavailable diagnosis approval metadata."""

from __future__ import annotations

import importlib
from pathlib import Path


EXPECTED_ARTIFACT_COUNT = 75
B111_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json"),
    Path("artifacts/tables/per_sample_export_retry_availability_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_after_recovery_report.md"),
)
B109_ARTIFACTS = (
    Path("artifacts/data_interface/controlled_data_interface_recovery_implementation.json"),
    Path("artifacts/reports/data_interface_recovery_implementation_report.md"),
)
FUTURE_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_unavailable_diagnosis.json"),
    Path("artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md"),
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
        "per_sample_export_retry_unavailable_diagnosis_approval",
    ):
        raise AssertionError("B112PSXD module unexpectedly exported")

    before_count = _artifact_count()
    module = importlib.import_module(
        "cascade_decoding.evaluation.per_sample_export_retry_unavailable_diagnosis_approval"
    )
    if _artifact_count() != before_count:
        raise AssertionError("direct import changed artifact inventory")

    metadata = (
        module.get_per_sample_export_retry_unavailable_diagnosis_approval_metadata()
    )
    module.validate_per_sample_export_retry_unavailable_diagnosis_approval_metadata(
        metadata
    )

    if not all(path.is_file() for path in B111_ARTIFACTS):
        raise AssertionError("missing B111PSXI retry artifact")
    if not all(path.is_file() for path in B109_ARTIFACTS):
        raise AssertionError("missing B109DII recovery artifact")
    if any(path.exists() for path in FUTURE_ARTIFACTS):
        raise AssertionError("future B113PSXDI artifact already exists")
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")
    if _artifact_count() != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")

    print("per-sample export retry unavailable diagnosis approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
