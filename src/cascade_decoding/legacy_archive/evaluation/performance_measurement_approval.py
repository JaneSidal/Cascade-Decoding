"""Dependency-free B71 performance measurement approval metadata."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


ALLOWED_PERFORMANCE_MEASUREMENT_APPROVAL_MODES: Final[tuple[str, ...]] = (
    "disabled",
    "bounded_performance_measurement_approval_candidate",
    "future_performance_measurement_execution_requested",
    "future_paper_comparison_requested",
)

SCHEMA_VERSION: Final[str] = "bounded_performance_measurement_approval_v0"
APPROVAL_POLICY: Final[str] = "controlled_b71_performance_measurement_approval_gate"
RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
MEASUREMENT_SCOPE: Final[str] = (
    "future_bounded_smoke_scale_performance_measurement_metadata_only"
)
EXECUTION_POLICY: Final[str] = "no_performance_measurement_execution_in_b71"
INTERPRETATION_POLICY: Final[str] = (
    "raw_measurement_metadata_only_no_performance_claim"
)
COMPARISON_POLICY: Final[str] = "no_comparison_no_speedup_no_regression_claim"
PAPER_COMPARISON_POLICY: Final[str] = (
    "no_paper_reference_extraction_or_reproduction_in_b71"
)
FUTURE_ARTIFACT_POLICY: Final[str] = (
    "future_bounded_performance_measurement_result_artifact"
)
FUTURE_PERFORMANCE_ARTIFACT_PATH: Final[str] = (
    "artifacts/performance/bounded_performance_measurement.json"
)

TARGET_SCOPE: Final[str] = "bounded_smoke_scale_performance_measurement_only"
TARGET_KIND: Final[str] = "existing_bounded_operation"
TARGET_REFERENCE: Final[str] = "bounded_ler_curve_execution_smoke_path"
TARGET_SCRIPT: Final[str] = "scripts/smoke/bounded_ler_curve_execution_smoke.py"
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
APPROVED_EXISTING_TIMING_ARTIFACT: Final[str] = (
    "artifacts/timing/bounded_runtime_timing_result.json"
)
FUTURE_WARMUP_RUNS: Final[int] = 1
FUTURE_MEASURED_RUNS: Final[int] = 3
FUTURE_MAX_TOTAL_RUNS: Final[int] = 4
FUTURE_TIMER_API_ALLOWLIST: Final[tuple[str, ...]] = ("time.perf_counter_ns",)
FUTURE_MEASUREMENT_RECORD_TYPES: Final[tuple[str, ...]] = (
    "raw_target_execution_records",
    "artifact_schema_presence_records",
    "environment_label_metadata",
)


@dataclass(frozen=True)
class PerformanceMeasurementApprovalPolicy:
    """Closed B71 policy object with inert future B72 metadata only."""

    mode: str
    schema_version: str = SCHEMA_VERSION
    approval_policy: str = APPROVAL_POLICY
    result_language_scope: str = RESULT_LANGUAGE_SCOPE
    measurement_scope: str = MEASUREMENT_SCOPE
    execution_policy: str = EXECUTION_POLICY
    interpretation_policy: str = INTERPRETATION_POLICY
    comparison_policy: str = COMPARISON_POLICY
    paper_comparison_policy: str = PAPER_COMPARISON_POLICY
    future_artifact_policy: str | None = None
    future_performance_artifact_path: str | None = None
    target_scope: str | None = None
    target_kind: str | None = None
    target_reference: str | None = None
    target_script: str | None = None
    target_environment: str | None = None
    approved_existing_timing_artifact: str | None = None
    future_warmup_runs: int | None = None
    future_measured_runs: int | None = None
    future_max_total_runs: int | None = None
    future_timer_api_allowlist: tuple[str, ...] = ()
    future_measurement_record_types: tuple[str, ...] = ()
    input_read_allowed: bool = False
    output_write_allowed: bool = False
    measurement_target_authorized: bool = False
    future_timer_api_authorized: bool = False
    future_performance_artifact_path_authorized: bool = False
    measurement_execution_allowed: bool = False
    timing_execution_allowed: bool = False
    duration_measurement_allowed: bool = False
    runtime_result_artifact_creation_allowed: bool = False
    performance_result_artifact_creation_allowed: bool = False
    benchmark_execution_allowed: bool = False
    performance_claim_allowed: bool = False
    speed_claim_allowed: bool = False
    throughput_claim_allowed: bool = False
    latency_claim_allowed: bool = False
    comparison_claim_allowed: bool = False
    ratio_calculation_allowed: bool = False
    difference_calculation_allowed: bool = False
    aggregate_timing_statistical_calculation_allowed: bool = False
    improvement_regression_language_allowed: bool = False
    statistical_significance_claim_allowed: bool = False
    paper_reference_extraction_allowed: bool = False
    paper_comparability_conclusion_allowed: bool = False
    paper_reproduction_claim_allowed: bool = False
    p_grid_execution_allowed: bool = False
    distance_grid_execution_allowed: bool = False
    multi_point_curve_execution_allowed: bool = False
    training_execution_allowed: bool = False
    evaluation_execution_allowed: bool = False
    checkpoint_loading_allowed: bool = False
    model_inference_allowed: bool = False
    pymatching_execution_allowed: bool = False
    stim_execution_allowed: bool = False
    torch_execution_allowed: bool = False
    arbitrary_output_path_allowed: bool = False
    arbitrary_result_writing_allowed: bool = False
    blocked_reasons: tuple[str, ...] = ()
    required_approvals: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        validate_performance_measurement_approval_policy(self)


def _closed_gate_values(policy: PerformanceMeasurementApprovalPolicy) -> tuple[bool, ...]:
    return (
        policy.measurement_execution_allowed,
        policy.timing_execution_allowed,
        policy.duration_measurement_allowed,
        policy.runtime_result_artifact_creation_allowed,
        policy.performance_result_artifact_creation_allowed,
        policy.benchmark_execution_allowed,
        policy.performance_claim_allowed,
        policy.speed_claim_allowed,
        policy.throughput_claim_allowed,
        policy.latency_claim_allowed,
        policy.comparison_claim_allowed,
        policy.ratio_calculation_allowed,
        policy.difference_calculation_allowed,
        policy.aggregate_timing_statistical_calculation_allowed,
        policy.improvement_regression_language_allowed,
        policy.statistical_significance_claim_allowed,
        policy.paper_reference_extraction_allowed,
        policy.paper_comparability_conclusion_allowed,
        policy.paper_reproduction_claim_allowed,
        policy.p_grid_execution_allowed,
        policy.distance_grid_execution_allowed,
        policy.multi_point_curve_execution_allowed,
        policy.training_execution_allowed,
        policy.evaluation_execution_allowed,
        policy.checkpoint_loading_allowed,
        policy.model_inference_allowed,
        policy.pymatching_execution_allowed,
        policy.stim_execution_allowed,
        policy.torch_execution_allowed,
        policy.arbitrary_output_path_allowed,
        policy.arbitrary_result_writing_allowed,
    )


def _validate_policy_strings(policy: PerformanceMeasurementApprovalPolicy) -> None:
    expected = {
        "schema_version": SCHEMA_VERSION,
        "approval_policy": APPROVAL_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "measurement_scope": MEASUREMENT_SCOPE,
        "execution_policy": EXECUTION_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "comparison_policy": COMPARISON_POLICY,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
    }
    for field_name, expected_value in expected.items():
        if getattr(policy, field_name) != expected_value:
            raise ValueError(f"{field_name} is not supported")


def _validate_disabled(policy: PerformanceMeasurementApprovalPolicy) -> None:
    if policy.input_read_allowed or policy.output_write_allowed:
        raise ValueError("disabled mode must not authorize reads or writes")
    if policy.measurement_target_authorized:
        raise ValueError("disabled mode must not authorize a measurement target")
    if policy.future_timer_api_authorized:
        raise ValueError("disabled mode must not authorize a future timer API")
    if policy.future_performance_artifact_path_authorized:
        raise ValueError("disabled mode must not authorize a future artifact path")
    future_values = (
        policy.future_artifact_policy,
        policy.future_performance_artifact_path,
        policy.target_scope,
        policy.target_kind,
        policy.target_reference,
        policy.target_script,
        policy.target_environment,
        policy.approved_existing_timing_artifact,
        policy.future_warmup_runs,
        policy.future_measured_runs,
        policy.future_max_total_runs,
    )
    if any(value is not None for value in future_values):
        raise ValueError("disabled mode must not expose future target metadata")
    if policy.future_timer_api_allowlist or policy.future_measurement_record_types:
        raise ValueError("disabled mode must not expose future record metadata")


def _validate_candidate(policy: PerformanceMeasurementApprovalPolicy) -> None:
    expected = {
        "future_artifact_policy": FUTURE_ARTIFACT_POLICY,
        "future_performance_artifact_path": FUTURE_PERFORMANCE_ARTIFACT_PATH,
        "target_scope": TARGET_SCOPE,
        "target_kind": TARGET_KIND,
        "target_reference": TARGET_REFERENCE,
        "target_script": TARGET_SCRIPT,
        "target_environment": TARGET_ENVIRONMENT,
        "approved_existing_timing_artifact": APPROVED_EXISTING_TIMING_ARTIFACT,
        "future_warmup_runs": FUTURE_WARMUP_RUNS,
        "future_measured_runs": FUTURE_MEASURED_RUNS,
        "future_max_total_runs": FUTURE_MAX_TOTAL_RUNS,
    }
    for field_name, expected_value in expected.items():
        if getattr(policy, field_name) != expected_value:
            raise ValueError(f"{field_name} is not supported")
    if policy.future_timer_api_allowlist != FUTURE_TIMER_API_ALLOWLIST:
        raise ValueError("future_timer_api_allowlist is not supported")
    if policy.future_measurement_record_types != FUTURE_MEASUREMENT_RECORD_TYPES:
        raise ValueError("future_measurement_record_types are not supported")
    if policy.input_read_allowed or policy.output_write_allowed:
        raise ValueError("B71 candidate must not authorize reads or writes")
    if not policy.measurement_target_authorized:
        raise ValueError("B71 candidate must expose inert target metadata")
    if not policy.future_timer_api_authorized:
        raise ValueError("B71 candidate must expose inert future timer metadata")
    if not policy.future_performance_artifact_path_authorized:
        raise ValueError("B71 candidate must expose inert future artifact metadata")


def validate_performance_measurement_approval_policy(
    policy: PerformanceMeasurementApprovalPolicy,
) -> None:
    """Validate a closed B71 performance measurement approval policy."""

    _validate_policy_strings(policy)
    if policy.mode not in ALLOWED_PERFORMANCE_MEASUREMENT_APPROVAL_MODES:
        raise ValueError("mode is not supported")
    if policy.mode in (
        "future_performance_measurement_execution_requested",
        "future_paper_comparison_requested",
    ):
        raise ValueError("future execution and comparison modes are closed in B71")
    if any(_closed_gate_values(policy)):
        raise ValueError("B71 forbidden gates must remain closed")
    if policy.mode == "disabled":
        _validate_disabled(policy)
        return
    if policy.mode == "bounded_performance_measurement_approval_candidate":
        _validate_candidate(policy)
        return
    raise ValueError("mode is not executable in B71")


def build_disabled_performance_measurement_approval() -> (
    PerformanceMeasurementApprovalPolicy
):
    """Return a closed disabled B71 policy."""

    return PerformanceMeasurementApprovalPolicy(
        mode="disabled",
        blocked_reasons=("performance_measurement_approval_disabled",),
        required_approvals=("select_bounded_performance_measurement_candidate",),
    )


def build_bounded_performance_measurement_approval_candidate() -> (
    PerformanceMeasurementApprovalPolicy
):
    """Return inert future B72 metadata with all B71 execution gates closed."""

    return PerformanceMeasurementApprovalPolicy(
        mode="bounded_performance_measurement_approval_candidate",
        future_artifact_policy=FUTURE_ARTIFACT_POLICY,
        future_performance_artifact_path=FUTURE_PERFORMANCE_ARTIFACT_PATH,
        target_scope=TARGET_SCOPE,
        target_kind=TARGET_KIND,
        target_reference=TARGET_REFERENCE,
        target_script=TARGET_SCRIPT,
        target_environment=TARGET_ENVIRONMENT,
        approved_existing_timing_artifact=APPROVED_EXISTING_TIMING_ARTIFACT,
        future_warmup_runs=FUTURE_WARMUP_RUNS,
        future_measured_runs=FUTURE_MEASURED_RUNS,
        future_max_total_runs=FUTURE_MAX_TOTAL_RUNS,
        future_timer_api_allowlist=FUTURE_TIMER_API_ALLOWLIST,
        future_measurement_record_types=FUTURE_MEASUREMENT_RECORD_TYPES,
        measurement_target_authorized=True,
        future_timer_api_authorized=True,
        future_performance_artifact_path_authorized=True,
        blocked_reasons=(),
        required_approvals=("b72_bounded_performance_measurement_execution",),
    )


def reject_future_performance_measurement_execution_requested() -> (
    PerformanceMeasurementApprovalPolicy
):
    """Reject future B72 execution requests during B71."""

    raise ValueError("future performance measurement execution is not allowed in B71")


def reject_future_paper_comparison_requested() -> PerformanceMeasurementApprovalPolicy:
    """Reject future paper comparison requests during B71."""

    raise ValueError("future paper comparison is not allowed in B71")


def build_performance_measurement_approval(
    mode: str,
) -> PerformanceMeasurementApprovalPolicy:
    """Build a closed B71 approval policy for a supported mode."""

    if mode == "disabled":
        return build_disabled_performance_measurement_approval()
    if mode == "bounded_performance_measurement_approval_candidate":
        return build_bounded_performance_measurement_approval_candidate()
    if mode == "future_performance_measurement_execution_requested":
        return reject_future_performance_measurement_execution_requested()
    if mode == "future_paper_comparison_requested":
        return reject_future_paper_comparison_requested()
    raise ValueError("mode is not supported")


__all__ = [
    "ALLOWED_PERFORMANCE_MEASUREMENT_APPROVAL_MODES",
    "APPROVAL_POLICY",
    "APPROVED_EXISTING_TIMING_ARTIFACT",
    "COMPARISON_POLICY",
    "EXECUTION_POLICY",
    "FUTURE_ARTIFACT_POLICY",
    "FUTURE_MAX_TOTAL_RUNS",
    "FUTURE_MEASURED_RUNS",
    "FUTURE_MEASUREMENT_RECORD_TYPES",
    "FUTURE_PERFORMANCE_ARTIFACT_PATH",
    "FUTURE_TIMER_API_ALLOWLIST",
    "FUTURE_WARMUP_RUNS",
    "INTERPRETATION_POLICY",
    "MEASUREMENT_SCOPE",
    "PAPER_COMPARISON_POLICY",
    "PerformanceMeasurementApprovalPolicy",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "TARGET_ENVIRONMENT",
    "TARGET_KIND",
    "TARGET_REFERENCE",
    "TARGET_SCOPE",
    "TARGET_SCRIPT",
    "build_bounded_performance_measurement_approval_candidate",
    "build_disabled_performance_measurement_approval",
    "build_performance_measurement_approval",
    "reject_future_paper_comparison_requested",
    "reject_future_performance_measurement_execution_requested",
    "validate_performance_measurement_approval_policy",
]
