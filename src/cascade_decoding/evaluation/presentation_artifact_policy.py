"""Dependency-free policy for controlled presentation artifacts."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final


ALLOWED_PRESENTATION_ARTIFACT_POLICY_MODES: Final[tuple[str, ...]] = (
    "disabled",
    "bounded_single_point_presentation",
)

_SUMMARY_PATH = "artifacts/results/bounded_same_sample_statistical_summary.json"
_ESTIMATE_PATH = "artifacts/results/future_ler_estimate.json"
_CURVE_PATH = "artifacts/results/future_ler_curve.jsonl"
_TABLE_PATH = "artifacts/tables/bounded_ler_single_point_table.csv"
_PLOT_PATH = "artifacts/plots/bounded_ler_single_point_plot.svg"
_REPORT_PATH = "artifacts/reports/bounded_ler_single_point_report.md"
_ARTIFACT_POLICY = "controlled_b66_presentation_artifacts"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_STATISTICAL_SCOPE = "existing_bounded_results_only"
_INTERPRETATION_POLICY = "single_point_curve_only_no_comparison_claim"
_PRESENTATION_SCOPE = "bounded_single_point_plot_table_report"
_CURVE_SCOPE = "bounded_single_point_curve_only"
_TABLE_SCHEMA_VERSION = "bounded_ler_presentation_table_v0"
_PLOT_SCHEMA_VERSION = "bounded_ler_presentation_plot_v0"
_REPORT_SCHEMA_VERSION = "bounded_ler_presentation_report_v0"


@dataclass(frozen=True)
class PresentationArtifactPolicyRequest:
    """Request metadata for B66 presentation artifact policy."""

    mode: str = "disabled"
    explicit_presentation_artifact_approval: bool = False
    summary_result_path: str = _SUMMARY_PATH
    estimate_result_path: str = _ESTIMATE_PATH
    curve_result_path: str = _CURVE_PATH
    table_output_path: str = _TABLE_PATH
    plot_output_path: str = _PLOT_PATH
    report_output_path: str = _REPORT_PATH
    table_schema_version: str = _TABLE_SCHEMA_VERSION
    plot_schema_version: str = _PLOT_SCHEMA_VERSION
    report_schema_version: str = _REPORT_SCHEMA_VERSION
    artifact_policy: str = _ARTIFACT_POLICY
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE
    statistical_scope: str = _STATISTICAL_SCOPE
    interpretation_policy: str = _INTERPRETATION_POLICY
    presentation_scope: str = _PRESENTATION_SCOPE
    curve_scope: str = _CURVE_SCOPE

    def __post_init__(self) -> None:
        validate_presentation_artifact_policy_request(self)


@dataclass(frozen=True)
class PresentationArtifactPolicyPlan:
    """Closed B66 presentation artifact policy plan."""

    mode: str
    summary_result_path: str
    estimate_result_path: str
    curve_result_path: str
    table_output_path: str
    plot_output_path: str
    report_output_path: str
    table_schema_version: str
    plot_schema_version: str
    report_schema_version: str
    artifact_policy: str
    result_language_scope: str
    statistical_scope: str
    interpretation_policy: str
    presentation_scope: str
    curve_scope: str
    input_read_allowed: bool
    table_write_allowed: bool
    plot_write_allowed: bool
    report_write_allowed: bool
    timing_execution_allowed: bool
    runtime_result_artifact_allowed: bool
    benchmark_execution_allowed: bool
    performance_claim_allowed: bool
    speed_claim_allowed: bool
    comparison_claim_allowed: bool
    ratio_calculation_allowed: bool
    difference_calculation_allowed: bool
    improvement_regression_language_allowed: bool
    paper_reproduction_claim_allowed: bool
    p_grid_execution_allowed: bool
    distance_grid_execution_allowed: bool
    multi_point_curve_execution_allowed: bool
    new_estimate_computation_allowed: bool
    new_statistical_bound_computation_allowed: bool
    new_checkpoint_creation_allowed: bool
    arbitrary_result_writing_allowed: bool
    blocked_reasons: tuple[str, ...]
    required_approvals: tuple[str, ...]

    def __post_init__(self) -> None:
        validate_presentation_artifact_policy_plan(self)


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


def validate_presentation_artifact_policy_request(
    request: PresentationArtifactPolicyRequest,
) -> None:
    """Validate B66 presentation policy without filesystem access."""

    if request.mode not in ALLOWED_PRESENTATION_ARTIFACT_POLICY_MODES:
        raise ValueError("mode is not supported")
    if (
        request.mode == "bounded_single_point_presentation"
        and request.explicit_presentation_artifact_approval is not True
    ):
        raise ValueError("explicit presentation artifact approval is required")
    _validate_exact_relative_path(
        request.summary_result_path,
        _SUMMARY_PATH,
        "summary_result_path",
    )
    _validate_exact_relative_path(
        request.estimate_result_path,
        _ESTIMATE_PATH,
        "estimate_result_path",
    )
    _validate_exact_relative_path(
        request.curve_result_path,
        _CURVE_PATH,
        "curve_result_path",
    )
    _validate_exact_relative_path(
        request.table_output_path,
        _TABLE_PATH,
        "table_output_path",
    )
    _validate_exact_relative_path(
        request.plot_output_path,
        _PLOT_PATH,
        "plot_output_path",
    )
    _validate_exact_relative_path(
        request.report_output_path,
        _REPORT_PATH,
        "report_output_path",
    )
    if request.table_schema_version != _TABLE_SCHEMA_VERSION:
        raise ValueError("table_schema_version is not supported")
    if request.plot_schema_version != _PLOT_SCHEMA_VERSION:
        raise ValueError("plot_schema_version is not supported")
    if request.report_schema_version != _REPORT_SCHEMA_VERSION:
        raise ValueError("report_schema_version is not supported")
    if request.artifact_policy != _ARTIFACT_POLICY:
        raise ValueError("artifact_policy is not supported")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if request.statistical_scope != _STATISTICAL_SCOPE:
        raise ValueError("statistical_scope is not supported")
    if request.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if request.presentation_scope != _PRESENTATION_SCOPE:
        raise ValueError("presentation_scope is not supported")
    if request.curve_scope != _CURVE_SCOPE:
        raise ValueError("curve_scope is not supported")


def build_presentation_artifact_policy_plan(
    request: PresentationArtifactPolicyRequest,
) -> PresentationArtifactPolicyPlan:
    """Build a closed B66 presentation policy plan."""

    validate_presentation_artifact_policy_request(request)
    approved = request.mode == "bounded_single_point_presentation"
    return PresentationArtifactPolicyPlan(
        mode=request.mode,
        summary_result_path=request.summary_result_path,
        estimate_result_path=request.estimate_result_path,
        curve_result_path=request.curve_result_path,
        table_output_path=request.table_output_path,
        plot_output_path=request.plot_output_path,
        report_output_path=request.report_output_path,
        table_schema_version=request.table_schema_version,
        plot_schema_version=request.plot_schema_version,
        report_schema_version=request.report_schema_version,
        artifact_policy=request.artifact_policy,
        result_language_scope=request.result_language_scope,
        statistical_scope=request.statistical_scope,
        interpretation_policy=request.interpretation_policy,
        presentation_scope=request.presentation_scope,
        curve_scope=request.curve_scope,
        input_read_allowed=approved,
        table_write_allowed=approved,
        plot_write_allowed=approved,
        report_write_allowed=approved,
        timing_execution_allowed=False,
        runtime_result_artifact_allowed=False,
        benchmark_execution_allowed=False,
        performance_claim_allowed=False,
        speed_claim_allowed=False,
        comparison_claim_allowed=False,
        ratio_calculation_allowed=False,
        difference_calculation_allowed=False,
        improvement_regression_language_allowed=False,
        paper_reproduction_claim_allowed=False,
        p_grid_execution_allowed=False,
        distance_grid_execution_allowed=False,
        multi_point_curve_execution_allowed=False,
        new_estimate_computation_allowed=False,
        new_statistical_bound_computation_allowed=False,
        new_checkpoint_creation_allowed=False,
        arbitrary_result_writing_allowed=False,
        blocked_reasons=()
        if approved
        else ("presentation_artifact_policy_disabled",),
        required_approvals=()
        if approved
        else ("select_bounded_single_point_presentation_mode",),
    )


def validate_presentation_artifact_policy_plan(
    plan: PresentationArtifactPolicyPlan,
) -> None:
    """Validate a B66 presentation policy plan."""

    if plan.mode not in ALLOWED_PRESENTATION_ARTIFACT_POLICY_MODES:
        raise ValueError("mode is not supported")
    approved = plan.mode == "bounded_single_point_presentation"
    if plan.input_read_allowed is not approved:
        raise ValueError("input_read_allowed is not supported")
    if plan.table_write_allowed is not approved:
        raise ValueError("table_write_allowed is not supported")
    if plan.plot_write_allowed is not approved:
        raise ValueError("plot_write_allowed is not supported")
    if plan.report_write_allowed is not approved:
        raise ValueError("report_write_allowed is not supported")
    closed_gates = (
        plan.timing_execution_allowed,
        plan.runtime_result_artifact_allowed,
        plan.benchmark_execution_allowed,
        plan.performance_claim_allowed,
        plan.speed_claim_allowed,
        plan.comparison_claim_allowed,
        plan.ratio_calculation_allowed,
        plan.difference_calculation_allowed,
        plan.improvement_regression_language_allowed,
        plan.paper_reproduction_claim_allowed,
        plan.p_grid_execution_allowed,
        plan.distance_grid_execution_allowed,
        plan.multi_point_curve_execution_allowed,
        plan.new_estimate_computation_allowed,
        plan.new_statistical_bound_computation_allowed,
        plan.new_checkpoint_creation_allowed,
        plan.arbitrary_result_writing_allowed,
    )
    if any(closed_gates):
        raise ValueError("B66 policy gates must remain closed")
    request = PresentationArtifactPolicyRequest(
        mode=plan.mode,
        explicit_presentation_artifact_approval=approved,
        summary_result_path=plan.summary_result_path,
        estimate_result_path=plan.estimate_result_path,
        curve_result_path=plan.curve_result_path,
        table_output_path=plan.table_output_path,
        plot_output_path=plan.plot_output_path,
        report_output_path=plan.report_output_path,
        table_schema_version=plan.table_schema_version,
        plot_schema_version=plan.plot_schema_version,
        report_schema_version=plan.report_schema_version,
        artifact_policy=plan.artifact_policy,
        result_language_scope=plan.result_language_scope,
        statistical_scope=plan.statistical_scope,
        interpretation_policy=plan.interpretation_policy,
        presentation_scope=plan.presentation_scope,
        curve_scope=plan.curve_scope,
    )
    validate_presentation_artifact_policy_request(request)


__all__ = [
    "ALLOWED_PRESENTATION_ARTIFACT_POLICY_MODES",
    "PresentationArtifactPolicyRequest",
    "PresentationArtifactPolicyPlan",
    "build_presentation_artifact_policy_plan",
    "validate_presentation_artifact_policy_request",
    "validate_presentation_artifact_policy_plan",
]
