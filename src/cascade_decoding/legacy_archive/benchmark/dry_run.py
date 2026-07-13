"""In-memory dry-run summaries for benchmark plans."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.benchmark.config import (
    BenchmarkPlan,
    make_tiny_benchmark_plan,
    validate_benchmark_plan,
)


@dataclass(frozen=True)
class BenchmarkDryRunCase:
    """Metadata-only summary of one planned case."""

    index: int
    task: str
    memory_basis: str
    distance: int
    rounds: int
    shots: int
    seed: int
    threshold: float
    execution_enabled: bool
    timing_enabled: bool
    artifacts_enabled: bool
    large_shots_enabled: bool
    claims_enabled: bool


@dataclass(frozen=True)
class BenchmarkDryRunPlan:
    """Metadata-only summary of a planned case collection."""

    case_count: int
    cases: tuple[BenchmarkDryRunCase, ...]
    description: str


def build_dry_run_plan(plan: BenchmarkPlan) -> BenchmarkDryRunPlan:
    """Build an in-memory metadata summary from a validated plan."""

    validate_benchmark_plan(plan)
    cases = tuple(
        BenchmarkDryRunCase(
            index=index,
            task=case.task,
            memory_basis=case.memory_basis,
            distance=case.distance,
            rounds=case.rounds,
            shots=case.shots,
            seed=case.seed,
            threshold=case.threshold,
            execution_enabled=plan.safety.allow_execution,
            timing_enabled=plan.safety.allow_timing,
            artifacts_enabled=plan.safety.allow_artifacts,
            large_shots_enabled=plan.safety.allow_large_shots,
            claims_enabled=plan.safety.allow_claims,
        )
        for index, case in enumerate(plan.cases)
    )
    return BenchmarkDryRunPlan(
        case_count=len(cases),
        cases=cases,
        description=plan.description,
    )


def build_tiny_dry_run_plan() -> BenchmarkDryRunPlan:
    """Build the tiny metadata-only summary."""

    return build_dry_run_plan(make_tiny_benchmark_plan())


__all__ = [
    "BenchmarkDryRunCase",
    "BenchmarkDryRunPlan",
    "build_dry_run_plan",
    "build_tiny_dry_run_plan",
]
