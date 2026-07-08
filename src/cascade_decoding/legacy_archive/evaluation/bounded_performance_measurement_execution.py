"""Controlled B72 bounded performance measurement execution."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any, Final

from cascade_decoding.evaluation.performance_measurement_approval import (
    APPROVED_EXISTING_TIMING_ARTIFACT,
    FUTURE_MAX_TOTAL_RUNS,
    FUTURE_MEASURED_RUNS,
    FUTURE_MEASUREMENT_RECORD_TYPES,
    FUTURE_PERFORMANCE_ARTIFACT_PATH,
    FUTURE_TIMER_API_ALLOWLIST,
    FUTURE_WARMUP_RUNS,
    TARGET_ENVIRONMENT,
    TARGET_KIND,
    TARGET_REFERENCE,
    TARGET_SCOPE,
    TARGET_SCRIPT,
    build_bounded_performance_measurement_approval_candidate,
    build_performance_measurement_approval,
)


PERFORMANCE_ARTIFACT_PATH: Final[str] = (
    "artifacts/performance/bounded_performance_measurement.json"
)
SCHEMA_VERSION: Final[str] = "bounded_performance_measurement_result_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b72_bounded_performance_measurement_result_artifact"
)
SOURCE_APPROVAL_POLICY: Final[str] = "controlled_b71_performance_measurement_approval_gate"
RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
MEASUREMENT_SCOPE: Final[str] = "bounded_smoke_scale_performance_measurement_result"
EXECUTION_POLICY: Final[str] = "bounded_measurement_execution_b72_only"
INTERPRETATION_POLICY: Final[str] = (
    "raw_measurement_metadata_only_no_performance_claim"
)
COMPARISON_POLICY: Final[str] = "no_comparison_no_speedup_no_regression_claim"
PAPER_COMPARISON_POLICY: Final[str] = (
    "no_paper_reference_extraction_or_reproduction_in_b72"
)
EXPECTED_TARGET_STDOUT: Final[str] = "bounded ler curve execution smoke ok\n"
CHECKPOINT_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt",
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
)
SOURCE_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    *CHECKPOINT_ARTIFACT_PATHS,
    "artifacts/results/bounded_same_sample_statistical_summary.json",
    "artifacts/results/future_ler_estimate.json",
    "artifacts/results/future_ler_curve.jsonl",
    "artifacts/tables/bounded_ler_single_point_table.csv",
    "artifacts/plots/bounded_ler_single_point_plot.svg",
    "artifacts/reports/bounded_ler_single_point_report.md",
    "artifacts/timing/bounded_runtime_timing_result.json",
    "artifacts/reports/final_bounded_report_draft.md",
)
FORBIDDEN_KEYS: Final[tuple[str, ...]] = (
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
    "paper reproduction",
    "paper_reference",
    "logical_error_rate_estimate",
    "wilson_lower",
    "wilson_upper",
    "paired_outcome_counts",
)
FORBIDDEN_EXACT_KEYS: Final[tuple[str, ...]] = (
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
)
FORBIDDEN_SUBSTRINGS: Final[tuple[str, ...]] = tuple(
    key for key in FORBIDDEN_KEYS if key not in FORBIDDEN_EXACT_KEYS
)


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _read_json_object(path: str) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain one JSON object")
    return value


def _read_jsonl_object(path: str) -> dict[str, Any]:
    lines = [line for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(lines) != 1:
        raise ValueError(f"{path} must contain exactly one non-empty line")
    value = json.loads(lines[0])
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain one JSON object")
    return value


def _validate_b71_approval() -> None:
    approval = build_bounded_performance_measurement_approval_candidate()
    _require(approval.future_performance_artifact_path, PERFORMANCE_ARTIFACT_PATH, "B71 path")
    _require(approval.future_performance_artifact_path, FUTURE_PERFORMANCE_ARTIFACT_PATH, "B71 future path")
    _require(approval.target_scope, TARGET_SCOPE, "B71 target_scope")
    _require(approval.target_kind, TARGET_KIND, "B71 target_kind")
    _require(approval.target_reference, TARGET_REFERENCE, "B71 target_reference")
    _require(approval.target_script, TARGET_SCRIPT, "B71 target_script")
    _require(approval.target_environment, TARGET_ENVIRONMENT, "B71 target_environment")
    _require(
        approval.approved_existing_timing_artifact,
        APPROVED_EXISTING_TIMING_ARTIFACT,
        "B71 timing artifact",
    )
    _require(approval.future_warmup_runs, FUTURE_WARMUP_RUNS, "B71 warmup")
    _require(approval.future_measured_runs, FUTURE_MEASURED_RUNS, "B71 measured")
    _require(approval.future_max_total_runs, FUTURE_MAX_TOTAL_RUNS, "B71 total")
    _require(approval.future_timer_api_allowlist, FUTURE_TIMER_API_ALLOWLIST, "B71 timer")
    _require(
        approval.future_measurement_record_types,
        FUTURE_MEASUREMENT_RECORD_TYPES,
        "B71 record types",
    )
    for mode in (
        "future_performance_measurement_execution_requested",
        "future_paper_comparison_requested",
    ):
        try:
            build_performance_measurement_approval(mode)
        except ValueError:
            continue
        raise ValueError(f"{mode} must fail closed in B72")


def _validate_existing_artifacts() -> None:
    for path in SOURCE_ARTIFACT_PATHS:
        if not Path(path).is_file():
            raise FileNotFoundError(path)


def _validate_existing_timing_artifact() -> None:
    timing = _read_json_object(APPROVED_EXISTING_TIMING_ARTIFACT)
    expected = {
        "schema_version": "bounded_runtime_timing_result_v0",
        "artifact_policy": "controlled_b68_bounded_runtime_timing_result_artifact",
        "source_approval_policy": "controlled_b67_runtime_timing_approval_gate",
        "result_language_scope": "no_claim",
        "timing_scope": "bounded_smoke_scale_runtime_timing_result",
        "interpretation_policy": "raw_timing_metadata_only_no_performance_claim",
        "comparison_policy": "no_comparison_no_speedup_no_regression_claim",
        "target_script": TARGET_SCRIPT,
        "timer_api": "time.perf_counter_ns",
        "warmup_runs": 1,
        "measured_runs": 3,
        "total_runs": 4,
    }
    for key, value in expected.items():
        _require(timing.get(key), value, f"B68 {key}")
    records = timing.get("run_records")
    if not isinstance(records, list) or len(records) != 4:
        raise ValueError("B68 run records are not supported")


def _validate_b65_jsonl() -> None:
    curve = _read_jsonl_object("artifacts/results/future_ler_curve.jsonl")
    _require(curve.get("schema_version"), "bounded_ler_curve_result_v0", "B65 schema")
    _require(curve.get("artifact_policy"), "controlled_b65_ler_curve_result_artifact", "B65 policy")
    _require(curve.get("result_language_scope"), "no_claim", "B65 language")
    _require(curve.get("curve_scope"), "bounded_single_point_curve_only", "B65 scope")
    point = curve.get("point", {})
    expected_point = {
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 8,
        "seed": 0,
    }
    for key, value in expected_point.items():
        _require(point.get(key), value, f"B65 point {key}")


def _validate_performance_directory_before_write() -> None:
    directory = Path("artifacts/performance")
    if not directory.exists():
        return
    if not directory.is_dir():
        raise ValueError("artifacts/performance must be a directory")
    files = sorted(path for path in directory.iterdir() if path.is_file())
    allowed = [Path(PERFORMANCE_ARTIFACT_PATH)]
    if files not in ([], allowed):
        raise ValueError("artifacts/performance contains unsupported files")
    if any(path.is_symlink() for path in directory.iterdir()):
        raise ValueError("artifacts/performance must not contain symlinks")


def _schema_presence_records() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in SOURCE_ARTIFACT_PATHS:
        record: dict[str, Any] = {
            "path": path,
            "record_type": "artifact_schema_presence_record",
            "exists": Path(path).is_file(),
        }
        if path.endswith(".json"):
            payload = _read_json_object(path)
            record["schema_version_present"] = "schema_version" in payload
            record["artifact_policy_present"] = "artifact_policy" in payload
            record["result_language_scope_present"] = "result_language_scope" in payload
        elif path.endswith(".jsonl"):
            payload = _read_jsonl_object(path)
            record["schema_version_present"] = "schema_version" in payload
            record["artifact_policy_present"] = "artifact_policy" in payload
            record["result_language_scope_present"] = "result_language_scope" in payload
        else:
            record["schema_version_present"] = False
            record["artifact_policy_present"] = False
            record["result_language_scope_present"] = False
        records.append(record)
    return records


def _run_target(run_index: int, run_role: str) -> dict[str, Any]:
    env = os.environ.copy()
    env["PYTHONPATH"] = "src"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [sys.executable, TARGET_SCRIPT]
    before = time.perf_counter_ns()
    proc = subprocess.run(
        cmd,
        cwd=Path.cwd(),
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    after = time.perf_counter_ns()
    if cmd != [sys.executable, TARGET_SCRIPT]:
        raise ValueError("target command is not supported")
    if proc.returncode != 0:
        raise RuntimeError("target execution failed")
    if proc.stdout != EXPECTED_TARGET_STDOUT:
        raise RuntimeError("target stdout is not supported")
    if proc.stderr != "":
        raise RuntimeError("target stderr is not supported")
    elapsed_time_ns = after - before
    if not isinstance(elapsed_time_ns, int) or elapsed_time_ns <= 0:
        raise ValueError("elapsed time is not supported")
    return {
        "run_index": run_index,
        "run_role": run_role,
        "record_type": "raw_target_execution_record",
        "target_success": True,
        "target_exit_code": 0,
        "elapsed_time_ns": elapsed_time_ns,
        "target_stdout_ok": True,
    }


def _build_payload(run_records: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "result_language_scope": "no_claim",
        "measurement_scope": MEASUREMENT_SCOPE,
        "execution_policy": EXECUTION_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "comparison_policy": COMPARISON_POLICY,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "target_scope": TARGET_SCOPE,
        "target_kind": TARGET_KIND,
        "target_reference": TARGET_REFERENCE,
        "target_script": TARGET_SCRIPT,
        "target_environment": TARGET_ENVIRONMENT,
        "timer_api": "time.perf_counter_ns",
        "warmup_runs": FUTURE_WARMUP_RUNS,
        "measured_runs": FUTURE_MEASURED_RUNS,
        "total_runs": FUTURE_MAX_TOTAL_RUNS,
        "approved_existing_timing_artifact": APPROVED_EXISTING_TIMING_ARTIFACT,
        "future_approval_artifact_path": PERFORMANCE_ARTIFACT_PATH,
        "measurement_record_types": list(FUTURE_MEASUREMENT_RECORD_TYPES),
        "run_records": run_records,
        "artifact_schema_presence_records": _schema_presence_records(),
        "source_artifact_paths": list(SOURCE_ARTIFACT_PATHS),
        "checkpoint_artifact_paths": list(CHECKPOINT_ARTIFACT_PATHS),
        "environment_label_metadata": {
            "target_environment": TARGET_ENVIRONMENT,
            "execution_harness": "subprocess_current_python",
        },
        "artifact_creation_scope": "performance_json_only",
        "claim_scope": "no_performance_or_comparison_claim",
    }


def _walk_keys(value: Any) -> tuple[str, ...]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, nested in value.items():
            found.append(str(key))
            found.extend(_walk_keys(nested))
    elif isinstance(value, list):
        for nested in value:
            found.extend(_walk_keys(nested))
    return tuple(found)


def validate_bounded_performance_measurement_payload(payload: dict[str, Any]) -> None:
    """Validate the exact B72 bounded performance measurement payload."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "measurement_scope": MEASUREMENT_SCOPE,
        "execution_policy": EXECUTION_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "comparison_policy": COMPARISON_POLICY,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "target_scope": TARGET_SCOPE,
        "target_kind": TARGET_KIND,
        "target_reference": TARGET_REFERENCE,
        "target_script": TARGET_SCRIPT,
        "target_environment": TARGET_ENVIRONMENT,
        "timer_api": "time.perf_counter_ns",
        "warmup_runs": FUTURE_WARMUP_RUNS,
        "measured_runs": FUTURE_MEASURED_RUNS,
        "total_runs": FUTURE_MAX_TOTAL_RUNS,
        "approved_existing_timing_artifact": APPROVED_EXISTING_TIMING_ARTIFACT,
        "future_approval_artifact_path": PERFORMANCE_ARTIFACT_PATH,
        "artifact_creation_scope": "performance_json_only",
        "claim_scope": "no_performance_or_comparison_claim",
    }
    for key, value in expected.items():
        _require(payload.get(key), value, key)
    _require(payload.get("measurement_record_types"), list(FUTURE_MEASUREMENT_RECORD_TYPES), "record types")
    _require(payload.get("source_artifact_paths"), list(SOURCE_ARTIFACT_PATHS), "source paths")
    _require(payload.get("checkpoint_artifact_paths"), list(CHECKPOINT_ARTIFACT_PATHS), "checkpoint paths")
    _require(
        payload.get("environment_label_metadata"),
        {
            "target_environment": TARGET_ENVIRONMENT,
            "execution_harness": "subprocess_current_python",
        },
        "environment labels",
    )
    records = payload.get("run_records")
    if not isinstance(records, list) or len(records) != FUTURE_MAX_TOTAL_RUNS:
        raise ValueError("run_records are not supported")
    _require([record.get("run_index") for record in records], [0, 1, 2, 3], "indexes")
    _require(
        [record.get("run_role") for record in records],
        ["warmup", "measured", "measured", "measured"],
        "roles",
    )
    for record in records:
        _require(record.get("record_type"), "raw_target_execution_record", "record_type")
        _require(record.get("target_success"), True, "target_success")
        _require(record.get("target_exit_code"), 0, "target_exit_code")
        _require(record.get("target_stdout_ok"), True, "target_stdout_ok")
        elapsed = record.get("elapsed_time_ns")
        if not isinstance(elapsed, int) or elapsed <= 0:
            raise ValueError("elapsed_time_ns is not supported")
    schema_records = payload.get("artifact_schema_presence_records")
    if not isinstance(schema_records, list) or len(schema_records) != len(SOURCE_ARTIFACT_PATHS):
        raise ValueError("artifact schema presence records are not supported")
    all_text = json.dumps(payload, sort_keys=True)
    if "%" in all_text:
        raise ValueError("percentage symbols are not supported")
    for value in _walk_keys(payload):
        normalized = value.lower()
        for forbidden in FORBIDDEN_EXACT_KEYS:
            if forbidden == normalized:
                raise ValueError(f"forbidden payload token: {forbidden}")
        for forbidden in FORBIDDEN_SUBSTRINGS:
            if forbidden in normalized:
                raise ValueError(f"forbidden payload token: {forbidden}")
    for forbidden_value in ("stderr", "hostname", "username", "timestamp"):
        if forbidden_value in all_text.lower():
            raise ValueError(f"forbidden payload value: {forbidden_value}")


def create_bounded_performance_measurement_artifact() -> dict[str, Any]:
    """Execute the one approved B72 target and write the one B72 JSON artifact."""

    _validate_b71_approval()
    _validate_existing_artifacts()
    _validate_existing_timing_artifact()
    _validate_b65_jsonl()
    _validate_performance_directory_before_write()

    run_records = [_run_target(0, "warmup")]
    for run_index in range(1, FUTURE_MAX_TOTAL_RUNS):
        run_records.append(_run_target(run_index, "measured"))

    _validate_existing_artifacts()
    _validate_b65_jsonl()
    payload = _build_payload(run_records)
    validate_bounded_performance_measurement_payload(payload)

    output = Path(PERFORMANCE_ARTIFACT_PATH)
    output.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    output.write_text(text, encoding="utf-8")
    written = _read_json_object(PERFORMANCE_ARTIFACT_PATH)
    validate_bounded_performance_measurement_payload(written)
    _validate_performance_directory_before_write()
    return written


__all__ = [
    "ARTIFACT_POLICY",
    "CHECKPOINT_ARTIFACT_PATHS",
    "COMPARISON_POLICY",
    "EXECUTION_POLICY",
    "INTERPRETATION_POLICY",
    "MEASUREMENT_SCOPE",
    "PAPER_COMPARISON_POLICY",
    "PERFORMANCE_ARTIFACT_PATH",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_APPROVAL_POLICY",
    "SOURCE_ARTIFACT_PATHS",
    "create_bounded_performance_measurement_artifact",
    "validate_bounded_performance_measurement_payload",
]
