"""Smoke checks for the dependency-light benchmark harness skeleton."""

from cascade_decoding.benchmark import (
    BenchmarkCase,
    BenchmarkPlan,
    BenchmarkSafetyConfig,
    NoiseConfig,
    make_tiny_benchmark_plan,
    validate_benchmark_plan,
)


def _expect_value_error(callback):
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def main() -> None:
    plan = make_tiny_benchmark_plan()
    validate_benchmark_plan(plan)

    assert isinstance(plan, BenchmarkPlan)
    assert len(plan.cases) == 2
    assert not plan.safety.allow_execution
    assert not plan.safety.allow_timing
    assert not plan.safety.allow_artifacts
    assert not plan.safety.allow_large_shots
    assert not plan.safety.allow_claims

    assert max(case.distance for case in plan.cases) <= 3
    assert max(case.rounds for case in plan.cases) <= 3
    assert max(case.shots for case in plan.cases) <= 4

    expected = (
        ("surface_code:rotated_memory_x", "X_MEMORY"),
        ("surface_code:rotated_memory_z", "Z_MEMORY"),
    )
    assert tuple((case.task, case.memory_basis) for case in plan.cases) == expected

    noise = NoiseConfig(
        after_clifford_depolarization=0.001,
        after_reset_flip_probability=0.001,
        before_measure_flip_probability=0.001,
        before_round_data_depolarization=0.001,
    )
    valid_case = plan.cases[0]

    _expect_value_error(
        lambda: BenchmarkCase(
            task="invalid",
            memory_basis=valid_case.memory_basis,
            distance=valid_case.distance,
            rounds=valid_case.rounds,
            shots=valid_case.shots,
            seed=valid_case.seed,
            noise=noise,
            threshold=valid_case.threshold,
        )
    )
    _expect_value_error(
        lambda: BenchmarkCase(
            task=valid_case.task,
            memory_basis=valid_case.memory_basis,
            distance=valid_case.distance,
            rounds=valid_case.rounds,
            shots=0,
            seed=valid_case.seed,
            noise=noise,
            threshold=valid_case.threshold,
        )
    )
    _expect_value_error(lambda: BenchmarkSafetyConfig(allow_execution=True))
    _expect_value_error(lambda: BenchmarkSafetyConfig(allow_timing=True))
    _expect_value_error(lambda: BenchmarkSafetyConfig(allow_artifacts=True))
    _expect_value_error(lambda: BenchmarkSafetyConfig(allow_large_shots=True))
    _expect_value_error(lambda: BenchmarkSafetyConfig(allow_claims=True))

    print("benchmark harness skeleton smoke ok")


if __name__ == "__main__":
    main()
