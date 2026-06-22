"""Smoke check for the B67 runtime timing approval gate."""

from pathlib import Path

from cascade_decoding.evaluation.runtime_timing_approval import (
    ALLOWED_RUNTIME_TIMING_APPROVAL_MODES,
    RuntimeTimingApprovalPlan,
    RuntimeTimingApprovalRequest,
    build_bounded_runtime_timing_approval_candidate,
    build_disabled_runtime_timing_policy,
    build_runtime_timing_approval_policy,
    reject_future_runtime_timing_execution_requested,
)


_FUTURE_PATH = "artifacts/timing/bounded_runtime_timing_result.json"
_TARGET_SCRIPT = "scripts/smoke/bounded_ler_curve_execution_smoke.py"


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _assert_closed(plan: RuntimeTimingApprovalPlan) -> None:
    assert plan.timing_execution_allowed is False
    assert plan.duration_measurement_allowed is False
    assert plan.runtime_result_artifact_creation_allowed is False
    assert plan.benchmark_execution_allowed is False
    assert plan.performance_claim_allowed is False
    assert plan.speed_claim_allowed is False
    assert plan.throughput_claim_allowed is False
    assert plan.latency_claim_allowed is False
    assert plan.comparison_claim_allowed is False
    assert plan.ratio_calculation_allowed is False
    assert plan.difference_calculation_allowed is False
    assert plan.improvement_regression_language_allowed is False
    assert plan.paper_reproduction_claim_allowed is False
    assert plan.p_grid_execution_allowed is False
    assert plan.distance_grid_execution_allowed is False
    assert plan.multi_point_curve_execution_allowed is False
    assert plan.training_execution_allowed is False
    assert plan.evaluation_execution_allowed is False
    assert plan.checkpoint_loading_allowed is False
    assert plan.model_inference_allowed is False
    assert plan.pymatching_execution_allowed is False
    assert plan.stim_execution_allowed is False
    assert plan.torch_execution_allowed is False
    assert plan.arbitrary_output_path_allowed is False
    assert plan.arbitrary_result_writing_allowed is False


def _assert_policy_strings(plan: RuntimeTimingApprovalPlan) -> None:
    assert plan.approval_policy == "controlled_b67_runtime_timing_approval_gate"
    assert plan.result_language_scope == "no_claim"
    assert plan.timing_scope == "future_bounded_runtime_timing_metadata_only"
    assert plan.execution_policy == "no_timing_execution_in_b67"
    assert plan.interpretation_policy == "raw_timing_metadata_only_no_performance_claim"
    assert plan.comparison_policy == "no_comparison_no_speedup_no_regression_claim"


def _assert_candidate_metadata(plan: RuntimeTimingApprovalPlan) -> None:
    assert plan.future_artifact_policy == "future_bounded_runtime_timing_result_artifact"
    assert plan.future_timing_artifact_path == _FUTURE_PATH
    assert plan.target_scope == "bounded_smoke_scale_runtime_timing_only"
    assert plan.target_kind == "existing_bounded_operation"
    assert plan.target_reference == "bounded_ler_curve_execution_smoke_path"
    assert plan.target_script == _TARGET_SCRIPT
    assert plan.target_environment == "conda_env_ising"
    assert plan.future_warmup_runs == 1
    assert plan.future_measured_runs == 3
    assert plan.future_max_total_runs == 4
    assert plan.future_timer_api_allowlist == ("time.perf_counter_ns",)
    assert plan.future_timing_target_authorized is True
    assert plan.future_timer_api_authorized is True
    assert plan.future_timing_artifact_path_authorized is True


def _assert_disabled_metadata(plan: RuntimeTimingApprovalPlan) -> None:
    assert plan.future_artifact_policy == ""
    assert plan.future_timing_artifact_path == ""
    assert plan.target_scope == ""
    assert plan.target_kind == ""
    assert plan.target_reference == ""
    assert plan.target_script == ""
    assert plan.target_environment == ""
    assert plan.future_warmup_runs == 0
    assert plan.future_measured_runs == 0
    assert plan.future_max_total_runs == 0
    assert plan.future_timer_api_allowlist == ()
    assert plan.future_timing_target_authorized is False
    assert plan.future_timer_api_authorized is False
    assert plan.future_timing_artifact_path_authorized is False


def _replace(plan: RuntimeTimingApprovalPlan, **updates) -> RuntimeTimingApprovalPlan:
    values = {
        field_name: getattr(plan, field_name)
        for field_name in RuntimeTimingApprovalPlan.__dataclass_fields__
    }
    values.update(updates)
    return RuntimeTimingApprovalPlan(**values)


def main() -> int:
    timing_dir = Path("artifacts/timing")
    assert not timing_dir.exists()
    assert ALLOWED_RUNTIME_TIMING_APPROVAL_MODES == (
        "disabled",
        "bounded_runtime_timing_approval_candidate",
        "future_runtime_timing_execution_requested",
    )

    disabled = build_disabled_runtime_timing_policy()
    assert disabled.mode == "disabled"
    _assert_policy_strings(disabled)
    _assert_disabled_metadata(disabled)
    _assert_closed(disabled)
    assert disabled.blocked_reasons == ("runtime_timing_policy_disabled",)

    disabled_from_request = build_runtime_timing_approval_policy(
        RuntimeTimingApprovalRequest()
    )
    assert disabled_from_request == disabled

    candidate = build_bounded_runtime_timing_approval_candidate()
    assert candidate.mode == "bounded_runtime_timing_approval_candidate"
    _assert_policy_strings(candidate)
    _assert_candidate_metadata(candidate)
    _assert_closed(candidate)
    assert candidate.blocked_reasons == ("runtime_timing_execution_deferred_until_b68",)
    assert candidate.required_approvals == ("b68_bounded_runtime_timing_execution",)

    candidate_from_request = build_runtime_timing_approval_policy(
        RuntimeTimingApprovalRequest(mode="bounded_runtime_timing_approval_candidate")
    )
    assert candidate_from_request == candidate

    future_request = RuntimeTimingApprovalRequest(
        mode="future_runtime_timing_execution_requested"
    )
    _expect_value_error(lambda: reject_future_runtime_timing_execution_requested(future_request))
    _expect_value_error(lambda: build_runtime_timing_approval_policy(future_request))

    _expect_value_error(lambda: RuntimeTimingApprovalRequest(mode="unknown"))
    _expect_value_error(
        lambda: RuntimeTimingApprovalRequest(future_timing_artifact_path="/tmp/x.json")
    )
    _expect_value_error(
        lambda: RuntimeTimingApprovalRequest(future_timing_artifact_path="../x.json")
    )
    _expect_value_error(
        lambda: RuntimeTimingApprovalRequest(
            future_timing_artifact_path="artifacts/timing/x.json"
        )
    )
    _expect_value_error(lambda: RuntimeTimingApprovalRequest(target_script="x.py"))
    _expect_value_error(lambda: RuntimeTimingApprovalRequest(future_warmup_runs=2))
    _expect_value_error(lambda: RuntimeTimingApprovalRequest(future_measured_runs=4))
    _expect_value_error(lambda: RuntimeTimingApprovalRequest(future_max_total_runs=5))
    _expect_value_error(
        lambda: RuntimeTimingApprovalRequest(
            future_timer_api_allowlist=("time.perf_counter",)
        )
    )
    _expect_value_error(
        lambda: RuntimeTimingApprovalRequest(target_reference="different_target")
    )
    _expect_value_error(lambda: _replace(candidate, timing_execution_allowed=True))
    _expect_value_error(lambda: _replace(candidate, performance_claim_allowed=True))
    _expect_value_error(lambda: _replace(candidate, ratio_calculation_allowed=True))
    _expect_value_error(lambda: _replace(candidate, future_measured_runs=2))
    _expect_value_error(lambda: _replace(candidate, target_script="other.py"))
    _expect_value_error(
        lambda: _replace(candidate, future_timing_artifact_path="artifacts/timing/x.json")
    )

    assert not timing_dir.exists()
    print("runtime timing approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
