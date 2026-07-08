"""Bounded B68 runtime timing execution for the approved smoke target."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any, Final

from cascade_decoding.evaluation.runtime_timing_approval import (
    RuntimeTimingApprovalRequest,
    build_bounded_runtime_timing_approval_candidate,
    build_runtime_timing_approval_policy,
)


SCHEMA_VERSION: Final[str] = "bounded_runtime_timing_result_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b68_bounded_runtime_timing_result_artifact"
SOURCE_APPROVAL_POLICY: Final[str] = "controlled_b67_runtime_timing_approval_gate"
RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
TIMING_SCOPE: Final[str] = "bounded_smoke_scale_runtime_timing_result"
EXECUTION_POLICY: Final[str] = "bounded_timing_execution_b68_only"
INTERPRETATION_POLICY: Final[str] = "raw_timing_metadata_only_no_performance_claim"
COMPARISON_POLICY: Final[str] = "no_comparison_no_speedup_no_regression_claim"
TARGET_SCOPE: Final[str] = "bounded_smoke_scale_runtime_timing_only"
TARGET_KIND: Final[str] = "existing_bounded_operation"
TARGET_REFERENCE: Final[str] = "bounded_ler_curve_execution_smoke_path"
TARGET_SCRIPT: Final[str] = "scripts/smoke/bounded_ler_curve_execution_smoke.py"
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
TIMER_API: Final[str] = "time.perf_counter_ns"
WARMUP_RUNS: Final[int] = 1
MEASURED_RUNS: Final[int] = 3
TOTAL_RUNS: Final[int] = 4
TIMING_ARTIFACT_PATH: Final[str] = "artifacts/timing/bounded_runtime_timing_result.json"
ARTIFACT_CREATION_SCOPE: Final[str] = "timing_json_only"
CLAIM_SCOPE: Final[str] = "no_performance_or_comparison_claim"

SOURCE_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/results/bounded_same_sample_statistical_summary.json",
    "artifacts/results/future_ler_estimate.json",
    "artifacts/results/future_ler_curve.jsonl",
    "artifacts/tables/bounded_ler_single_point_table.csv",
    "artifacts/plots/bounded_ler_single_point_plot.svg",
    "artifacts/reports/bounded_ler_single_point_report.md",
)
CHECKPOINT_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt",
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
)
_TARGET_OK = "bounded ler curve execution smoke ok\n"
_FORBIDDEN_AGGREGATE_KEYS = (
    "average",
    "mean",
    "median",
    "min",
    "max",
    "std",
    "variance",
)
_PAYLOAD_KEYS = frozenset(
    {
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
)
_RUN_RECORD_KEYS = frozenset(
    {
        "run_index",
        "run_role",
        "target_success",
        "target_exit_code",
        "elapsed_time_ns",
    }
)


@dataclass(frozen=True)
class BoundedRuntimeTimingExecutionResult:
    """Metadata returned after B68 timing artifact creation."""

    artifact_path: str
    run_record_count: int
    warmup_runs: int
    measured_runs: int

    def __post_init__(self) -> None:
        if self.artifact_path != TIMING_ARTIFACT_PATH:
            raise ValueError("artifact_path is not supported")
        if self.run_record_count != TOTAL_RUNS:
            raise ValueError("run_record_count is not supported")
        if self.warmup_runs != WARMUP_RUNS:
            raise ValueError("warmup_runs is not supported")
        if self.measured_runs != MEASURED_RUNS:
            raise ValueError("measured_runs is not supported")


def _validate_b67_approval() -> None:
    candidate = build_bounded_runtime_timing_approval_candidate()
    if candidate.approval_policy != SOURCE_APPROVAL_POLICY:
        raise ValueError("B67 approval policy does not match B68")
    if candidate.future_timing_artifact_path != TIMING_ARTIFACT_PATH:
        raise ValueError("B67 timing artifact path does not match B68")
    if candidate.target_script != TARGET_SCRIPT:
        raise ValueError("B67 target script does not match B68")
    if candidate.target_environment != TARGET_ENVIRONMENT:
        raise ValueError("B67 target environment does not match B68")
    if candidate.future_warmup_runs != WARMUP_RUNS:
        raise ValueError("B67 warmup run count does not match B68")
    if candidate.future_measured_runs != MEASURED_RUNS:
        raise ValueError("B67 measured run count does not match B68")
    if candidate.future_max_total_runs != TOTAL_RUNS:
        raise ValueError("B67 total run count does not match B68")
    if candidate.future_timer_api_allowlist != (TIMER_API,):
        raise ValueError("B67 timer API allowlist does not match B68")
    if candidate.timing_execution_allowed:
        raise ValueError("B67 candidate must not authorize timing execution")
    try:
        build_runtime_timing_approval_policy(
            RuntimeTimingApprovalRequest(mode="future_runtime_timing_execution_requested")
        )
    except ValueError:
        return
    raise ValueError("B67 future execution request must fail closed")


def _validate_existing_artifacts() -> None:
    for artifact_path in (*SOURCE_ARTIFACT_PATHS, *CHECKPOINT_ARTIFACT_PATHS):
        if not Path(artifact_path).is_file():
            raise FileNotFoundError(f"required approved artifact is missing: {artifact_path}")


def _validate_timing_directory() -> None:
    timing_dir = Path("artifacts/timing")
    if not timing_dir.exists():
        return
    files = sorted(path for path in timing_dir.iterdir() if path.is_file())
    if files and files != [Path(TIMING_ARTIFACT_PATH)]:
        raise ValueError("artifacts/timing contains an unsupported file")
    if any(path.is_dir() for path in timing_dir.iterdir()):
        raise ValueError("artifacts/timing contains an unsupported directory")


def _target_command() -> list[str]:
    return [sys.executable, TARGET_SCRIPT]


def _run_target_once(run_index: int, run_role: str) -> dict[str, int | str | bool]:
    if run_role not in ("warmup", "measured"):
        raise ValueError("run_role is not supported")
    before = time.perf_counter_ns()
    completed = subprocess.run(
        _target_command(),
        check=False,
        capture_output=True,
        env={
            **os.environ,
            "PYTHONPATH": "src",
            "PYTHONDONTWRITEBYTECODE": "1",
        },
        text=True,
    )
    after = time.perf_counter_ns()
    elapsed_time_ns = after - before
    if completed.returncode != 0:
        raise RuntimeError("approved timing target failed")
    if completed.stdout != _TARGET_OK:
        raise RuntimeError("approved timing target stdout is not supported")
    if completed.stderr:
        raise RuntimeError("approved timing target stderr is not supported")
    if not isinstance(elapsed_time_ns, int) or elapsed_time_ns <= 0:
        raise RuntimeError("elapsed_time_ns must be a positive integer")
    return {
        "run_index": run_index,
        "run_role": run_role,
        "target_success": True,
        "target_exit_code": 0,
        "elapsed_time_ns": elapsed_time_ns,
    }


def _validate_b65_jsonl() -> None:
    path = Path("artifacts/results/future_ler_curve.jsonl")
    lines = [line for line in path.read_text().splitlines() if line.strip()]
    if len(lines) != 1:
        raise ValueError("B65 JSONL must contain exactly one non-empty line")
    payload = json.loads(lines[0])
    expected = {
        "schema_version": "bounded_ler_curve_result_v0",
        "artifact_policy": "controlled_b65_ler_curve_result_artifact",
        "result_language_scope": "no_claim",
        "statistical_scope": "bounded_ler_curve_result_artifact",
        "interpretation_policy": "single_point_curve_only_no_comparison_claim",
        "curve_scope": "bounded_single_point_curve_only",
    }
    for key, value in expected.items():
        if payload.get(key) != value:
            raise ValueError(f"B65 JSONL {key} is not supported")
    point = payload.get("point")
    if not isinstance(point, dict):
        raise ValueError("B65 JSONL point metadata is missing")
    if point.get("physical_error_rate") != 0.001:
        raise ValueError("B65 JSONL physical_error_rate is not supported")
    if point.get("distance") != 3:
        raise ValueError("B65 JSONL distance is not supported")
    if point.get("rounds") != 3:
        raise ValueError("B65 JSONL rounds is not supported")
    if payload.get("multi_point_curve_created") is True:
        raise ValueError("B65 JSONL must not contain a multi-point curve")
    text = json.dumps(payload, sort_keys=True)
    for token in ("speedup", "latency", "throughput"):
        if token in text:
            raise ValueError("B65 JSONL contains unsupported claim or grid metadata")


def _payload(run_records: list[dict[str, int | str | bool]]) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "timing_scope": TIMING_SCOPE,
        "execution_policy": EXECUTION_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "comparison_policy": COMPARISON_POLICY,
        "target_scope": TARGET_SCOPE,
        "target_kind": TARGET_KIND,
        "target_reference": TARGET_REFERENCE,
        "target_script": TARGET_SCRIPT,
        "target_environment": TARGET_ENVIRONMENT,
        "timer_api": TIMER_API,
        "warmup_runs": WARMUP_RUNS,
        "measured_runs": MEASURED_RUNS,
        "total_runs": TOTAL_RUNS,
        "future_approval_artifact_path": TIMING_ARTIFACT_PATH,
        "run_records": run_records,
        "source_artifact_paths": list(SOURCE_ARTIFACT_PATHS),
        "checkpoint_artifact_paths": list(CHECKPOINT_ARTIFACT_PATHS),
        "artifact_creation_scope": ARTIFACT_CREATION_SCOPE,
        "claim_scope": CLAIM_SCOPE,
    }


def _walk_keys(obj: Any) -> tuple[str, ...]:
    keys: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            keys.append(str(key))
            keys.extend(_walk_keys(value))
    elif isinstance(obj, list):
        for value in obj:
            keys.extend(_walk_keys(value))
    return tuple(keys)


def validate_bounded_runtime_timing_payload(payload: dict[str, Any]) -> None:
    """Validate the B68 timing result payload."""

    if set(payload) != _PAYLOAD_KEYS:
        raise ValueError("timing payload contains unsupported top-level keys")
    expected_scalars = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "timing_scope": TIMING_SCOPE,
        "execution_policy": EXECUTION_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "comparison_policy": COMPARISON_POLICY,
        "target_scope": TARGET_SCOPE,
        "target_kind": TARGET_KIND,
        "target_reference": TARGET_REFERENCE,
        "target_script": TARGET_SCRIPT,
        "target_environment": TARGET_ENVIRONMENT,
        "timer_api": TIMER_API,
        "warmup_runs": WARMUP_RUNS,
        "measured_runs": MEASURED_RUNS,
        "total_runs": TOTAL_RUNS,
        "future_approval_artifact_path": TIMING_ARTIFACT_PATH,
        "artifact_creation_scope": ARTIFACT_CREATION_SCOPE,
        "claim_scope": CLAIM_SCOPE,
    }
    for key, value in expected_scalars.items():
        if payload.get(key) != value:
            raise ValueError(f"{key} is not supported")
    if payload.get("source_artifact_paths") != list(SOURCE_ARTIFACT_PATHS):
        raise ValueError("source_artifact_paths are not supported")
    if payload.get("checkpoint_artifact_paths") != list(CHECKPOINT_ARTIFACT_PATHS):
        raise ValueError("checkpoint_artifact_paths are not supported")
    records = payload.get("run_records")
    if not isinstance(records, list) or len(records) != TOTAL_RUNS:
        raise ValueError("run_records must contain exactly four records")
    expected_roles = ("warmup", "measured", "measured", "measured")
    for index, (record, role) in enumerate(zip(records, expected_roles, strict=True)):
        if set(record) != _RUN_RECORD_KEYS:
            raise ValueError("run record contains unsupported keys")
        if record.get("run_index") != index:
            raise ValueError("run_index is not supported")
        if record.get("run_role") != role:
            raise ValueError("run_role is not supported")
        if record.get("target_success") is not True:
            raise ValueError("target_success is not supported")
        if record.get("target_exit_code") != 0:
            raise ValueError("target_exit_code is not supported")
        elapsed = record.get("elapsed_time_ns")
        if not isinstance(elapsed, int) or elapsed <= 0:
            raise ValueError("elapsed_time_ns must be a positive integer")
    keys = _walk_keys(payload)
    for forbidden in _FORBIDDEN_AGGREGATE_KEYS:
        if forbidden in keys:
            raise ValueError("aggregate timing statistics are not supported")
    if "%" in json.dumps(payload, sort_keys=True):
        raise ValueError("percentage text is not supported")


def create_bounded_runtime_timing_result_artifact() -> BoundedRuntimeTimingExecutionResult:
    """Execute the one approved B68 target and write the one approved timing JSON."""

    _validate_b67_approval()
    _validate_existing_artifacts()
    _validate_timing_directory()
    _validate_b65_jsonl()

    run_records: list[dict[str, int | str | bool]] = []
    roles = ("warmup", "measured", "measured", "measured")
    for index, role in enumerate(roles):
        run_records.append(_run_target_once(index, role))

    _validate_b65_jsonl()
    _validate_existing_artifacts()
    payload = _payload(run_records)
    validate_bounded_runtime_timing_payload(payload)

    path = Path(TIMING_ARTIFACT_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    loaded = json.loads(path.read_text(encoding="utf-8"))
    validate_bounded_runtime_timing_payload(loaded)
    _validate_timing_directory()
    return BoundedRuntimeTimingExecutionResult(
        artifact_path=TIMING_ARTIFACT_PATH,
        run_record_count=len(run_records),
        warmup_runs=WARMUP_RUNS,
        measured_runs=MEASURED_RUNS,
    )


__all__ = [
    "ARTIFACT_POLICY",
    "CHECKPOINT_ARTIFACT_PATHS",
    "CLAIM_SCOPE",
    "COMPARISON_POLICY",
    "EXECUTION_POLICY",
    "INTERPRETATION_POLICY",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_APPROVAL_POLICY",
    "SOURCE_ARTIFACT_PATHS",
    "TARGET_SCRIPT",
    "TIMER_API",
    "TIMING_ARTIFACT_PATH",
    "TIMING_SCOPE",
    "TOTAL_RUNS",
    "BoundedRuntimeTimingExecutionResult",
    "create_bounded_runtime_timing_result_artifact",
    "validate_bounded_runtime_timing_payload",
]
