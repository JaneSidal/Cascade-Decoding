"""Smoke checks for benchmark dry-run plan summaries."""

from cascade_decoding.benchmark import (
    BenchmarkCase,
    BenchmarkPlan,
    BenchmarkSafetyConfig,
    NoiseConfig,
    build_dry_run_plan,
    build_tiny_dry_run_plan,
    make_tiny_benchmark_plan,
)


def _expect_value_error(callback):
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def main() -> None:
    plan = make_tiny_benchmark_plan()
    summary = build_dry_run_plan(plan)
    tiny_summary = build_tiny_dry_run_plan()

    assert summary == tiny_summary
    assert summary.case_count == 2
    assert len(summary.cases) == 2
    assert summary.description

    expected = (
        ("surface_code:rotated_memory_x", "X_MEMORY"),
        ("surface_code:rotated_memory_z", "Z_MEMORY"),
    )
    assert tuple((case.task, case.memory_basis) for case in summary.cases) == expected

    for index, case in enumerate(summary.cases):
        assert case.index == index
        assert case.distance == 3
        assert case.rounds == 3
        assert case.shots == 4
        assert case.seed == 0
        assert case.threshold == 0.5
        assert not case.execution_enabled
        assert not case.timing_enabled
        assert not case.artifacts_enabled
        assert not case.large_shots_enabled
        assert not case.claims_enabled

    noise = NoiseConfig(
        after_clifford_depolarization=0.001,
        after_reset_flip_probability=0.001,
        before_measure_flip_probability=0.001,
        before_round_data_depolarization=0.001,
    )
    _expect_value_error(
        lambda: build_dry_run_plan(
            BenchmarkPlan(
                cases=(
                    BenchmarkCase(
                        task="surface_code:rotated_memory_x",
                        memory_basis="X_MEMORY",
                        distance=3,
                        rounds=3,
                        shots=0,
                        seed=0,
                        noise=noise,
                        threshold=0.5,
                    ),
                ),
                safety=BenchmarkSafetyConfig(),
                description="invalid",
            )
        )
    )
    _expect_value_error(
        lambda: build_dry_run_plan(
            BenchmarkPlan(
                cases=plan.cases,
                safety=BenchmarkSafetyConfig(allow_execution=True),
                description="invalid",
            )
        )
    )

    print("benchmark dry-run smoke ok")


if __name__ == "__main__":
    main()
