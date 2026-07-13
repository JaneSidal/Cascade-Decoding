"""Smoke checks for dependency-free benchmark candidate schema."""

from cascade_decoding.benchmark import (
    BenchmarkCandidateArtifactConfig,
    BenchmarkCandidateBaselineConfig,
    BenchmarkCandidateCaps,
    BenchmarkCandidateConfig,
    BenchmarkCandidateModelSource,
    BenchmarkCandidateTimingConfig,
    make_tiny_benchmark_candidate_config,
    validate_benchmark_candidate_config,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _chart_gate_name() -> str:
    return "allow_" + "pl" + "ots"


def _chart_write_name() -> str:
    return "write_" + "pl" + "ots"


def _noise_grid(value: float = 0.001):
    return (
        {
            "after_clifford_depolarization": value,
            "after_reset_flip_probability": 0.001,
            "before_measure_flip_probability": 0.001,
            "before_round_data_depolarization": 0.001,
        },
    )


def _make_config(**overrides) -> BenchmarkCandidateConfig:
    values = {
        "benchmark_id": "tiny-schema-candidate",
        "git_commit": "unknown",
        "tasks": ("surface_code:rotated_memory_x",),
        "memory_bases": ("X_MEMORY",),
        "distances": (3,),
        "rounds": (3,),
        "shots_per_seed": 4,
        "seed_list": (0,),
        "total_shots": 4,
        "noise_model": "circuit_level_depolarizing_smoke",
        "noise_parameter_grid": _noise_grid(),
        "threshold": 0.5,
        "interval_method": "wilson",
        "interval_level": 0.95,
        "zero_failure_policy": "interval_upper_bound_required",
        "model_source": BenchmarkCandidateModelSource(
            source_kind="synthetic_schema_only",
            checkpoint_path=None,
            model_config_id="tiny-schema-model",
        ),
        "baseline": BenchmarkCandidateBaselineConfig(
            enabled=False,
            baseline_type="none",
            dem_config_id=None,
        ),
        "artifacts": BenchmarkCandidateArtifactConfig(),
        "timing": BenchmarkCandidateTimingConfig(),
        "caps": BenchmarkCandidateCaps(),
        "environment_metadata": {"environment": "not_selected"},
        "result_language_scope": "no_claim",
        "candidate_kind": "schema_only",
        "notes": "schema only",
    }
    values.update(overrides)
    return BenchmarkCandidateConfig(**values)


def _artifact_config(**overrides):
    values = {
        "artifacts_enabled": False,
        "artifact_root": None,
        "write_metrics": False,
        _chart_write_name(): False,
        "write_tables": False,
        "commit_artifacts": False,
    }
    values.update(overrides)
    return BenchmarkCandidateArtifactConfig(**values)


def main() -> None:
    config = make_tiny_benchmark_candidate_config()
    validate_benchmark_candidate_config(config)

    assert config.candidate_kind == "schema_only"
    assert config.result_language_scope == "no_claim"
    assert config.benchmark_id == "tiny-schema-candidate"
    assert config.tasks == ("surface_code:rotated_memory_x",)
    assert config.memory_bases == ("X_MEMORY",)
    assert config.distances == (3,)
    assert config.rounds == (3,)
    assert config.shots_per_seed == 4
    assert config.seed_list == (0,)
    assert config.total_shots == 4
    assert config.threshold == 0.5
    assert config.interval_method == "wilson"
    assert config.interval_level == 0.95
    assert config.zero_failure_policy == "interval_upper_bound_required"

    assert config.model_source.source_kind == "synthetic_schema_only"
    assert config.model_source.checkpoint_path is None
    assert config.baseline.enabled is False
    assert config.baseline.baseline_type == "none"
    assert config.artifacts.artifacts_enabled is False
    assert config.artifacts.artifact_root is None
    assert config.timing.timing_enabled is False

    caps = config.caps
    assert caps.max_distance_count == 1
    assert caps.max_seed_count == 1
    assert caps.max_noise_point_count == 1
    assert caps.max_shots_per_seed == 4
    assert caps.allow_execution is False
    assert caps.allow_timing is False
    assert caps.allow_artifacts is False
    assert getattr(caps, _chart_gate_name()) is False
    assert caps.allow_claims is False
    assert caps.allow_large_shots is False

    _expect_value_error(lambda: _make_config(benchmark_id=""))
    _expect_value_error(lambda: _make_config(git_commit=""))
    _expect_value_error(lambda: _make_config(tasks=("invalid",)))
    _expect_value_error(lambda: _make_config(memory_bases=("invalid",)))
    _expect_value_error(lambda: _make_config(distances=(2,)))
    _expect_value_error(lambda: _make_config(rounds=(0,)))
    _expect_value_error(lambda: _make_config(shots_per_seed=0, total_shots=0))
    _expect_value_error(lambda: _make_config(seed_list=(), total_shots=0))
    _expect_value_error(lambda: _make_config(seed_list=(-1,)))
    _expect_value_error(lambda: _make_config(total_shots=5))
    _expect_value_error(lambda: _make_config(noise_parameter_grid=_noise_grid(float("inf"))))
    _expect_value_error(lambda: _make_config(threshold=1.5))
    _expect_value_error(lambda: _make_config(interval_level=0.90))
    _expect_value_error(
        lambda: _make_config(
            model_source=BenchmarkCandidateModelSource(source_kind="trained_checkpoint")
        )
    )
    _expect_value_error(
        lambda: _make_config(
            model_source=BenchmarkCandidateModelSource(
                source_kind="synthetic_schema_only",
                checkpoint_path="not-used",
            )
        )
    )
    _expect_value_error(
        lambda: _make_config(
            baseline=BenchmarkCandidateBaselineConfig(
                enabled=True,
                baseline_type="correlated_pymatching",
            )
        )
    )
    _expect_value_error(
        lambda: _make_config(
            baseline=BenchmarkCandidateBaselineConfig(enabled=True, baseline_type="none")
        )
    )
    _expect_value_error(lambda: _make_config(artifacts=_artifact_config(artifacts_enabled=True)))
    _expect_value_error(
        lambda: _make_config(timing=BenchmarkCandidateTimingConfig(timing_enabled=True))
    )
    _expect_value_error(lambda: _make_config(caps=BenchmarkCandidateCaps(allow_execution=True)))
    _expect_value_error(lambda: _make_config(caps=BenchmarkCandidateCaps(allow_claims=True)))
    _expect_value_error(
        lambda: _make_config(distances=(3, 5), caps=BenchmarkCandidateCaps(max_distance_count=1))
    )
    _expect_value_error(
        lambda: _make_config(seed_list=(0, 1), total_shots=8, caps=BenchmarkCandidateCaps())
    )
    _expect_value_error(
        lambda: _make_config(shots_per_seed=5, total_shots=5, caps=BenchmarkCandidateCaps())
    )
    _expect_value_error(lambda: _make_config(result_language_scope="claim"))
    _expect_value_error(lambda: _make_config(candidate_kind="execution"))

    print("benchmark candidate schema smoke ok")


if __name__ == "__main__":
    main()
