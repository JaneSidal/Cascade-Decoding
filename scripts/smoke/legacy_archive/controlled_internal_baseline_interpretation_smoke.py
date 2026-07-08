"""Smoke check for B84 controlled internal baseline interpretation artifact."""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path


_ARTIFACT = Path("artifacts/repository_performance/internal_baseline_interpretation.json")
_FUTURE_REPORT = Path("artifacts/reports/internal_baseline_interpretation_report_draft.md")
_REPOSITORY_PERFORMANCE_FILES = [
    "controlled_repository_performance_evaluation.json",
    "controlled_repository_performance_summary.json",
    "internal_baseline_interpretation.json",
]


def main() -> int:
    evaluation = importlib.import_module("cascade_decoding.evaluation")
    assert not hasattr(evaluation, "controlled_internal_baseline_interpretation")
    assert "cascade_decoding.evaluation.controlled_internal_baseline_interpretation" not in sys.modules

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_internal_baseline_interpretation"
    )
    path = module.write_controlled_internal_baseline_interpretation_artifact()
    assert path == _ARTIFACT
    assert _ARTIFACT.is_file()
    assert not _FUTURE_REPORT.exists()
    text = _ARTIFACT.read_text(encoding="utf-8")
    assert text.endswith("\n")
    artifact = json.loads(text)
    module.validate_controlled_internal_baseline_interpretation_artifact(artifact)

    assert artifact["schema_version"] == "controlled_internal_baseline_interpretation_v0"
    assert artifact["artifact_policy"] == "controlled_b84_internal_baseline_interpretation_artifact"
    assert artifact["source_approval_policy"] == "controlled_b83_internal_baseline_interpretation_approval_gate"
    assert artifact["source_artifact_policy"] == "use_existing_b79_summary_and_b82_presentation_artifacts_only"
    assert artifact["interpretation_scope"] == "same_sample_repository_internal_descriptive_interpretation_only"
    assert artifact["result_language_scope"] == "descriptive_only_no_claim"
    assert artifact["paper_artifact_usage"] == "none"
    assert artifact["paper_comparison_scope"] == "closed"
    assert artifact["repository_internal_only"] is True
    assert artifact["future_report_path"] == str(_FUTURE_REPORT)
    assert len(artifact["case_interpretation_records"]) == 2
    assert len(artifact["descriptive_difference_records"]) == 6
    for record in artifact["case_interpretation_records"]:
        assert record["record_type"] == "internal_baseline_case_interpretation_record"
        assert record["model_records_present"] is True
        assert record["same_sample_baseline_records_present"] is True
        assert record["paired_context_present"] is True
        assert record["descriptive_difference_records_present"] is True
        assert record["interpretation_label"] == "descriptive_only_no_claim"
        assert record["no_preferential_decoder_conclusion"] is True
        assert record["no_statistical_significance_claim"] is True
        assert record["no_generalization_claim"] is True
        assert record["no_paper_comparison"] is True
    for record in artifact["descriptive_difference_records"]:
        assert record["interpretation_label"] == "descriptive_only_no_claim"
        assert record["no_preferential_decoder_conclusion"] is True
        assert record["no_statistical_significance_claim"] is True
        assert record["no_generalization_claim"] is True
        assert record["no_paper_comparison"] is True
    assert artifact["non_claim_guards"] == {
        "repository_performance_claim_established": False,
        "preferential_decoder_conclusion_established": False,
        "statistical_strength_conclusion_established": False,
        "paper_comparison_established": False,
        "paper_reproduction_established": False,
        "runtime_relation_conclusion_established": False,
        "generalization_claim_established": False,
    }
    assert sorted(path.name for path in Path("artifacts/repository_performance").iterdir() if path.is_file()) == _REPOSITORY_PERFORMANCE_FILES
    print("controlled internal baseline interpretation smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
