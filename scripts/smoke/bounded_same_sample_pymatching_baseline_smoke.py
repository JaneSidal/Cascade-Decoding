"""Smoke check for bounded same-sample PyMatching count metadata."""

from pathlib import Path

from cascade_decoding.evaluation.torch_pymatching_same_sample_baseline import (
    BoundedSameSamplePyMatchingBaselineRequest,
    run_bounded_same_sample_pymatching_baseline,
)


_TARGET = Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt")
_FORBIDDEN_RESULT_KEYS = {
    "logical_error_rate",
    "ler",
    "failure_rate",
    "model_ler",
    "pymatching_ler",
    "ratio",
    "improvement",
    "regression",
    "better",
    "worse",
    "interval",
    "confidence_interval",
    "ci",
    "speedup",
    "latency",
    "throughput",
    "runtime",
    "duration",
    "benchmark_result",
    "statistical_result",
    "performance_result",
}


def _result_artifacts() -> list[Path]:
    if not Path("artifacts").exists():
        return []
    return sorted(
        path
        for path in Path("artifacts").rglob("*")
        if path.is_file() and path.suffix in {".json", ".jsonl", ".csv"}
    )


def _checkpoint_files() -> list[Path]:
    if not Path("artifacts/checkpoints").exists():
        return []
    return sorted(Path("artifacts/checkpoints").glob("*.pt"))


def main() -> int:
    if not _TARGET.exists():
        raise FileNotFoundError(
            "B54 checkpoint is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )
    checkpoint_files_before = _checkpoint_files()

    request = BoundedSameSamplePyMatchingBaselineRequest(
        explicit_same_sample_baseline_approval=True,
    )
    result = run_bounded_same_sample_pymatching_baseline(request)

    assert _TARGET.exists()
    assert _checkpoint_files() == checkpoint_files_before
    assert not _result_artifacts()
    assert result["checkpoint_path"] == str(_TARGET)
    assert result["checkpoint_exists"] is True
    assert result["result_language_scope"] == "no_claim"
    assert result["artifact_policy"] == "read_existing_untracked_checkpoint_only"
    assert result["checkpoint_scope"] == "bounded_controlled_training_checkpoint"
    assert result["evaluation_scope"] == (
        "bounded_same_sample_pymatching_baseline_smoke_only"
    )
    assert result["num_samples"] == request.shots
    assert result["paired_sample_count"] == result["num_samples"]
    assert (
        result["model_num_failures"] + result["model_num_matches"]
        == result["num_samples"]
    )
    assert (
        result["pymatching_num_failures"] + result["pymatching_num_matches"]
        == result["num_samples"]
    )
    assert result["prediction_disagreement_count"] >= 0
    assert not (_FORBIDDEN_RESULT_KEYS & set(result))

    print("bounded same-sample pymatching baseline smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
