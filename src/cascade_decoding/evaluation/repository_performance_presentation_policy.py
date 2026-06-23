"""Policy constants for B82 repository performance presentation artifacts."""

from __future__ import annotations

from typing import Any, Final


TABLE_ARTIFACT_POLICY: Final[str] = (
    "controlled_b82_repository_performance_descriptive_table_artifact"
)
PLOT_ARTIFACT_POLICY: Final[str] = (
    "controlled_b82_repository_performance_descriptive_plot_artifact"
)
NOTE_ARTIFACT_POLICY: Final[str] = (
    "controlled_b82_repository_performance_presentation_note_artifact"
)
SOURCE_POLICY: Final[str] = (
    "controlled_b79_repository_performance_summary_descriptive_only"
)
RESULT_LANGUAGE_SCOPE: Final[str] = (
    "repository_internal_descriptive_presentation_no_claim"
)
PRESENTATION_SCOPE: Final[str] = (
    "bounded_repository_internal_descriptive_presentation"
)
COMPARISON_SCOPE: Final[str] = (
    "repository_internal_same_sample_descriptive_context_only"
)
PAPER_COMPARISON_POLICY: Final[str] = (
    "no_paper_reference_use_no_paper_comparison_no_reproduction_claim"
)
INTERPRETATION_POLICY: Final[str] = (
    "descriptive_presentation_only_no_performance_claim"
)
TABLE_ARTIFACT_PATH: Final[str] = (
    "artifacts/tables/repository_performance_descriptive_table.csv"
)
PLOT_ARTIFACT_PATH: Final[str] = (
    "artifacts/plots/repository_performance_descriptive_plot.svg"
)
NOTE_ARTIFACT_PATH: Final[str] = (
    "artifacts/reports/repository_performance_presentation_note.md"
)
SOURCE_ARTIFACT_PATH: Final[str] = (
    "artifacts/repository_performance/controlled_repository_performance_summary.json"
)


def expected_presentation_policy_metadata() -> dict[str, Any]:
    """Return fixed B82 presentation policy metadata."""

    return {
        "table_artifact_policy": TABLE_ARTIFACT_POLICY,
        "plot_artifact_policy": PLOT_ARTIFACT_POLICY,
        "note_artifact_policy": NOTE_ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "presentation_scope": PRESENTATION_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "table_artifact_path": TABLE_ARTIFACT_PATH,
        "plot_artifact_path": PLOT_ARTIFACT_PATH,
        "note_artifact_path": NOTE_ARTIFACT_PATH,
        "source_artifact_path": SOURCE_ARTIFACT_PATH,
    }


def validate_repository_performance_presentation_policy(
    metadata: dict[str, Any],
) -> None:
    """Validate fixed B82 presentation policy metadata."""

    expected = expected_presentation_policy_metadata()
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"{key} is not supported")


__all__ = [
    "COMPARISON_SCOPE",
    "INTERPRETATION_POLICY",
    "NOTE_ARTIFACT_PATH",
    "NOTE_ARTIFACT_POLICY",
    "PAPER_COMPARISON_POLICY",
    "PLOT_ARTIFACT_PATH",
    "PLOT_ARTIFACT_POLICY",
    "PRESENTATION_SCOPE",
    "RESULT_LANGUAGE_SCOPE",
    "SOURCE_ARTIFACT_PATH",
    "SOURCE_POLICY",
    "TABLE_ARTIFACT_PATH",
    "TABLE_ARTIFACT_POLICY",
    "expected_presentation_policy_metadata",
    "validate_repository_performance_presentation_policy",
]
