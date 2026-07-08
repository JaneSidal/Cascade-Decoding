"""Controlled B88 larger-scale benchmark execution."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import time
from typing import Any, Final

from cascade_decoding.evaluation.larger_scale_benchmark_approval import (
    get_larger_scale_benchmark_approval_metadata,
    validate_larger_scale_benchmark_approval_metadata,
)


LARGER_SCALE_BENCHMARK_EVALUATION_ARTIFACT_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json"
)
FUTURE_SUMMARY_ARTIFACT_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json"
)
FUTURE_REPORT_ARTIFACT_PATH: Final[str] = "artifacts/reports/larger_scale_benchmark_report_draft.md"
FUTURE_TABLE_ARTIFACT_PATH: Final[str] = "artifacts/tables/larger_scale_benchmark_descriptive_table.csv"
FUTURE_PLOT_ARTIFACT_PATH: Final[str] = "artifacts/plots/larger_scale_benchmark_descriptive_plot.svg"
FUTURE_NOTE_ARTIFACT_PATH: Final[str] = "artifacts/reports/larger_scale_benchmark_presentation_note.md"
SCHEMA_VERSION: Final[str] = "controlled_larger_scale_benchmark_evaluation_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b88_larger_scale_benchmark_execution"
SOURCE_APPROVAL_POLICY: Final[str] = "controlled_b87_larger_scale_benchmark_approval_gate"
SOURCE_APPROVAL_COMMIT: Final[str] = "50e6385a2f8d79b1edb9311a091e467247bd40dc"
BENCHMARK_SCOPE: Final[str] = "repository_internal_larger_scale_descriptive_benchmark"
RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
COMPARISON_SCOPE: Final[str] = "repository_internal_same_sample_descriptive_records_only"
PAPER_ARTIFACT_USAGE: Final[str] = "none"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
PAPER_REPRODUCTION_SCOPE: Final[str] = "closed"
REPOSITORY_INTERNAL_ONLY: Final[bool] = True
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
EXECUTION_HARNESS: Final[str] = "subprocess_current_python"
TIMER_API: Final[str] = "time.perf_counter_ns"
WARMUP_RUNS: Final[int] = 1
MEASURED_RUNS: Final[int] = 3
MAX_TOTAL_RUNS: Final[int] = 4
PER_CASE_TIMEOUT_SECONDS: Final[int] = 900
OUTPUT_POLICY: Final[str] = "fixed_json_artifact_only_no_stdout_metrics"
ABORT_POLICY: Final[str] = "fail_closed_on_timeout_nonzero_exit_or_invalid_structured_result"
RUN_ROLES: Final[tuple[str, ...]] = ("warmup", "measured", "measured", "measured")
TASK: Final[str] = "surface_code:rotated_memory_x"
MEMORY_BASIS: Final[str] = "X_MEMORY"
NOISE_FIELD_NAMES: Final[tuple[str, ...]] = (
    "after_clifford_depolarization",
    "after_reset_flip_probability",
    "before_measure_flip_probability",
    "before_round_data_depolarization",
)
MEASUREMENT_RECORD_TYPES: Final[tuple[str, ...]] = (
    "raw_case_execution_records",
    "bounded_model_metric_records",
    "bounded_same_sample_baseline_metric_records",
    "paired_count_metadata",
    "environment_label_metadata",
    "artifact_schema_presence_records",
)
CHECKPOINT_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt",
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
)
FUTURE_FORBIDDEN_ARTIFACTS: Final[tuple[str, ...]] = (
    FUTURE_SUMMARY_ARTIFACT_PATH,
    FUTURE_REPORT_ARTIFACT_PATH,
    FUTURE_TABLE_ARTIFACT_PATH,
    FUTURE_PLOT_ARTIFACT_PATH,
    FUTURE_NOTE_ARTIFACT_PATH,
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_generalization_claim",
)


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _noise_kwargs(physical_error_rate: float) -> dict[str, float]:
    return {name: physical_error_rate for name in NOISE_FIELD_NAMES}


def _validate_b87_approval() -> tuple[dict[str, Any], ...]:
    metadata = get_larger_scale_benchmark_approval_metadata()
    validate_larger_scale_benchmark_approval_metadata(metadata)
    _require(metadata["approval_policy"], SOURCE_APPROVAL_POLICY, "approval policy")
    _require(metadata["benchmark_scope"], BENCHMARK_SCOPE, "benchmark scope")
    _require(metadata["result_language_scope"], RESULT_LANGUAGE_SCOPE, "result scope")
    _require(metadata["comparison_scope"], COMPARISON_SCOPE, "comparison scope")
    _require(metadata["future_execution_policy"], ARTIFACT_POLICY, "execution policy")
    _require(metadata["future_evaluation_artifact_path"], LARGER_SCALE_BENCHMARK_EVALUATION_ARTIFACT_PATH, "B88 artifact")
    _require(metadata["future_summary_artifact_path"], FUTURE_SUMMARY_ARTIFACT_PATH, "B89 artifact")
    _require(metadata["future_report_artifact_path"], FUTURE_REPORT_ARTIFACT_PATH, "B90 artifact")
    _require(metadata["future_table_artifact_path"], FUTURE_TABLE_ARTIFACT_PATH, "B91 table")
    _require(metadata["future_plot_artifact_path"], FUTURE_PLOT_ARTIFACT_PATH, "B91 plot")
    _require(metadata["future_note_artifact_path"], FUTURE_NOTE_ARTIFACT_PATH, "B91 note")
    _require(metadata["target_environment"], TARGET_ENVIRONMENT, "target environment")
    _require(metadata["execution_harness"], EXECUTION_HARNESS, "execution harness")
    _require(metadata["future_runtime_timer_api_allowlist"], TIMER_API, "timer")
    _require(metadata["future_warmup_runs"], WARMUP_RUNS, "warmup runs")
    _require(metadata["future_measured_runs"], MEASURED_RUNS, "measured runs")
    _require(metadata["future_max_total_runs"], MAX_TOTAL_RUNS, "total runs")
    _require(metadata["future_per_case_timeout_seconds"], PER_CASE_TIMEOUT_SECONDS, "timeout")
    _require(metadata["future_abort_policy"], ABORT_POLICY, "abort policy")
    _require(metadata["future_output_policy"], OUTPUT_POLICY, "output policy")
    _require(tuple(metadata["future_measurement_record_types"]), MEASUREMENT_RECORD_TYPES, "record types")
    _require(tuple(metadata["future_checkpoint_artifact_paths"]), CHECKPOINT_ARTIFACT_PATHS, "checkpoint paths")
    _require(metadata["future_paper_artifact_usage"], PAPER_ARTIFACT_USAGE, "paper usage")
    _require(metadata["future_docs_or_zip_changes"], "forbidden", "docs or zip policy")
    return tuple(dict(case) for case in metadata["future_benchmark_cases"])


def get_controlled_larger_scale_benchmark_execution_policy() -> dict[str, Any]:
    """Return the fixed B88 execution policy without running evaluation."""

    cases = _validate_b87_approval()
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "benchmark_scope": BENCHMARK_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "paper_reproduction_scope": PAPER_REPRODUCTION_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
        "target_environment": TARGET_ENVIRONMENT,
        "execution_harness": EXECUTION_HARNESS,
        "timer_api": TIMER_API,
        "warmup_runs": WARMUP_RUNS,
        "measured_runs": MEASURED_RUNS,
        "max_total_runs": MAX_TOTAL_RUNS,
        "per_case_timeout_seconds": PER_CASE_TIMEOUT_SECONDS,
        "output_policy": OUTPUT_POLICY,
        "abort_policy": ABORT_POLICY,
        "benchmark_cases": [dict(case) for case in cases],
        "measurement_record_types": list(MEASUREMENT_RECORD_TYPES),
        "checkpoint_artifact_paths": list(CHECKPOINT_ARTIFACT_PATHS),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _validate_required_inputs() -> None:
    for path in CHECKPOINT_ARTIFACT_PATHS:
        if not Path(path).is_file():
            raise FileNotFoundError(path)
    for path in FUTURE_FORBIDDEN_ARTIFACTS:
        if Path(path).exists():
            raise ValueError("future larger-scale derived artifact must be absent in B88")


def _validate_output_directory_before_write() -> None:
    directory = Path("artifacts/larger_scale_benchmark")
    if not directory.exists():
        return
    if not directory.is_dir():
        raise ValueError("larger-scale benchmark artifact path must be a directory")
    files = sorted(path for path in directory.iterdir() if path.is_file())
    allowed = [Path(LARGER_SCALE_BENCHMARK_EVALUATION_ARTIFACT_PATH)]
    if files not in ([], allowed):
        raise ValueError("larger-scale benchmark directory contains unsupported files")
    if any(path.is_symlink() for path in directory.iterdir()):
        raise ValueError("larger-scale benchmark directory must not contain symlinks")


def _case_by_id(case_id: str) -> dict[str, Any]:
    cases = _validate_b87_approval()
    matches = [dict(case) for case in cases if case["case_id"] == case_id]
    if len(matches) != 1:
        raise ValueError("unsupported B88 case id")
    return matches[0]


def _make_model(case: dict[str, Any]):
    import torch

    from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
    from cascade_decoding.models.torch_cascade import (
        TorchCascadeSurface,
        TorchCascadeSurfaceConfig,
    )

    torch.manual_seed(0)
    geometry = make_rotated_surface_code_geometry(
        distance=int(case["distance"]),
        rounds=int(case["rounds"]),
        memory_basis=MemoryBasis.X_MEMORY,
    )
    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )
    return model, geometry


def _make_supervised_sample(case: dict[str, Any], geometry):
    from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
    from cascade_decoding.data.stim_generator import (
        make_rotated_memory_circuit,
        sample_dets_and_obs,
    )
    from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords

    physical_error_rate = float(case["physical_error_rate"])
    sample = sample_dets_and_obs(
        task=TASK,
        distance=int(case["distance"]),
        rounds=int(case["rounds"]),
        shots=int(case["shots"]),
        seed=int(case["seed"]),
        **_noise_kwargs(physical_error_rate),
    )
    circuit = make_rotated_memory_circuit(
        task=TASK,
        distance=int(case["distance"]),
        rounds=int(case["rounds"]),
        **_noise_kwargs(physical_error_rate),
    )
    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=_detector_lattice_coords(circuit),
    )
    return circuit, supervised


def _normalize_pred_obs(value: Any, *, shots: int, num_obs: int):
    import torch

    shape = getattr(value, "shape", None)
    if shape == (shots,) and num_obs == 1:
        value = value.reshape((shots, 1))
    if value.shape != (shots, num_obs):
        raise ValueError("prediction shape must match observable shape")
    return torch.as_tensor(value, dtype=torch.bool)


def _count_failures(pred_obs: Any, gt_obs: Any) -> tuple[int, int]:
    if pred_obs.shape != gt_obs.shape:
        raise ValueError("prediction and target shapes must match")
    sample_failures = (pred_obs != gt_obs).any(dim=1)
    failure_count = int(sample_failures.sum().item())
    sample_count = int(gt_obs.shape[0])
    return failure_count, sample_count - failure_count


def _execute_child_case(case: dict[str, Any], run_index: int, run_role: str) -> dict[str, Any]:
    import pymatching
    import torch

    from cascade_decoding.adapters.torch_prediction import (
        TorchThresholdPredictionConfig,
        torch_logits_to_pred_obs,
    )

    if run_role not in RUN_ROLES:
        raise ValueError("unsupported run role")
    model, geometry = _make_model(case)
    circuit, supervised = _make_supervised_sample(case, geometry)

    detector_lattice = torch.as_tensor(supervised.detector_lattice, dtype=torch.float32)
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.bool)

    getattr(model, "eval")()
    with torch.no_grad():
        logits = model(detector_lattice)
    model_pred_obs = torch_logits_to_pred_obs(
        logits=logits,
        config=TorchThresholdPredictionConfig(threshold=float(case["threshold"])),
    )
    model_failures, model_matches = _count_failures(model_pred_obs, gt_obs)

    dem = circuit.detector_error_model(decompose_errors=True)
    matching = pymatching.Matching.from_detector_error_model(dem)
    matching_pred_obs = matching.decode_batch(supervised.detector_bits)
    baseline_pred_obs = _normalize_pred_obs(
        matching_pred_obs,
        shots=int(case["shots"]),
        num_obs=int(gt_obs.shape[1]),
    )
    baseline_failures, baseline_matches = _count_failures(baseline_pred_obs, gt_obs)
    prediction_disagreement_count = int(
        (model_pred_obs != baseline_pred_obs).any(dim=1).sum().item()
    )

    return {
        "case_id": case["case_id"],
        "distance": case["distance"],
        "rounds": case["rounds"],
        "physical_error_rate": case["physical_error_rate"],
        "shots": case["shots"],
        "seed": case["seed"],
        "threshold": case["threshold"],
        "run_index": run_index,
        "run_role": run_role,
        "model_failure_count": model_failures,
        "model_match_count": model_matches,
        "baseline_failure_count": baseline_failures,
        "baseline_match_count": baseline_matches,
        "paired_sample_count": int(gt_obs.shape[0]),
        "prediction_disagreement_count": prediction_disagreement_count,
    }


def _run_child_mode(argv: list[str]) -> int:
    if len(argv) != 5 or argv[1] != "--child":
        raise ValueError("unsupported child invocation")
    case = _case_by_id(argv[2])
    run_index = int(argv[3])
    run_role = argv[4]
    if run_index not in (0, 1, 2, 3):
        raise ValueError("unsupported run index")
    if RUN_ROLES[run_index] != run_role:
        raise ValueError("unsupported run role for run index")
    structured = _execute_child_case(case, run_index, run_role)
    print(json.dumps(structured, sort_keys=True))
    return 0


def _validate_child_result(case: dict[str, Any], run_index: int, run_role: str, result: dict[str, Any]) -> None:
    for key in ("case_id", "distance", "rounds", "physical_error_rate", "shots", "seed", "threshold"):
        _require(result.get(key), case[key], f"child {key}")
    _require(result.get("run_index"), run_index, "child run index")
    _require(result.get("run_role"), run_role, "child run role")
    for key in (
        "model_failure_count",
        "model_match_count",
        "baseline_failure_count",
        "baseline_match_count",
        "paired_sample_count",
        "prediction_disagreement_count",
    ):
        if not isinstance(result.get(key), int) or result[key] < 0:
            raise ValueError(f"child {key} is not supported")
    _require(result["paired_sample_count"], case["shots"], "child paired samples")
    _require(result["model_failure_count"] + result["model_match_count"], case["shots"], "child model sample count")
    _require(result["baseline_failure_count"] + result["baseline_match_count"], case["shots"], "child baseline sample count")


def _execute_one_parent(case: dict[str, Any], run_index: int, run_role: str) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any] | None, dict[str, Any] | None]:
    before = time.perf_counter_ns()
    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "cascade_decoding.evaluation.controlled_larger_scale_benchmark_execution",
            "--child",
            str(case["case_id"]),
            str(run_index),
            run_role,
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=PER_CASE_TIMEOUT_SECONDS,
    )
    after = time.perf_counter_ns()
    elapsed_time_ns = after - before
    if completed.returncode != 0:
        raise RuntimeError("B88 child execution failed")
    stdout = completed.stdout.strip()
    if not stdout or "\n" in stdout:
        raise ValueError("B88 child stdout must contain exactly one JSON object")
    if completed.stderr.strip():
        raise ValueError("B88 child stderr must be empty")
    result = json.loads(stdout)
    if not isinstance(result, dict):
        raise ValueError("B88 child result must be one JSON object")
    _validate_child_result(case, run_index, run_role, result)
    if not isinstance(elapsed_time_ns, int) or elapsed_time_ns <= 0:
        raise ValueError("elapsed_time_ns must be positive")

    common = {
        "case_id": case["case_id"],
        "distance": case["distance"],
        "rounds": case["rounds"],
        "physical_error_rate": case["physical_error_rate"],
        "shots": case["shots"],
        "seed": case["seed"],
        "threshold": case["threshold"],
        "run_index": run_index,
        "run_role": run_role,
    }
    raw_record = {
        **common,
        "record_type": "raw_case_execution_record",
        "elapsed_time_ns": elapsed_time_ns,
        "status": "ok",
    }
    if run_role != "measured":
        return raw_record, None, None, None
    model_record = {
        **common,
        "record_type": "bounded_model_metric_record",
        "sample_count": result["paired_sample_count"],
        "failure_count": result["model_failure_count"],
        "match_count": result["model_match_count"],
    }
    baseline_record = {
        **common,
        "record_type": "bounded_same_sample_baseline_metric_record",
        "sample_count": result["paired_sample_count"],
        "failure_count": result["baseline_failure_count"],
        "match_count": result["baseline_match_count"],
    }
    paired_record = {
        **common,
        "record_type": "paired_count_metadata_record",
        "paired_sample_count": result["paired_sample_count"],
        "prediction_disagreement_count": result["prediction_disagreement_count"],
    }
    return raw_record, model_record, baseline_record, paired_record


def _artifact_schema_presence_records() -> list[dict[str, Any]]:
    return [
        {"record_type": "artifact_schema_presence_record", "section": name, "present": True}
        for name in (
            "benchmark_cases",
            "raw_case_execution_records",
            "bounded_model_metric_records",
            "bounded_same_sample_baseline_metric_records",
            "paired_count_metadata",
            "environment_label_metadata",
            "closed_claims",
        )
    ]


def _build_artifact(
    *,
    raw_records: list[dict[str, Any]],
    model_records: list[dict[str, Any]],
    baseline_records: list[dict[str, Any]],
    paired_records: list[dict[str, Any]],
) -> dict[str, Any]:
    policy = get_controlled_larger_scale_benchmark_execution_policy()
    return {
        **policy,
        "raw_case_execution_records": raw_records,
        "bounded_model_metric_records": model_records,
        "bounded_same_sample_baseline_metric_records": baseline_records,
        "paired_count_metadata": paired_records,
        "environment_label_metadata": [
            {
                "record_type": "environment_label_metadata_record",
                "target_environment": TARGET_ENVIRONMENT,
                "execution_harness": EXECUTION_HARNESS,
            }
        ],
        "artifact_schema_presence_records": _artifact_schema_presence_records(),
    }


def _validate_case_record_common(record: dict[str, Any], *, measured_only: bool = False) -> None:
    case = _case_by_id(str(record.get("case_id")))
    for key in ("distance", "rounds", "physical_error_rate", "shots", "seed", "threshold"):
        _require(record.get(key), case[key], key)
    run_index = record.get("run_index")
    run_role = record.get("run_role")
    if run_index not in (0, 1, 2, 3):
        raise ValueError("run_index is not supported")
    if run_role not in ("warmup", "measured"):
        raise ValueError("run_role is not supported")
    if RUN_ROLES[int(run_index)] != run_role:
        raise ValueError("run_role does not match run_index")
    if measured_only and run_role != "measured":
        raise ValueError("measured record must have measured run_role")


def _validate_records(artifact: dict[str, Any]) -> None:
    raw_records = artifact.get("raw_case_execution_records")
    model_records = artifact.get("bounded_model_metric_records")
    baseline_records = artifact.get("bounded_same_sample_baseline_metric_records")
    paired_records = artifact.get("paired_count_metadata")
    if not isinstance(raw_records, list) or len(raw_records) != 32:
        raise ValueError("B88 raw record count is not supported")
    if not isinstance(model_records, list) or len(model_records) != 24:
        raise ValueError("B88 model record count is not supported")
    if not isinstance(baseline_records, list) or len(baseline_records) != 24:
        raise ValueError("B88 baseline record count is not supported")
    if not isinstance(paired_records, list) or len(paired_records) != 24:
        raise ValueError("B88 paired record count is not supported")

    for record in raw_records:
        _require(record.get("record_type"), "raw_case_execution_record", "raw record type")
        _validate_case_record_common(record)
        elapsed = record.get("elapsed_time_ns")
        if not isinstance(elapsed, int) or elapsed <= 0:
            raise ValueError("raw elapsed_time_ns is not supported")
        _require(record.get("status"), "ok", "raw status")
    for label, records, record_type in (
        ("model", model_records, "bounded_model_metric_record"),
        ("baseline", baseline_records, "bounded_same_sample_baseline_metric_record"),
    ):
        for record in records:
            _require(record.get("record_type"), record_type, f"{label} record type")
            _validate_case_record_common(record, measured_only=True)
            _require(record.get("sample_count"), record.get("shots"), f"{label} sample count")
            if not isinstance(record.get("failure_count"), int) or not isinstance(record.get("match_count"), int):
                raise ValueError(f"{label} counts are not supported")
            _require(record["failure_count"] + record["match_count"], record["shots"], f"{label} count total")
    for record in paired_records:
        _require(record.get("record_type"), "paired_count_metadata_record", "paired record type")
        _validate_case_record_common(record, measured_only=True)
        _require(record.get("paired_sample_count"), record.get("shots"), "paired sample count")
        if not isinstance(record.get("prediction_disagreement_count"), int):
            raise ValueError("paired disagreement count is not supported")


def validate_controlled_larger_scale_benchmark_execution_artifact(artifact: dict[str, Any]) -> None:
    """Validate the exact B88 larger-scale benchmark execution artifact."""

    policy = get_controlled_larger_scale_benchmark_execution_policy()
    for key, value in policy.items():
        _require(artifact.get(key), value, key)
    _validate_records(artifact)
    environment = artifact.get("environment_label_metadata")
    if not isinstance(environment, list) or environment != [
        {
            "record_type": "environment_label_metadata_record",
            "target_environment": TARGET_ENVIRONMENT,
            "execution_harness": EXECUTION_HARNESS,
        }
    ]:
        raise ValueError("environment labels are not supported")
    schema_records = artifact.get("artifact_schema_presence_records")
    if not isinstance(schema_records, list) or not schema_records:
        raise ValueError("artifact schema presence records are not supported")
    all_text = json.dumps(artifact, sort_keys=True).lower()
    for forbidden in (
        "hostname",
        "username",
        "timestamp",
        "artifact_hash",
        "paper full text",
        "statistically significant",
        "speedup claim",
        "latency advantage claim",
        "throughput claim",
        "paper comparison result",
        "paper reproduction result",
    ):
        if forbidden in all_text:
            raise ValueError(f"forbidden B88 artifact text: {forbidden}")


def run_controlled_larger_scale_benchmark_execution() -> dict[str, Any]:
    """Execute exactly the B87-approved B88 cases and return the artifact."""

    _validate_b87_approval()
    _validate_required_inputs()
    _validate_output_directory_before_write()

    raw_records: list[dict[str, Any]] = []
    model_records: list[dict[str, Any]] = []
    baseline_records: list[dict[str, Any]] = []
    paired_records: list[dict[str, Any]] = []
    for case in _validate_b87_approval():
        for run_index, run_role in enumerate(RUN_ROLES):
            raw_record, model_record, baseline_record, paired_record = _execute_one_parent(
                dict(case),
                run_index,
                run_role,
            )
            raw_records.append(raw_record)
            if model_record is not None and baseline_record is not None and paired_record is not None:
                model_records.append(model_record)
                baseline_records.append(baseline_record)
                paired_records.append(paired_record)

    artifact = _build_artifact(
        raw_records=raw_records,
        model_records=model_records,
        baseline_records=baseline_records,
        paired_records=paired_records,
    )
    validate_controlled_larger_scale_benchmark_execution_artifact(artifact)
    return artifact


def write_controlled_larger_scale_benchmark_execution_artifact() -> dict[str, Any]:
    """Write exactly the single approved B88 JSON artifact."""

    artifact = run_controlled_larger_scale_benchmark_execution()
    output = Path(LARGER_SCALE_BENCHMARK_EVALUATION_ARTIFACT_PATH)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    written = json.loads(output.read_text(encoding="utf-8"))
    if not isinstance(written, dict):
        raise ValueError("B88 artifact must contain one JSON object")
    validate_controlled_larger_scale_benchmark_execution_artifact(written)
    _validate_output_directory_before_write()
    return written


def _main(argv: list[str]) -> int:
    if len(argv) > 1 and argv[1] == "--child":
        return _run_child_mode(argv)
    if len(argv) != 1:
        raise ValueError("unsupported B88 invocation")
    write_controlled_larger_scale_benchmark_execution_artifact()
    print("controlled larger scale benchmark execution artifact ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))


__all__ = [
    "get_controlled_larger_scale_benchmark_execution_policy",
    "run_controlled_larger_scale_benchmark_execution",
    "validate_controlled_larger_scale_benchmark_execution_artifact",
    "write_controlled_larger_scale_benchmark_execution_artifact",
]
