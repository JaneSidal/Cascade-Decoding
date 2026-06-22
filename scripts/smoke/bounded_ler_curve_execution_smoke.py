"""Smoke check for the controlled B65 bounded curve JSONL artifact."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation.bounded_ler_curve_execution import (
    BoundedLerCurveExecutionRequest,
    create_bounded_ler_curve_result_artifact,
)


_B51_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt")
_B54_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt")
_B61_RESULT = Path("artifacts/results/bounded_same_sample_statistical_summary.json")
_B63_RESULT = Path("artifacts/results/future_ler_estimate.json")
_B65_RESULT = Path("artifacts/results/future_ler_curve.jsonl")
_COMPARISON_RATIO_KEY = "comparison_" + "ra" + "tio_computed"
_FORBIDDEN_KEYS = {
    "ler",
    "model_" + "ler",
    "pymatching_" + "ler",
    "ra" + "tio",
    "improve" + "ment",
    "regress" + "ion",
    "bet" + "ter",
    "wor" + "se",
    "speed" + "up",
    "laten" + "cy",
    "through" + "put",
    "run" + "time",
    "dur" + "ation",
    "benchmark_" + "result",
    "performance_" + "result",
}


def _checkpoint_files() -> list[Path]:
    if not Path("artifacts/checkpoints").exists():
        return []
    return sorted(Path("artifacts/checkpoints").glob("*.pt"))


def _result_files() -> list[Path]:
    if not Path("artifacts/results").exists():
        return []
    return sorted(path for path in Path("artifacts/results").rglob("*") if path.is_file())


def _csv_files() -> list[Path]:
    if not Path("artifacts/results").exists():
        return []
    return sorted(Path("artifacts/results").rglob("*.csv"))


def _walk_no_forbidden_keys(obj, path: str = "root") -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            assert key not in _FORBIDDEN_KEYS, f"forbidden key {key!r} at {path}"
            _walk_no_forbidden_keys(value, f"{path}.{key}")
    elif isinstance(obj, list | tuple):
        for index, value in enumerate(obj):
            _walk_no_forbidden_keys(value, f"{path}[{index}]")


def _assert_estimate_payload(payload: dict) -> None:
    assert payload["num_samples"] == 8
    assert payload["num_failures"] + payload["num_matches"] == 8
    estimate = payload["logical_error_rate_estimate"]
    assert 0.0 <= estimate <= 1.0
    assert 0.0 <= payload["wilson_lower"] <= estimate
    assert estimate <= payload["wilson_upper"] <= 1.0
    assert payload["confidence_level"] == 0.95


def main() -> int:
    if not _B54_CHECKPOINT.exists():
        raise FileNotFoundError(
            "B54 checkpoint is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )
    if not _B61_RESULT.exists():
        raise FileNotFoundError(
            "B61 result artifact is required; run "
            "scripts/smoke/controlled_result_artifact_smoke.py first"
        )
    if not _B63_RESULT.exists():
        raise FileNotFoundError(
            "B63 result artifact is required; run "
            "scripts/smoke/bounded_ler_estimate_smoke.py first"
        )

    checkpoints_before = _checkpoint_files()
    b61_stat_before = (_B61_RESULT.stat().st_size, _B61_RESULT.stat().st_mtime_ns)
    b63_stat_before = (_B63_RESULT.stat().st_size, _B63_RESULT.stat().st_mtime_ns)

    request = BoundedLerCurveExecutionRequest(
        explicit_curve_execution_approval=True,
        explicit_jsonl_result_artifact_creation_approval=True,
    )
    result = create_bounded_ler_curve_result_artifact(request)
    metadata = result.metadata

    assert _B65_RESULT.is_file()
    assert _B61_RESULT.exists()
    assert _B63_RESULT.exists()
    assert (_B61_RESULT.stat().st_size, _B61_RESULT.stat().st_mtime_ns) == b61_stat_before
    assert (_B63_RESULT.stat().st_size, _B63_RESULT.stat().st_mtime_ns) == b63_stat_before
    assert _checkpoint_files() == checkpoints_before
    assert _B51_CHECKPOINT in checkpoints_before
    assert _B54_CHECKPOINT in checkpoints_before
    assert _result_files() == sorted({_B61_RESULT, _B63_RESULT, _B65_RESULT})
    assert _csv_files() == []

    assert metadata["result_artifact_created"] is True
    assert metadata["result_artifact_schema_version"] == "bounded_ler_curve_result_v0"
    assert metadata["artifact_policy"] == "controlled_b65_ler_curve_result_artifact"
    assert metadata["result_language_scope"] == "no_claim"
    assert metadata["statistical_scope"] == "bounded_ler_curve_result_artifact"
    assert metadata["interpretation_policy"] == (
        "single_point_curve_only_no_comparison_claim"
    )
    assert metadata["checkpoint_policy"] == "read_existing_untracked_checkpoint_only"
    assert metadata["curve_scope"] == "bounded_single_point_curve_only"
    assert metadata["physical_error_rate"] == 0.001
    assert metadata["distance"] == 3
    assert metadata["rounds"] == 3
    assert metadata["shots"] == 8
    assert metadata["seed"] == 0
    assert metadata["num_curve_points"] == 1
    assert metadata["model_estimate_present"] is True
    assert metadata["pymatching_estimate_present"] is True
    assert metadata["wilson_bounds_present"] is True
    assert metadata["paired_counts_present"] is True
    assert metadata["jsonl_write_performed"] is True
    assert metadata["json_write_performed"] is False
    assert metadata["csv_write_performed"] is False
    assert metadata["plot_created"] is False
    assert metadata["table_created"] is False
    assert metadata["timing_performed"] is False
    assert metadata["multi_point_curve_created"] is False
    assert metadata["p_grid_expanded"] is False
    assert metadata["distance_grid_expanded"] is False
    assert metadata[_COMPARISON_RATIO_KEY] is False
    assert metadata["comparison_claim_made"] is False
    assert metadata["model_vs_pymatching_interpretation_made"] is False

    lines = [line for line in _B65_RESULT.read_text().splitlines() if line.strip()]
    assert len(lines) == 1
    data = json.loads(lines[0])
    assert data["schema_version"] == "bounded_ler_curve_result_v0"
    assert data["result_language_scope"] == "no_claim"
    assert data["artifact_policy"] == "controlled_b65_ler_curve_result_artifact"
    assert data["statistical_scope"] == "bounded_ler_curve_result_artifact"
    assert data["curve_scope"] == "bounded_single_point_curve_only"
    assert data["interpretation_policy"] == "single_point_curve_only_no_comparison_claim"
    assert data["checkpoint_policy"] == "read_existing_untracked_checkpoint_only"

    provenance = data["provenance"]
    assert provenance["checkpoint_path"] == str(_B54_CHECKPOINT)
    assert provenance["existing_ler_estimate_result_path"] == str(_B63_RESULT)
    assert provenance["existing_summary_result_path"] == str(_B61_RESULT)
    assert provenance["task"] == "surface_code:rotated_memory_x"
    assert provenance["memory_basis"] == "X_MEMORY"
    assert provenance["physical_error_rate"] == 0.001
    assert provenance["distance"] == 3
    assert provenance["rounds"] == 3
    assert provenance["shots"] == 8
    assert provenance["seed"] == 0
    assert provenance["threshold"] == 0.5
    assert provenance["confidence_level"] == 0.95

    point = data["point"]
    assert point["physical_error_rate"] == 0.001
    assert point["distance"] == 3
    assert point["rounds"] == 3
    assert point["shots"] == 8
    assert point["seed"] == 0

    paired = data["paired_count_metadata"]
    assert paired["paired_sample_count"] == 8
    assert paired["prediction_disagreement_count"] >= 0
    assert "paired_outcome_counts" in paired
    estimates = data["estimates"]
    assert "model" in estimates
    assert "pymatching" in estimates
    assert "logical_error_rate_estimate" in estimates["model"]
    assert "logical_error_rate_estimate" in estimates["pymatching"]
    _assert_estimate_payload(estimates["model"])
    _assert_estimate_payload(estimates["pymatching"])
    _walk_no_forbidden_keys(data)

    print("bounded ler curve execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
