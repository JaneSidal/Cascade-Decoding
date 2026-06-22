"""Smoke check for bounded persistent checkpoint creation."""

from pathlib import Path

from cascade_decoding.checkpoints.torch_persistent_handoff import (
    BoundedPersistentCheckpointRequest,
    run_bounded_persistent_checkpoint_handoff,
)


_FORBIDDEN_RESULT_KEYS = {
    "logical_error_rate",
    "ler",
    "speedup",
    "latency",
    "throughput",
    "runtime",
    "duration",
    "interval",
    "ci",
}
_TARGET = Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt")


def _result_artifacts() -> list[Path]:
    if not Path("artifacts").exists():
        return []
    return sorted(
        path
        for path in Path("artifacts").rglob("*")
        if path.is_file() and path.suffix in {".json", ".jsonl", ".csv"}
    )


def main() -> int:
    if _TARGET.exists():
        _TARGET.unlink()

    request = BoundedPersistentCheckpointRequest(
        explicit_persistent_checkpoint_approval=True,
    )
    result = run_bounded_persistent_checkpoint_handoff(request)

    checkpoint_files = sorted(Path("artifacts/checkpoints").glob("*.pt"))
    assert checkpoint_files == [_TARGET]
    assert _TARGET.exists()
    assert not _result_artifacts()
    assert result["checkpoint_path"] == str(_TARGET)
    assert result["checkpoint_exists"] is True
    assert result["result_language_scope"] == "no_claim"
    assert result["artifact_policy"] == "untracked_not_for_commit"
    assert result["num_samples"] == request.eval_shots
    assert result["num_failures"] + result["num_matches"] == result["num_samples"]
    assert not (_FORBIDDEN_RESULT_KEYS & set(result))

    print("bounded persistent checkpoint smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
