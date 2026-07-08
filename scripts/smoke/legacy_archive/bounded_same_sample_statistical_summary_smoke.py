"""Smoke check for bounded same-sample statistical summary metadata."""

from pathlib import Path

from cascade_decoding.evaluation.same_sample_statistical_summary import (
    SameSampleStatisticalSummaryRequest,
    build_same_sample_statistical_summary,
)
from cascade_decoding.evaluation.torch_pymatching_same_sample_baseline import (
    BoundedSameSamplePyMatchingBaselineRequest,
    run_bounded_same_sample_pymatching_baseline,
)


_TARGET = Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt")
_FORBIDDEN_RESULT_KEYS = {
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


def _assert_count_summary(summary) -> None:
    assert summary.num_failures + summary.num_matches == summary.num_samples
    assert 0.0 <= summary.failure_probability_estimate <= 1.0
    assert summary.wilson_lower <= summary.failure_probability_estimate
    assert summary.failure_probability_estimate <= summary.wilson_upper
    assert 0.0 <= summary.wilson_lower <= summary.wilson_upper <= 1.0


def main() -> int:
    if not _TARGET.exists():
        raise FileNotFoundError(
            "B54 checkpoint is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )
    checkpoint_files_before = _checkpoint_files()

    baseline_request = BoundedSameSamplePyMatchingBaselineRequest(
        explicit_same_sample_baseline_approval=True,
    )
    baseline = run_bounded_same_sample_pymatching_baseline(baseline_request)
    summary_request = SameSampleStatisticalSummaryRequest(
        explicit_statistical_summary_approval=True,
        num_samples=baseline["num_samples"],
        model_num_failures=baseline["model_num_failures"],
        model_num_matches=baseline["model_num_matches"],
        pymatching_num_failures=baseline["pymatching_num_failures"],
        pymatching_num_matches=baseline["pymatching_num_matches"],
        paired_sample_count=baseline["paired_sample_count"],
        prediction_disagreement_count=baseline["prediction_disagreement_count"],
    )
    summary = build_same_sample_statistical_summary(summary_request)

    assert _checkpoint_files() == checkpoint_files_before
    assert not _result_artifacts()
    assert summary.result_language_scope == "no_claim"
    assert summary.statistical_scope == "bounded_same_sample_summary_only"
    assert summary.artifact_policy == "no_result_artifacts"
    assert summary.interpretation_policy == (
        "counts_and_intervals_only_no_comparison_claim"
    )
    assert summary.paired_sample_count == summary.num_samples
    assert summary.prediction_disagreement_count >= 0
    assert summary.prediction_disagreement_count <= summary.num_samples
    assert summary.model_summary is not None
    assert summary.pymatching_summary is not None
    _assert_count_summary(summary.model_summary)
    _assert_count_summary(summary.pymatching_summary)
    assert not (_FORBIDDEN_RESULT_KEYS & set(summary.__dict__))
    assert not (_FORBIDDEN_RESULT_KEYS & set(summary.model_summary.__dict__))
    assert not (_FORBIDDEN_RESULT_KEYS & set(summary.pymatching_summary.__dict__))

    print("bounded same-sample statistical summary smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
