"""Validation-only smoke for B88 controlled larger-scale benchmark execution."""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path


_B88_ARTIFACT = Path(
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json"
)
_FORBIDDEN_FUTURE_ARTIFACTS = (
    Path("artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json"),
    Path("artifacts/reports/larger_scale_benchmark_report_draft.md"),
    Path("artifacts/tables/larger_scale_benchmark_descriptive_table.csv"),
    Path("artifacts/plots/larger_scale_benchmark_descriptive_plot.svg"),
    Path("artifacts/reports/larger_scale_benchmark_presentation_note.md"),
)


def _artifact_inventory() -> set[Path]:
    root = Path("artifacts")
    if not root.exists():
        raise AssertionError("artifacts directory is required")
    files = {path for path in root.rglob("*") if path.is_file()}
    if any(path.is_symlink() for path in root.rglob("*")):
        raise AssertionError("unexpected artifact symlink")
    return files


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "controlled_larger_scale_benchmark_execution")
    assert (
        "cascade_decoding.evaluation.controlled_larger_scale_benchmark_execution"
        not in sys.modules
    )

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_larger_scale_benchmark_execution"
    )
    assert _B88_ARTIFACT.is_file()
    artifact = json.loads(_B88_ARTIFACT.read_text(encoding="utf-8"))
    module.validate_controlled_larger_scale_benchmark_execution_artifact(artifact)
    assert artifact["schema_version"] == "controlled_larger_scale_benchmark_evaluation_v0"
    assert artifact["artifact_policy"] == "controlled_b88_larger_scale_benchmark_execution"
    assert artifact["source_approval_policy"] == "controlled_b87_larger_scale_benchmark_approval_gate"
    assert len(artifact["benchmark_cases"]) == 8
    assert len(artifact["raw_case_execution_records"]) == 32
    assert len(artifact["bounded_model_metric_records"]) == 24
    assert len(artifact["bounded_same_sample_baseline_metric_records"]) == 24
    assert len(artifact["paired_count_metadata"]) == 24
    assert artifact["paper_artifact_usage"] == "none"
    assert artifact["paper_comparison_scope"] == "closed"
    assert artifact["paper_reproduction_scope"] == "closed"
    assert artifact["result_language_scope"] == "no_claim"
    for path in _FORBIDDEN_FUTURE_ARTIFACTS:
        assert not path.exists()
    assert len(_artifact_inventory()) == 23
    print("controlled larger scale benchmark execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
