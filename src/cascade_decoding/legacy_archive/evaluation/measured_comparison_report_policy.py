"""Controlled B75 measured-comparison report draft policy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


SCHEMA_VERSION: Final[str] = "controlled_measured_comparison_report_draft_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b75_measured_comparison_report_draft_artifact"
)
SOURCE_POLICY: Final[str] = (
    "controlled_b74_comparability_matrix_condition_alignment_only"
)
RESULT_LANGUAGE_SCOPE: Final[str] = (
    "condition_alignment_and_non_comparability_only"
)
COMPARISON_POLICY: Final[str] = "no_metric_comparison_no_repo_vs_paper_conclusion"
REPRODUCTION_POLICY: Final[str] = "no_paper_reproduction_claim"
CLAIM_POLICY: Final[str] = "no_performance_or_paper_result_claim"
FUTURE_AUDIT_POLICY: Final[str] = (
    "audit_053_final_measured_comparison_claim_language_required"
)
ARTIFACT_PATH: Final[str] = "artifacts/reports/measured_comparison_report_draft.md"
SOURCE_ARTIFACT_PATH: Final[str] = (
    "artifacts/comparability/controlled_comparability_matrix.json"
)


@dataclass(frozen=True)
class MeasuredComparisonReportPolicy:
    """Closed policy metadata for the B75 report draft boundary."""

    schema_version: str = SCHEMA_VERSION
    artifact_policy: str = ARTIFACT_POLICY
    source_policy: str = SOURCE_POLICY
    result_language_scope: str = RESULT_LANGUAGE_SCOPE
    comparison_policy: str = COMPARISON_POLICY
    reproduction_policy: str = REPRODUCTION_POLICY
    claim_policy: str = CLAIM_POLICY
    future_audit_policy: str = FUTURE_AUDIT_POLICY
    artifact_path: str = ARTIFACT_PATH
    source_artifact_path: str = SOURCE_ARTIFACT_PATH
    arbitrary_source_path_allowed: bool = False
    arbitrary_output_path_allowed: bool = False
    generic_report_api_allowed: bool = False
    generic_comparison_api_allowed: bool = False
    benchmark_api_allowed: bool = False
    performance_api_allowed: bool = False
    metric_comparison_allowed: bool = False
    repo_vs_paper_conclusion_allowed: bool = False
    paper_reproduction_claim_allowed: bool = False
    paper_outcome_value_copying_allowed: bool = False
    repository_metric_value_copying_allowed: bool = False

    def __post_init__(self) -> None:
        validate_measured_comparison_report_policy(self)


def validate_measured_comparison_report_policy(
    policy: MeasuredComparisonReportPolicy,
) -> None:
    """Validate the fixed B75 closed report-draft policy."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "comparison_policy": COMPARISON_POLICY,
        "reproduction_policy": REPRODUCTION_POLICY,
        "claim_policy": CLAIM_POLICY,
        "future_audit_policy": FUTURE_AUDIT_POLICY,
        "artifact_path": ARTIFACT_PATH,
        "source_artifact_path": SOURCE_ARTIFACT_PATH,
    }
    for field_name, expected_value in expected.items():
        if getattr(policy, field_name) != expected_value:
            raise ValueError(f"{field_name} is not supported")

    closed_gates = (
        policy.arbitrary_source_path_allowed,
        policy.arbitrary_output_path_allowed,
        policy.generic_report_api_allowed,
        policy.generic_comparison_api_allowed,
        policy.benchmark_api_allowed,
        policy.performance_api_allowed,
        policy.metric_comparison_allowed,
        policy.repo_vs_paper_conclusion_allowed,
        policy.paper_reproduction_claim_allowed,
        policy.paper_outcome_value_copying_allowed,
        policy.repository_metric_value_copying_allowed,
    )
    if any(closed_gates):
        raise ValueError("B75 closed gates must remain closed")


def build_measured_comparison_report_policy() -> MeasuredComparisonReportPolicy:
    """Return the fixed B75 policy object."""

    return MeasuredComparisonReportPolicy()


__all__ = [
    "ARTIFACT_PATH",
    "ARTIFACT_POLICY",
    "CLAIM_POLICY",
    "COMPARISON_POLICY",
    "FUTURE_AUDIT_POLICY",
    "REPRODUCTION_POLICY",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_ARTIFACT_PATH",
    "SOURCE_POLICY",
    "MeasuredComparisonReportPolicy",
    "build_measured_comparison_report_policy",
    "validate_measured_comparison_report_policy",
]
