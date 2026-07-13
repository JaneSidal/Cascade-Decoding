"""Smoke check for persistent checkpoint evaluation preparation."""

from pathlib import Path

from cascade_decoding.evaluation.torch_persistent_checkpoint_eval import (
    PersistentCheckpointEvalPrepRequest,
    run_persistent_checkpoint_eval_prep,
)


_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt")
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
    if not _CHECKPOINT.exists():
        raise FileNotFoundError(
            "B51 checkpoint artifact is required; run "
            "scripts/smoke/bounded_persistent_checkpoint_smoke.py first"
        )

    request = PersistentCheckpointEvalPrepRequest(
        explicit_checkpoint_eval_prep_approval=True,
    )
    result = run_persistent_checkpoint_eval_prep(request)

    assert _CHECKPOINT.exists()
    assert not _result_artifacts()
    assert result["checkpoint_path"] == str(_CHECKPOINT)
    assert result["checkpoint_exists"] is True
    assert result["result_language_scope"] == "no_claim"
    assert result["artifact_policy"] == "read_existing_untracked_checkpoint_only"
    assert result["evaluation_scope"] == "bounded_smoke_prep_only"
    assert result["num_samples"] == request.eval_shots
    assert result["num_failures"] + result["num_matches"] == result["num_samples"]
    assert not (_FORBIDDEN_RESULT_KEYS & set(result))

    print("persistent checkpoint eval prep smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
