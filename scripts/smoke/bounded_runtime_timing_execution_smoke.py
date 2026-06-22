"""Smoke check for the B68 bounded runtime timing execution artifact."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation.bounded_runtime_timing_execution import (
    CHECKPOINT_ARTIFACT_PATHS,
    SOURCE_ARTIFACT_PATHS,
    TIMING_ARTIFACT_PATH,
    create_bounded_runtime_timing_result_artifact,
    validate_bounded_runtime_timing_payload,
)


_TIMING_PATH = Path(TIMING_ARTIFACT_PATH)
_FORBIDDEN_AGGREGATES = {
    "average",
    "mean",
    "median",
    "min",
    "max",
    "std",
    "variance",
}
_PAYLOAD_KEYS = {
    "schema_version",
    "artifact_policy",
    "source_approval_policy",
    "result_language_scope",
    "timing_scope",
    "execution_policy",
    "interpretation_policy",
    "comparison_policy",
    "target_scope",
    "target_kind",
    "target_reference",
    "target_script",
    "target_environment",
    "timer_api",
    "warmup_runs",
    "measured_runs",
    "total_runs",
    "future_approval_artifact_path",
    "run_records",
    "source_artifact_paths",
    "checkpoint_artifact_paths",
    "artifact_creation_scope",
    "claim_scope",
}
_RUN_RECORD_KEYS = {
    "run_index",
    "run_role",
    "target_success",
    "target_exit_code",
    "elapsed_time_ns",
}


def _artifact_files() -> list[Path]:
    if not Path("artifacts").exists():
        return []
    return sorted(path for path in Path("artifacts").rglob("*") if path.is_file())


def _assert_only_allowed_artifacts() -> None:
    expected = sorted(
        [
            *(Path(path) for path in SOURCE_ARTIFACT_PATHS),
            *(Path(path) for path in CHECKPOINT_ARTIFACT_PATHS),
            _TIMING_PATH,
        ]
    )
    assert _artifact_files() == expected
    assert sorted(Path("artifacts/timing").iterdir()) == [_TIMING_PATH]


def _walk_keys(obj) -> tuple[str, ...]:
    keys = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            keys.append(str(key))
            keys.extend(_walk_keys(value))
    elif isinstance(obj, list):
        for value in obj:
            keys.extend(_walk_keys(value))
    return tuple(keys)


def _assert_b65_jsonl_valid() -> None:
    lines = [
        line
        for line in Path("artifacts/results/future_ler_curve.jsonl")
        .read_text()
        .splitlines()
        if line.strip()
    ]
    assert len(lines) == 1
    data = json.loads(lines[0])
    assert data["schema_version"] == "bounded_ler_curve_result_v0"
    assert data["artifact_policy"] == "controlled_b65_ler_curve_result_artifact"
    assert data["result_language_scope"] == "no_claim"
    assert data["statistical_scope"] == "bounded_ler_curve_result_artifact"
    assert data["curve_scope"] == "bounded_single_point_curve_only"
    assert data["point"]["physical_error_rate"] == 0.001
    assert data["point"]["distance"] == 3
    assert data["point"]["rounds"] == 3


def _assert_timing_payload(payload: dict) -> None:
    validate_bounded_runtime_timing_payload(payload)
    assert set(payload) == _PAYLOAD_KEYS
    assert payload["schema_version"] == "bounded_runtime_timing_result_v0"
    assert payload["artifact_policy"] == (
        "controlled_b68_bounded_runtime_timing_result_artifact"
    )
    assert payload["source_approval_policy"] == (
        "controlled_b67_runtime_timing_approval_gate"
    )
    assert payload["result_language_scope"] == "no_claim"
    assert payload["timing_scope"] == "bounded_smoke_scale_runtime_timing_result"
    assert payload["execution_policy"] == "bounded_timing_execution_b68_only"
    assert payload["interpretation_policy"] == (
        "raw_timing_metadata_only_no_performance_claim"
    )
    assert payload["comparison_policy"] == (
        "no_comparison_no_speedup_no_regression_claim"
    )
    assert payload["target_scope"] == "bounded_smoke_scale_runtime_timing_only"
    assert payload["target_kind"] == "existing_bounded_operation"
    assert payload["target_reference"] == "bounded_ler_curve_execution_smoke_path"
    assert payload["target_script"] == "scripts/smoke/bounded_ler_curve_execution_smoke.py"
    assert payload["target_environment"] == "conda_env_ising"
    assert payload["timer_api"] == "time.perf_counter_ns"
    assert payload["warmup_runs"] == 1
    assert payload["measured_runs"] == 3
    assert payload["total_runs"] == 4
    assert payload["future_approval_artifact_path"] == TIMING_ARTIFACT_PATH
    assert payload["source_artifact_paths"] == list(SOURCE_ARTIFACT_PATHS)
    assert payload["checkpoint_artifact_paths"] == list(CHECKPOINT_ARTIFACT_PATHS)
    assert payload["artifact_creation_scope"] == "timing_json_only"
    assert payload["claim_scope"] == "no_performance_or_comparison_claim"
    records = payload["run_records"]
    assert len(records) == 4
    assert [record["run_role"] for record in records] == [
        "warmup",
        "measured",
        "measured",
        "measured",
    ]
    assert [record["run_index"] for record in records] == [0, 1, 2, 3]
    for record in records:
        assert set(record) == _RUN_RECORD_KEYS
        assert record["target_success"] is True
        assert record["target_exit_code"] == 0
        assert isinstance(record["elapsed_time_ns"], int)
        assert record["elapsed_time_ns"] > 0
    for key in _walk_keys(payload):
        assert key not in _FORBIDDEN_AGGREGATES
    assert "%" not in json.dumps(payload, sort_keys=True)


def main() -> int:
    create_bounded_runtime_timing_result_artifact()
    assert _TIMING_PATH.is_file()
    payload = json.loads(_TIMING_PATH.read_text(encoding="utf-8"))
    _assert_timing_payload(payload)
    _assert_b65_jsonl_valid()
    _assert_only_allowed_artifacts()

    create_bounded_runtime_timing_result_artifact()
    payload = json.loads(_TIMING_PATH.read_text(encoding="utf-8"))
    _assert_timing_payload(payload)
    _assert_b65_jsonl_valid()
    _assert_only_allowed_artifacts()

    print("bounded runtime timing execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
