"""Smoke check for optional bounded small evaluation runner."""

from cascade_decoding.evaluation.torch_bounded_evaluation import (
    BoundedEvaluationCounts,
    BoundedEvaluationResult,
    make_tiny_bounded_evaluation_config,
    run_bounded_small_evaluation,
    validate_bounded_evaluation_config,
    validate_bounded_evaluation_counts,
    validate_bounded_evaluation_result,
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
        "shots": config.shots,
        "seed": config.seed,
        "threshold": config.threshold,
        "max_shots": config.max_shots,
        "execution_kind": config.execution_kind,
        "result_language_scope": config.result_language_scope,
        "timing_enabled": config.timing_enabled,
        "artifacts_enabled": config.artifacts_enabled,
        "pymatching_enabled": config.pymatching_enabled,
        "statistical_interval_enabled": config.statistical_interval_enabled,
        "claim_enabled": config.claim_enabled,
    }
    values.update(overrides)
    return type(config)(**values)


def _result_with(result, **overrides):
    values = {
        "config": result.config,
        "counts": result.counts,
        "logits_shape": result.logits_shape,
        "prediction_shape": result.prediction_shape,
        "gt_obs_shape": result.gt_obs_shape,
        "detector_lattice_shape": result.detector_lattice_shape,
        "result_kind": result.result_kind,
        "result_language_scope": result.result_language_scope,
        "timing_performed": result.timing_performed,
        "artifacts_written": result.artifacts_written,
        "pymatching_performed": result.pymatching_performed,
        "statistical_interval_computed": result.statistical_interval_computed,
        "claim_enabled": result.claim_enabled,
    }
    values.update(overrides)
    return BoundedEvaluationResult(**values)


def main() -> int:
    config = make_tiny_bounded_evaluation_config()
    validate_bounded_evaluation_config(config)
    result = run_bounded_small_evaluation(config)
    validate_bounded_evaluation_result(result)

    assert result.config.task == "surface_code:rotated_memory_x"
    assert result.config.memory_basis == "X_MEMORY"
    assert result.config.distance == 3
    assert result.config.rounds == 3
    assert result.config.shots == 8
    assert result.config.seed == 0
    assert result.config.threshold == 0.5
    assert result.config.max_shots == 16
    assert result.counts.num_samples == 8
    assert result.counts.num_failures + result.counts.num_matches == 8
    assert result.prediction_shape == result.gt_obs_shape
    assert result.gt_obs_shape[0] == 8
    assert result.detector_lattice_shape[0] == 8
    assert result.result_kind == "bounded_small_evaluation_smoke"
    assert result.result_language_scope == "no_claim"
    assert result.timing_performed is False
    assert result.artifacts_written is False
    assert result.pymatching_performed is False
    assert result.statistical_interval_computed is False
    assert result.claim_enabled is False

    _expect_value_error(lambda: _config_with(config, task="invalid"))
    _expect_value_error(lambda: _config_with(config, memory_basis="invalid"))
    _expect_value_error(lambda: _config_with(config, distance=2))
    _expect_value_error(lambda: _config_with(config, rounds=0))
    _expect_value_error(lambda: _config_with(config, shots=0))
    _expect_value_error(lambda: _config_with(config, shots=17))
    _expect_value_error(lambda: _config_with(config, seed=-1))
    _expect_value_error(lambda: _config_with(config, threshold=-0.1))
    _expect_value_error(lambda: _config_with(config, threshold=1.1))
    _expect_value_error(lambda: _config_with(config, execution_kind="invalid"))
    _expect_value_error(lambda: _config_with(config, result_language_scope="claim"))
    _expect_value_error(lambda: _config_with(config, timing_enabled=True))
    _expect_value_error(lambda: _config_with(config, artifacts_enabled=True))
    _expect_value_error(lambda: _config_with(config, pymatching_enabled=True))
    _expect_value_error(lambda: _config_with(config, statistical_interval_enabled=True))
    _expect_value_error(lambda: _config_with(config, claim_enabled=True))
    _expect_value_error(
        lambda: validate_bounded_evaluation_counts(
            BoundedEvaluationCounts(num_samples=8, num_failures=3, num_matches=4)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_evaluation_result(
            _result_with(result, timing_performed=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_evaluation_result(
            _result_with(result, artifacts_written=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_evaluation_result(
            _result_with(result, pymatching_performed=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_evaluation_result(
            _result_with(result, statistical_interval_computed=True)
        )
    )
    _expect_value_error(
        lambda: validate_bounded_evaluation_result(
            _result_with(result, claim_enabled=True)
        )
    )

    print("bounded small evaluation smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
