"""Policy constants for B79 repository performance summary artifacts."""

from __future__ import annotations

from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_repository_performance_summary_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b79_repository_performance_summary_artifact"
)
SOURCE_POLICY: Final[str] = (
    "controlled_b78_repository_performance_evaluation_records_only"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
SUMMARY_SCOPE: Final[str] = "bounded_repository_internal_descriptive_summary"
COMPARISON_SCOPE: Final[str] = (
    "repository_internal_same_sample_descriptive_summary_only"
)
PAPER_COMPARISON_POLICY: Final[str] = (
    "no_paper_reference_use_no_paper_comparison_no_reproduction_claim"
)
INTERPRETATION_POLICY: Final[str] = (
    "descriptive_summary_only_no_performance_claim"
)
REPORT_POLICY: Final[str] = "no_report_generation_b80_required"
ARTIFACT_CREATION_SCOPE: Final[str] = "repository_performance_summary_json_only"
CLAIM_SCOPE: Final[str] = "no_repository_performance_or_generalization_claim"
PAPER_ARTIFACT_USAGE: Final[str] = "none"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
REPOSITORY_INTERNAL_ONLY: Final[bool] = True
ARTIFACT_PATH: Final[str] = (
    "artifacts/repository_performance/controlled_repository_performance_summary.json"
)
SOURCE_ARTIFACT_PATH: Final[str] = (
    "artifacts/repository_performance/controlled_repository_performance_evaluation.json"
)
FUTURE_REPORT_ARTIFACT_PATH: Final[str] = (
    "artifacts/reports/repository_performance_report_draft.md"
)
SOURCE_SCHEMA_VERSION: Final[str] = (
    "controlled_repository_performance_evaluation_execution_v0"
)
SOURCE_ARTIFACT_POLICY: Final[str] = (
    "controlled_b78_repository_performance_evaluation_execution_artifact"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b77_repository_performance_evaluation_approval_gate"
)
SOURCE_EXECUTION_SCOPE: Final[str] = (
    "bounded_dev_scale_repository_internal_performance_evaluation"
)
SOURCE_COMPARISON_SCOPE: Final[str] = (
    "repository_internal_same_sample_descriptive_records_only"
)
RUN_ROLES: Final[tuple[str, ...]] = ("warmup", "measured", "measured", "measured")
EVALUATION_CASES: Final[tuple[dict[str, object], ...]] = (
    {
        "case_id": "repo_perf_d3_p001_shots128_seed0",
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 128,
        "seed": 0,
        "threshold": 0.5,
        "case_scope": "bounded_dev_scale_repository_internal",
    },
    {
        "case_id": "repo_perf_d3_p003_shots128_seed1",
        "physical_error_rate": 0.003,
        "distance": 3,
        "rounds": 3,
        "shots": 128,
        "seed": 1,
        "threshold": 0.5,
        "case_scope": "bounded_dev_scale_repository_internal",
    },
)


def expected_policy_metadata() -> dict[str, Any]:
    """Return the fixed B79 policy metadata."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "summary_scope": SUMMARY_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "report_policy": REPORT_POLICY,
        "artifact_creation_scope": ARTIFACT_CREATION_SCOPE,
        "claim_scope": CLAIM_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
        "source_artifact_path": SOURCE_ARTIFACT_PATH,
        "future_report_artifact_path": FUTURE_REPORT_ARTIFACT_PATH,
    }


def validate_repository_performance_summary_policy(metadata: dict[str, Any]) -> None:
    """Validate fixed B79 policy metadata."""

    expected = expected_policy_metadata()
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"{key} is not supported")


__all__ = [
    "ARTIFACT_PATH",
    "ARTIFACT_POLICY",
    "CLAIM_SCOPE",
    "COMPARISON_SCOPE",
    "EVALUATION_CASES",
    "FUTURE_REPORT_ARTIFACT_PATH",
    "INTERPRETATION_POLICY",
    "PAPER_ARTIFACT_USAGE",
    "PAPER_COMPARISON_POLICY",
    "PAPER_COMPARISON_SCOPE",
    "REPOSITORY_INTERNAL_ONLY",
    "REPORT_POLICY",
    "RESULT_LANGUAGE_SCOPE",
    "RUN_ROLES",
    "SCHEMA_VERSION",
    "SOURCE_APPROVAL_POLICY",
    "SOURCE_ARTIFACT_PATH",
    "SOURCE_ARTIFACT_POLICY",
    "SOURCE_COMPARISON_SCOPE",
    "SOURCE_EXECUTION_SCOPE",
    "SOURCE_POLICY",
    "SOURCE_SCHEMA_VERSION",
    "SUMMARY_SCOPE",
    "expected_policy_metadata",
    "validate_repository_performance_summary_policy",
]
