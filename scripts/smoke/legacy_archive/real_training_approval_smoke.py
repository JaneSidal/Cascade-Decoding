"""Smoke check for real-training approval-gate schema."""

from cascade_decoding.training.real_training_approval import (
    RealTrainingApprovalConfig,
    build_real_training_approval_plan,
    explain_real_training_approval_plan,
    make_bounded_controlled_candidate_config,
    make_disabled_real_training_approval_config,
    make_future_real_training_requested_config,
    require_real_training_execution_blocked,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _assert_closed(plan) -> None:
    assert plan.real_training_allowed is False
    assert plan.bounded_controlled_training_allowed is False
    assert plan.checkpoint_write_allowed is False
    assert plan.result_artifact_write_allowed is False
    assert plan.benchmark_execution_allowed is False
    assert plan.pymatching_comparison_allowed is False
    assert plan.timing_allowed is False
    assert plan.claim_language_scope == "no_claim"
    assert plan.blocked_reasons
    require_real_training_execution_blocked(plan)
    explanation = explain_real_training_approval_plan(plan)
    assert explanation
    assert all(isinstance(line, str) for line in explanation)


def main() -> int:
    disabled = build_real_training_approval_plan(
        make_disabled_real_training_approval_config()
    )
    candidate = build_real_training_approval_plan(
        make_bounded_controlled_candidate_config()
    )
    requested = build_real_training_approval_plan(
        make_future_real_training_requested_config()
    )

    for plan in (disabled, candidate, requested):
        _assert_closed(plan)

    assert disabled.training_scope == "disabled"
    assert disabled.planned_checkpoint_path is None
    assert "training_mode_disabled" in disabled.blocked_reasons

    assert candidate.training_scope == "bounded_controlled_candidate"
    assert candidate.max_train_steps <= 2
    assert candidate.max_train_shots <= 8
    assert candidate.max_eval_shots <= 8
    assert candidate.distance == 3
    assert candidate.rounds == 3
    assert candidate.seed == 0
    assert candidate.threshold == 0.5
    assert candidate.planned_checkpoint_path == (
        "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
    )
    assert candidate.required_future_gates

    assert requested.training_scope == "future_real_training_requested"
    assert requested.required_future_gates
    assert "future_real_training_requires_later_explicit_approval" in (
        requested.blocked_reasons
    )

    _expect_value_error(
        lambda: RealTrainingApprovalConfig(real_training_allowed=True)
    )
    _expect_value_error(
        lambda: RealTrainingApprovalConfig(
            training_scope="bounded_controlled_candidate",
            approval_mode="future_explicit_approval_required",
            max_train_steps=3,
            planned_checkpoint_path=(
                "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
            ),
        )
    )
    _expect_value_error(
        lambda: RealTrainingApprovalConfig(
            training_scope="bounded_controlled_candidate",
            approval_mode="future_explicit_approval_required",
            max_train_shots=9,
            planned_checkpoint_path=(
                "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
            ),
        )
    )
    _expect_value_error(
        lambda: RealTrainingApprovalConfig(result_artifact_write_allowed=True)
    )
    _expect_value_error(
        lambda: RealTrainingApprovalConfig(benchmark_execution_allowed=True)
    )
    _expect_value_error(
        lambda: RealTrainingApprovalConfig(pymatching_comparison_allowed=True)
    )
    _expect_value_error(lambda: RealTrainingApprovalConfig(timing_allowed=True))
    _expect_value_error(
        lambda: RealTrainingApprovalConfig(claim_language_scope="claim")
    )
    _expect_value_error(
        lambda: RealTrainingApprovalConfig(planned_checkpoint_path="/tmp/model.pt")
    )
    _expect_value_error(
        lambda: RealTrainingApprovalConfig(planned_checkpoint_path="../model.pt")
    )

    print("real training approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
