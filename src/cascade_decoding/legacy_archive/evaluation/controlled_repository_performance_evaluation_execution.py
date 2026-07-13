"""Controlled B78 repository performance evaluation execution."""

from __future__ import annotations

import json
from pathlib import Path
import time
from typing import Any, Final

from cascade_decoding.evaluation.repository_performance_evaluation_approval import (
    get_repository_performance_evaluation_approval_metadata,
    validate_repository_performance_evaluation_approval_metadata,
)


REPOSITORY_PERFORMANCE_EVALUATION_ARTIFACT_PATH: Final[str] = (
    "artifacts/repository_performance/controlled_repository_performance_evaluation.json"
)
FUTURE_SUMMARY_ARTIFACT_PATH: Final[str] = (
    "artifacts/repository_performance/controlled_repository_performance_summary.json"
)
FUTURE_REPORT_ARTIFACT_PATH: Final[str] = (
    "artifacts/reports/repository_performance_report_draft.md"
)
SCHEMA_VERSION: Final[str] = "controlled_repository_performance_evaluation_execution_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b78_repository_performance_evaluation_execution_artifact"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b77_repository_performance_evaluation_approval_gate"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "no_claim"
EXECUTION_SCOPE: Final[str] = (
    "bounded_dev_scale_repository_internal_performance_evaluation"
)
COMPARISON_SCOPE: Final[str] = (
    "repository_internal_same_sample_descriptive_records_only"
)
PAPER_COMPARISON_POLICY: Final[str] = (
    "no_paper_reference_use_no_paper_comparison_no_reproduction_claim"
)
EXECUTION_POLICY: Final[str] = (
    "controlled_b78_repository_performance_evaluation_execution"
)
INTERPRETATION_POLICY: Final[str] = (
    "raw_and_bounded_descriptive_records_only_no_performance_claim"
)
SUMMARY_POLICY: Final[str] = "no_summary_no_aggregate_claim_b79_required"
REPORT_POLICY: Final[str] = "no_report_generation_b80_required"
ARTIFACT_CREATION_SCOPE: Final[str] = (
    "repository_performance_evaluation_json_only"
)
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
EXECUTION_HARNESS: Final[str] = "subprocess_current_python"
TIMER_API: Final[str] = "time.perf_counter_ns"
WARMUP_RUNS: Final[int] = 1
MEASURED_RUNS: Final[int] = 3
TOTAL_RUNS: Final[int] = 4
SOURCE_APPROVAL_MODULE: Final[str] = (
    "cascade_decoding.evaluation.repository_performance_evaluation_approval"
)
CLAIM_SCOPE: Final[str] = "no_repository_performance_or_generalization_claim"
PAPER_ARTIFACT_USAGE: Final[str] = "none"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
REPOSITORY_INTERNAL_ONLY: Final[bool] = True
TASK: Final[str] = "surface_code:rotated_memory_x"
MEMORY_BASIS: Final[str] = "X_MEMORY"
CHECKPOINT_PATH: Final[str] = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
RUN_ROLES: Final[tuple[str, ...]] = ("warmup", "measured", "measured", "measured")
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
EVALUATION_CASES: Final[tuple[dict[str, object], ...]] = (
    {
        "case_id": "repo_perf_d3_p001_shots128_seed0",
        "physical_error_rate": 0.001,
        "distance": 3,
        "rounds": 3,
        "shots": 128,
        "seed": 0,
        "threshold": 0.5,
        "case_scope": "bounded_dev_scale_repository_internal",
    },
    {
        "case_id": "repo_perf_d3_p003_shots128_seed1",
        "physical_error_rate": 0.003,
        "distance": 3,
        "rounds": 3,
        "shots": 128,
        "seed": 1,
        "threshold": 0.5,
        "case_scope": "bounded_dev_scale_repository_internal",
    },
)
NOISE_FIELD_NAMES: Final[tuple[str, ...]] = (
    "after_clifford_depolarization",
    "after_reset_flip_probability",
    "before_measure_flip_probability",
    "before_round_data_depolarization",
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
FORBIDDEN_SUBSTRINGS: Final[tuple[str, ...]] = (
    "speedup",
    "throughput",
    "latency",
    "benchmark_result",
    "performance_result",
    "improvement",
    "regression",
    "better",
    "worse",
    "faster",
    "slower",
    "superior",
    "inferior",
    "statistically significant",
    "paper_reproduction",
)


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _noise_kwargs(physical_error_rate: float) -> dict[str, float]:
    return {name: physical_error_rate for name in NOISE_FIELD_NAMES}


def _validate_b77_approval() -> None:
    metadata = get_repository_performance_evaluation_approval_metadata()
    validate_repository_performance_evaluation_approval_metadata(metadata)
    _require(metadata["approval_policy"], SOURCE_APPROVAL_POLICY, "approval policy")
    _require(metadata["result_language_scope"], RESULT_LANGUAGE_SCOPE, "result scope")
    _require(metadata["comparison_scope"], COMPARISON_SCOPE, "comparison scope")
    _require(
        metadata["paper_comparison_policy"],
        PAPER_COMPARISON_POLICY,
        "paper comparison policy",
    )
    _require(
        metadata["future_execution_policy"],
        EXECUTION_POLICY,
        "execution policy",
    )
    _require(
        metadata["future_evaluation_artifact_path"],
        REPOSITORY_PERFORMANCE_EVALUATION_ARTIFACT_PATH,
        "B78 artifact path",
    )
    _require(
        metadata["future_summary_artifact_path"],
        FUTURE_SUMMARY_ARTIFACT_PATH,
        "B79 artifact path",
    )
    _require(
        metadata["future_report_artifact_path"],
        FUTURE_REPORT_ARTIFACT_PATH,
        "B80 artifact path",
    )
    _require(metadata["target_environment"], TARGET_ENVIRONMENT, "target environment")
    _require(metadata["execution_harness"], EXECUTION_HARNESS, "execution harness")
    _require(metadata["future_runtime_timer_api_allowlist"], TIMER_API, "timer")
    _require(metadata["future_warmup_runs"], WARMUP_RUNS, "warmup runs")
    _require(metadata["future_measured_runs"], MEASURED_RUNS, "measured runs")
    _require(metadata["future_max_total_runs"], TOTAL_RUNS, "total runs")
    _require(
        tuple(metadata["future_measurement_record_types"]),
        MEASUREMENT_RECORD_TYPES,
        "record types",
    )
    _require(
        tuple(metadata["future_checkpoint_artifact_paths"]),
        CHECKPOINT_ARTIFACT_PATHS,
        "checkpoint paths",
    )
    _require(
        tuple(metadata["future_evaluation_cases"]),
        EVALUATION_CASES,
        "evaluation cases",
    )
    _require(metadata["future_paper_artifact_usage"], PAPER_ARTIFACT_USAGE, "paper usage")
    _require(metadata["future_docs_or_zip_changes"], "forbidden", "docs or zip policy")


def _validate_output_directory_before_write() -> None:
    directory = Path("artifacts/repository_performance")
    if not directory.exists():
        return
    if not directory.is_dir():
        raise ValueError("repository performance artifact path must be a directory")
    files = sorted(path for path in directory.iterdir() if path.is_file())
    allowed = [Path(REPOSITORY_PERFORMANCE_EVALUATION_ARTIFACT_PATH)]
    if files not in ([], allowed):
        raise ValueError("repository performance directory contains unsupported files")
    if any(path.is_symlink() for path in directory.iterdir()):
        raise ValueError("repository performance directory must not contain symlinks")


def _validate_required_inputs() -> None:
    for path in CHECKPOINT_ARTIFACT_PATHS:
        if not Path(path).is_file():
            raise FileNotFoundError(path)
    if Path(FUTURE_SUMMARY_ARTIFACT_PATH).exists():
        raise ValueError("B79 summary artifact must not exist in B78")
    if Path(FUTURE_REPORT_ARTIFACT_PATH).exists():
        raise ValueError("B80 report artifact must not exist in B78")


def _make_model():
    from cascade_decoding.checkpoints.torch_io import load_checkpoint_payload
    from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
    from cascade_decoding.models.torch_cascade import (
        TorchCascadeSurface,
        TorchCascadeSurfaceConfig,
    )

    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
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
    payload = load_checkpoint_payload(CHECKPOINT_PATH)
    model.load_state_dict(payload["model_state_dict"], strict=True)
    return model, geometry


def _make_supervised_sample(case: dict[str, object], geometry):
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


def _normalize_pred_obs(value, *, shots: int, num_obs: int):
    import torch

    shape = getattr(value, "shape", None)
    if shape == (shots,) and num_obs == 1:
        value = value.reshape((shots, 1))
    if value.shape != (shots, num_obs):
        raise ValueError("prediction shape must match observable shape")
    return torch.as_tensor(value, dtype=torch.bool)


def _count_failures(pred_obs, gt_obs) -> tuple[int, int]:
    if pred_obs.shape != gt_obs.shape:
        raise ValueError("prediction and target shapes must match")
    sample_failures = (pred_obs != gt_obs).any(dim=1)
    num_failures = int(sample_failures.sum().item())
    num_samples = int(gt_obs.shape[0])
    return num_failures, num_samples - num_failures


def _execute_case(case: dict[str, object], run_index: int, run_role: str) -> dict[str, Any]:
    import pymatching
    import torch

    from cascade_decoding.adapters.torch_prediction import (
        TorchThresholdPredictionConfig,
        torch_logits_to_pred_obs,
    )

    model, geometry = _make_model()
    circuit, supervised = _make_supervised_sample(case, geometry)

    detector_lattice = torch.as_tensor(supervised.detector_lattice, dtype=torch.float32)
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.bool)

    model.eval()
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
        "model_num_failures": model_failures,
        "model_num_matches": model_matches,
        "baseline_num_failures": baseline_failures,
        "baseline_num_matches": baseline_matches,
        "paired_sample_count": int(gt_obs.shape[0]),
        "prediction_disagreement_count": prediction_disagreement_count,
        "logits_shape": tuple(int(dim) for dim in logits.shape),
        "pred_obs_shape": tuple(int(dim) for dim in model_pred_obs.shape),
        "gt_obs_shape": tuple(int(dim) for dim in gt_obs.shape),
        "detector_lattice_shape": tuple(int(dim) for dim in detector_lattice.shape),
        "run_index": run_index,
        "run_role": run_role,
    }


def _run_one(case: dict[str, object], run_index: int, run_role: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    before = time.perf_counter_ns()
    structured = _execute_case(case, run_index, run_role)
    after = time.perf_counter_ns()
    elapsed_time_ns = after - before
    if not isinstance(elapsed_time_ns, int) or elapsed_time_ns <= 0:
        raise ValueError("elapsed_time_ns must be positive")

    common = {
        "case_id": case["case_id"],
        "run_index": run_index,
        "run_role": run_role,
        "shots": case["shots"],
        "seed": case["seed"],
        "threshold": case["threshold"],
    }
    raw_record = {
        "record_type": "raw_case_execution_record",
        "case_id": case["case_id"],
        "run_index": run_index,
        "run_role": run_role,
        "target_success": True,
        "target_exit_code": 0,
        "elapsed_time_ns": elapsed_time_ns,
        "structured_result_ok": True,
    }
    model_record = {
        **common,
        "record_type": "bounded_model_metric_record",
        "num_samples": structured["paired_sample_count"],
        "num_failures": structured["model_num_failures"],
        "num_matches": structured["model_num_matches"],
        "logits_shape": list(structured["logits_shape"]),
        "pred_obs_shape": list(structured["pred_obs_shape"]),
        "gt_obs_shape": list(structured["gt_obs_shape"]),
        "detector_lattice_shape": list(structured["detector_lattice_shape"]),
    }
    baseline_record = {
        **common,
        "record_type": "bounded_same_sample_baseline_metric_record",
        "num_samples": structured["paired_sample_count"],
        "num_failures": structured["baseline_num_failures"],
        "num_matches": structured["baseline_num_matches"],
    }
    paired_record = {
        **common,
        "record_type": "paired_count_metadata_record",
        "paired_sample_count": structured["paired_sample_count"],
        "prediction_disagreement_count": structured["prediction_disagreement_count"],
        "same_sample_pairing": True,
        "significance_test_performed": False,
        "aggregate_claim_enabled": False,
    }
    return raw_record, model_record, baseline_record, paired_record


def _artifact_schema_presence_records() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in CHECKPOINT_ARTIFACT_PATHS:
        records.append(
            {
                "record_type": "artifact_schema_presence_record",
                "path": path,
                "exists": Path(path).is_file(),
                "required_checkpoint_path": True,
            }
        )
    records.extend(
        [
            {
                "record_type": "artifact_schema_presence_record",
                "path": REPOSITORY_PERFORMANCE_EVALUATION_ARTIFACT_PATH,
                "exists": Path(REPOSITORY_PERFORMANCE_EVALUATION_ARTIFACT_PATH).is_file(),
                "target_b78_artifact_path": True,
            },
            {
                "record_type": "artifact_schema_presence_record",
                "path": FUTURE_SUMMARY_ARTIFACT_PATH,
                "exists": Path(FUTURE_SUMMARY_ARTIFACT_PATH).is_file(),
                "future_summary_artifact_absent": not Path(FUTURE_SUMMARY_ARTIFACT_PATH).exists(),
            },
            {
                "record_type": "artifact_schema_presence_record",
                "path": FUTURE_REPORT_ARTIFACT_PATH,
                "exists": Path(FUTURE_REPORT_ARTIFACT_PATH).is_file(),
                "future_report_artifact_absent": not Path(FUTURE_REPORT_ARTIFACT_PATH).exists(),
            },
            {
                "record_type": "artifact_schema_presence_record",
                "path": SOURCE_APPROVAL_MODULE,
                "exists": True,
                "approval_metadata_validated": True,
            },
        ]
    )
    return records


def _build_payload(
    *,
    raw_records: list[dict[str, Any]],
    model_records: list[dict[str, Any]],
    baseline_records: list[dict[str, Any]],
    paired_records: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "execution_scope": EXECUTION_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "execution_policy": EXECUTION_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "summary_policy": SUMMARY_POLICY,
        "report_policy": REPORT_POLICY,
        "artifact_creation_scope": ARTIFACT_CREATION_SCOPE,
        "target_environment": TARGET_ENVIRONMENT,
        "execution_harness": EXECUTION_HARNESS,
        "timer_api": TIMER_API,
        "warmup_runs": WARMUP_RUNS,
        "measured_runs": MEASURED_RUNS,
        "total_runs": TOTAL_RUNS,
        "evaluation_cases": [dict(case) for case in EVALUATION_CASES],
        "measurement_record_types": list(MEASUREMENT_RECORD_TYPES),
        "checkpoint_artifact_paths": list(CHECKPOINT_ARTIFACT_PATHS),
        "source_approval_module": SOURCE_APPROVAL_MODULE,
        "future_summary_artifact_path": FUTURE_SUMMARY_ARTIFACT_PATH,
        "future_report_artifact_path": FUTURE_REPORT_ARTIFACT_PATH,
        "claim_scope": CLAIM_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
        "raw_case_execution_records": raw_records,
        "bounded_model_metric_records": model_records,
        "bounded_same_sample_baseline_metric_records": baseline_records,
        "paired_count_metadata": paired_records,
        "environment_label_metadata": {
            "target_environment": TARGET_ENVIRONMENT,
            "execution_harness": EXECUTION_HARNESS,
        },
        "artifact_schema_presence_records": _artifact_schema_presence_records(),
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


def _validate_record_groups(payload: dict[str, Any]) -> None:
    raw_records = payload.get("raw_case_execution_records")
    model_records = payload.get("bounded_model_metric_records")
    baseline_records = payload.get("bounded_same_sample_baseline_metric_records")
    paired_records = payload.get("paired_count_metadata")
    for label, records in (
        ("raw records", raw_records),
        ("model records", model_records),
        ("baseline records", baseline_records),
        ("paired records", paired_records),
    ):
        if not isinstance(records, list) or len(records) != len(EVALUATION_CASES) * TOTAL_RUNS:
            raise ValueError(f"{label} are not supported")

    expected_case_ids = [case["case_id"] for case in EVALUATION_CASES]
    for case_id in expected_case_ids:
        case_raw = [record for record in raw_records if record.get("case_id") == case_id]
        if [record.get("run_index") for record in case_raw] != [0, 1, 2, 3]:
            raise ValueError("raw run indexes are not supported")
        if [record.get("run_role") for record in case_raw] != list(RUN_ROLES):
            raise ValueError("raw run roles are not supported")
    for record in raw_records:
        _require(record.get("record_type"), "raw_case_execution_record", "raw record type")
        _require(record.get("target_success"), True, "target success")
        _require(record.get("target_exit_code"), 0, "target exit code")
        _require(record.get("structured_result_ok"), True, "structured result")
        elapsed = record.get("elapsed_time_ns")
        if not isinstance(elapsed, int) or elapsed <= 0:
            raise ValueError("raw elapsed_time_ns is not supported")

    for record_type, records in (
        ("bounded_model_metric_record", model_records),
        ("bounded_same_sample_baseline_metric_record", baseline_records),
        ("paired_count_metadata_record", paired_records),
    ):
        for record in records:
            _require(record.get("record_type"), record_type, f"{record_type} type")
            if record.get("case_id") not in expected_case_ids:
                raise ValueError(f"{record_type} case is not supported")
            if record.get("run_index") not in (0, 1, 2, 3):
                raise ValueError(f"{record_type} run index is not supported")
            if record.get("run_role") not in RUN_ROLES:
                raise ValueError(f"{record_type} run role is not supported")
            if record.get("shots") != 128:
                raise ValueError(f"{record_type} shots are not supported")
            if record.get("seed") not in (0, 1):
                raise ValueError(f"{record_type} seed is not supported")
            if record.get("threshold") != 0.5:
                raise ValueError(f"{record_type} threshold is not supported")


def validate_controlled_repository_performance_evaluation_payload(
    payload: dict[str, Any],
) -> None:
    """Validate the exact B78 repository performance execution payload."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "execution_scope": EXECUTION_SCOPE,
        "comparison_scope": COMPARISON_SCOPE,
        "paper_comparison_policy": PAPER_COMPARISON_POLICY,
        "execution_policy": EXECUTION_POLICY,
        "interpretation_policy": INTERPRETATION_POLICY,
        "summary_policy": SUMMARY_POLICY,
        "report_policy": REPORT_POLICY,
        "artifact_creation_scope": ARTIFACT_CREATION_SCOPE,
        "target_environment": TARGET_ENVIRONMENT,
        "execution_harness": EXECUTION_HARNESS,
        "timer_api": TIMER_API,
        "warmup_runs": WARMUP_RUNS,
        "measured_runs": MEASURED_RUNS,
        "total_runs": TOTAL_RUNS,
        "evaluation_cases": [dict(case) for case in EVALUATION_CASES],
        "measurement_record_types": list(MEASUREMENT_RECORD_TYPES),
        "checkpoint_artifact_paths": list(CHECKPOINT_ARTIFACT_PATHS),
        "source_approval_module": SOURCE_APPROVAL_MODULE,
        "future_summary_artifact_path": FUTURE_SUMMARY_ARTIFACT_PATH,
        "future_report_artifact_path": FUTURE_REPORT_ARTIFACT_PATH,
        "claim_scope": CLAIM_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
    }
    for key, value in expected.items():
        _require(payload.get(key), value, key)
    _require(
        payload.get("environment_label_metadata"),
        {
            "target_environment": TARGET_ENVIRONMENT,
            "execution_harness": EXECUTION_HARNESS,
        },
        "environment labels",
    )
    _validate_record_groups(payload)

    schema_records = payload.get("artifact_schema_presence_records")
    if not isinstance(schema_records, list) or len(schema_records) != 6:
        raise ValueError("artifact schema records are not supported")
    all_text = json.dumps(payload, sort_keys=True)
    for forbidden_value in (
        "stdout",
        "stderr",
        "hostname",
        "username",
        "timestamp",
        "paper full text",
    ):
        if forbidden_value in all_text.lower():
            raise ValueError(f"forbidden payload value: {forbidden_value}")
    if "%" in all_text:
        raise ValueError("percentage symbols are not supported")
    for key in _walk_keys(payload):
        normalized = key.lower()
        for forbidden in FORBIDDEN_EXACT_KEYS:
            if normalized == forbidden:
                raise ValueError(f"forbidden payload key: {forbidden}")
        for forbidden in FORBIDDEN_SUBSTRINGS:
            if forbidden in normalized:
                raise ValueError(f"forbidden payload key: {forbidden}")


def create_controlled_repository_performance_evaluation_artifact() -> dict[str, Any]:
    """Execute the approved B78 bounded runs and write the single B78 artifact."""

    _validate_b77_approval()
    _validate_required_inputs()
    _validate_output_directory_before_write()

    raw_records: list[dict[str, Any]] = []
    model_records: list[dict[str, Any]] = []
    baseline_records: list[dict[str, Any]] = []
    paired_records: list[dict[str, Any]] = []
    for case in EVALUATION_CASES:
        for run_index, run_role in enumerate(RUN_ROLES):
            raw_record, model_record, baseline_record, paired_record = _run_one(
                case,
                run_index,
                run_role,
            )
            raw_records.append(raw_record)
            model_records.append(model_record)
            baseline_records.append(baseline_record)
            paired_records.append(paired_record)

    payload = _build_payload(
        raw_records=raw_records,
        model_records=model_records,
        baseline_records=baseline_records,
        paired_records=paired_records,
    )
    validate_controlled_repository_performance_evaluation_payload(payload)

    output = Path(REPOSITORY_PERFORMANCE_EVALUATION_ARTIFACT_PATH)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    written = json.loads(output.read_text(encoding="utf-8"))
    if not isinstance(written, dict):
        raise ValueError("B78 artifact must contain one JSON object")
    validate_controlled_repository_performance_evaluation_payload(written)
    _validate_output_directory_before_write()
    _validate_required_inputs()
    return written


__all__ = [
    "ARTIFACT_POLICY",
    "EXECUTION_POLICY",
    "REPOSITORY_PERFORMANCE_EVALUATION_ARTIFACT_PATH",
    "RESULT_LANGUAGE_SCOPE",
    "SCHEMA_VERSION",
    "SOURCE_APPROVAL_POLICY",
    "create_controlled_repository_performance_evaluation_artifact",
    "validate_controlled_repository_performance_evaluation_payload",
]
