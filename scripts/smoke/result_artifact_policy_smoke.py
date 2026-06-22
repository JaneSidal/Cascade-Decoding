"""Smoke check for result artifact policy schema."""

from pathlib import Path

from cascade_decoding.evaluation.result_artifact_policy import (
    ResultArtifactPolicyRequest,
    build_result_artifact_policy_plan,
)


_RESULT_ROOT = "artifacts/results"
_CHECKPOINT = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_PATHS_BY_MODE = {
    "disabled": "artifacts/results/disabled_result_artifact_policy_placeholder.json",
    "bounded_summary_json_candidate": (
        "artifacts/results/bounded_same_sample_statistical_summary.json"
    ),
    "future_ler_estimate_json_candidate": "artifacts/results/future_ler_estimate.json",
    "future_curve_jsonl_candidate": "artifacts/results/future_ler_curve.jsonl",
}
_FORBIDDEN_RESULT_KEYS = {
    "logical_error_rate",
    "ler",
    "model_ler",
    "pymatching_ler",
    "ratio",
    "improvement",
    "regression",
    "better",
    "worse",
    "speedup",
    "latency",
    "throughput",
    "runtime",
    "duration",
    "benchmark_result",
    "performance_result",
}
_MODES = (
    "disabled",
    "bounded_summary_json_candidate",
    "future_ler_estimate_json_candidate",
    "future_curve_jsonl_candidate",
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _result_artifacts() -> list[Path]:
    if not Path("artifacts").exists():
        return []
    return sorted(
        path
        for path in Path("artifacts").rglob("*")
        if path.is_file() and path.suffix in {".json", ".jsonl", ".csv"}
    )


def _assert_closed(plan) -> None:
    assert plan.result_artifact_policy_defined is True
    assert plan.result_artifact_write_allowed is False
    assert plan.result_directory_creation_allowed is False
    assert plan.json_write_allowed is False
    assert plan.jsonl_write_allowed is False
    assert plan.csv_write_allowed is False
    assert plan.execution_allowed is False
    assert plan.ler_estimate_allowed is False
    assert plan.ler_curve_allowed is False
    assert plan.p_grid_allowed is False
    assert plan.distance_grid_allowed is False
    assert plan.timing_allowed is False
    assert plan.comparison_claim_allowed is False
    assert plan.model_vs_pymatching_interpretation_allowed is False
    assert plan.paper_reproduction_claim_allowed is False
    assert plan.blocked_reasons
    assert plan.required_future_approvals
    assert not (_FORBIDDEN_RESULT_KEYS & set(plan.__dict__))


def _assert_caps(plan) -> None:
    assert plan.planned_result_root == _RESULT_ROOT
    assert plan.planned_result_path == _PATHS_BY_MODE[plan.mode]
    assert plan.planned_checkpoint_path == _CHECKPOINT
    assert plan.task == "surface_code:rotated_memory_x"
    assert plan.memory_basis == "X_MEMORY"
    assert plan.distance == 3
    assert plan.rounds == 3
    assert plan.shots == 8
    assert plan.seed == 0
    assert plan.threshold == 0.5
    assert plan.confidence_level == 0.95
    assert plan.statistical_scope == "result_artifact_policy_only"
    assert plan.result_language_scope == "no_claim"
    assert plan.artifact_policy == "policy_schema_only_no_artifact_creation"
    assert plan.checkpoint_policy == (
        "read_existing_untracked_checkpoint_only_in_future_execution"
    )
    assert plan.interpretation_policy == "no_claim_no_better_worse"
    assert plan.result_artifact_schema_version == "bounded_result_artifact_policy_v0"


def _request(mode: str, approved: bool) -> ResultArtifactPolicyRequest:
    return ResultArtifactPolicyRequest(
        mode=mode,
        explicit_result_artifact_policy_approval=approved,
        planned_result_path=_PATHS_BY_MODE[mode],
    )


def main() -> int:
    checkpoint_files_before = sorted(Path("artifacts/checkpoints").glob("*.pt"))
    assert not Path(_RESULT_ROOT).exists()
    disabled = build_result_artifact_policy_plan(_request("disabled", False))
    assert disabled.mode == "disabled"
    assert "result_artifact_policy_disabled" in disabled.blocked_reasons
    assert "b60_policy_schema_only" in disabled.blocked_reasons
    _assert_closed(disabled)
    _assert_caps(disabled)

    for mode in _MODES[1:]:
        _expect_value_error(lambda mode=mode: _request(mode, False))
        plan = build_result_artifact_policy_plan(_request(mode, True))
        assert plan.mode == mode
        assert "b60_policy_schema_only" in plan.blocked_reasons
        assert "future_result_artifact_creation_requires_b61" in plan.blocked_reasons
        _assert_closed(plan)
        _assert_caps(plan)

    bounded = build_result_artifact_policy_plan(_request("bounded_summary_json_candidate", True))
    assert bounded.allowed_future_scope == (
        "bounded_same_sample_statistical_summary_result_json",
    )
    assert "future_execution_requires_separate_batch" in bounded.blocked_reasons

    estimate = build_result_artifact_policy_plan(
        _request("future_ler_estimate_json_candidate", True)
    )
    assert "future_ler_estimate_requires_separate_execution_batch" in estimate.blocked_reasons

    curve = build_result_artifact_policy_plan(_request("future_curve_jsonl_candidate", True))
    assert "future_curve_requires_separate_execution_batch" in curve.blocked_reasons
    assert "future_grid_requires_separate_approval" in curve.blocked_reasons

    _expect_value_error(lambda: ResultArtifactPolicyRequest(mode="unknown"))
    _expect_value_error(
        lambda: ResultArtifactPolicyRequest(
            mode="bounded_summary_json_candidate",
            explicit_result_artifact_policy_approval=True,
            planned_result_root="/tmp/results",
            planned_result_path=_PATHS_BY_MODE["bounded_summary_json_candidate"],
        )
    )
    _expect_value_error(
        lambda: ResultArtifactPolicyRequest(
            mode="bounded_summary_json_candidate",
            explicit_result_artifact_policy_approval=True,
            planned_result_root="../results",
            planned_result_path=_PATHS_BY_MODE["bounded_summary_json_candidate"],
        )
    )
    _expect_value_error(
        lambda: ResultArtifactPolicyRequest(
            mode="bounded_summary_json_candidate",
            explicit_result_artifact_policy_approval=True,
            planned_result_path="/tmp/result.json",
        )
    )
    _expect_value_error(
        lambda: ResultArtifactPolicyRequest(
            mode="bounded_summary_json_candidate",
            explicit_result_artifact_policy_approval=True,
            planned_result_path="../result.json",
        )
    )
    _expect_value_error(
        lambda: ResultArtifactPolicyRequest(
            mode="bounded_summary_json_candidate",
            explicit_result_artifact_policy_approval=True,
            planned_result_path="artifacts/results/not_allowed.csv",
        )
    )
    _expect_value_error(
        lambda: ResultArtifactPolicyRequest(
            mode="bounded_summary_json_candidate",
            explicit_result_artifact_policy_approval=True,
            planned_checkpoint_path="/tmp/checkpoint.pt",
            planned_result_path=_PATHS_BY_MODE["bounded_summary_json_candidate"],
        )
    )
    _expect_value_error(
        lambda: ResultArtifactPolicyRequest(
            mode="bounded_summary_json_candidate",
            explicit_result_artifact_policy_approval=True,
            planned_checkpoint_path="../checkpoint.pt",
            planned_result_path=_PATHS_BY_MODE["bounded_summary_json_candidate"],
        )
    )
    _expect_value_error(
        lambda: ResultArtifactPolicyRequest(
            mode="bounded_summary_json_candidate",
            explicit_result_artifact_policy_approval=True,
            shots=9,
            planned_result_path=_PATHS_BY_MODE["bounded_summary_json_candidate"],
        )
    )
    assert sorted(Path("artifacts/checkpoints").glob("*.pt")) == checkpoint_files_before
    assert not Path(_RESULT_ROOT).exists()
    assert not _result_artifacts()

    print("result artifact policy smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
