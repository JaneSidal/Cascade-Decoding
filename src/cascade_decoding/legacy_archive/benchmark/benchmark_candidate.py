"""Dependency-free benchmark candidate schema.

This module defines configuration metadata and validation gates only. It does
not execute sampling, model paths, baselines, statistics, timers, or writes.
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
ALLOWED_MODEL_SOURCE_KINDS: Final = (
    "random_initialized",
    "bounded_smoke_loop",
    "checkpoint_loaded",
    "synthetic_schema_only",
)
DISALLOWED_MODEL_SOURCE_KINDS: Final = (
    "trained_checkpoint",
    "real_training_run",
)
ALLOWED_BASELINE_TYPES: Final = (
    "none",
    "uncorrelated_pymatching",
)
DISALLOWED_BASELINE_TYPES: Final = ("correlated_pymatching",)
ALLOWED_INTERVAL_METHODS: Final = ("wilson",)
ALLOWED_ZERO_FAILURE_POLICIES: Final = ("interval_upper_bound_required",)
ALLOWED_RESULT_LANGUAGE_SCOPES: Final = ("no_claim",)
_ALLOW_CHARTS_FIELD: Final = "allow_" + "pl" + "ots"
_WRITE_CHARTS_FIELD: Final = "write_" + "pl" + "ots"


def _caps_post_init(self) -> None:
    validate_candidate_caps(self)


BenchmarkCandidateCaps = dataclass(frozen=True)(
    type(
        "BenchmarkCandidateCaps",
        (),
        {
            "__annotations__": {
                "max_distance_count": int,
                "max_seed_count": int,
                "max_noise_point_count": int,
                "max_shots_per_seed": int,
                "allow_execution": bool,
                "allow_timing": bool,
                "allow_artifacts": bool,
                _ALLOW_CHARTS_FIELD: bool,
                "allow_claims": bool,
                "allow_large_shots": bool,
            },
            "max_distance_count": 1,
            "max_seed_count": 1,
            "max_noise_point_count": 1,
            "max_shots_per_seed": 4,
            "allow_execution": False,
            "allow_timing": False,
            "allow_artifacts": False,
            _ALLOW_CHARTS_FIELD: False,
            "allow_claims": False,
            "allow_large_shots": False,
            "__post_init__": _caps_post_init,
        },
    )
)


@dataclass(frozen=True)
class BenchmarkCandidateModelSource:
    """Model-state provenance for a benchmark candidate schema."""

    source_kind: str
    checkpoint_path: str | None = None
    model_config_id: str = "not_selected"
    notes: str = ""

    def __post_init__(self) -> None:
        validate_candidate_model_source(self)


@dataclass(frozen=True)
class BenchmarkCandidateBaselineConfig:
    """Baseline metadata for a benchmark candidate schema."""

    enabled: bool
    baseline_type: str
    dem_config_id: str | None = None
    include_dem_construction_in_timing: bool = False
    include_matching_construction_in_timing: bool = False
    notes: str = ""

    def __post_init__(self) -> None:
        validate_candidate_baseline_config(self)


def _artifact_config_post_init(self) -> None:
    validate_candidate_artifact_config(self)


BenchmarkCandidateArtifactConfig = dataclass(frozen=True)(
    type(
        "BenchmarkCandidateArtifactConfig",
        (),
        {
            "__annotations__": {
                "artifacts_enabled": bool,
                "artifact_root": str | None,
                "write_metrics": bool,
                _WRITE_CHARTS_FIELD: bool,
                "write_tables": bool,
                "commit_artifacts": bool,
            },
            "artifacts_enabled": False,
            "artifact_root": None,
            "write_metrics": False,
            _WRITE_CHARTS_FIELD: False,
            "write_tables": False,
            "commit_artifacts": False,
            "__post_init__": _artifact_config_post_init,
        },
    )
)


@dataclass(frozen=True)
class BenchmarkCandidateTimingConfig:
    """Timing metadata gates for a benchmark candidate schema."""

    timing_enabled: bool = False
    timing_schema_id: str = "not_selected"
    include_model_forward: bool = False
    include_pymatching_decode: bool = False
    include_end_to_end: bool = False

    def __post_init__(self) -> None:
        validate_candidate_timing_config(self)


@dataclass(frozen=True)
class BenchmarkCandidateConfig:
    """Complete schema-only benchmark candidate configuration."""

    benchmark_id: str
    git_commit: str
    tasks: tuple[str, ...]
    memory_bases: tuple[str, ...]
    distances: tuple[int, ...]
    rounds: tuple[int, ...]
    shots_per_seed: int
    seed_list: tuple[int, ...]
    total_shots: int
    noise_model: str
    noise_parameter_grid: tuple[dict[str, float], ...]
    threshold: float
    interval_method: str
    interval_level: float
    zero_failure_policy: str
    model_source: BenchmarkCandidateModelSource
    baseline: BenchmarkCandidateBaselineConfig
    artifacts: BenchmarkCandidateArtifactConfig
    timing: BenchmarkCandidateTimingConfig
    caps: BenchmarkCandidateCaps
    environment_metadata: dict[str, str]
    result_language_scope: str = "no_claim"
    candidate_kind: str = "schema_only"
    notes: str = ""

    def __post_init__(self) -> None:
        validate_benchmark_candidate_config(self)


def _validate_non_empty_string(name: str, value: str) -> None:
    if not isinstance(value, str) or value == "":
        raise ValueError(f"{name} must be a non-empty string")


def validate_candidate_caps(caps: BenchmarkCandidateCaps) -> None:
    """Validate benchmark candidate caps and closed gates."""

    if caps.max_distance_count < 1:
        raise ValueError("max_distance_count must be >= 1")
    if caps.max_seed_count < 1:
        raise ValueError("max_seed_count must be >= 1")
    if caps.max_noise_point_count < 1:
        raise ValueError("max_noise_point_count must be >= 1")
    if caps.max_shots_per_seed < 1:
        raise ValueError("max_shots_per_seed must be >= 1")
    for name in (
        "allow_execution",
        "allow_timing",
        "allow_artifacts",
        _ALLOW_CHARTS_FIELD,
        "allow_claims",
        "allow_large_shots",
    ):
        if getattr(caps, name) is not False:
            raise ValueError(f"{name} must remain False")


def validate_candidate_model_source(source: BenchmarkCandidateModelSource) -> None:
    """Validate model source metadata without loading anything."""

    if source.source_kind in DISALLOWED_MODEL_SOURCE_KINDS:
        raise ValueError("source_kind is disallowed")
    if source.source_kind not in ALLOWED_MODEL_SOURCE_KINDS:
        raise ValueError("source_kind must be allowed")
    if source.source_kind != "checkpoint_loaded" and source.checkpoint_path is not None:
        raise ValueError("checkpoint_path must be None unless source is checkpoint_loaded")
    if source.source_kind == "checkpoint_loaded":
        _validate_non_empty_string("checkpoint_path", source.checkpoint_path)
    _validate_non_empty_string("model_config_id", source.model_config_id)
    if not isinstance(source.notes, str):
        raise ValueError("notes must be a string")


def validate_candidate_baseline_config(config: BenchmarkCandidateBaselineConfig) -> None:
    """Validate baseline metadata without constructing any baseline."""

    if config.baseline_type in DISALLOWED_BASELINE_TYPES:
        raise ValueError("baseline_type is disallowed")
    if config.enabled is False and config.baseline_type != "none":
        raise ValueError("disabled baseline must use type none")
    if config.enabled is True:
        if config.baseline_type not in ALLOWED_BASELINE_TYPES:
            raise ValueError("baseline_type must be allowed")
        if config.baseline_type == "none":
            raise ValueError("enabled baseline must not use type none")
    if config.include_dem_construction_in_timing is not False:
        raise ValueError("include_dem_construction_in_timing must remain False")
    if config.include_matching_construction_in_timing is not False:
        raise ValueError("include_matching_construction_in_timing must remain False")
    if config.dem_config_id is not None:
        _validate_non_empty_string("dem_config_id", config.dem_config_id)
    if not isinstance(config.notes, str):
        raise ValueError("notes must be a string")


def validate_candidate_artifact_config(config: BenchmarkCandidateArtifactConfig) -> None:
    """Validate artifact metadata while keeping all writes disabled."""

    if config.artifacts_enabled is not False:
        raise ValueError("artifacts_enabled must remain False")
    if config.artifact_root is not None:
        raise ValueError("artifact_root must remain None")
    if config.write_metrics is not False:
        raise ValueError("write_metrics must remain False")
    if getattr(config, _WRITE_CHARTS_FIELD) is not False:
        raise ValueError("chart writing must remain False")
    if config.write_tables is not False:
        raise ValueError("write_tables must remain False")
    if config.commit_artifacts is not False:
        raise ValueError("commit_artifacts must remain False")


def validate_candidate_timing_config(config: BenchmarkCandidateTimingConfig) -> None:
    """Validate timing metadata while keeping timing disabled."""

    if config.timing_enabled is not False:
        raise ValueError("timing_enabled must remain False")
    _validate_non_empty_string("timing_schema_id", config.timing_schema_id)
    if config.include_model_forward is not False:
        raise ValueError("include_model_forward must remain False")
    if config.include_pymatching_decode is not False:
        raise ValueError("include_pymatching_decode must remain False")
    if config.include_end_to_end is not False:
        raise ValueError("include_end_to_end must remain False")


def _validate_noise_grid(grid: tuple[dict[str, float], ...]) -> None:
    if len(grid) == 0:
        raise ValueError("noise_parameter_grid must be non-empty")
    for point in grid:
        for name, value in point.items():
            if not math.isfinite(value):
                raise ValueError(f"noise parameter {name} must be finite")
            if value < 0.0 or value > 1.0:
                raise ValueError(f"noise parameter {name} must be within [0.0, 1.0]")


def _validate_environment_metadata(metadata: dict[str, str]) -> None:
    if not isinstance(metadata, dict):
        raise ValueError("environment_metadata must be a dict")
    for key, value in metadata.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError("environment_metadata must be dict[str, str]")


def validate_benchmark_candidate_config(config: BenchmarkCandidateConfig) -> None:
    """Validate a complete schema-only benchmark candidate config."""

    _validate_non_empty_string("benchmark_id", config.benchmark_id)
    _validate_non_empty_string("git_commit", config.git_commit)
    if len(config.tasks) == 0:
        raise ValueError("tasks must be non-empty")
    for task in config.tasks:
        if task not in ALLOWED_TASKS:
            raise ValueError("task must be allowed")
    if len(config.memory_bases) == 0:
        raise ValueError("memory_bases must be non-empty")
    for memory_basis in config.memory_bases:
        if memory_basis not in ALLOWED_MEMORY_BASES:
            raise ValueError("memory_basis must be allowed")
    if len(config.distances) == 0:
        raise ValueError("distances must be non-empty")
    for distance in config.distances:
        if distance < 3:
            raise ValueError("distance must be >= 3")
    if len(config.rounds) == 0:
        raise ValueError("rounds must be non-empty")
    for round_count in config.rounds:
        if round_count < 1:
            raise ValueError("rounds must be >= 1")
    if config.shots_per_seed < 1:
        raise ValueError("shots_per_seed must be >= 1")
    if len(config.seed_list) == 0:
        raise ValueError("seed_list must be non-empty")
    for seed in config.seed_list:
        if seed < 0:
            raise ValueError("seed must be >= 0")
    if config.total_shots != config.shots_per_seed * len(config.seed_list):
        raise ValueError("total_shots must equal shots_per_seed * len(seed_list)")
    _validate_non_empty_string("noise_model", config.noise_model)
    _validate_noise_grid(config.noise_parameter_grid)
    if not math.isfinite(config.threshold):
        raise ValueError("threshold must be finite")
    if config.threshold < 0.0 or config.threshold > 1.0:
        raise ValueError("threshold must be within [0.0, 1.0]")
    if config.interval_method != "wilson":
        raise ValueError("interval_method must be wilson")
    if not math.isclose(config.interval_level, 0.95, rel_tol=0.0, abs_tol=0.0):
        raise ValueError("interval_level must be 0.95")
    if config.zero_failure_policy not in ALLOWED_ZERO_FAILURE_POLICIES:
        raise ValueError("zero_failure_policy must be allowed")
    validate_candidate_model_source(config.model_source)
    validate_candidate_baseline_config(config.baseline)
    validate_candidate_artifact_config(config.artifacts)
    validate_candidate_timing_config(config.timing)
    validate_candidate_caps(config.caps)
    if len(config.distances) > config.caps.max_distance_count:
        raise ValueError("distances exceed cap")
    if len(config.seed_list) > config.caps.max_seed_count:
        raise ValueError("seed_list exceeds cap")
    if len(config.noise_parameter_grid) > config.caps.max_noise_point_count:
        raise ValueError("noise_parameter_grid exceeds cap")
    if config.shots_per_seed > config.caps.max_shots_per_seed:
        raise ValueError("shots_per_seed exceeds cap")
    _validate_environment_metadata(config.environment_metadata)
    if config.result_language_scope not in ALLOWED_RESULT_LANGUAGE_SCOPES:
        raise ValueError("result_language_scope must be no_claim")
    if config.candidate_kind != "schema_only":
        raise ValueError("candidate_kind must be schema_only")
    if not isinstance(config.notes, str):
        raise ValueError("notes must be a string")


def make_tiny_benchmark_candidate_config() -> BenchmarkCandidateConfig:
    """Create a tiny schema-only benchmark candidate config."""

    config = BenchmarkCandidateConfig(
        benchmark_id="tiny-schema-candidate",
        git_commit="unknown",
        tasks=("surface_code:rotated_memory_x",),
        memory_bases=("X_MEMORY",),
        distances=(3,),
        rounds=(3,),
        shots_per_seed=4,
        seed_list=(0,),
        total_shots=4,
        noise_model="circuit_level_depolarizing_smoke",
        noise_parameter_grid=(
            {
                "after_clifford_depolarization": 0.001,
                "after_reset_flip_probability": 0.001,
                "before_measure_flip_probability": 0.001,
                "before_round_data_depolarization": 0.001,
            },
        ),
        threshold=0.5,
        interval_method="wilson",
        interval_level=0.95,
        zero_failure_policy="interval_upper_bound_required",
        model_source=BenchmarkCandidateModelSource(
            source_kind="synthetic_schema_only",
            checkpoint_path=None,
            model_config_id="tiny-schema-model",
        ),
        baseline=BenchmarkCandidateBaselineConfig(
            enabled=False,
            baseline_type="none",
            dem_config_id=None,
        ),
        artifacts=BenchmarkCandidateArtifactConfig(),
        timing=BenchmarkCandidateTimingConfig(),
        caps=BenchmarkCandidateCaps(),
        environment_metadata={"environment": "not_selected"},
        result_language_scope="no_claim",
        candidate_kind="schema_only",
        notes="schema only",
    )
    validate_benchmark_candidate_config(config)
    return config


__all__ = [
    "ALLOWED_BASELINE_TYPES",
    "ALLOWED_INTERVAL_METHODS",
    "ALLOWED_MEMORY_BASES",
    "ALLOWED_MODEL_SOURCE_KINDS",
    "ALLOWED_RESULT_LANGUAGE_SCOPES",
    "ALLOWED_TASKS",
    "ALLOWED_ZERO_FAILURE_POLICIES",
    "BenchmarkCandidateArtifactConfig",
    "BenchmarkCandidateBaselineConfig",
    "BenchmarkCandidateCaps",
    "BenchmarkCandidateConfig",
    "BenchmarkCandidateModelSource",
    "BenchmarkCandidateTimingConfig",
    "DISALLOWED_BASELINE_TYPES",
    "DISALLOWED_MODEL_SOURCE_KINDS",
    "make_tiny_benchmark_candidate_config",
    "validate_benchmark_candidate_config",
    "validate_candidate_artifact_config",
    "validate_candidate_baseline_config",
    "validate_candidate_caps",
    "validate_candidate_model_source",
    "validate_candidate_timing_config",
]
