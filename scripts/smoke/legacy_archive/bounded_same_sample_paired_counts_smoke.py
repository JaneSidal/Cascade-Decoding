"""Smoke check for bounded same-sample paired count metadata."""

from pathlib import Path

from cascade_decoding.evaluation.same_sample_paired_counts import (
    BoundedSameSamplePairedCountsRequest,
    run_bounded_same_sample_paired_counts,
)


_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt")
_B51_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt")
_B61_RESULT = Path("artifacts/results/bounded_same_sample_statistical_summary.json")
_FORBIDDEN_KEYS = {
    "logical_error_rate",
    "ler",
    "model_ler",
    "pymatching_ler",
    "failure_probability_estimate",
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


def main() -> int:
    if not _CHECKPOINT.exists():
        raise FileNotFoundError(
            "B54 checkpoint is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )
    checkpoint_files_before = _checkpoint_files()
    result_files_before = _result_files()

    request = BoundedSameSamplePairedCountsRequest(
        explicit_paired_count_evaluation_approval=True,
    )
    result = run_bounded_same_sample_paired_counts(request)

    assert _CHECKPOINT.exists()
    if _B51_CHECKPOINT in checkpoint_files_before:
        assert _B51_CHECKPOINT.exists()
    assert _checkpoint_files() == checkpoint_files_before
    assert _result_files() == result_files_before
    if _B61_RESULT in result_files_before:
        assert _B61_RESULT.exists()

    assert result.checkpoint_exists is True
    assert result.artifact_policy == "no_new_result_artifacts"
    assert result.checkpoint_policy == "read_existing_untracked_checkpoint_only"
    assert result.evaluation_scope == "bounded_same_sample_paired_counts_only"
    assert result.result_language_scope == "no_claim"
    assert result.interpretation_policy == "paired_counts_only_no_comparison_claim"
    assert result.num_samples == 8
    assert result.paired_sample_count == 8
    assert result.model_num_failures + result.model_num_matches == result.num_samples
    assert (
        result.pymatching_num_failures + result.pymatching_num_matches
        == result.num_samples
    )
    assert result.paired_outcome_count_total == result.num_samples
    paired = result.paired_outcome_counts
    assert paired["both_match_count"] >= 0
    assert paired["both_failure_count"] >= 0
    assert paired["model_failure_pymatching_match_count"] >= 0
    assert paired["model_match_pymatching_failure_count"] >= 0
    assert (
        paired["both_match_count"]
        + paired["both_failure_count"]
        + paired["model_failure_pymatching_match_count"]
        + paired["model_match_pymatching_failure_count"]
        == result.num_samples
    )
    assert result.prediction_disagreement_count >= 0
    assert result.prediction_disagreement_count <= result.num_samples
    assert result.prediction_disagreement_count == (
        paired["model_failure_pymatching_match_count"]
        + paired["model_match_pymatching_failure_count"]
    )
    assert result.json_write_performed is False
    assert result.jsonl_write_performed is False
    assert result.csv_write_performed is False
    assert result.result_artifact_created is False
    assert result.timing_performed is False
    assert result.comparison_claim_made is False
    assert result.model_vs_pymatching_interpretation_made is False
    _walk_no_forbidden_keys(result.__dict__)

    print("bounded same-sample paired counts smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
