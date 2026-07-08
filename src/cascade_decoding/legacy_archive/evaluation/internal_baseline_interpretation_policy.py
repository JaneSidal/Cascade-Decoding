"""Policy constants for B84 internal baseline interpretation artifacts."""

from __future__ import annotations

from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_internal_baseline_interpretation_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b84_internal_baseline_interpretation_artifact"
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b83_internal_baseline_interpretation_approval_gate"
)
SOURCE_ARTIFACT_POLICY: Final[str] = (
    "use_existing_b79_summary_and_b82_presentation_artifacts_only"
)
INTERPRETATION_SCOPE: Final[str] = (
    "same_sample_repository_internal_descriptive_interpretation_only"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
PAPER_ARTIFACT_USAGE: Final[str] = "none"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
REPOSITORY_INTERNAL_ONLY: Final[bool] = True
ARTIFACT_PATH: Final[str] = (
    "artifacts/repository_performance/internal_baseline_interpretation.json"
)
FUTURE_REPORT_PATH: Final[str] = (
    "artifacts/reports/internal_baseline_interpretation_report_draft.md"
)
ALLOWED_SOURCE_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/repository_performance/controlled_repository_performance_summary.json",
    "artifacts/tables/repository_performance_descriptive_table.csv",
    "artifacts/plots/repository_performance_descriptive_plot.svg",
    "artifacts/reports/repository_performance_presentation_note.md",
)
FORBIDDEN_SOURCE_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/repository_performance/controlled_repository_performance_evaluation.json",
    "artifacts/paper_references/controlled_paper_reference_extraction.json",
    "artifacts/comparability/controlled_comparability_matrix.json",
    "artifacts/reports/measured_comparison_report_draft.md",
)
NON_CLAIM_GUARDS: Final[dict[str, bool]] = {
    "repository_performance_claim_established": False,
    "preferential_decoder_conclusion_established": False,
    "statistical_strength_conclusion_established": False,
    "paper_comparison_established": False,
    "paper_reproduction_established": False,
    "runtime_relation_conclusion_established": False,
    "generalization_claim_established": False,
}


def expected_internal_baseline_interpretation_policy_metadata() -> dict[str, Any]:
    """Return fixed B84 interpretation artifact policy metadata."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_artifact_policy": SOURCE_ARTIFACT_POLICY,
        "interpretation_scope": INTERPRETATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
        "artifact_path": ARTIFACT_PATH,
        "future_report_path": FUTURE_REPORT_PATH,
        "allowed_source_artifacts": ALLOWED_SOURCE_ARTIFACTS,
        "forbidden_source_artifacts": FORBIDDEN_SOURCE_ARTIFACTS,
        "non_claim_guards": dict(NON_CLAIM_GUARDS),
    }


def validate_internal_baseline_interpretation_policy_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate fixed B84 interpretation artifact policy metadata."""

    expected = expected_internal_baseline_interpretation_policy_metadata()
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"{key} is not supported")


__all__ = [
    "ALLOWED_SOURCE_ARTIFACTS",
    "ARTIFACT_PATH",
    "ARTIFACT_POLICY",
    "FORBIDDEN_SOURCE_ARTIFACTS",
    "FUTURE_REPORT_PATH",
    "INTERPRETATION_SCOPE",
    "NON_CLAIM_GUARDS",
    "PAPER_ARTIFACT_USAGE",
    "PAPER_COMPARISON_SCOPE",
    "REPOSITORY_INTERNAL_ONLY",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_APPROVAL_POLICY",
    "SOURCE_ARTIFACT_POLICY",
    "expected_internal_baseline_interpretation_policy_metadata",
    "validate_internal_baseline_interpretation_policy_metadata",
]
