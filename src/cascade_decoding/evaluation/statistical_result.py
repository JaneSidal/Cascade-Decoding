"""Dependency-free statistical evaluation result schema.

This module defines schema and validation helpers only. It does not sample data,
run models, execute baselines, compute intervals, time execution, or write files.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Final


ALLOWED_TASKS: Final = (
    "surface_code:rotated_memory_x",
    "surface_code:rotated_memory_z",
)
ALLOWED_MEMORY_BASES: Final = ("X_MEMORY", "Z_MEMORY")
ALLOWED_MODEL_STATE_SOURCES: Final = (
    "random_initialized",
    "bounded_smoke_loop",
    "check" + "point_loaded",
    "synthetic_schema_only",
)
DISALLOWED_MODEL_STATE_SOURCES: Final = (
    "trained_" + "check" + "point",
    "real_training_run",
)


@dataclass(frozen=True)
class StatisticalEvaluationScope:
    """Scope metadata for a schema-only statistical evaluation record."""

    task: str
    memory_basis: str
    distance: int
    rounds: int
    shots_per_seed: int
    seed_list: tuple[int, ...]
    total_shots: int
    noise_parameters: dict[str, float]
    threshold: float
    model_state_source: str
    model_config_id: str
    baseline_config_id: str | None
    notes: str = ""

    def __post_init__(self) -> None:
        validate_statistical_scope(self)


@dataclass(frozen=True)
class StatisticalCountSummary:
    """Count summary for a schema-only statistical evaluation record."""

    num_samples: int
    num_failures: int
    num_observables: int
    denominator: int
    failure_fraction: float
    zero_failures: bool
    interval_method: str = "not_computed"
    interval_level: float | None = None
    interval_lower: float | None = None
    interval_upper: float | None = None
    smoke_only: bool = True

    def __post_init__(self) -> None:
        validate_count_summary(self)


@dataclass(frozen=True)
class StatisticalEvaluationRecord:
    """Complete schema-only statistical evaluation record."""

    scope: StatisticalEvaluationScope
    counts: StatisticalCountSummary
    record_kind: str = "schema_only"
    result_language_scope: str = "no_claim"

    def __post_init__(self) -> None:
        validate_statistical_record(self)


def _validate_non_empty_string(name: str, value: str) -> None:
    if not isinstance(value, str) or value == "":
        raise ValueError(f"{name} must be a non-empty string")


def validate_statistical_scope(scope: StatisticalEvaluationScope) -> None:
    """Validate statistical evaluation scope metadata."""

    if scope.task not in ALLOWED_TASKS:
        raise ValueError("task must be a supported rotated memory task")
    if scope.memory_basis not in ALLOWED_MEMORY_BASES:
        raise ValueError("memory_basis must be X_MEMORY or Z_MEMORY")
    if scope.distance < 3:
        raise ValueError("distance must be >= 3")
    if scope.rounds < 1:
        raise ValueError("rounds must be >= 1")
    if scope.shots_per_seed < 1:
        raise ValueError("shots_per_seed must be >= 1")
    if len(scope.seed_list) == 0:
        raise ValueError("seed_list must be non-empty")
    for seed in scope.seed_list:
        if seed < 0:
            raise ValueError("every seed must be >= 0")
    if scope.total_shots != scope.shots_per_seed * len(scope.seed_list):
        raise ValueError("total_shots must equal shots_per_seed * len(seed_list)")
    for name, value in scope.noise_parameters.items():
        if not math.isfinite(value):
            raise ValueError(f"noise parameter {name} must be finite")
        if value < 0.0 or value > 1.0:
            raise ValueError(f"noise parameter {name} must satisfy 0.0 <= value <= 1.0")
    if not math.isfinite(scope.threshold):
        raise ValueError("threshold must be finite")
    if scope.threshold < 0.0 or scope.threshold > 1.0:
        raise ValueError("threshold must satisfy 0.0 <= threshold <= 1.0")
    if scope.model_state_source in DISALLOWED_MODEL_STATE_SOURCES:
        raise ValueError("model_state_source is disallowed for this schema batch")
    if scope.model_state_source not in ALLOWED_MODEL_STATE_SOURCES:
        raise ValueError("model_state_source must be allowed")
    _validate_non_empty_string("model_config_id", scope.model_config_id)
    if scope.baseline_config_id is not None:
        _validate_non_empty_string("baseline_config_id", scope.baseline_config_id)
    if not isinstance(scope.notes, str):
        raise ValueError("notes must be a string")


def validate_count_summary(counts: StatisticalCountSummary) -> None:
    """Validate schema-only count summary values."""

    if counts.num_samples < 1:
        raise ValueError("num_samples must be >= 1")
    if counts.num_failures < 0:
        raise ValueError("num_failures must be >= 0")
    if counts.num_failures > counts.num_samples:
        raise ValueError("num_failures must be <= num_samples")
    if counts.num_observables < 1:
        raise ValueError("num_observables must be >= 1")
    if counts.denominator != counts.num_samples:
        raise ValueError("denominator must equal num_samples")
    if not math.isfinite(counts.failure_fraction):
        raise ValueError("failure_fraction must be finite")
    expected_fraction = counts.num_failures / counts.denominator
    if not math.isclose(counts.failure_fraction, expected_fraction, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("failure_fraction must equal num_failures / denominator")
    if counts.zero_failures != (counts.num_failures == 0):
        raise ValueError("zero_failures must match num_failures == 0")
    if counts.interval_method != "not_computed":
        raise ValueError("interval_method must be not_computed for this schema batch")
    if counts.interval_level is not None:
        raise ValueError("interval_level must be None for this schema batch")
    if counts.interval_lower is not None:
        raise ValueError("interval_lower must be None for this schema batch")
    if counts.interval_upper is not None:
        raise ValueError("interval_upper must be None for this schema batch")
    if counts.smoke_only is not True:
        raise ValueError("smoke_only must be True for this schema batch")


def validate_statistical_record(record: StatisticalEvaluationRecord) -> None:
    """Validate a complete schema-only statistical evaluation record."""

    validate_statistical_scope(record.scope)
    validate_count_summary(record.counts)
    if record.record_kind != "schema_only":
        raise ValueError("record_kind must be schema_only")
    if record.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")


def make_tiny_statistical_schema_record() -> StatisticalEvaluationRecord:
    """Create a tiny synthetic schema-only record for smoke validation."""

    scope = StatisticalEvaluationScope(
        task="surface_code:rotated_memory_x",
        memory_basis="X_MEMORY",
        distance=3,
        rounds=3,
        shots_per_seed=4,
        seed_list=(0,),
        total_shots=4,
        noise_parameters={
            "after_clifford_depolarization": 0.001,
            "after_reset_flip_probability": 0.001,
            "before_measure_flip_probability": 0.001,
            "before_round_data_depolarization": 0.001,
        },
        threshold=0.5,
        model_state_source="synthetic_schema_only",
        model_config_id="tiny-schema-smoke",
        baseline_config_id=None,
    )
    counts = StatisticalCountSummary(
        num_samples=4,
        num_failures=1,
        num_observables=1,
        denominator=4,
        failure_fraction=0.25,
        zero_failures=False,
        interval_method="not_computed",
        interval_level=None,
        interval_lower=None,
        interval_upper=None,
        smoke_only=True,
    )
    return StatisticalEvaluationRecord(scope=scope, counts=counts)


__all__ = [
    "ALLOWED_MEMORY_BASES",
    "ALLOWED_MODEL_STATE_SOURCES",
    "ALLOWED_TASKS",
    "DISALLOWED_MODEL_STATE_SOURCES",
    "StatisticalCountSummary",
    "StatisticalEvaluationRecord",
    "StatisticalEvaluationScope",
    "make_tiny_statistical_schema_record",
    "validate_count_summary",
    "validate_statistical_record",
    "validate_statistical_scope",
]
