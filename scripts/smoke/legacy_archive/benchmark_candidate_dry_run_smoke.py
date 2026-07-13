"""Smoke checks for benchmark candidate dry-run metadata."""

from cascade_decoding.benchmark import (
    BenchmarkCandidateCaps,
    BenchmarkCandidateConfig,
    BenchmarkCandidateDryRunCase,
    BenchmarkCandidateDryRunPlan,
    build_benchmark_candidate_dry_run,
    make_tiny_benchmark_candidate_config,
    make_tiny_benchmark_candidate_dry_run,
    validate_benchmark_candidate_dry_run_case,
    validate_benchmark_candidate_dry_run_plan,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def main() -> None:
    config = make_tiny_benchmark_candidate_config()
    plan = build_benchmark_candidate_dry_run(config)
    validate_benchmark_candidate_dry_run_plan(plan)

    tiny_plan = make_tiny_benchmark_candidate_dry_run()
    validate_benchmark_candidate_dry_run_plan(tiny_plan)

    assert plan.dry_run_kind == "candidate_dry_run"
    assert plan.execution_performed is False
    assert plan.timing_performed is False
    assert plan.artifacts_written is False
    assert plan.claims_enabled is False
    assert plan.case_count == 1
    assert len(plan.cases) == 1

    case = plan.cases[0]
    assert case.index == 0
    assert case.task == "surface_code:rotated_memory_x"
    assert case.memory_basis == "X_MEMORY"
    assert case.distance == 3
    assert case.rounds == 3
    assert case.shots_per_seed == 4
    assert case.seed_count == 1
    assert case.total_shots == 4
    assert case.noise_point_count == 1
    assert case.model_source_kind == "synthetic_schema_only"
    assert case.baseline_enabled is False
    assert case.baseline_type == "none"
    assert case.timing_enabled is False
    assert case.artifacts_enabled is False
    assert case.execution_enabled is False
    assert case.claims_enabled is False
    assert case.candidate_kind == "schema_only"
    assert case.result_language_scope == "no_claim"

    _expect_value_error(
        lambda: BenchmarkCandidateConfig(
            benchmark_id="",
            git_commit=config.git_commit,
            tasks=config.tasks,
            memory_bases=config.memory_bases,
            distances=config.distances,
            rounds=config.rounds,
            shots_per_seed=config.shots_per_seed,
            seed_list=config.seed_list,
            total_shots=config.total_shots,
            noise_model=config.noise_model,
            noise_parameter_grid=config.noise_parameter_grid,
            threshold=config.threshold,
            interval_method=config.interval_method,
            interval_level=config.interval_level,
            zero_failure_policy=config.zero_failure_policy,
            model_source=config.model_source,
            baseline=config.baseline,
            artifacts=config.artifacts,
            timing=config.timing,
            caps=config.caps,
            environment_metadata=config.environment_metadata,
            result_language_scope=config.result_language_scope,
            candidate_kind=config.candidate_kind,
            notes=config.notes,
        )
    )
    _expect_value_error(lambda: BenchmarkCandidateCaps(allow_execution=True))
    _expect_value_error(lambda: BenchmarkCandidateCaps(allow_timing=True))
    _expect_value_error(lambda: BenchmarkCandidateCaps(allow_artifacts=True))
    _expect_value_error(lambda: BenchmarkCandidateCaps(allow_claims=True))
    _expect_value_error(
        lambda: validate_benchmark_candidate_dry_run_case(
            BenchmarkCandidateDryRunCase(
                index=case.index,
                task=case.task,
                memory_basis=case.memory_basis,
                distance=case.distance,
                rounds=case.rounds,
                shots_per_seed=case.shots_per_seed,
                seed_count=case.seed_count,
                total_shots=case.total_shots,
                noise_point_count=case.noise_point_count,
                model_source_kind=case.model_source_kind,
                baseline_enabled=case.baseline_enabled,
                baseline_type=case.baseline_type,
                timing_enabled=case.timing_enabled,
                artifacts_enabled=case.artifacts_enabled,
                execution_enabled=True,
                claims_enabled=case.claims_enabled,
                candidate_kind=case.candidate_kind,
                result_language_scope=case.result_language_scope,
            )
        )
    )
    _expect_value_error(
        lambda: validate_benchmark_candidate_dry_run_case(
            BenchmarkCandidateDryRunCase(
                index=case.index,
                task=case.task,
                memory_basis=case.memory_basis,
                distance=case.distance,
                rounds=case.rounds,
                shots_per_seed=case.shots_per_seed,
                seed_count=case.seed_count,
                total_shots=case.total_shots,
                noise_point_count=case.noise_point_count,
                model_source_kind=case.model_source_kind,
                baseline_enabled=case.baseline_enabled,
                baseline_type=case.baseline_type,
                timing_enabled=True,
                artifacts_enabled=case.artifacts_enabled,
                execution_enabled=case.execution_enabled,
                claims_enabled=case.claims_enabled,
                candidate_kind=case.candidate_kind,
                result_language_scope=case.result_language_scope,
            )
        )
    )
    _expect_value_error(
        lambda: validate_benchmark_candidate_dry_run_plan(
            BenchmarkCandidateDryRunPlan(
                benchmark_id=plan.benchmark_id,
                git_commit=plan.git_commit,
                case_count=plan.case_count,
                cases=plan.cases,
                execution_performed=True,
            )
        )
    )
    _expect_value_error(
        lambda: validate_benchmark_candidate_dry_run_plan(
            BenchmarkCandidateDryRunPlan(
                benchmark_id=plan.benchmark_id,
                git_commit=plan.git_commit,
                case_count=plan.case_count + 1,
                cases=plan.cases,
            )
        )
    )
    _expect_value_error(
        lambda: validate_benchmark_candidate_dry_run_plan(
            BenchmarkCandidateDryRunPlan(
                benchmark_id=plan.benchmark_id,
                git_commit=plan.git_commit,
                case_count=plan.case_count,
                cases=plan.cases,
                dry_run_kind="invalid",
            )
        )
    )
    _expect_value_error(
        lambda: validate_benchmark_candidate_dry_run_plan(
            BenchmarkCandidateDryRunPlan(
                benchmark_id=plan.benchmark_id,
                git_commit=plan.git_commit,
                case_count=plan.case_count,
                cases=plan.cases,
                claims_enabled=True,
            )
        )
    )

    copied_plan = BenchmarkCandidateDryRunPlan(
        benchmark_id=plan.benchmark_id,
        git_commit=plan.git_commit,
        case_count=plan.case_count,
        cases=plan.cases,
    )
    validate_benchmark_candidate_dry_run_plan(copied_plan)

    print("benchmark candidate dry-run smoke ok")


if __name__ == "__main__":
    main()
