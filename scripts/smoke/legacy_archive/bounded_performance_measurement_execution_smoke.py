"""Smoke check for B72 bounded performance measurement execution."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation.bounded_performance_measurement_execution import (
    CHECKPOINT_ARTIFACT_PATHS,
    PERFORMANCE_ARTIFACT_PATH,
    SOURCE_ARTIFACT_PATHS,
    create_bounded_performance_measurement_artifact,
    validate_bounded_performance_measurement_payload,
)


_OUTPUT = Path(PERFORMANCE_ARTIFACT_PATH)
_PERFORMANCE_DIR = Path("artifacts/performance")
_FORBIDDEN_KEYS = {
    "average",
    "mean",
    "median",
    "min",
    "max",
    "std",
    "variance",
    "percentile",
    "quantile",
    "total_elapsed",
    "duration_summary",
    "speedup",
    "latency",
    "throughput",
    "benchmark_result",
    "performance_result",
    "ratio",
    "improvement",
    "regression",
    "better",
    "worse",
    "faster",
    "slower",
    "superior",
    "inferior",
    "statistically significant",
    "paper_reference",
    "logical_error_rate_estimate",
    "wilson_lower",
    "wilson_upper",
    "paired_outcome_counts",
}
_FORBIDDEN_EXACT_KEYS = {
    "average",
    "mean",
    "median",
    "min",
    "max",
    "std",
    "variance",
    "percentile",
    "quantile",
    "total_elapsed",
    "duration_summary",
}
_FORBIDDEN_SUBSTRINGS = _FORBIDDEN_KEYS - _FORBIDDEN_EXACT_KEYS


def _artifact_files() -> list[Path]:
    if not Path("artifacts").exists():
        return []
    return sorted(path for path in Path("artifacts").rglob("*") if path.is_file())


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


def _assert_no_forbidden_payload_shape(payload: dict) -> None:
    text = json.dumps(payload, sort_keys=True)
    assert "%" not in text
    assert "stderr" not in text.lower()
    assert "hostname" not in text.lower()
    assert "username" not in text.lower()
    assert "timestamp" not in text.lower()
    for key in _walk_keys(payload):
        normalized = key.lower()
        for forbidden in _FORBIDDEN_EXACT_KEYS:
            assert forbidden != normalized
        for forbidden in _FORBIDDEN_SUBSTRINGS:
            assert forbidden not in normalized


def _assert_b65_single_point() -> None:
    lines = [
        line
        for line in Path("artifacts/results/future_ler_curve.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    assert len(lines) == 1
    data = json.loads(lines[0])
    assert data["schema_version"] == "bounded_ler_curve_result_v0"
    assert data["artifact_policy"] == "controlled_b65_ler_curve_result_artifact"
    assert data["result_language_scope"] == "no_claim"
    assert data["curve_scope"] == "bounded_single_point_curve_only"


def _assert_payload(payload: dict) -> None:
    validate_bounded_performance_measurement_payload(payload)
    assert payload["schema_version"] == "bounded_performance_measurement_result_v0"
    assert (
        payload["artifact_policy"]
        == "controlled_b72_bounded_performance_measurement_result_artifact"
    )
    assert payload["source_approval_policy"] == (
        "controlled_b71_performance_measurement_approval_gate"
    )
    assert payload["result_language_scope"] == "no_claim"
    assert payload["measurement_scope"] == "bounded_smoke_scale_performance_measurement_result"
    assert payload["execution_policy"] == "bounded_measurement_execution_b72_only"
    assert payload["interpretation_policy"] == (
        "raw_measurement_metadata_only_no_performance_claim"
    )
    assert payload["comparison_policy"] == "no_comparison_no_speedup_no_regression_claim"
    assert (
        payload["paper_comparison_policy"]
        == "no_paper_reference_extraction_or_reproduction_in_b72"
    )
    assert payload["target_script"] == "scripts/smoke/bounded_ler_curve_execution_smoke.py"
    assert payload["target_environment"] == "conda_env_ising"
    assert payload["timer_api"] == "time.perf_counter_ns"
    assert payload["warmup_runs"] == 1
    assert payload["measured_runs"] == 3
    assert payload["total_runs"] == 4
    assert payload["approved_existing_timing_artifact"] == (
        "artifacts/timing/bounded_runtime_timing_result.json"
    )
    assert payload["future_approval_artifact_path"] == PERFORMANCE_ARTIFACT_PATH
    assert payload["measurement_record_types"] == [
        "raw_target_execution_records",
        "artifact_schema_presence_records",
        "environment_label_metadata",
    ]
    records = payload["run_records"]
    assert len(records) == 4
    assert [record["run_index"] for record in records] == [0, 1, 2, 3]
    assert [record["run_role"] for record in records] == [
        "warmup",
        "measured",
        "measured",
        "measured",
    ]
    for record in records:
        assert record["record_type"] == "raw_target_execution_record"
        assert record["target_success"] is True
        assert record["target_exit_code"] == 0
        assert isinstance(record["elapsed_time_ns"], int)
        assert record["elapsed_time_ns"] > 0
        assert record["target_stdout_ok"] is True
    assert payload["source_artifact_paths"] == list(SOURCE_ARTIFACT_PATHS)
    assert payload["checkpoint_artifact_paths"] == list(CHECKPOINT_ARTIFACT_PATHS)
    assert payload["environment_label_metadata"] == {
        "target_environment": "conda_env_ising",
        "execution_harness": "subprocess_current_python",
    }
    assert payload["artifact_creation_scope"] == "performance_json_only"
    assert payload["claim_scope"] == "no_performance_or_comparison_claim"
    _assert_no_forbidden_payload_shape(payload)


def _assert_artifact_inventory() -> None:
    expected = sorted([*(Path(path) for path in SOURCE_ARTIFACT_PATHS), _OUTPUT])
    assert _artifact_files() == expected
    assert _PERFORMANCE_DIR.is_dir()
    assert sorted(path for path in _PERFORMANCE_DIR.iterdir() if path.is_file()) == [
        _OUTPUT
    ]


def main() -> int:
    payload = create_bounded_performance_measurement_artifact()
    assert _OUTPUT.is_file()
    _assert_payload(payload)
    _assert_payload(json.loads(_OUTPUT.read_text(encoding="utf-8")))
    _assert_b65_single_point()
    _assert_artifact_inventory()

    create_bounded_performance_measurement_artifact()
    payload = json.loads(_OUTPUT.read_text(encoding="utf-8"))
    _assert_payload(payload)
    assert len(payload["run_records"]) == 4
    _assert_b65_single_point()
    _assert_artifact_inventory()

    print("bounded performance measurement execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
