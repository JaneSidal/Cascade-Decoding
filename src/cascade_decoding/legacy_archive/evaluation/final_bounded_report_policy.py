"""Dependency-free policy for the B69 final bounded report draft."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final


ALLOWED_FINAL_BOUNDED_REPORT_POLICY_MODES: Final[tuple[str, ...]] = (
    "disabled",
    "bounded_final_report_draft",
    "future_claim_language_audit_requested",
)

SCHEMA_VERSION: Final[str] = "final_bounded_report_draft_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b69_final_bounded_report_draft_artifact"
SOURCE_SCOPE: Final[str] = "existing_bounded_artifacts_only"
RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
REPORT_SCOPE: Final[str] = "bounded_smoke_scale_final_draft"
INTERPRETATION_POLICY: Final[str] = (
    "bounded_smoke_scale_no_performance_or_comparison_claim"
)
COMPARISON_POLICY: Final[str] = "no_comparison_no_speedup_no_regression_claim"
TIMING_POLICY: Final[str] = "raw_timing_artifact_referenced_without_values"
PAPER_REPRODUCTION_POLICY: Final[str] = "no_paper_reproduction_claim"
CLAIM_REVIEW_STATUS: Final[str] = "draft_pending_audit_047"
OUTPUT_PATH: Final[str] = "artifacts/reports/final_bounded_report_draft.md"
INPUT_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt",
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
    "artifacts/results/bounded_same_sample_statistical_summary.json",
    "artifacts/results/future_ler_estimate.json",
    "artifacts/results/future_ler_curve.jsonl",
    "artifacts/tables/bounded_ler_single_point_table.csv",
    "artifacts/plots/bounded_ler_single_point_plot.svg",
    "artifacts/reports/bounded_ler_single_point_report.md",
    "artifacts/timing/bounded_runtime_timing_result.json",
)


@dataclass(frozen=True)
class FinalBoundedReportPolicyRequest:
    """Request metadata for B69 final bounded report policy."""

    mode: str = "disabled"
    schema_version: str = SCHEMA_VERSION
    artifact_policy: str = ARTIFACT_POLICY
    source_scope: str = SOURCE_SCOPE
    result_language_scope: str = RESULT_LANGUAGE_SCOPE
    report_scope: str = REPORT_SCOPE
    interpretation_policy: str = INTERPRETATION_POLICY
    comparison_policy: str = COMPARISON_POLICY
    timing_policy: str = TIMING_POLICY
    paper_reproduction_policy: str = PAPER_REPRODUCTION_POLICY
    claim_review_status: str = CLAIM_REVIEW_STATUS
    input_artifact_paths: tuple[str, ...] = INPUT_ARTIFACT_PATHS
    output_path: str = OUTPUT_PATH

    def __post_init__(self) -> None:
        validate_final_bounded_report_policy_request(self)


@dataclass(frozen=True)
class FinalBoundedReportPolicyPlan:
    """Closed B69 final bounded report policy plan."""

    mode: str
    schema_version: str
    artifact_policy: str
    source_scope: str
    result_language_scope: str
    report_scope: str
    interpretation_policy: str
    comparison_policy: str
    timing_policy: str
    paper_reproduction_policy: str
    claim_review_status: str
    input_artifact_paths: tuple[str, ...]
    output_path: str
    input_read_allowed: bool
    report_write_allowed: bool
    timing_execution_allowed: bool
    runtime_measurement_allowed: bool
    benchmark_execution_allowed: bool
    performance_claim_allowed: bool
    speed_claim_allowed: bool
    latency_claim_allowed: bool
    throughput_claim_allowed: bool
    comparison_claim_allowed: bool
    ratio_calculation_allowed: bool
    difference_calculation_allowed: bool
    ordering_ranking_conclusion_allowed: bool
    improvement_regression_language_allowed: bool
    statistical_significance_claim_allowed: bool
    paper_reproduction_claim_allowed: bool
    p_grid_execution_allowed: bool
    distance_grid_execution_allowed: bool
    multi_point_curve_execution_allowed: bool
    new_estimate_computation_allowed: bool
    new_statistical_bound_computation_allowed: bool
    checkpoint_deserialization_allowed: bool
    model_inference_allowed: bool
    pymatching_execution_allowed: bool
    stim_execution_allowed: bool
    torch_execution_allowed: bool
    arbitrary_artifact_writing_allowed: bool
    blocked_reasons: tuple[str, ...]
    required_approvals: tuple[str, ...]

    def __post_init__(self) -> None:
        validate_final_bounded_report_policy_plan(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_exact_relative_path(value: str, expected: str, field_name: str) -> None:
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")
    if value != expected:
        raise ValueError(f"{field_name} is not supported")


def _validate_metadata(request: FinalBoundedReportPolicyRequest) -> None:
    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_scope": SOURCE_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "report_scope": REPORT_SCOPE,
        "interpretation_policy": INTERPRETATION_POLICY,
        "comparison_policy": COMPARISON_POLICY,
        "timing_policy": TIMING_POLICY,
        "paper_reproduction_policy": PAPER_REPRODUCTION_POLICY,
        "claim_review_status": CLAIM_REVIEW_STATUS,
    }
    for field_name, expected_value in expected.items():
        if getattr(request, field_name) != expected_value:
            raise ValueError(f"{field_name} is not supported")


def validate_final_bounded_report_policy_request(
    request: FinalBoundedReportPolicyRequest,
) -> None:
    """Validate B69 final report policy without filesystem access."""

    if request.mode not in ALLOWED_FINAL_BOUNDED_REPORT_POLICY_MODES:
        raise ValueError("mode is not supported")
    _validate_metadata(request)
    if request.input_artifact_paths != INPUT_ARTIFACT_PATHS:
        raise ValueError("input_artifact_paths are not supported")
    for index, path in enumerate(request.input_artifact_paths):
        _validate_exact_relative_path(path, INPUT_ARTIFACT_PATHS[index], "input_artifact_path")
    _validate_exact_relative_path(request.output_path, OUTPUT_PATH, "output_path")


def _closed_gate_values(plan: FinalBoundedReportPolicyPlan) -> tuple[bool, ...]:
    return (
        plan.timing_execution_allowed,
        plan.runtime_measurement_allowed,
        plan.benchmark_execution_allowed,
        plan.performance_claim_allowed,
        plan.speed_claim_allowed,
        plan.latency_claim_allowed,
        plan.throughput_claim_allowed,
        plan.comparison_claim_allowed,
        plan.ratio_calculation_allowed,
        plan.difference_calculation_allowed,
        plan.ordering_ranking_conclusion_allowed,
        plan.improvement_regression_language_allowed,
        plan.statistical_significance_claim_allowed,
        plan.paper_reproduction_claim_allowed,
        plan.p_grid_execution_allowed,
        plan.distance_grid_execution_allowed,
        plan.multi_point_curve_execution_allowed,
        plan.new_estimate_computation_allowed,
        plan.new_statistical_bound_computation_allowed,
        plan.checkpoint_deserialization_allowed,
        plan.model_inference_allowed,
        plan.pymatching_execution_allowed,
        plan.stim_execution_allowed,
        plan.torch_execution_allowed,
        plan.arbitrary_artifact_writing_allowed,
    )


def build_disabled_final_bounded_report_policy() -> FinalBoundedReportPolicyPlan:
    """Return the closed disabled B69 final report policy."""

    return _build_plan(
        FinalBoundedReportPolicyRequest(),
        input_read_allowed=False,
        report_write_allowed=False,
        blocked_reasons=("final_bounded_report_policy_disabled",),
        required_approvals=("select_bounded_final_report_draft_mode",),
    )


def build_bounded_final_report_draft_policy() -> FinalBoundedReportPolicyPlan:
    """Return the B69 policy authorizing only the bounded final report draft."""

    return _build_plan(
        FinalBoundedReportPolicyRequest(mode="bounded_final_report_draft"),
        input_read_allowed=True,
        report_write_allowed=True,
        blocked_reasons=(),
        required_approvals=("audit_047_claim_language_review",),
    )


def reject_future_claim_language_audit_requested(
    request: FinalBoundedReportPolicyRequest,
) -> FinalBoundedReportPolicyPlan:
    """Reject future claim-language audit execution during B69."""

    validate_final_bounded_report_policy_request(request)
    if request.mode != "future_claim_language_audit_requested":
        raise ValueError("future claim-language audit request mode is required")
    raise ValueError("future claim-language audit is not executable in B69")


def build_final_bounded_report_policy(
    request: FinalBoundedReportPolicyRequest,
) -> FinalBoundedReportPolicyPlan:
    """Build a closed B69 final bounded report policy plan."""

    validate_final_bounded_report_policy_request(request)
    if request.mode == "disabled":
        return build_disabled_final_bounded_report_policy()
    if request.mode == "bounded_final_report_draft":
        return build_bounded_final_report_draft_policy()
    return reject_future_claim_language_audit_requested(request)


def _build_plan(
    request: FinalBoundedReportPolicyRequest,
    *,
    input_read_allowed: bool,
    report_write_allowed: bool,
    blocked_reasons: tuple[str, ...],
    required_approvals: tuple[str, ...],
) -> FinalBoundedReportPolicyPlan:
    return FinalBoundedReportPolicyPlan(
        mode=request.mode,
        schema_version=request.schema_version,
        artifact_policy=request.artifact_policy,
        source_scope=request.source_scope,
        result_language_scope=request.result_language_scope,
        report_scope=request.report_scope,
        interpretation_policy=request.interpretation_policy,
        comparison_policy=request.comparison_policy,
        timing_policy=request.timing_policy,
        paper_reproduction_policy=request.paper_reproduction_policy,
        claim_review_status=request.claim_review_status,
        input_artifact_paths=request.input_artifact_paths,
        output_path=request.output_path,
        input_read_allowed=input_read_allowed,
        report_write_allowed=report_write_allowed,
        timing_execution_allowed=False,
        runtime_measurement_allowed=False,
        benchmark_execution_allowed=False,
        performance_claim_allowed=False,
        speed_claim_allowed=False,
        latency_claim_allowed=False,
        throughput_claim_allowed=False,
        comparison_claim_allowed=False,
        ratio_calculation_allowed=False,
        difference_calculation_allowed=False,
        ordering_ranking_conclusion_allowed=False,
        improvement_regression_language_allowed=False,
        statistical_significance_claim_allowed=False,
        paper_reproduction_claim_allowed=False,
        p_grid_execution_allowed=False,
        distance_grid_execution_allowed=False,
        multi_point_curve_execution_allowed=False,
        new_estimate_computation_allowed=False,
        new_statistical_bound_computation_allowed=False,
        checkpoint_deserialization_allowed=False,
        model_inference_allowed=False,
        pymatching_execution_allowed=False,
        stim_execution_allowed=False,
        torch_execution_allowed=False,
        arbitrary_artifact_writing_allowed=False,
        blocked_reasons=blocked_reasons,
        required_approvals=required_approvals,
    )


def validate_final_bounded_report_policy_plan(plan: FinalBoundedReportPolicyPlan) -> None:
    """Validate a closed B69 final report policy plan."""

    if plan.mode not in ("disabled", "bounded_final_report_draft"):
        raise ValueError("plan mode is not executable in B69")
    request = FinalBoundedReportPolicyRequest(
        mode=plan.mode,
        schema_version=plan.schema_version,
        artifact_policy=plan.artifact_policy,
        source_scope=plan.source_scope,
        result_language_scope=plan.result_language_scope,
        report_scope=plan.report_scope,
        interpretation_policy=plan.interpretation_policy,
        comparison_policy=plan.comparison_policy,
        timing_policy=plan.timing_policy,
        paper_reproduction_policy=plan.paper_reproduction_policy,
        claim_review_status=plan.claim_review_status,
        input_artifact_paths=plan.input_artifact_paths,
        output_path=plan.output_path,
    )
    validate_final_bounded_report_policy_request(request)
    if any(_closed_gate_values(plan)):
        raise ValueError("B69 final report forbidden gates must remain closed")
    if plan.mode == "disabled":
        if plan.input_read_allowed or plan.report_write_allowed:
            raise ValueError("disabled mode must not authorize reads or writes")
        return
    if not plan.input_read_allowed:
        raise ValueError("bounded_final_report_draft must authorize exact input reads")
    if not plan.report_write_allowed:
        raise ValueError("bounded_final_report_draft must authorize exact report write")


__all__ = [
    "ALLOWED_FINAL_BOUNDED_REPORT_POLICY_MODES",
    "ARTIFACT_POLICY",
    "CLAIM_REVIEW_STATUS",
    "COMPARISON_POLICY",
    "FinalBoundedReportPolicyPlan",
    "FinalBoundedReportPolicyRequest",
    "INPUT_ARTIFACT_PATHS",
    "INTERPRETATION_POLICY",
    "OUTPUT_PATH",
    "PAPER_REPRODUCTION_POLICY",
    "REPORT_SCOPE",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_SCOPE",
    "TIMING_POLICY",
    "build_bounded_final_report_draft_policy",
    "build_disabled_final_bounded_report_policy",
    "build_final_bounded_report_policy",
    "reject_future_claim_language_audit_requested",
    "validate_final_bounded_report_policy_plan",
    "validate_final_bounded_report_policy_request",
]
