"""Controlled B74 comparability-matrix policy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


SCHEMA_VERSION: Final[str] = "controlled_comparability_matrix_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b74_comparability_matrix_artifact"
SOURCE_POLICY: Final[str] = (
    "controlled_b73_paper_references_plus_static_repo_condition_metadata"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "no_measured_comparison_claim"
COMPARISON_POLICY: Final[str] = (
    "comparability_assessment_only_no_metric_comparison"
)
REPRODUCTION_POLICY: Final[str] = "no_paper_reproduction_claim"
FUTURE_USE_POLICY: Final[str] = "b75_measured_comparison_report_draft_input_only"
CLAIM_SCOPE: Final[str] = "no_project_performance_or_paper_claim"
REPOSITORY_RESULT_USAGE: Final[str] = "condition_metadata_only_no_metric_values"
PAPER_REFERENCE_USAGE: Final[str] = (
    "record_keys_source_locators_and_context_only_no_outcome_values"
)
ARTIFACT_PATH: Final[str] = "artifacts/comparability/controlled_comparability_matrix.json"
SOURCE_ARTIFACT_PATH: Final[str] = (
    "artifacts/paper_references/controlled_paper_reference_extraction.json"
)


@dataclass(frozen=True)
class ComparabilityMatrixPolicy:
    """Closed policy metadata for the B74 comparability matrix."""

    schema_version: str = SCHEMA_VERSION
    artifact_policy: str = ARTIFACT_POLICY
    source_policy: str = SOURCE_POLICY
    result_language_scope: str = RESULT_LANGUAGE_SCOPE
    comparison_policy: str = COMPARISON_POLICY
    reproduction_policy: str = REPRODUCTION_POLICY
    future_use_policy: str = FUTURE_USE_POLICY
    claim_scope: str = CLAIM_SCOPE
    repository_result_usage: str = REPOSITORY_RESULT_USAGE
    paper_reference_usage: str = PAPER_REFERENCE_USAGE
    artifact_path: str = ARTIFACT_PATH
    source_artifact_path: str = SOURCE_ARTIFACT_PATH
    arbitrary_source_path_allowed: bool = False
    arbitrary_output_path_allowed: bool = False
    generic_comparison_api_allowed: bool = False
    benchmark_api_allowed: bool = False
    performance_api_allowed: bool = False
    report_generation_api_allowed: bool = False
    metric_comparison_allowed: bool = False
    repo_vs_paper_conclusion_allowed: bool = False
    paper_reproduction_claim_allowed: bool = False
    paper_outcome_value_copying_allowed: bool = False
    repository_metric_value_copying_allowed: bool = False

    def __post_init__(self) -> None:
        validate_comparability_matrix_policy(self)


def validate_comparability_matrix_policy(policy: ComparabilityMatrixPolicy) -> None:
    """Validate that the B74 policy stays fixed and closed."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "comparison_policy": COMPARISON_POLICY,
        "reproduction_policy": REPRODUCTION_POLICY,
        "future_use_policy": FUTURE_USE_POLICY,
        "claim_scope": CLAIM_SCOPE,
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "paper_reference_usage": PAPER_REFERENCE_USAGE,
        "artifact_path": ARTIFACT_PATH,
        "source_artifact_path": SOURCE_ARTIFACT_PATH,
    }
    for field_name, expected_value in expected.items():
        if getattr(policy, field_name) != expected_value:
            raise ValueError(f"{field_name} is not supported")

    closed_gates = (
        policy.arbitrary_source_path_allowed,
        policy.arbitrary_output_path_allowed,
        policy.generic_comparison_api_allowed,
        policy.benchmark_api_allowed,
        policy.performance_api_allowed,
        policy.report_generation_api_allowed,
        policy.metric_comparison_allowed,
        policy.repo_vs_paper_conclusion_allowed,
        policy.paper_reproduction_claim_allowed,
        policy.paper_outcome_value_copying_allowed,
        policy.repository_metric_value_copying_allowed,
    )
    if any(closed_gates):
        raise ValueError("B74 closed gates must remain closed")


def build_comparability_matrix_policy() -> ComparabilityMatrixPolicy:
    """Return the fixed B74 policy object."""

    return ComparabilityMatrixPolicy()


__all__ = [
    "ARTIFACT_PATH",
    "ARTIFACT_POLICY",
    "CLAIM_SCOPE",
    "COMPARISON_POLICY",
    "FUTURE_USE_POLICY",
    "PAPER_REFERENCE_USAGE",
    "REPOSITORY_RESULT_USAGE",
    "REPRODUCTION_POLICY",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_ARTIFACT_PATH",
    "SOURCE_POLICY",
    "ComparabilityMatrixPolicy",
    "build_comparability_matrix_policy",
    "validate_comparability_matrix_policy",
]
