"""Policy constants for B85 internal baseline interpretation report drafts."""

from __future__ import annotations

from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_internal_baseline_interpretation_report_draft_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b85_internal_baseline_interpretation_report_draft_artifact"
)
SOURCE_POLICY: Final[str] = "controlled_b84_internal_baseline_interpretation_artifact_only"
RESULT_LANGUAGE_SCOPE: Final[str] = "repository_internal_descriptive_report_no_claim"
REPORT_SCOPE: Final[str] = "repository_internal_baseline_interpretation_report_draft"
COMPARISON_SCOPE: Final[str] = "same_sample_repository_internal_descriptive_context_only"
PAPER_COMPARISON_POLICY: Final[str] = (
    "no_paper_reference_use_no_paper_comparison_no_reproduction_claim"
)
INTERPRETATION_POLICY: Final[str] = (
    "descriptive_internal_baseline_interpretation_only_no_performance_claim"
)
FUTURE_AUDIT_POLICY: Final[str] = (
    "audit_063_internal_baseline_interpretation_claim_language_required"
)
ARTIFACT_PATH: Final[str] = (
    "artifacts/reports/internal_baseline_interpretation_report_draft.md"
)
SOURCE_ARTIFACT_PATH: Final[str] = (
    "artifacts/repository_performance/internal_baseline_interpretation.json"
)


def expected_internal_baseline_interpretation_report_policy_metadata() -> dict[str, Any]:
    """Return fixed B85 report policy metadata."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "report_scope": REPORT_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "future_audit_policy": FUTURE_AUDIT_POLICY,
        "artifact_path": ARTIFACT_PATH,
        "source_artifact_path": SOURCE_ARTIFACT_PATH,
    }


def validate_internal_baseline_interpretation_report_policy(
    metadata: dict[str, Any],
) -> None:
    """Validate fixed B85 report policy metadata."""

    expected = expected_internal_baseline_interpretation_report_policy_metadata()
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"{key} is not supported")


__all__ = [
    "ARTIFACT_PATH",
    "ARTIFACT_POLICY",
    "COMPARISON_SCOPE",
    "FUTURE_AUDIT_POLICY",
    "INTERPRETATION_POLICY",
    "PAPER_COMPARISON_POLICY",
    "REPORT_SCOPE",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_ARTIFACT_PATH",
    "SOURCE_POLICY",
    "expected_internal_baseline_interpretation_report_policy_metadata",
    "validate_internal_baseline_interpretation_report_policy",
]
