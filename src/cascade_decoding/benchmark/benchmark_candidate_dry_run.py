"""Dependency-free dry-run metadata for benchmark candidates."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.benchmark.benchmark_candidate import (
    BenchmarkCandidateConfig,
    make_tiny_benchmark_candidate_config,
    validate_benchmark_candidate_config,
)


@dataclass(frozen=True)
class BenchmarkCandidateDryRunCase:
    """One schema-only benchmark candidate case."""

    index: int
    task: str
    memory_basis: str
    distance: int
    rounds: int
    shots_per_seed: int
    seed_count: int
    total_shots: int
    noise_point_count: int
    model_source_kind: str
    baseline_enabled: bool
    baseline_type: str
    timing_enabled: bool
    artifacts_enabled: bool
    execution_enabled: bool
    claims_enabled: bool
    candidate_kind: str
    result_language_scope: str

    def __post_init__(self) -> None:
        validate_benchmark_candidate_dry_run_case(self)


@dataclass(frozen=True)
class BenchmarkCandidateDryRunPlan:
    """Schema-only dry-run plan for benchmark candidate metadata."""

    benchmark_id: str
    git_commit: str
    case_count: int
    cases: tuple[BenchmarkCandidateDryRunCase, ...]
    dry_run_kind: str = "candidate_dry_run"
    execution_performed: bool = False
    timing_performed: bool = False
    artifacts_written: bool = False
    claims_enabled: bool = False
    notes: str = ""

    def __post_init__(self) -> None:
        validate_benchmark_candidate_dry_run_plan(self)


def validate_benchmark_candidate_dry_run_case(
    case: BenchmarkCandidateDryRunCase,
) -> None:
    """Validate one dry-run metadata case with all safety gates closed."""

    if case.index < 0:
        raise ValueError("index must be >= 0")
    if not isinstance(case.task, str) or case.task == "":
        raise ValueError("task must be a non-empty string")
    if not isinstance(case.memory_basis, str) or case.memory_basis == "":
        raise ValueError("memory_basis must be a non-empty string")
    if case.distance < 3:
        raise ValueError("distance must be >= 3")
    if case.rounds < 1:
        raise ValueError("rounds must be >= 1")
    if case.shots_per_seed < 1:
        raise ValueError("shots_per_seed must be >= 1")
    if case.seed_count < 1:
        raise ValueError("seed_count must be >= 1")
    if case.total_shots < case.shots_per_seed:
        raise ValueError("total_shots must be >= shots_per_seed")
    if case.noise_point_count < 1:
        raise ValueError("noise_point_count must be >= 1")
    if not isinstance(case.model_source_kind, str) or case.model_source_kind == "":
        raise ValueError("model_source_kind must be a non-empty string")
    if case.candidate_kind != "schema_only":
        raise ValueError("candidate_kind must be schema_only")
    if case.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")
    if case.timing_enabled is not False:
        raise ValueError("timing_enabled must remain False")
    if case.artifacts_enabled is not False:
        raise ValueError("artifacts_enabled must remain False")
    if case.execution_enabled is not False:
        raise ValueError("execution_enabled must remain False")
    if case.claims_enabled is not False:
        raise ValueError("claims_enabled must remain False")


def validate_benchmark_candidate_dry_run_plan(
    plan: BenchmarkCandidateDryRunPlan,
) -> None:
    """Validate a dry-run plan with no actions performed."""

    if plan.case_count != len(plan.cases):
        raise ValueError("case_count must equal len(cases)")
    if plan.dry_run_kind != "candidate_dry_run":
        raise ValueError("dry_run_kind must be candidate_dry_run")
    if plan.execution_performed is not False:
        raise ValueError("execution_performed must remain False")
    if plan.timing_performed is not False:
        raise ValueError("timing_performed must remain False")
    if plan.artifacts_written is not False:
        raise ValueError("artifacts_written must remain False")
    if plan.claims_enabled is not False:
        raise ValueError("claims_enabled must remain False")
    if not isinstance(plan.notes, str):
        raise ValueError("notes must be a string")
    for case in plan.cases:
        validate_benchmark_candidate_dry_run_case(case)


def build_benchmark_candidate_dry_run(
    config: BenchmarkCandidateConfig,
) -> BenchmarkCandidateDryRunPlan:
    """Build benchmark candidate metadata without performing any work."""

    validate_benchmark_candidate_config(config)
    if config.caps.allow_execution is not False:
        raise ValueError("allow_execution must remain False")
    if config.caps.allow_timing is not False:
        raise ValueError("allow_timing must remain False")
    if config.caps.allow_artifacts is not False:
        raise ValueError("allow_artifacts must remain False")
    if config.caps.allow_claims is not False:
        raise ValueError("allow_claims must remain False")
    if config.timing.timing_enabled is not False:
        raise ValueError("timing_enabled must remain False")
    if config.artifacts.artifacts_enabled is not False:
        raise ValueError("artifacts_enabled must remain False")

    cases: list[BenchmarkCandidateDryRunCase] = []
    for task in config.tasks:
        for memory_basis in config.memory_bases:
            for distance in config.distances:
                for round_count in config.rounds:
                    cases.append(
                        BenchmarkCandidateDryRunCase(
                            index=len(cases),
                            task=task,
                            memory_basis=memory_basis,
                            distance=distance,
                            rounds=round_count,
                            shots_per_seed=config.shots_per_seed,
                            seed_count=len(config.seed_list),
                            total_shots=config.total_shots,
                            noise_point_count=len(config.noise_parameter_grid),
                            model_source_kind=config.model_source.source_kind,
                            baseline_enabled=config.baseline.enabled,
                            baseline_type=config.baseline.baseline_type,
                            timing_enabled=False,
                            artifacts_enabled=False,
                            execution_enabled=False,
                            claims_enabled=False,
                            candidate_kind=config.candidate_kind,
                            result_language_scope=config.result_language_scope,
                        )
                    )

    plan = BenchmarkCandidateDryRunPlan(
        benchmark_id=config.benchmark_id,
        git_commit=config.git_commit,
        case_count=len(cases),
        cases=tuple(cases),
        dry_run_kind="candidate_dry_run",
        execution_performed=False,
        timing_performed=False,
        artifacts_written=False,
        claims_enabled=False,
        notes=config.notes,
    )
    validate_benchmark_candidate_dry_run_plan(plan)
    return plan


def make_tiny_benchmark_candidate_dry_run() -> BenchmarkCandidateDryRunPlan:
    """Create and validate the tiny benchmark candidate dry-run plan."""

    plan = build_benchmark_candidate_dry_run(make_tiny_benchmark_candidate_config())
    validate_benchmark_candidate_dry_run_plan(plan)
    return plan


__all__ = [
    "BenchmarkCandidateDryRunCase",
    "BenchmarkCandidateDryRunPlan",
    "build_benchmark_candidate_dry_run",
    "make_tiny_benchmark_candidate_dry_run",
    "validate_benchmark_candidate_dry_run_case",
    "validate_benchmark_candidate_dry_run_plan",
]
