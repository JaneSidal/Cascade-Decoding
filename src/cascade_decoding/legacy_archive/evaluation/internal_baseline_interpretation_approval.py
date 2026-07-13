"""B83 internal baseline interpretation approval gate metadata."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Final


_ALLOWED_SOURCE_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/repository_performance/controlled_repository_performance_summary.json",
    "artifacts/tables/repository_performance_descriptive_table.csv",
    "artifacts/plots/repository_performance_descriptive_plot.svg",
    "artifacts/reports/repository_performance_presentation_note.md",
)
_FORBIDDEN_SOURCE_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/repository_performance/controlled_repository_performance_evaluation.json",
    "artifacts/paper_references/controlled_paper_reference_extraction.json",
    "artifacts/comparability/controlled_comparability_matrix.json",
    "artifacts/reports/measured_comparison_report_draft.md",
)
_ALLOWED_FUTURE_INTERPRETATION: Final[tuple[str, ...]] = (
    "confirm model and same-sample baseline records are both present",
    "present paired repository-internal descriptive context",
    "present controlled descriptive differences only if explicitly labeled descriptive_only_no_claim",
    "no statistical significance claim",
    "no generalization claim",
)
_FORBIDDEN_FUTURE_INTERPRETATION: Final[tuple[str, ...]] = (
    "model better/worse than baseline",
    "performance improvement/regression",
    "faster/slower",
    "speedup",
    "latency conclusion",
    "throughput conclusion",
    "benchmark result",
    "lower/higher LER claim",
    "statistically significant",
    "paper comparison",
    "paper reproduction",
)
_FUTURE_REQUIRED_AUDITS: Final[tuple[str, ...]] = (
    "Audit-061_internal_baseline_interpretation_approval_audit",
    "Audit-062_internal_baseline_interpretation_artifact_audit",
    "Audit-063_internal_baseline_interpretation_report_claim_language_audit",
)
_APPROVAL_METADATA: Final[dict[str, object]] = {
    "approval_policy": "controlled_b83_internal_baseline_interpretation_approval_gate",
    "approval_scope": "repository_internal_same_sample_baseline_interpretation_approval_only",
    "source_artifact_policy": "use_existing_b79_summary_and_b82_presentation_artifacts_only",
    "allowed_source_artifacts": _ALLOWED_SOURCE_ARTIFACTS,
    "forbidden_source_artifacts": _FORBIDDEN_SOURCE_ARTIFACTS,
    "interpretation_scope": "same_sample_repository_internal_descriptive_interpretation_only",
    "allowed_future_interpretation": _ALLOWED_FUTURE_INTERPRETATION,
    "forbidden_future_interpretation": _FORBIDDEN_FUTURE_INTERPRETATION,
    "future_artifact_path": "artifacts/repository_performance/internal_baseline_interpretation.json",
    "future_report_path": "artifacts/reports/internal_baseline_interpretation_report_draft.md",
    "future_required_audits": _FUTURE_REQUIRED_AUDITS,
    "result_language_scope": "descriptive_only_no_claim",
    "paper_comparison_policy": "closed_no_paper_reference_use_no_paper_comparison_no_reproduction_claim",
    "repository_performance_claim_allowed": False,
    "model_vs_baseline_better_worse_claim_allowed": False,
    "paper_comparison_allowed": False,
    "paper_reproduction_claim_allowed": False,
    "statistical_significance_claim_allowed": False,
    "generalization_claim_allowed": False,
    "execution_allowed_in_b83": False,
    "artifact_creation_allowed_in_b83": False,
    "metric_value_reading_allowed_in_b83": False,
    "docs_or_zip_changes_allowed_in_b83": False,
}


def get_internal_baseline_interpretation_approval_metadata() -> dict[str, Any]:
    """Return deterministic fixed metadata for the future interpretation boundary."""

    metadata = deepcopy(_APPROVAL_METADATA)
    validate_internal_baseline_interpretation_approval_metadata(metadata)
    return metadata


def validate_internal_baseline_interpretation_approval_metadata(
    metadata: dict[str, Any],
) -> None:
    """Validate that B83 metadata keeps future interpretation fixed and closed."""

    if metadata != _APPROVAL_METADATA:
        raise ValueError("B83 internal baseline interpretation approval metadata changed")

    if tuple(metadata["allowed_source_artifacts"]) != _ALLOWED_SOURCE_ARTIFACTS:
        raise ValueError("B83 allowed source artifacts are not fixed")
    if tuple(metadata["forbidden_source_artifacts"]) != _FORBIDDEN_SOURCE_ARTIFACTS:
        raise ValueError("B83 forbidden source artifacts are not fixed")
    if tuple(metadata["allowed_future_interpretation"]) != _ALLOWED_FUTURE_INTERPRETATION:
        raise ValueError("B83 allowed future interpretation scope is not fixed")
    if tuple(metadata["forbidden_future_interpretation"]) != _FORBIDDEN_FUTURE_INTERPRETATION:
        raise ValueError("B83 forbidden future interpretation scope is not fixed")
    if tuple(metadata["future_required_audits"]) != _FUTURE_REQUIRED_AUDITS:
        raise ValueError("B83 future audit chain is not fixed")

    if metadata["future_artifact_path"] != "artifacts/repository_performance/internal_baseline_interpretation.json":
        raise ValueError("B83 future artifact path is not fixed")
    if metadata["future_report_path"] != "artifacts/reports/internal_baseline_interpretation_report_draft.md":
        raise ValueError("B83 future report path is not fixed")

    closed_flags = (
        "repository_performance_claim_allowed",
        "model_vs_baseline_better_worse_claim_allowed",
        "paper_comparison_allowed",
        "paper_reproduction_claim_allowed",
        "statistical_significance_claim_allowed",
        "generalization_claim_allowed",
        "execution_allowed_in_b83",
        "artifact_creation_allowed_in_b83",
        "metric_value_reading_allowed_in_b83",
        "docs_or_zip_changes_allowed_in_b83",
    )
    for key in closed_flags:
        if metadata[key] is not False:
            raise ValueError(f"B83 must keep {key} closed")

    if metadata["paper_comparison_policy"] != "closed_no_paper_reference_use_no_paper_comparison_no_reproduction_claim":
        raise ValueError("B83 must not open paper comparison or reproduction")
    if metadata["result_language_scope"] != "descriptive_only_no_claim":
        raise ValueError("B83 must not open claim language")


__all__ = [
    "get_internal_baseline_interpretation_approval_metadata",
    "validate_internal_baseline_interpretation_approval_metadata",
]
