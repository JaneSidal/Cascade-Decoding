"""Smoke check for B71 performance measurement approval metadata."""

from dataclasses import replace
from pathlib import Path

from cascade_decoding.evaluation.performance_measurement_approval import (
    ALLOWED_PERFORMANCE_MEASUREMENT_APPROVAL_MODES,
    APPROVED_EXISTING_TIMING_ARTIFACT,
    FUTURE_MAX_TOTAL_RUNS,
    FUTURE_MEASURED_RUNS,
    FUTURE_MEASUREMENT_RECORD_TYPES,
    FUTURE_PERFORMANCE_ARTIFACT_PATH,
    FUTURE_TIMER_API_ALLOWLIST,
    FUTURE_WARMUP_RUNS,
    TARGET_ENVIRONMENT,
    TARGET_KIND,
    TARGET_REFERENCE,
    TARGET_SCOPE,
    TARGET_SCRIPT,
    PerformanceMeasurementApprovalPolicy,
    build_bounded_performance_measurement_approval_candidate,
    build_disabled_performance_measurement_approval,
    build_performance_measurement_approval,
    reject_future_paper_comparison_requested,
    reject_future_performance_measurement_execution_requested,
)


_PERFORMANCE_DIR = Path("artifacts/performance")


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _assert_closed(policy: PerformanceMeasurementApprovalPolicy) -> None:
    assert policy.measurement_execution_allowed is False
    assert policy.timing_execution_allowed is False
    assert policy.duration_measurement_allowed is False
    assert policy.runtime_result_artifact_creation_allowed is False
    assert policy.performance_result_artifact_creation_allowed is False
    assert policy.benchmark_execution_allowed is False
    assert policy.performance_claim_allowed is False
    assert policy.speed_claim_allowed is False
    assert policy.throughput_claim_allowed is False
    assert policy.latency_claim_allowed is False
    assert policy.comparison_claim_allowed is False
    assert policy.ratio_calculation_allowed is False
    assert policy.difference_calculation_allowed is False
    assert policy.aggregate_timing_statistical_calculation_allowed is False
    assert policy.improvement_regression_language_allowed is False
    assert policy.statistical_significance_claim_allowed is False
    assert policy.paper_reference_extraction_allowed is False
    assert policy.paper_comparability_conclusion_allowed is False
    assert policy.paper_reproduction_claim_allowed is False
    assert policy.p_grid_execution_allowed is False
    assert policy.distance_grid_execution_allowed is False
    assert policy.multi_point_curve_execution_allowed is False
    assert policy.training_execution_allowed is False
    assert policy.evaluation_execution_allowed is False
    assert policy.checkpoint_loading_allowed is False
    assert policy.model_inference_allowed is False
    assert policy.pymatching_execution_allowed is False
    assert policy.stim_execution_allowed is False
    assert policy.torch_execution_allowed is False
    assert policy.arbitrary_output_path_allowed is False
    assert policy.arbitrary_result_writing_allowed is False


def _assert_policy_strings(policy: PerformanceMeasurementApprovalPolicy) -> None:
    assert policy.schema_version == "bounded_performance_measurement_approval_v0"
    assert policy.approval_policy == "controlled_b71_performance_measurement_approval_gate"
    assert policy.result_language_scope == "no_claim"
    assert (
        policy.measurement_scope
        == "future_bounded_smoke_scale_performance_measurement_metadata_only"
    )
    assert policy.execution_policy == "no_performance_measurement_execution_in_b71"
    assert (
        policy.interpretation_policy
        == "raw_measurement_metadata_only_no_performance_claim"
    )
    assert policy.comparison_policy == "no_comparison_no_speedup_no_regression_claim"
    assert (
        policy.paper_comparison_policy
        == "no_paper_reference_extraction_or_reproduction_in_b71"
    )


def _assert_disabled(policy: PerformanceMeasurementApprovalPolicy) -> None:
    assert policy.mode == "disabled"
    assert policy.input_read_allowed is False
    assert policy.output_write_allowed is False
    assert policy.measurement_target_authorized is False
    assert policy.future_timer_api_authorized is False
    assert policy.future_performance_artifact_path_authorized is False
    assert policy.future_artifact_policy is None
    assert policy.future_performance_artifact_path is None
    assert policy.target_scope is None
    assert policy.target_kind is None
    assert policy.target_reference is None
    assert policy.target_script is None
    assert policy.target_environment is None
    assert policy.approved_existing_timing_artifact is None
    assert policy.future_warmup_runs is None
    assert policy.future_measured_runs is None
    assert policy.future_max_total_runs is None
    assert policy.future_timer_api_allowlist == ()
    assert policy.future_measurement_record_types == ()
    _assert_policy_strings(policy)
    _assert_closed(policy)


def _assert_candidate(policy: PerformanceMeasurementApprovalPolicy) -> None:
    assert policy.mode == "bounded_performance_measurement_approval_candidate"
    assert policy.input_read_allowed is False
    assert policy.output_write_allowed is False
    assert policy.measurement_target_authorized is True
    assert policy.future_timer_api_authorized is True
    assert policy.future_performance_artifact_path_authorized is True
    assert policy.future_artifact_policy == "future_bounded_performance_measurement_result_artifact"
    assert policy.future_performance_artifact_path == FUTURE_PERFORMANCE_ARTIFACT_PATH
    assert policy.target_scope == TARGET_SCOPE
    assert policy.target_kind == TARGET_KIND
    assert policy.target_reference == TARGET_REFERENCE
    assert policy.target_script == TARGET_SCRIPT
    assert policy.target_environment == TARGET_ENVIRONMENT
    assert policy.approved_existing_timing_artifact == APPROVED_EXISTING_TIMING_ARTIFACT
    assert policy.future_warmup_runs == FUTURE_WARMUP_RUNS
    assert policy.future_measured_runs == FUTURE_MEASURED_RUNS
    assert policy.future_max_total_runs == FUTURE_MAX_TOTAL_RUNS
    assert policy.future_timer_api_allowlist == FUTURE_TIMER_API_ALLOWLIST
    assert policy.future_timer_api_allowlist == ("time.perf_counter_ns",)
    assert policy.future_measurement_record_types == FUTURE_MEASUREMENT_RECORD_TYPES
    assert policy.future_measurement_record_types == (
        "raw_target_execution_records",
        "artifact_schema_presence_records",
        "environment_label_metadata",
    )
    _assert_policy_strings(policy)
    _assert_closed(policy)


def main() -> int:
    assert not _PERFORMANCE_DIR.exists()
    assert ALLOWED_PERFORMANCE_MEASUREMENT_APPROVAL_MODES == (
        "disabled",
        "bounded_performance_measurement_approval_candidate",
        "future_performance_measurement_execution_requested",
        "future_paper_comparison_requested",
    )

    disabled = build_disabled_performance_measurement_approval()
    _assert_disabled(disabled)
    assert build_performance_measurement_approval("disabled") == disabled

    candidate = build_bounded_performance_measurement_approval_candidate()
    _assert_candidate(candidate)
    assert (
        build_performance_measurement_approval(
            "bounded_performance_measurement_approval_candidate"
        )
        == candidate
    )

    _expect_value_error(reject_future_performance_measurement_execution_requested)
    _expect_value_error(reject_future_paper_comparison_requested)
    _expect_value_error(
        lambda: build_performance_measurement_approval(
            "future_performance_measurement_execution_requested"
        )
    )
    _expect_value_error(
        lambda: build_performance_measurement_approval(
            "future_paper_comparison_requested"
        )
    )
    _expect_value_error(lambda: build_performance_measurement_approval("unknown"))
    _expect_value_error(lambda: PerformanceMeasurementApprovalPolicy(mode="unknown"))
    _expect_value_error(lambda: replace(candidate, future_performance_artifact_path="x"))
    _expect_value_error(lambda: replace(candidate, future_warmup_runs=2))
    _expect_value_error(lambda: replace(candidate, target_script="x"))
    _expect_value_error(lambda: replace(candidate, target_scope="x"))
    _expect_value_error(lambda: replace(candidate, future_timer_api_allowlist=("x",)))
    _expect_value_error(
        lambda: replace(candidate, future_measurement_record_types=("x",))
    )
    _expect_value_error(lambda: replace(candidate, measurement_execution_allowed=True))
    _expect_value_error(lambda: replace(candidate, timing_execution_allowed=True))
    _expect_value_error(lambda: replace(candidate, performance_claim_allowed=True))
    _expect_value_error(lambda: replace(candidate, paper_reference_extraction_allowed=True))
    _expect_value_error(lambda: replace(disabled, future_timer_api_allowlist=("time.perf_counter_ns",)))

    assert not _PERFORMANCE_DIR.exists()
    print("performance measurement approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
