"""Smoke check for B66 presentation artifact policy."""

from pathlib import Path

from cascade_decoding.evaluation.presentation_artifact_policy import (
    ALLOWED_PRESENTATION_ARTIFACT_POLICY_MODES,
    PresentationArtifactPolicyRequest,
    build_presentation_artifact_policy_plan,
)


_SUMMARY = "artifacts/results/bounded_same_sample_statistical_summary.json"
_ESTIMATE = "artifacts/results/future_ler_estimate.json"
_CURVE = "artifacts/results/future_ler_curve.jsonl"
_TABLE = "artifacts/tables/bounded_ler_single_point_table.csv"
_PLOT = "artifacts/plots/bounded_ler_single_point_plot.svg"
_REPORT = "artifacts/reports/bounded_ler_single_point_report.md"


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _assert_closed(plan) -> None:
    assert plan.timing_execution_allowed is False
    assert plan.runtime_result_artifact_allowed is False
    assert plan.benchmark_execution_allowed is False
    assert plan.performance_claim_allowed is False
    assert plan.speed_claim_allowed is False
    assert plan.comparison_claim_allowed is False
    assert plan.ratio_calculation_allowed is False
    assert plan.difference_calculation_allowed is False
    assert plan.improvement_regression_language_allowed is False
    assert plan.paper_reproduction_claim_allowed is False
    assert plan.p_grid_execution_allowed is False
    assert plan.distance_grid_execution_allowed is False
    assert plan.multi_point_curve_execution_allowed is False
    assert plan.new_estimate_computation_allowed is False
    assert plan.new_statistical_bound_computation_allowed is False
    assert plan.new_checkpoint_creation_allowed is False
    assert plan.arbitrary_result_writing_allowed is False


def _assert_caps(plan) -> None:
    assert plan.summary_result_path == _SUMMARY
    assert plan.estimate_result_path == _ESTIMATE
    assert plan.curve_result_path == _CURVE
    assert plan.table_output_path == _TABLE
    assert plan.plot_output_path == _PLOT
    assert plan.report_output_path == _REPORT
    assert plan.table_schema_version == "bounded_ler_presentation_table_v0"
    assert plan.plot_schema_version == "bounded_ler_presentation_plot_v0"
    assert plan.report_schema_version == "bounded_ler_presentation_report_v0"
    assert plan.artifact_policy == "controlled_b66_presentation_artifacts"
    assert plan.result_language_scope == "no_claim"
    assert plan.statistical_scope == "existing_bounded_results_only"
    assert plan.interpretation_policy == "single_point_curve_only_no_comparison_claim"
    assert plan.presentation_scope == "bounded_single_point_plot_table_report"
    assert plan.curve_scope == "bounded_single_point_curve_only"


def main() -> int:
    output_paths = [Path(_TABLE), Path(_PLOT), Path(_REPORT)]
    before = [path.exists() for path in output_paths]
    assert ALLOWED_PRESENTATION_ARTIFACT_POLICY_MODES == (
        "disabled",
        "bounded_single_point_presentation",
    )
    disabled = build_presentation_artifact_policy_plan(PresentationArtifactPolicyRequest())
    assert disabled.mode == "disabled"
    assert disabled.input_read_allowed is False
    assert disabled.table_write_allowed is False
    assert disabled.plot_write_allowed is False
    assert disabled.report_write_allowed is False
    assert disabled.blocked_reasons == ("presentation_artifact_policy_disabled",)
    assert disabled.required_approvals == ("select_bounded_single_point_presentation_mode",)
    _assert_caps(disabled)
    _assert_closed(disabled)

    _expect_value_error(
        lambda: PresentationArtifactPolicyRequest(mode="bounded_single_point_presentation")
    )
    approved = build_presentation_artifact_policy_plan(
        PresentationArtifactPolicyRequest(
            mode="bounded_single_point_presentation",
            explicit_presentation_artifact_approval=True,
        )
    )
    assert approved.input_read_allowed is True
    assert approved.table_write_allowed is True
    assert approved.plot_write_allowed is True
    assert approved.report_write_allowed is True
    assert approved.blocked_reasons == ()
    assert approved.required_approvals == ()
    _assert_caps(approved)
    _assert_closed(approved)

    _expect_value_error(lambda: PresentationArtifactPolicyRequest(mode="unknown"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(summary_result_path="/tmp/x.json"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(estimate_result_path="../x.json"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(curve_result_path="artifacts/results/x.jsonl"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(table_output_path="artifacts/tables/x.csv"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(plot_output_path="artifacts/plots/x.svg"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(report_output_path="artifacts/reports/x.md"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(table_schema_version="x"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(plot_schema_version="x"))
    _expect_value_error(lambda: PresentationArtifactPolicyRequest(report_schema_version="x"))

    assert [path.exists() for path in output_paths] == before
    print("presentation artifact policy smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
