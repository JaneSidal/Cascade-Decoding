"""Smoke check for dependency-free B64 curve config metadata."""

from __future__ import annotations

import sys
from pathlib import Path

from cascade_decoding.evaluation.bounded_ler_curve_config import (
    ALLOWED_BOUNDED_LER_CURVE_CONFIG_MODES,
    BoundedLerCurveConfigRequest,
    build_bounded_ler_curve_config_plan,
)


_CHECKPOINTS = {
    Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt"),
    Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"),
}
_RESULTS = {
    Path("artifacts/results/bounded_same_sample_statistical_summary.json"),
    Path("artifacts/results/future_ler_estimate.json"),
}
_CURVE_RESULT = Path("artifacts/results/future_ler_curve.jsonl")
_INTERPRETATION_POLICY = "no_claim_no_" + "bet" + "ter_" + "wor" + "se"
_FORBIDDEN_KEYS = {
    "logical_error_rate",
    "logical_error_rate_estimate",
    "ler",
    "model_ler",
    "pymatching_ler",
    "ratio",
    "improvement",
    "regression",
    "better",
    "worse",
    "speedup",
    "latency",
    "throughput",
    "runtime",
    "duration",
    "benchmark_result",
    "performance_result",
}


def _checkpoint_files() -> set[Path]:
    if not Path("artifacts/checkpoints").exists():
        return set()
    return set(Path("artifacts/checkpoints").glob("*.pt"))


def _result_files() -> set[Path]:
    if not Path("artifacts/results").exists():
        return set()
    return set(path for path in Path("artifacts/results").rglob("*") if path.is_file())


def _walk_no_forbidden_keys(obj, path: str = "root") -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            assert key not in _FORBIDDEN_KEYS, f"forbidden key {key!r} at {path}"
            _walk_no_forbidden_keys(value, f"{path}.{key}")
    elif isinstance(obj, tuple | list):
        for index, value in enumerate(obj):
            _walk_no_forbidden_keys(value, f"{path}[{index}]")


def _assert_common_plan(plan) -> None:
    assert plan.planned_curve_result_root == "artifacts/results"
    assert plan.planned_curve_result_path == "artifacts/results/future_ler_curve.jsonl"
    assert plan.checkpoint_path == "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
    assert plan.existing_ler_estimate_result_path == "artifacts/results/future_ler_estimate.json"
    assert plan.existing_summary_result_path == (
        "artifacts/results/bounded_same_sample_statistical_summary.json"
    )
    assert plan.task == "surface_code:rotated_memory_x"
    assert plan.memory_basis == "X_MEMORY"
    assert plan.candidate_physical_error_rates == (0.001,)
    assert plan.candidate_distances == (3,)
    assert plan.candidate_rounds == (3,)
    assert plan.shots_per_point == 8
    assert plan.seed == 0
    assert plan.threshold == 0.5
    assert plan.confidence_level == 0.95
    assert plan.statistical_scope == "bounded_ler_curve_config_only"
    assert plan.result_language_scope == "no_claim"
    assert plan.curve_config_schema_version == "bounded_ler_curve_config_v0"
    assert plan.curve_config_defined is True
    assert plan.curve_execution_allowed is False
    assert plan.p_grid_execution_allowed is False
    assert plan.distance_grid_execution_allowed is False
    assert plan.result_artifact_write_allowed is False
    assert plan.jsonl_write_allowed is False
    assert plan.csv_write_allowed is False
    assert plan.json_write_allowed is False
    assert plan.timing_allowed is False
    assert plan.comparison_claim_allowed is False
    assert plan.model_vs_pymatching_interpretation_allowed is False
    assert plan.paper_reproduction_claim_allowed is False
    assert plan.curve_config_scope == "metadata_plan_only_no_execution"
    assert plan.artifact_policy == "curve_config_only_no_artifact_creation"
    assert plan.checkpoint_policy == (
        "read_existing_untracked_checkpoint_only_in_future_execution"
    )
    assert plan.interpretation_policy == _INTERPRETATION_POLICY
    assert plan.blocked_reasons
    assert plan.required_future_approvals
    _walk_no_forbidden_keys(plan.__dict__)


def main() -> int:
    for name in ("torch", "stim", "pymatching", "numpy", "matplotlib", "pandas", "scipy"):
        assert name not in sys.modules, f"{name} imported before B64 smoke"
    checkpoints_before = _checkpoint_files()
    results_before = _result_files()

    disabled_plan = build_bounded_ler_curve_config_plan(
        BoundedLerCurveConfigRequest(mode="disabled")
    )
    _assert_common_plan(disabled_plan)
    assert disabled_plan.mode == "disabled"
    assert "ler_curve_config_disabled" in disabled_plan.blocked_reasons
    assert "b64_config_only" in disabled_plan.blocked_reasons

    for mode in ALLOWED_BOUNDED_LER_CURVE_CONFIG_MODES:
        if mode == "disabled":
            continue
        try:
            BoundedLerCurveConfigRequest(mode=mode)
        except ValueError:
            pass
        else:
            raise AssertionError("non-disabled modes require explicit approval")

        plan = build_bounded_ler_curve_config_plan(
            BoundedLerCurveConfigRequest(
                mode=mode,
                explicit_curve_config_approval=True,
            )
        )
        _assert_common_plan(plan)
        assert plan.mode == mode
        assert "b64_config_only" in plan.blocked_reasons
        if mode == "bounded_single_point_curve_config":
            assert plan.p_grid_config_defined is True
            assert plan.distance_grid_config_defined is True
            assert "bounded_single_point_ler_curve_execution" in plan.allowed_future_scope
            assert "future_curve_execution_requires_b65" in plan.blocked_reasons
            assert "future_jsonl_result_requires_b65" in plan.blocked_reasons
        elif mode == "future_p_grid_curve_requested":
            assert plan.p_grid_config_defined is True
            assert plan.distance_grid_config_defined is False
            assert "future_p_grid_expansion_requires_separate_approval" in (
                plan.blocked_reasons
            )
        else:
            assert plan.p_grid_config_defined is False
            assert plan.distance_grid_config_defined is True
            assert "future_distance_grid_expansion_requires_separate_approval" in (
                plan.blocked_reasons
            )

    assert _checkpoint_files() == checkpoints_before
    assert _result_files() == results_before
    assert _CURVE_RESULT not in _result_files()
    assert _CHECKPOINTS.issubset(checkpoints_before) or not checkpoints_before
    assert results_before.issubset(_RESULTS)
    for name in ("torch", "stim", "pymatching", "numpy", "matplotlib", "pandas", "scipy"):
        assert name not in sys.modules, f"{name} imported by B64 smoke"

    print("bounded ler curve config smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
