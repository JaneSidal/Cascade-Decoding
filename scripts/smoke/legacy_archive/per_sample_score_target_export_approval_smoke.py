"""Smoke check for the B102PSD per-sample export approval gate."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path


_FUTURE_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json"),
    Path("artifacts/tables/per_sample_score_target_availability_table.csv"),
    Path("artifacts/reports/per_sample_score_target_export_report_draft.md"),
)
_OPTIONAL_DEBUG_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt")


def _artifact_inventory() -> set[Path]:
    return {path for path in Path("artifacts").rglob("*") if path.is_file()}


def _assert_future_artifacts_absent() -> None:
    future_dir = Path("artifacts/per_sample_diagnostics")
    if future_dir.exists() and any(path.is_file() for path in future_dir.rglob("*")):
        raise AssertionError("unexpected per-sample diagnostic artifact")
    if any(path.exists() for path in _FUTURE_ARTIFACTS):
        raise AssertionError("unexpected future per-sample export artifact")


def main() -> int:
    before = _artifact_inventory()
    if len(before) != 61:
        raise AssertionError("unexpected starting artifact inventory")
    _assert_future_artifacts_absent()
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "per_sample_score_target_export_approval"):
        raise AssertionError("B102PSD module unexpectedly exported")
    if "cascade_decoding.evaluation.per_sample_score_target_export_approval" in sys.modules:
        raise AssertionError("B102PSD module imported before direct smoke import")

    approval = importlib.import_module(
        "cascade_decoding.evaluation.per_sample_score_target_export_approval"
    )
    metadata = approval.get_per_sample_score_target_export_approval_metadata()
    approval.validate_per_sample_score_target_export_approval_metadata(metadata)

    if metadata["approval_policy"] != "controlled_b102psd_per_sample_score_target_export_approval_gate":
        raise AssertionError("unexpected approval policy")
    if len(metadata["future_per_sample_export_cases"]) != 8:
        raise AssertionError("unexpected export case count")
    if len(metadata["future_per_sample_field_groups"]) != 7:
        raise AssertionError("unexpected field group count")
    if tuple(metadata["future_generated_artifact_paths"]) != tuple(str(path) for path in _FUTURE_ARTIFACTS):
        raise AssertionError("unexpected future artifact boundary")
    if metadata["future_threshold_sweep_execution_allowed"] is not False:
        raise AssertionError("threshold sweep boundary opened")
    if metadata["future_calibration_execution_allowed"] is not False:
        raise AssertionError("calibration boundary opened")
    if metadata["future_training_allowed"] is not False:
        raise AssertionError("training boundary opened")
    if metadata["future_retraining_allowed"] is not False:
        raise AssertionError("retraining boundary opened")
    if metadata["future_debug_checkpoint_usage"] != "forbidden":
        raise AssertionError("debug checkpoint boundary opened")
    if metadata["future_full_raw_input_tensor_export"] != "forbidden":
        raise AssertionError("raw input tensor export boundary opened")
    if metadata["future_paper_outcome_value_usage"] != "forbidden":
        raise AssertionError("paper value boundary opened")
    if metadata["paper_comparison_scope"] != "closed":
        raise AssertionError("paper comparison boundary opened")
    if metadata["paper_reproduction_scope"] != "closed":
        raise AssertionError("paper reproduction boundary opened")

    after = _artifact_inventory()
    if before != after:
        raise AssertionError("artifact inventory changed")
    _assert_future_artifacts_absent()
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    print("per sample score target export approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
