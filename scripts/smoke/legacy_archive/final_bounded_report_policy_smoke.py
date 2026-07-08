"""Smoke check for B69 final bounded report policy."""

from dataclasses import replace

from cascade_decoding.evaluation.final_bounded_report_policy import (
    ALLOWED_FINAL_BOUNDED_REPORT_POLICY_MODES,
    INPUT_ARTIFACT_PATHS,
    OUTPUT_PATH,
    FinalBoundedReportPolicyRequest,
    build_bounded_final_report_draft_policy,
    build_disabled_final_bounded_report_policy,
    build_final_bounded_report_policy,
    reject_future_claim_language_audit_requested,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _assert_closed(plan) -> None:
    assert plan.timing_execution_allowed is False
    assert plan.runtime_measurement_allowed is False
    assert plan.benchmark_execution_allowed is False
    assert plan.performance_claim_allowed is False
    assert plan.speed_claim_allowed is False
    assert plan.latency_claim_allowed is False
    assert plan.throughput_claim_allowed is False
    assert plan.comparison_claim_allowed is False
    assert plan.ratio_calculation_allowed is False
    assert plan.difference_calculation_allowed is False
    assert plan.ordering_ranking_conclusion_allowed is False
    assert plan.improvement_regression_language_allowed is False
    assert plan.statistical_significance_claim_allowed is False
    assert plan.paper_reproduction_claim_allowed is False
    assert plan.p_grid_execution_allowed is False
    assert plan.distance_grid_execution_allowed is False
    assert plan.multi_point_curve_execution_allowed is False
    assert plan.new_estimate_computation_allowed is False
    assert plan.new_statistical_bound_computation_allowed is False
    assert plan.checkpoint_deserialization_allowed is False
    assert plan.model_inference_allowed is False
    assert plan.pymatching_execution_allowed is False
    assert plan.stim_execution_allowed is False
    assert plan.torch_execution_allowed is False
    assert plan.arbitrary_artifact_writing_allowed is False


def _assert_metadata(plan) -> None:
    assert plan.schema_version == "final_bounded_report_draft_v0"
    assert plan.artifact_policy == "controlled_b69_final_bounded_report_draft_artifact"
    assert plan.source_scope == "existing_bounded_artifacts_only"
    assert plan.result_language_scope == "no_claim"
    assert plan.report_scope == "bounded_smoke_scale_final_draft"
    assert plan.interpretation_policy == (
        "bounded_smoke_scale_no_performance_or_comparison_claim"
    )
    assert plan.comparison_policy == "no_comparison_no_speedup_no_regression_claim"
    assert plan.timing_policy == "raw_timing_artifact_referenced_without_values"
    assert plan.paper_reproduction_policy == "no_paper_reproduction_claim"
    assert plan.claim_review_status == "draft_pending_audit_047"
    assert plan.input_artifact_paths == INPUT_ARTIFACT_PATHS
    assert plan.output_path == OUTPUT_PATH


def main() -> int:
    assert ALLOWED_FINAL_BOUNDED_REPORT_POLICY_MODES == (
        "disabled",
        "bounded_final_report_draft",
        "future_claim_language_audit_requested",
    )
    disabled = build_disabled_final_bounded_report_policy()
    assert disabled.mode == "disabled"
    assert disabled.input_read_allowed is False
    assert disabled.report_write_allowed is False
    _assert_metadata(disabled)
    _assert_closed(disabled)

    approved = build_bounded_final_report_draft_policy()
    assert approved.mode == "bounded_final_report_draft"
    assert approved.input_read_allowed is True
    assert approved.report_write_allowed is True
    _assert_metadata(approved)
    _assert_closed(approved)

    assert build_final_bounded_report_policy(FinalBoundedReportPolicyRequest()) == disabled
    assert build_final_bounded_report_policy(
        FinalBoundedReportPolicyRequest(mode="bounded_final_report_draft")
    ) == approved
    future = FinalBoundedReportPolicyRequest(mode="future_claim_language_audit_requested")
    _expect_value_error(lambda: reject_future_claim_language_audit_requested(future))
    _expect_value_error(lambda: build_final_bounded_report_policy(future))

    _expect_value_error(lambda: FinalBoundedReportPolicyRequest(mode="unknown"))
    _expect_value_error(lambda: FinalBoundedReportPolicyRequest(output_path="x.md"))
    _expect_value_error(lambda: FinalBoundedReportPolicyRequest(output_path="../x.md"))
    _expect_value_error(lambda: FinalBoundedReportPolicyRequest(schema_version="x"))
    _expect_value_error(lambda: FinalBoundedReportPolicyRequest(artifact_policy="x"))
    _expect_value_error(lambda: FinalBoundedReportPolicyRequest(input_artifact_paths=()))
    _expect_value_error(lambda: replace(approved, timing_execution_allowed=True))
    _expect_value_error(lambda: replace(approved, performance_claim_allowed=True))
    _expect_value_error(lambda: replace(approved, arbitrary_artifact_writing_allowed=True))

    print("final bounded report policy smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
