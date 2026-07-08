"""Smoke check for the controlled B63 bounded estimate JSON artifact."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation.bounded_ler_estimate import (
    BoundedLerEstimateArtifactRequest,
    create_bounded_ler_estimate_result_artifact,
)


_B51_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt")
_B54_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt")
_B61_RESULT = Path("artifacts/results/bounded_same_sample_statistical_summary.json")
_B63_RESULT = Path("artifacts/results/future_ler_estimate.json")
_COMPARISON_RATIO_KEY = "comparison_" + "ra" + "tio_computed"
_FORBIDDEN_KEYS = {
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


def _checkpoint_files() -> list[Path]:
    if not Path("artifacts/checkpoints").exists():
        return []
    return sorted(Path("artifacts/checkpoints").glob("*.pt"))


def _result_files() -> list[Path]:
    if not Path("artifacts/results").exists():
        return []
    return sorted(path for path in Path("artifacts/results").rglob("*") if path.is_file())


def _jsonl_csv_files() -> list[Path]:
    if not Path("artifacts/results").exists():
        return []
    return sorted(
        path
        for pattern in ("*.jsonl", "*.csv")
        for path in Path("artifacts/results").rglob(pattern)
    )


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

    checkpoints_before = _checkpoint_files()
    results_before = _result_files()
    b61_stat_before = (
        (_B61_RESULT.stat().st_size, _B61_RESULT.stat().st_mtime_ns)
        if _B61_RESULT.exists()
        else None
    )

    request = BoundedLerEstimateArtifactRequest(
        explicit_ler_estimate_execution_approval=True,
        explicit_result_artifact_creation_approval=True,
    )
    result = create_bounded_ler_estimate_result_artifact(request)
    metadata = result.metadata

    assert _B63_RESULT.is_file()
    assert _B51_CHECKPOINT in _checkpoint_files()
    assert _B54_CHECKPOINT in _checkpoint_files()
    assert _checkpoint_files() == checkpoints_before
    expected_results = sorted(set(results_before) | {_B63_RESULT})
    assert _result_files() == expected_results
    if b61_stat_before is not None:
        assert _B61_RESULT.exists()
        assert (_B61_RESULT.stat().st_size, _B61_RESULT.stat().st_mtime_ns) == b61_stat_before
    assert _jsonl_csv_files() == []

    assert metadata["result_artifact_created"] is True
    assert metadata["result_artifact_schema_version"] == "bounded_ler_estimate_result_v0"
    assert metadata["artifact_policy"] == "controlled_b63_ler_estimate_result_artifact"
    assert metadata["result_language_scope"] == "no_claim"
    assert metadata["statistical_scope"] == "bounded_ler_estimate_result_artifact"
    assert metadata["interpretation_policy"] == (
        "estimates_and_intervals_only_no_comparison_claim"
    )
    assert metadata["checkpoint_policy"] == "read_existing_untracked_checkpoint_only"
    assert metadata["num_samples"] == 8
    assert metadata["paired_sample_count"] == 8
    assert metadata["model_estimate_present"] is True
    assert metadata["pymatching_estimate_present"] is True
    assert metadata["wilson_bounds_present"] is True
    assert metadata["paired_counts_present"] is True
    assert metadata["json_write_performed"] is True
    assert metadata["jsonl_write_performed"] is False
    assert metadata["csv_write_performed"] is False
    assert metadata["plot_created"] is False
    assert metadata["table_created"] is False
    assert metadata["timing_performed"] is False
    assert metadata["curve_created"] is False
    assert metadata["p_grid_executed"] is False
    assert metadata["distance_grid_executed"] is False
    assert metadata[_COMPARISON_RATIO_KEY] is False
    assert metadata["comparison_claim_made"] is False
    assert metadata["model_vs_pymatching_interpretation_made"] is False

    data = json.loads(_B63_RESULT.read_text())
    assert data["schema_version"] == "bounded_ler_estimate_result_v0"
    assert data["result_language_scope"] == "no_claim"
    assert data["artifact_policy"] == "controlled_b63_ler_estimate_result_artifact"
    assert data["statistical_scope"] == "bounded_ler_estimate_result_artifact"
    assert data["interpretation_policy"] == (
        "estimates_and_intervals_only_no_comparison_claim"
    )
    provenance = data["provenance"]
    assert provenance["checkpoint_path"] == str(_B54_CHECKPOINT)
    assert provenance["task"] == "surface_code:rotated_memory_x"
    assert provenance["memory_basis"] == "X_MEMORY"
    assert provenance["distance"] == 3
    assert provenance["rounds"] == 3
    assert provenance["shots"] == 8
    assert provenance["seed"] == 0
    assert provenance["threshold"] == 0.5
    assert provenance["confidence_level"] == 0.95

    paired = data["paired_count_metadata"]
    assert paired["paired_sample_count"] == 8
    assert paired["prediction_disagreement_count"] >= 0
    assert "paired_outcome_counts" in paired
    estimates = data["estimates"]
    assert "model" in estimates
    assert "pymatching" in estimates
    _assert_estimate_payload(estimates["model"])
    _assert_estimate_payload(estimates["pymatching"])
    _walk_no_forbidden_keys(data)

    print("bounded ler estimate smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
