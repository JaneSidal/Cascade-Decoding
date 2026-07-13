"""Dependency-free approval gate for future bounded runtime timing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


ALLOWED_RUNTIME_TIMING_APPROVAL_MODES: Final[tuple[str, ...]] = (
    "disabled",
    "bounded_runtime_timing_approval_candidate",
    "future_runtime_timing_execution_requested",
)

_CANDIDATE_MODE = "bounded_runtime_timing_approval_candidate"
_FUTURE_EXECUTION_MODE = "future_runtime_timing_execution_requested"

_APPROVAL_POLICY = "controlled_b67_runtime_timing_approval_gate"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_TIMING_SCOPE = "future_bounded_runtime_timing_metadata_only"
_EXECUTION_POLICY = "no_timing_execution_in_b67"
_INTERPRETATION_POLICY = "raw_timing_metadata_only_no_performance_claim"
_COMPARISON_POLICY = "no_comparison_no_speedup_no_regression_claim"
_FUTURE_ARTIFACT_POLICY = "future_bounded_runtime_timing_result_artifact"
_FUTURE_TIMING_ARTIFACT_PATH = "artifacts/timing/bounded_runtime_timing_result.json"

_TARGET_SCOPE = "bounded_smoke_scale_runtime_timing_only"
_TARGET_KIND = "existing_bounded_operation"
_TARGET_REFERENCE = "bounded_ler_curve_execution_smoke_path"
_TARGET_SCRIPT = "scripts/smoke/bounded_ler_curve_execution_smoke.py"
_TARGET_ENVIRONMENT = "conda_env_ising"
_FUTURE_WARMUP_RUNS = 1
_FUTURE_MEASURED_RUNS = 3
_FUTURE_MAX_TOTAL_RUNS = 4
_FUTURE_TIMER_API_ALLOWLIST = ("time.perf_counter_ns",)


@dataclass(frozen=True)
class RuntimeTimingApprovalRequest:
    """Request metadata for the B67 runtime timing approval gate."""

    mode: str = "disabled"
    approval_policy: str = _APPROVAL_POLICY
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE
    timing_scope: str = _TIMING_SCOPE
    execution_policy: str = _EXECUTION_POLICY
    interpretation_policy: str = _INTERPRETATION_POLICY
    comparison_policy: str = _COMPARISON_POLICY
    future_artifact_policy: str = _FUTURE_ARTIFACT_POLICY
    future_timing_artifact_path: str = _FUTURE_TIMING_ARTIFACT_PATH
    target_scope: str = _TARGET_SCOPE
    target_kind: str = _TARGET_KIND
    target_reference: str = _TARGET_REFERENCE
    target_script: str = _TARGET_SCRIPT
    target_environment: str = _TARGET_ENVIRONMENT
    future_warmup_runs: int = _FUTURE_WARMUP_RUNS
    future_measured_runs: int = _FUTURE_MEASURED_RUNS
    future_max_total_runs: int = _FUTURE_MAX_TOTAL_RUNS
    future_timer_api_allowlist: tuple[str, ...] = _FUTURE_TIMER_API_ALLOWLIST

    def __post_init__(self) -> None:
        validate_runtime_timing_approval_request(self)


@dataclass(frozen=True)
class RuntimeTimingApprovalPlan:
    """Closed B67 runtime timing approval plan."""

    mode: str
    approval_policy: str
    result_language_scope: str
    timing_scope: str
    execution_policy: str
    interpretation_policy: str
    comparison_policy: str
    future_artifact_policy: str
    future_timing_artifact_path: str
    target_scope: str
    target_kind: str
    target_reference: str
    target_script: str
    target_environment: str
    future_warmup_runs: int
    future_measured_runs: int
    future_max_total_runs: int
    future_timer_api_allowlist: tuple[str, ...]
    future_timing_target_authorized: bool
    future_timer_api_authorized: bool
    future_timing_artifact_path_authorized: bool
    timing_execution_allowed: bool
    duration_measurement_allowed: bool
    runtime_result_artifact_creation_allowed: bool
    benchmark_execution_allowed: bool
    performance_claim_allowed: bool
    speed_claim_allowed: bool
    throughput_claim_allowed: bool
    latency_claim_allowed: bool
    comparison_claim_allowed: bool
    ratio_calculation_allowed: bool
    difference_calculation_allowed: bool
    improvement_regression_language_allowed: bool
    paper_reproduction_claim_allowed: bool
    p_grid_execution_allowed: bool
    distance_grid_execution_allowed: bool
    multi_point_curve_execution_allowed: bool
    training_execution_allowed: bool
    evaluation_execution_allowed: bool
    checkpoint_loading_allowed: bool
    model_inference_allowed: bool
    pymatching_execution_allowed: bool
    stim_execution_allowed: bool
    torch_execution_allowed: bool
    arbitrary_output_path_allowed: bool
    arbitrary_result_writing_allowed: bool
    blocked_reasons: tuple[str, ...]
    required_approvals: tuple[str, ...]

    def __post_init__(self) -> None:
        validate_runtime_timing_approval_plan(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_exact_relative_path(value: str, expected: str, field_name: str) -> None:
    if value.startswith("/"):
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")
    if value != expected:
        raise ValueError(f"{field_name} is not supported")


def validate_runtime_timing_approval_request(
    request: RuntimeTimingApprovalRequest,
) -> None:
    """Validate B67 runtime timing approval metadata without filesystem access."""

    if request.mode not in ALLOWED_RUNTIME_TIMING_APPROVAL_MODES:
        raise ValueError("mode is not supported")
    if request.approval_policy != _APPROVAL_POLICY:
        raise ValueError("approval_policy is not supported")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if request.timing_scope != _TIMING_SCOPE:
        raise ValueError("timing_scope is not supported")
    if request.execution_policy != _EXECUTION_POLICY:
        raise ValueError("execution_policy is not supported")
    if request.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if request.comparison_policy != _COMPARISON_POLICY:
        raise ValueError("comparison_policy is not supported")
    if request.future_artifact_policy != _FUTURE_ARTIFACT_POLICY:
        raise ValueError("future_artifact_policy is not supported")
    _validate_exact_relative_path(
        request.future_timing_artifact_path,
        _FUTURE_TIMING_ARTIFACT_PATH,
        "future_timing_artifact_path",
    )
    if request.target_scope != _TARGET_SCOPE:
        raise ValueError("target_scope is not supported")
    if request.target_kind != _TARGET_KIND:
        raise ValueError("target_kind is not supported")
    if request.target_reference != _TARGET_REFERENCE:
        raise ValueError("target_reference is not supported")
    _validate_exact_relative_path(request.target_script, _TARGET_SCRIPT, "target_script")
    if request.target_environment != _TARGET_ENVIRONMENT:
        raise ValueError("target_environment is not supported")
    if request.future_warmup_runs != _FUTURE_WARMUP_RUNS:
        raise ValueError("future_warmup_runs is not supported")
    if request.future_measured_runs != _FUTURE_MEASURED_RUNS:
        raise ValueError("future_measured_runs is not supported")
    if request.future_max_total_runs != _FUTURE_MAX_TOTAL_RUNS:
        raise ValueError("future_max_total_runs is not supported")
    if request.future_timer_api_allowlist != _FUTURE_TIMER_API_ALLOWLIST:
        raise ValueError("future_timer_api_allowlist is not supported")


def build_disabled_runtime_timing_policy() -> RuntimeTimingApprovalPlan:
    """Return the closed disabled B67 runtime timing policy."""

    return RuntimeTimingApprovalPlan(
        mode="disabled",
        approval_policy=_APPROVAL_POLICY,
        result_language_scope=_RESULT_LANGUAGE_SCOPE,
        timing_scope=_TIMING_SCOPE,
        execution_policy=_EXECUTION_POLICY,
        interpretation_policy=_INTERPRETATION_POLICY,
        comparison_policy=_COMPARISON_POLICY,
        future_artifact_policy="",
        future_timing_artifact_path="",
        target_scope="",
        target_kind="",
        target_reference="",
        target_script="",
        target_environment="",
        future_warmup_runs=0,
        future_measured_runs=0,
        future_max_total_runs=0,
        future_timer_api_allowlist=(),
        future_timing_target_authorized=False,
        future_timer_api_authorized=False,
        future_timing_artifact_path_authorized=False,
        timing_execution_allowed=False,
        duration_measurement_allowed=False,
        runtime_result_artifact_creation_allowed=False,
        benchmark_execution_allowed=False,
        performance_claim_allowed=False,
        speed_claim_allowed=False,
        throughput_claim_allowed=False,
        latency_claim_allowed=False,
        comparison_claim_allowed=False,
        ratio_calculation_allowed=False,
        difference_calculation_allowed=False,
        improvement_regression_language_allowed=False,
        paper_reproduction_claim_allowed=False,
        p_grid_execution_allowed=False,
        distance_grid_execution_allowed=False,
        multi_point_curve_execution_allowed=False,
        training_execution_allowed=False,
        evaluation_execution_allowed=False,
        checkpoint_loading_allowed=False,
        model_inference_allowed=False,
        pymatching_execution_allowed=False,
        stim_execution_allowed=False,
        torch_execution_allowed=False,
        arbitrary_output_path_allowed=False,
        arbitrary_result_writing_allowed=False,
        blocked_reasons=("runtime_timing_policy_disabled",),
        required_approvals=("select_bounded_runtime_timing_approval_candidate",),
    )


def build_bounded_runtime_timing_approval_candidate(
    request: RuntimeTimingApprovalRequest | None = None,
) -> RuntimeTimingApprovalPlan:
    """Return inert future B68 runtime timing metadata with all B67 gates closed."""

    if request is None:
        request = RuntimeTimingApprovalRequest(mode=_CANDIDATE_MODE)
    validate_runtime_timing_approval_request(request)
    if request.mode != _CANDIDATE_MODE:
        raise ValueError("bounded runtime timing approval candidate mode is required")
    return RuntimeTimingApprovalPlan(
        mode=request.mode,
        approval_policy=request.approval_policy,
        result_language_scope=request.result_language_scope,
        timing_scope=request.timing_scope,
        execution_policy=request.execution_policy,
        interpretation_policy=request.interpretation_policy,
        comparison_policy=request.comparison_policy,
        future_artifact_policy=request.future_artifact_policy,
        future_timing_artifact_path=request.future_timing_artifact_path,
        target_scope=request.target_scope,
        target_kind=request.target_kind,
        target_reference=request.target_reference,
        target_script=request.target_script,
        target_environment=request.target_environment,
        future_warmup_runs=request.future_warmup_runs,
        future_measured_runs=request.future_measured_runs,
        future_max_total_runs=request.future_max_total_runs,
        future_timer_api_allowlist=request.future_timer_api_allowlist,
        future_timing_target_authorized=True,
        future_timer_api_authorized=True,
        future_timing_artifact_path_authorized=True,
        timing_execution_allowed=False,
        duration_measurement_allowed=False,
        runtime_result_artifact_creation_allowed=False,
        benchmark_execution_allowed=False,
        performance_claim_allowed=False,
        speed_claim_allowed=False,
        throughput_claim_allowed=False,
        latency_claim_allowed=False,
        comparison_claim_allowed=False,
        ratio_calculation_allowed=False,
        difference_calculation_allowed=False,
        improvement_regression_language_allowed=False,
        paper_reproduction_claim_allowed=False,
        p_grid_execution_allowed=False,
        distance_grid_execution_allowed=False,
        multi_point_curve_execution_allowed=False,
        training_execution_allowed=False,
        evaluation_execution_allowed=False,
        checkpoint_loading_allowed=False,
        model_inference_allowed=False,
        pymatching_execution_allowed=False,
        stim_execution_allowed=False,
        torch_execution_allowed=False,
        arbitrary_output_path_allowed=False,
        arbitrary_result_writing_allowed=False,
        blocked_reasons=("runtime_timing_execution_deferred_until_b68",),
        required_approvals=("b68_bounded_runtime_timing_execution",),
    )


def build_runtime_timing_approval_policy(
    request: RuntimeTimingApprovalRequest,
) -> RuntimeTimingApprovalPlan:
    """Build a closed B67 runtime timing approval policy."""

    validate_runtime_timing_approval_request(request)
    if request.mode == "disabled":
        return build_disabled_runtime_timing_policy()
    if request.mode == _CANDIDATE_MODE:
        return build_bounded_runtime_timing_approval_candidate(request)
    reject_future_runtime_timing_execution_requested(request)


def reject_future_runtime_timing_execution_requested(
    request: RuntimeTimingApprovalRequest,
) -> RuntimeTimingApprovalPlan:
    """Reject future runtime timing execution requests during B67."""

    validate_runtime_timing_approval_request(request)
    if request.mode != _FUTURE_EXECUTION_MODE:
        raise ValueError("future runtime timing execution request mode is required")
    raise ValueError("future runtime timing execution is not authorized in B67")


def _validate_all_closed(plan: RuntimeTimingApprovalPlan) -> None:
    closed_gates = (
        plan.timing_execution_allowed,
        plan.duration_measurement_allowed,
        plan.runtime_result_artifact_creation_allowed,
        plan.benchmark_execution_allowed,
        plan.performance_claim_allowed,
        plan.speed_claim_allowed,
        plan.throughput_claim_allowed,
        plan.latency_claim_allowed,
        plan.comparison_claim_allowed,
        plan.ratio_calculation_allowed,
        plan.difference_calculation_allowed,
        plan.improvement_regression_language_allowed,
        plan.paper_reproduction_claim_allowed,
        plan.p_grid_execution_allowed,
        plan.distance_grid_execution_allowed,
        plan.multi_point_curve_execution_allowed,
        plan.training_execution_allowed,
        plan.evaluation_execution_allowed,
        plan.checkpoint_loading_allowed,
        plan.model_inference_allowed,
        plan.pymatching_execution_allowed,
        plan.stim_execution_allowed,
        plan.torch_execution_allowed,
        plan.arbitrary_output_path_allowed,
        plan.arbitrary_result_writing_allowed,
    )
    if any(closed_gates):
        raise ValueError("B67 runtime timing execution gates must remain closed")


def validate_runtime_timing_approval_plan(plan: RuntimeTimingApprovalPlan) -> None:
    """Validate a closed B67 runtime timing approval plan."""

    if plan.mode not in ("disabled", _CANDIDATE_MODE):
        raise ValueError("runtime timing approval plan mode is not supported in B67")
    if plan.approval_policy != _APPROVAL_POLICY:
        raise ValueError("approval_policy is not supported")
    if plan.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if plan.timing_scope != _TIMING_SCOPE:
        raise ValueError("timing_scope is not supported")
    if plan.execution_policy != _EXECUTION_POLICY:
        raise ValueError("execution_policy is not supported")
    if plan.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if plan.comparison_policy != _COMPARISON_POLICY:
        raise ValueError("comparison_policy is not supported")
    _validate_all_closed(plan)

    if plan.mode == "disabled":
        if plan.future_artifact_policy != "":
            raise ValueError("disabled mode must not expose future_artifact_policy")
        if plan.future_timing_artifact_path != "":
            raise ValueError("disabled mode must not expose future_timing_artifact_path")
        if plan.future_timer_api_allowlist != ():
            raise ValueError("disabled mode must not expose future_timer_api_allowlist")
        if plan.future_timing_target_authorized:
            raise ValueError("disabled mode must not authorize a future timing target")
        if plan.future_timer_api_authorized:
            raise ValueError("disabled mode must not authorize a future timer API")
        if plan.future_timing_artifact_path_authorized:
            raise ValueError("disabled mode must not authorize a future artifact path")
        if plan.future_warmup_runs != 0:
            raise ValueError("disabled mode must not expose future_warmup_runs")
        if plan.future_measured_runs != 0:
            raise ValueError("disabled mode must not expose future_measured_runs")
        if plan.future_max_total_runs != 0:
            raise ValueError("disabled mode must not expose future_max_total_runs")
        if plan.blocked_reasons != ("runtime_timing_policy_disabled",):
            raise ValueError("disabled mode blocked_reasons are not supported")
        return

    if plan.future_artifact_policy != _FUTURE_ARTIFACT_POLICY:
        raise ValueError("future_artifact_policy is not supported")
    _validate_exact_relative_path(
        plan.future_timing_artifact_path,
        _FUTURE_TIMING_ARTIFACT_PATH,
        "future_timing_artifact_path",
    )
    if plan.target_scope != _TARGET_SCOPE:
        raise ValueError("target_scope is not supported")
    if plan.target_kind != _TARGET_KIND:
        raise ValueError("target_kind is not supported")
    if plan.target_reference != _TARGET_REFERENCE:
        raise ValueError("target_reference is not supported")
    _validate_exact_relative_path(plan.target_script, _TARGET_SCRIPT, "target_script")
    if plan.target_environment != _TARGET_ENVIRONMENT:
        raise ValueError("target_environment is not supported")
    if plan.future_warmup_runs != _FUTURE_WARMUP_RUNS:
        raise ValueError("future_warmup_runs is not supported")
    if plan.future_measured_runs != _FUTURE_MEASURED_RUNS:
        raise ValueError("future_measured_runs is not supported")
    if plan.future_max_total_runs != _FUTURE_MAX_TOTAL_RUNS:
        raise ValueError("future_max_total_runs is not supported")
    if plan.future_timer_api_allowlist != _FUTURE_TIMER_API_ALLOWLIST:
        raise ValueError("future_timer_api_allowlist is not supported")
    if not plan.future_timing_target_authorized:
        raise ValueError("candidate mode must expose a future timing target")
    if not plan.future_timer_api_authorized:
        raise ValueError("candidate mode must expose a future timer API string")
    if not plan.future_timing_artifact_path_authorized:
        raise ValueError("candidate mode must expose a future artifact path string")
    if plan.blocked_reasons != ("runtime_timing_execution_deferred_until_b68",):
        raise ValueError("candidate mode blocked_reasons are not supported")


__all__ = [
    "ALLOWED_RUNTIME_TIMING_APPROVAL_MODES",
    "RuntimeTimingApprovalPlan",
    "RuntimeTimingApprovalRequest",
    "build_bounded_runtime_timing_approval_candidate",
    "build_disabled_runtime_timing_policy",
    "build_runtime_timing_approval_policy",
    "reject_future_runtime_timing_execution_requested",
    "validate_runtime_timing_approval_plan",
    "validate_runtime_timing_approval_request",
]
