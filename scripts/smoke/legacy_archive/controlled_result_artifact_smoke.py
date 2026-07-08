"""Smoke check for controlled B61 result artifact creation."""

import json
from pathlib import Path

from cascade_decoding.evaluation.controlled_result_artifact import (
    ControlledResultArtifactRequest,
    create_bounded_same_sample_statistical_summary_result_artifact,
)


_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt")
_B51_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt")
_RESULT = Path("artifacts/results/bounded_same_sample_statistical_summary.json")
_FORBIDDEN_KEYS = {
    "logical_error_rate",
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


def _walk_no_forbidden_keys(obj, path: str = "root") -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            assert key not in _FORBIDDEN_KEYS, f"forbidden key {key!r} at {path}"
            _walk_no_forbidden_keys(value, f"{path}.{key}")
    elif isinstance(obj, list | tuple):
        for index, value in enumerate(obj):
            _walk_no_forbidden_keys(value, f"{path}[{index}]")


def _assert_summary(summary: dict) -> None:
    assert summary["num_samples"] == 8
    assert summary["num_failures"] + summary["num_matches"] == 8
    assert 0.0 <= summary["failure_probability_estimate"] <= 1.0
    assert 0.0 <= summary["wilson_lower"] <= summary["failure_probability_estimate"]
    assert summary["failure_probability_estimate"] <= summary["wilson_upper"] <= 1.0
    assert summary["confidence_level"] == 0.95


def main() -> int:
    if not _CHECKPOINT.exists():
        raise FileNotFoundError(
            "B54 checkpoint is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )
    checkpoint_files_before = _checkpoint_files()

    result = create_bounded_same_sample_statistical_summary_result_artifact(
        ControlledResultArtifactRequest(
            explicit_result_artifact_creation_approval=True,
            explicit_bounded_same_sample_execution_approval=True,
        )
    )

    assert _CHECKPOINT.exists()
    if _B51_CHECKPOINT in checkpoint_files_before:
        assert _B51_CHECKPOINT.exists()
    assert _checkpoint_files() == checkpoint_files_before
    assert _result_files() == [_RESULT]
    assert not list(Path("artifacts").rglob("*.jsonl"))
    assert not list(Path("artifacts").rglob("*.csv"))

    assert result.result_path == str(_RESULT)
    assert result.result_root == "artifacts/results"
    assert result.result_artifact_created is True
    assert result.result_artifact_schema_version == (
        "bounded_same_sample_statistical_summary_result_v0"
    )
    assert result.artifact_policy == "controlled_b61_result_artifact_creation"
    assert result.result_language_scope == "no_claim"
    assert result.statistical_scope == "bounded_same_sample_summary_result_artifact"
    assert result.interpretation_policy == (
        "counts_and_intervals_only_no_comparison_claim"
    )
    assert result.checkpoint_path == str(_CHECKPOINT)
    assert result.checkpoint_policy == "read_existing_untracked_checkpoint_only"
    assert result.num_samples == 8
    assert result.paired_sample_count == 8
    assert result.model_summary_present is True
    assert result.pymatching_summary_present is True
    assert result.wilson_bounds_present is True
    assert result.json_write_performed is True
    assert result.jsonl_write_performed is False
    assert result.csv_write_performed is False
    assert result.timing_performed is False
    assert result.comparison_claim_made is False
    assert result.model_vs_pymatching_interpretation_made is False
    assert not (_FORBIDDEN_KEYS & set(result.__dict__))

    data = json.loads(_RESULT.read_text(encoding="utf-8"))
    assert data["schema_version"] == "bounded_same_sample_statistical_summary_result_v0"
    assert data["result_language_scope"] == "no_claim"
    assert data["artifact_policy"] == "controlled_b61_result_artifact_creation"
    assert data["statistical_scope"] == "bounded_same_sample_summary_result_artifact"
    assert data["interpretation_policy"] == (
        "counts_and_intervals_only_no_comparison_claim"
    )
    assert data["checkpoint_policy"] == "read_existing_untracked_checkpoint_only"

    provenance = data["provenance"]
    assert provenance["checkpoint_path"] == str(_CHECKPOINT)
    assert provenance["task"] == "surface_code:rotated_memory_x"
    assert provenance["memory_basis"] == "X_MEMORY"
    assert provenance["distance"] == 3
    assert provenance["rounds"] == 3
    assert provenance["shots"] == 8
    assert provenance["seed"] == 0
    assert provenance["threshold"] == 0.5
    assert provenance["confidence_level"] == 0.95

    assert data["same_sample_metadata"]["paired_sample_count"] == 8
    assert data["same_sample_metadata"]["prediction_disagreement_count"] >= 0
    summaries = data["summaries"]
    assert "model" in summaries
    assert "pymatching" in summaries
    _assert_summary(summaries["model"])
    _assert_summary(summaries["pymatching"])
    _walk_no_forbidden_keys(data)

    print("controlled result artifact smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
