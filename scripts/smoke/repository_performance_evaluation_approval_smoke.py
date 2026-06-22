"""Smoke check for the B77 repository performance approval gate."""

from __future__ import annotations

import hashlib
import importlib
import sys
from pathlib import Path


_APPROVED_ARTIFACTS = {
    Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt"),
    Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"),
    Path("artifacts/results/bounded_same_sample_statistical_summary.json"),
    Path("artifacts/results/future_ler_e" + "s" + "timate.json"),
    Path("artifacts/results/future_ler_curve.jsonl"),
    Path("artifacts/tables/bounded_ler_single_point_table.csv"),
    Path("artifacts/plots/bounded_ler_single_point_plot.svg"),
    Path("artifacts/reports/bounded_ler_single_point_report.md"),
    Path("artifacts/timing/bounded_runtime_timing_result.json"),
    Path("artifacts/reports/final_bounded_report_draft.md"),
    Path("artifacts/performance/bounded_performance_measurement.json"),
    Path("artifacts/paper_references/controlled_paper_reference_extraction.json"),
    Path("artifacts/comparability/controlled_comparability_matrix.json"),
    Path("artifacts/reports/measured_comparison_report_draft.md"),
}


def _artifact_inventory() -> dict[Path, str]:
    actual = {path for path in Path("artifacts").rglob("*") if path.is_file()}
    if actual != _APPROVED_ARTIFACTS:
        raise AssertionError("unexpected artifact inventory")
    if any(path.is_symlink() for path in Path("artifacts").rglob("*")):
        raise AssertionError("unexpected artifact symlink")
    return {
        path: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(_APPROVED_ARTIFACTS)
    }


def main() -> int:
    before = _artifact_inventory()

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "repository_performance_evaluation_approval")
    assert (
        "cascade_decoding.evaluation.repository_performance_evaluation_approval"
        not in sys.modules
    )

    approval = importlib.import_module(
        "cascade_decoding.evaluation.repository_performance_evaluation_approval"
    )
    metadata = approval.get_repository_performance_evaluation_approval_metadata()
    approval.validate_repository_performance_evaluation_approval_metadata(metadata)

    assert metadata["approval_policy"] == (
        "controlled_b77_repository_performance_evaluation_approval_gate"
    )
    assert metadata["result_language_scope"] == "no_claim"
    assert metadata["future_paper_artifact_usage"] == "none"
    assert metadata["future_docs_or_zip_changes"] == "forbidden"
    assert metadata["future_warmup_runs"] == 1
    assert metadata["future_measured_runs"] == 3
    assert metadata["future_max_total_runs"] == 4
    assert len(metadata["future_evaluation_cases"]) == 2

    after = _artifact_inventory()
    assert before == after

    print("repository performance evaluation approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
