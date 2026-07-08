"""Smoke check for optional bounded train/eval handoff."""

from cascade_decoding.training.torch_bounded_handoff import (
    BoundedTrainEvalHandoffResult,
    make_tiny_bounded_train_eval_handoff_config,
    run_bounded_train_eval_handoff,
    validate_bounded_train_eval_handoff_config,
    validate_bounded_train_eval_handoff_result,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _config_with(config, **overrides):
    values = {
        "task": config.task,
        "memory_basis": config.memory_basis,
        "distance": config.distance,
        "rounds": config.rounds,
        "train_shots": config.train_shots,
        "eval_shots": config.eval_shots,
        "seed": config.seed,
        "threshold": config.threshold,
        "max_train_steps": config.max_train_steps,
        "learning_rate": config.learning_rate,
        "execution_kind": config.execution_kind,
        "result_language_scope": config.result_language_scope,
        "checkpoint_enabled": config.checkpoint_enabled,
        "artifacts_enabled": config.artifacts_enabled,
        "timing_enabled": config.timing_enabled,
        "pymatching_enabled": config.pymatching_enabled,
        "statistical_interval_enabled": config.statistical_interval_enabled,
        "claim_enabled": config.claim_enabled,
    }
    values.update(overrides)
    return type(config)(**values)


def _result_with(result, **overrides):
    values = {
        "config": result.config,
        "update_steps_run": result.update_steps_run,
        "finite_loss_count": result.finite_loss_count,
        "evaluation_num_samples": result.evaluation_num_samples,
        "evaluation_num_failures": result.evaluation_num_failures,
        "evaluation_num_matches": result.evaluation_num_matches,
        "evaluation_prediction_shape": result.evaluation_prediction_shape,
        "evaluation_gt_obs_shape": result.evaluation_gt_obs_shape,
        "result_kind": result.result_kind,
        "result_language_scope": result.result_language_scope,
        "checkpoint_written": result.checkpoint_written,
        "artifacts_written": result.artifacts_written,
        "timing_performed": result.timing_performed,
        "pymatching_performed": result.pymatching_performed,
        "statistical_interval_computed": result.statistical_interval_computed,
        "claim_enabled": result.claim_enabled,
    }
    values.update(overrides)
    return BoundedTrainEvalHandoffResult(**values)


def main() -> int:
    config = make_tiny_bounded_train_eval_handoff_config()
    validate_bounded_train_eval_handoff_config(config)
    result = run_bounded_train_eval_handoff(config)
    validate_bounded_train_eval_handoff_result(result)

    assert result.config.task == "surface_code:rotated_memory_x"
    assert result.config.memory_basis == "X_MEMORY"
    assert result.config.distance == 3
    assert result.config.rounds == 3
    assert result.config.train_shots == 8
    assert result.config.eval_shots == 8
    assert result.config.seed == 0
    assert result.config.threshold == 0.5
    assert result.config.max_train_steps == 2
    assert result.update_steps_run <= 2
    assert result.update_steps_run >= 1
    assert result.finite_loss_count == result.update_steps_run
    assert result.evaluation_num_samples == 8
    assert result.evaluation_num_failures + result.evaluation_num_matches == 8
    assert result.evaluation_prediction_shape == result.evaluation_gt_obs_shape
    assert result.evaluation_gt_obs_shape[0] == 8
    assert result.result_kind == "bounded_train_eval_handoff_smoke"
    assert result.result_language_scope == "no_claim"
    assert result.checkpoint_written is False
    assert result.artifacts_written is False
    assert result.timing_performed is False
    assert result.pymatching_performed is False
    assert result.statistical_interval_computed is False
    assert result.claim_enabled is False

    _expect_value_error(lambda: _config_with(config, task="invalid"))
    _expect_value_error(lambda: _config_with(config, memory_basis="invalid"))
    _expect_value_error(lambda: _config_with(config, distance=2))
    _expect_value_error(lambda: _config_with(config, rounds=0))
    _expect_value_error(lambda: _config_with(config, train_shots=0))
    _expect_value_error(lambda: _config_with(config, eval_shots=0))
    _expect_value_error(lambda: _config_with(config, train_shots=17))
    _expect_value_error(lambda: _config_with(config, eval_shots=17))
    _expect_value_error(lambda: _config_with(config, seed=-1))
    _expect_value_error(lambda: _config_with(config, threshold=-0.1))
    _expect_value_error(lambda: _config_with(config, threshold=1.1))
    _expect_value_error(lambda: _config_with(config, max_train_steps=3))
    _expect_value_error(lambda: _config_with(config, learning_rate=0.0))
    _expect_value_error(lambda: _config_with(config, execution_kind="invalid"))
    _expect_value_error(lambda: _config_with(config, result_language_scope="claim"))
    _expect_value_error(lambda: _config_with(config, checkpoint_enabled=True))
    _expect_value_error(lambda: _config_with(config, artifacts_enabled=True))
    _expect_value_error(lambda: _config_with(config, timing_enabled=True))
    _expect_value_error(lambda: _config_with(config, pymatching_enabled=True))
    _expect_value_error(lambda: _config_with(config, statistical_interval_enabled=True))
    _expect_value_error(lambda: _config_with(config, claim_enabled=True))
    _expect_value_error(
        lambda: validate_bounded_train_eval_handoff_result(
            _result_with(result, checkpoint_written=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_train_eval_handoff_result(
            _result_with(result, artifacts_written=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_train_eval_handoff_result(
            _result_with(result, timing_performed=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_train_eval_handoff_result(
            _result_with(result, pymatching_performed=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_train_eval_handoff_result(
            _result_with(result, statistical_interval_computed=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_train_eval_handoff_result(
            _result_with(result, claim_enabled=True)
        )
    )

    print("bounded train-eval handoff smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
