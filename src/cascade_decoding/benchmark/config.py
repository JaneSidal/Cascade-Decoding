"""Pure-Python benchmark plan configuration.

This module defines bounded dry-run planning structures only. It does not
execute sampling, decoding, timing, artifact writing, or evaluation.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


ALLOWED_TASKS = (
    "surface_code:rotated_memory_x",
    "surface_code:rotated_memory_z",
)
ALLOWED_MEMORY_BASES = ("X_MEMORY", "Z_MEMORY")
MAX_DRY_RUN_CASES = 2
MAX_DRY_RUN_DISTANCE = 3
MAX_DRY_RUN_ROUNDS = 3
MAX_DRY_RUN_SHOTS = 4


@dataclass(frozen=True)
class NoiseConfig:
    """Surface-code noise probabilities for a planned dry-run case."""

    after_clifford_depolarization: float
    after_reset_flip_probability: float
    before_measure_flip_probability: float
    before_round_data_depolarization: float

    def __post_init__(self) -> None:
        validate_noise_config(self)


@dataclass(frozen=True)
class BenchmarkCase:
    """Single planned dry-run case for the benchmark harness skeleton."""

    task: str
    memory_basis: str
    distance: int
    rounds: int
    shots: int
    seed: int
    noise: NoiseConfig
    threshold: float

    def __post_init__(self) -> None:
        validate_benchmark_case(self)


@dataclass(frozen=True)
class BenchmarkSafetyConfig:
    """Policy gates that must remain closed for the skeleton batch."""

    allow_execution: bool = False
    allow_timing: bool = False
    allow_artifacts: bool = False
    allow_large_shots: bool = False
    allow_claims: bool = False

    def __post_init__(self) -> None:
        if self.allow_execution:
            raise ValueError("allow_execution must remain False")
        if self.allow_timing:
            raise ValueError("allow_timing must remain False")
        if self.allow_artifacts:
            raise ValueError("allow_artifacts must remain False")
        if self.allow_large_shots:
            raise ValueError("allow_large_shots must remain False")
        if self.allow_claims:
            raise ValueError("allow_claims must remain False")


@dataclass(frozen=True)
class BenchmarkPlan:
    """Bounded dry-run benchmark plan."""

    cases: tuple[BenchmarkCase, ...]
    safety: BenchmarkSafetyConfig
    description: str

    def __post_init__(self) -> None:
        validate_benchmark_plan(self)


def _validate_probability(name: str, value: float) -> None:
    if not isinstance(value, float):
        raise ValueError(f"{name} must be a float")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if value < 0.0:
        raise ValueError(f"{name} must be >= 0.0")
    if value > 1.0:
        raise ValueError(f"{name} must be <= 1.0")


def validate_noise_config(noise: NoiseConfig) -> None:
    """Validate noise probabilities."""

    _validate_probability(
        "after_clifford_depolarization",
        noise.after_clifford_depolarization,
    )
    _validate_probability(
        "after_reset_flip_probability",
        noise.after_reset_flip_probability,
    )
    _validate_probability(
        "before_measure_flip_probability",
        noise.before_measure_flip_probability,
    )
    _validate_probability(
        "before_round_data_depolarization",
        noise.before_round_data_depolarization,
    )


def validate_benchmark_case(case: BenchmarkCase) -> None:
    """Validate one bounded dry-run case."""

    if case.task not in ALLOWED_TASKS:
        raise ValueError("task must be a supported rotated memory task")
    if case.memory_basis not in ALLOWED_MEMORY_BASES:
        raise ValueError("memory_basis must be X_MEMORY or Z_MEMORY")
    if case.distance < 3:
        raise ValueError("distance must be >= 3")
    if case.rounds < 1:
        raise ValueError("rounds must be >= 1")
    if case.shots < 1:
        raise ValueError("shots must be >= 1")
    if case.seed < 0:
        raise ValueError("seed must be >= 0")
    if not math.isfinite(case.threshold):
        raise ValueError("threshold must be finite")
    if case.threshold < 0.0 or case.threshold > 1.0:
        raise ValueError("threshold must satisfy 0.0 <= threshold <= 1.0")
    validate_noise_config(case.noise)


def validate_benchmark_plan(plan: BenchmarkPlan) -> None:
    """Validate a bounded dry-run plan."""

    if len(plan.cases) == 0:
        raise ValueError("plan must contain at least one case")
    if len(plan.cases) > MAX_DRY_RUN_CASES:
        raise ValueError("plan exceeds the dry-run case limit")
    BenchmarkSafetyConfig(
        allow_execution=plan.safety.allow_execution,
        allow_timing=plan.safety.allow_timing,
        allow_artifacts=plan.safety.allow_artifacts,
        allow_large_shots=plan.safety.allow_large_shots,
        allow_claims=plan.safety.allow_claims,
    )
    for case in plan.cases:
        validate_benchmark_case(case)
        if case.distance > MAX_DRY_RUN_DISTANCE:
            raise ValueError("case exceeds the dry-run distance limit")
        if case.rounds > MAX_DRY_RUN_ROUNDS:
            raise ValueError("case exceeds the dry-run rounds limit")
        if case.shots > MAX_DRY_RUN_SHOTS:
            raise ValueError("case exceeds the dry-run shots limit")


def make_tiny_benchmark_plan() -> BenchmarkPlan:
    """Create the bounded two-case dry-run plan."""

    noise = NoiseConfig(
        after_clifford_depolarization=0.001,
        after_reset_flip_probability=0.001,
        before_measure_flip_probability=0.001,
        before_round_data_depolarization=0.001,
    )
    cases = (
        BenchmarkCase(
            task="surface_code:rotated_memory_x",
            memory_basis="X_MEMORY",
            distance=3,
            rounds=3,
            shots=4,
            seed=0,
            noise=noise,
            threshold=0.5,
        ),
        BenchmarkCase(
            task="surface_code:rotated_memory_z",
            memory_basis="Z_MEMORY",
            distance=3,
            rounds=3,
            shots=4,
            seed=0,
            noise=noise,
            threshold=0.5,
        ),
    )
    return BenchmarkPlan(
        cases=cases,
        safety=BenchmarkSafetyConfig(),
        description="Tiny two-case dry-run benchmark harness skeleton plan.",
    )


__all__ = [
    "BenchmarkCase",
    "BenchmarkPlan",
    "BenchmarkSafetyConfig",
    "NoiseConfig",
    "make_tiny_benchmark_plan",
    "validate_benchmark_case",
    "validate_benchmark_plan",
    "validate_noise_config",
]
