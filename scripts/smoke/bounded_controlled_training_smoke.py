"""Smoke check for bounded controlled training execution."""

from pathlib import Path

from cascade_decoding.training.torch_bounded_controlled_training import (
    BoundedControlledTrainingRequest,
    run_bounded_controlled_training,
)


_TARGET = Path("artifacts/checkpoints/checkpoint_bounded_controlled_training.pt")
_B51_TARGET = Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt")
_FORBIDDEN_RESULT_KEYS = {
    "logical_error_rate",
    "ler",
    "failure_rate",
    "ratio",
    "interval",
    "confidence_interval",
    "ci",
    "speedup",
    "latency",
    "throughput",
    "runtime",
    "duration",
    "benchmark_result",
    "pymatching_result",
}


def _result_artifacts() -> list[Path]:
    if not Path("artifacts").exists():
        return []
    return sorted(
        path
        for path in Path("artifacts").rglob("*")
        if path.is_file() and path.suffix in {".json", ".jsonl", ".csv"}
    )


def main() -> int:
    b51_existed_before = _B51_TARGET.exists()
    if _TARGET.exists():
        _TARGET.unlink()

    request = BoundedControlledTrainingRequest(
        explicit_bounded_training_execution_approval=True,
        explicit_persistent_checkpoint_write_approval=True,
    )
    result = run_bounded_controlled_training(request)

    assert _TARGET.exists()
    if b51_existed_before:
        assert _B51_TARGET.exists()
    assert not _result_artifacts()

    assert result["checkpoint_path"] == str(_TARGET)
    assert result["checkpoint_exists"] is True
    assert result["result_language_scope"] == "no_claim"
    assert result["artifact_policy"] == "untracked_not_for_commit"
    assert result["training_scope"] == "bounded_controlled_smoke_only"
    assert result["num_samples"] == request.eval_shots
    assert result["num_failures"] + result["num_matches"] == result["num_samples"]
    assert result["max_train_steps"] <= 2
    assert result["train_shots"] <= 8
    assert result["eval_shots"] <= 8
    assert not (_FORBIDDEN_RESULT_KEYS & set(result))

    print("bounded controlled training smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
