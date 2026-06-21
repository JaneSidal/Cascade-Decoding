"""Smoke checks for the dependency-free statistical result schema."""

from cascade_decoding.evaluation import (
    StatisticalCountSummary,
    StatisticalEvaluationRecord,
    StatisticalEvaluationScope,
    make_tiny_statistical_schema_record,
    validate_statistical_record,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _make_scope(**overrides) -> StatisticalEvaluationScope:
    values = {
        "task": "surface_code:rotated_memory_x",
        "memory_basis": "X_MEMORY",
        "distance": 3,
        "rounds": 3,
        "shots_per_seed": 4,
        "seed_list": (0,),
        "total_shots": 4,
        "noise_parameters": {
            "after_clifford_depolarization": 0.001,
            "after_reset_flip_probability": 0.001,
            "before_measure_flip_probability": 0.001,
            "before_round_data_depolarization": 0.001,
        },
        "threshold": 0.5,
        "model_state_source": "synthetic_schema_only",
        "model_config_id": "tiny-schema-smoke",
        "baseline_config_id": None,
    }
    values.update(overrides)
    return StatisticalEvaluationScope(**values)


def _make_counts(**overrides) -> StatisticalCountSummary:
    values = {
        "num_samples": 4,
        "num_failures": 1,
        "num_observables": 1,
        "denominator": 4,
        "failure_fraction": 0.25,
        "zero_failures": False,
        "interval_method": "not_computed",
        "interval_level": None,
        "interval_lower": None,
        "interval_upper": None,
        "smoke_only": True,
    }
    values.update(overrides)
    return StatisticalCountSummary(**values)


def main() -> None:
    record = make_tiny_statistical_schema_record()
    validate_statistical_record(record)

    assert isinstance(record, StatisticalEvaluationRecord)
    assert record.record_kind == "schema_only"
    assert record.result_language_scope == "no_claim"

    scope = record.scope
    assert scope.task == "surface_code:rotated_memory_x"
    assert scope.memory_basis == "X_MEMORY"
    assert scope.distance == 3
    assert scope.rounds == 3
    assert scope.shots_per_seed == 4
    assert scope.seed_list == (0,)
    assert scope.total_shots == 4
    assert scope.threshold == 0.5
    assert scope.model_state_source == "synthetic_schema_only"

    counts = record.counts
    assert counts.num_samples == 4
    assert counts.num_failures == 1
    assert counts.denominator == 4
    assert counts.failure_fraction == 0.25
    assert counts.zero_failures is False
    assert counts.interval_method == "not_computed"
    assert counts.interval_level is None
    assert counts.interval_lower is None
    assert counts.interval_upper is None
    assert counts.smoke_only is True

    _expect_value_error(lambda: _make_scope(task="invalid"))
    _expect_value_error(lambda: _make_scope(memory_basis="invalid"))
    _expect_value_error(lambda: _make_scope(seed_list=(), total_shots=0))
    _expect_value_error(lambda: _make_scope(total_shots=5))
    _expect_value_error(lambda: _make_counts(num_failures=5))
    _expect_value_error(lambda: _make_counts(failure_fraction=0.5))
    _expect_value_error(lambda: _make_counts(zero_failures=True))
    _expect_value_error(lambda: _make_counts(interval_method="placeholder"))
    _expect_value_error(lambda: _make_counts(interval_lower=0.0))
    _expect_value_error(lambda: _make_counts(smoke_only=False))
    _expect_value_error(lambda: _make_scope(model_state_source="trained_" + "check" + "point"))

    print("statistical result schema smoke ok")


if __name__ == "__main__":
    main()
