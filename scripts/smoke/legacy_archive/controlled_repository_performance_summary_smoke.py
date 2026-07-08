"""Smoke check for B79 controlled repository performance summary."""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path


_SOURCE_ARTIFACT = Path(
    "artifacts/repository_performance/controlled_repository_performance_evaluation.json"
)
_SUMMARY_ARTIFACT = Path(
    "artifacts/repository_performance/controlled_repository_performance_summary.json"
)
_B80_ARTIFACT = Path("artifacts/reports/repository_performance_report_draft.md")


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "controlled_repository_performance_summary")
    assert "cascade_decoding.evaluation.controlled_repository_performance_summary" not in sys.modules

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_repository_performance_summary"
    )
    path = module.write_controlled_repository_performance_summary_artifact()
    assert path == _SUMMARY_ARTIFACT
    assert _SOURCE_ARTIFACT.is_file()
    assert _SUMMARY_ARTIFACT.is_file()
    assert not _B80_ARTIFACT.exists()

    source = json.loads(_SOURCE_ARTIFACT.read_text(encoding="utf-8"))
    summary = json.loads(_SUMMARY_ARTIFACT.read_text(encoding="utf-8"))
    module.validate_b78_source_artifact(source)
    module.validate_controlled_repository_performance_summary_artifact(summary)

    assert summary["source_artifact_path"] == str(_SOURCE_ARTIFACT)
    assert len(summary["case_summary_records"]) == 2
    for record in summary["case_summary_records"]:
        assert record["measured_run_count"] == 3
        assert record["total_run_count"] == 4
    assert summary["descriptive_summary_records"]
    assert summary["paper_artifact_usage"] == "none"
    assert summary["paper_comparison_scope"] == "closed"

    files = sorted(path.name for path in _SOURCE_ARTIFACT.parent.iterdir() if path.is_file())
    assert files == [
        "controlled_repository_performance_evaluation.json",
        "controlled_repository_performance_summary.json",
    ]

    print("controlled repository performance summary smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
