"""Controlled B73 paper-reference extraction policy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


SCHEMA_VERSION: Final[str] = "controlled_paper_reference_extraction_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b73_paper_reference_extraction_artifact"
SOURCE_POLICY: Final[str] = "controlled_static_paper_reference_metadata_only"
RESULT_LANGUAGE_SCOPE: Final[str] = "no_repo_claim"
EXTRACTION_POLICY: Final[str] = (
    "controlled_static_reference_extraction_no_runtime_pdf_parsing"
)
COMPARISON_POLICY: Final[str] = "no_repo_comparison_no_reproduction_claim"
FUTURE_USE_POLICY: Final[str] = "b74_comparability_matrix_input_only"
CLAIM_SCOPE: Final[str] = "no_project_performance_claim"
REPOSITORY_RESULT_USAGE: Final[str] = "none"
PAPER_REFERENCE_SCOPE: Final[str] = "paper_reported_reference_metadata_only"
FUTURE_REQUIRED_STEP: Final[str] = "B74_controlled_comparability_matrix"
ARTIFACT_PATH: Final[str] = (
    "artifacts/paper_references/controlled_paper_reference_extraction.json"
)


@dataclass(frozen=True)
class PaperReferenceExtractionPolicy:
    """Closed policy metadata for the B73 static extraction boundary."""

    schema_version: str = SCHEMA_VERSION
    artifact_policy: str = ARTIFACT_POLICY
    source_policy: str = SOURCE_POLICY
    result_language_scope: str = RESULT_LANGUAGE_SCOPE
    extraction_policy: str = EXTRACTION_POLICY
    comparison_policy: str = COMPARISON_POLICY
    future_use_policy: str = FUTURE_USE_POLICY
    claim_scope: str = CLAIM_SCOPE
    repository_result_usage: str = REPOSITORY_RESULT_USAGE
    paper_reference_scope: str = PAPER_REFERENCE_SCOPE
    future_required_step: str = FUTURE_REQUIRED_STEP
    artifact_path: str = ARTIFACT_PATH
    static_metadata_only: bool = True
    runtime_pdf_parsing_allowed: bool = False
    network_access_allowed: bool = False
    repository_result_read_allowed: bool = False
    repository_comparison_allowed: bool = False
    paper_reproduction_claim_allowed: bool = False
    project_performance_claim_allowed: bool = False
    arbitrary_output_path_allowed: bool = False
    generic_extraction_api_allowed: bool = False
    parser_api_allowed: bool = False
    comparison_api_allowed: bool = False

    def __post_init__(self) -> None:
        validate_paper_reference_extraction_policy(self)


def validate_paper_reference_extraction_policy(
    policy: PaperReferenceExtractionPolicy,
) -> None:
    """Validate the B73 policy object is the fixed closed-gate policy."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "extraction_policy": EXTRACTION_POLICY,
        "comparison_policy": COMPARISON_POLICY,
        "future_use_policy": FUTURE_USE_POLICY,
        "claim_scope": CLAIM_SCOPE,
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "paper_reference_scope": PAPER_REFERENCE_SCOPE,
        "future_required_step": FUTURE_REQUIRED_STEP,
        "artifact_path": ARTIFACT_PATH,
    }
    for field_name, expected_value in expected.items():
        if getattr(policy, field_name) != expected_value:
            raise ValueError(f"{field_name} is not supported")

    if not policy.static_metadata_only:
        raise ValueError("B73 must remain static metadata only")

    closed_gates = (
        policy.runtime_pdf_parsing_allowed,
        policy.network_access_allowed,
        policy.repository_result_read_allowed,
        policy.repository_comparison_allowed,
        policy.paper_reproduction_claim_allowed,
        policy.project_performance_claim_allowed,
        policy.arbitrary_output_path_allowed,
        policy.generic_extraction_api_allowed,
        policy.parser_api_allowed,
        policy.comparison_api_allowed,
    )
    if any(closed_gates):
        raise ValueError("B73 closed gates must remain closed")


def build_paper_reference_extraction_policy() -> PaperReferenceExtractionPolicy:
    """Return the fixed B73 policy object."""

    return PaperReferenceExtractionPolicy()


__all__ = [
    "ARTIFACT_PATH",
    "ARTIFACT_POLICY",
    "CLAIM_SCOPE",
    "COMPARISON_POLICY",
    "EXTRACTION_POLICY",
    "FUTURE_REQUIRED_STEP",
    "FUTURE_USE_POLICY",
    "PAPER_REFERENCE_SCOPE",
    "REPOSITORY_RESULT_USAGE",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_POLICY",
    "PaperReferenceExtractionPolicy",
    "build_paper_reference_extraction_policy",
    "validate_paper_reference_extraction_policy",
]
