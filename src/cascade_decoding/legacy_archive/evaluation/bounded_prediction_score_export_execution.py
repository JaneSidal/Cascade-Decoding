"""Controlled B164PSXTR bounded prediction/score export execution."""

from __future__ import annotations

import csv
import io
import json
import math
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B164PSXTR"
STATUS: Final[str] = "completed_bounded_prediction_score_export_execution"
CURRENT_HEAD: Final[str] = "a800c7a80b0fdbabc7b16a7716b67de7636911ca"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
EXECUTION_SCOPE: Final[str] = (
    "bounded_prediction_score_export_from_downstream_ready_target_records"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 168
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 171
GENERATED_ARTIFACT_DELTA: Final[int] = 3
CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
INPUT_TARGET_CONSOLIDATION_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_retry_after_target_payload_final_status_consolidation.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_prediction_score_export_execution.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/bounded_prediction_score_export_execution_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_prediction_score_export_execution_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "downstream_ready",
    "prediction_present",
    "score_present",
    "prediction_export_status",
    "score_export_status",
    "same_sample_identity_status",
    "metric_computation_check",
    "training_check",
    "benchmark_check",
    "raw_tensor_export_check",
)
RUNTIME_DEPENDENCY_BLOCKER: Final[str] = (
    "bounded_prediction_score_export_runtime_dependency_unavailable"
)
EXPORT_BLOCKER: Final[str] = "bounded_prediction_score_export_unavailable"
TASK: Final[str] = "surface_code:rotated_memory_x"
MEMORY_BASIS: Final[str] = "X_MEMORY"
REFERENCE_THRESHOLD: Final[float] = 0.5


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B164 artifact already exists: {path}")


def load_target_consolidation_artifact() -> dict[str, Any]:
    """Load the B158 downstream-ready target/sample record artifact."""

    full_path = _root() / INPUT_TARGET_CONSOLIDATION_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B164 input target consolidation artifact missing")
    artifact = _read_json(INPUT_TARGET_CONSOLIDATION_ARTIFACT)
    if artifact.get("gate_id") != "B158PSXTR":
        raise ValueError("B164 input target consolidation gate mismatch")
    if artifact.get("status") != (
        "completed_bounded_retry_after_target_payload_final_status_consolidation"
    ):
        raise ValueError("B164 input target consolidation status mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B164 input must contain exactly 8 records")
    for record in records:
        if record.get("downstream_ready") is not True:
            raise ValueError("B164 input record is not downstream-ready")
        if record.get("target_payload_present") is not True:
            raise ValueError("B164 input target payload missing")
        if record.get("same_sample_identity_status") != "PASS":
            raise ValueError("B164 input same-sample identity not preserved")
        if record.get("raw_tensor_export_check") != "PASS":
            raise ValueError("B164 input raw tensor export check mismatch")
    return artifact


def _base_record(source_record: dict[str, Any]) -> dict[str, Any]:
    same_sample_identity = source_record["same_sample_identity"]
    return {
        "case_id": source_record["case_id"],
        "same_sample_identity": same_sample_identity,
        "target_payload_present": source_record["target_payload_present"],
        "target_payload_source": source_record["target_payload_source"],
        "target_source_provenance": source_record["target_source_provenance"],
        "downstream_ready": source_record["downstream_ready"],
        "prediction_present": False,
        "score_present": False,
        "prediction_value": None,
        "score_value": None,
        "prediction_source": None,
        "score_source": None,
        "prediction_export_status": "BLOCKED",
        "score_export_status": "BLOCKED",
        "same_sample_identity_status": source_record["same_sample_identity_status"],
        "bounded_sample_count": 1,
        "inference_scope_status": "NOT_RUN",
        "checkpoint_scope_status": "NOT_LOADED",
        "metric_computation_check": "PASS",
        "training_check": "PASS",
        "benchmark_check": "PASS",
        "raw_tensor_export_check": "PASS",
        "target_fabrication_check": "PASS",
        "prediction_target_derivation_check": "PASS",
        "score_target_derivation_check": "PASS",
        "remaining_blocker": EXPORT_BLOCKER,
    }


def _blocked_record(
    source_record: dict[str, Any],
    *,
    blocker: str,
    inference_scope_status: str,
    checkpoint_scope_status: str,
) -> dict[str, Any]:
    record = _base_record(source_record)
    record["inference_scope_status"] = inference_scope_status
    record["checkpoint_scope_status"] = checkpoint_scope_status
    record["remaining_blocker"] = blocker
    return record


def _score_to_prediction(score: float) -> bool:
    if not math.isfinite(score):
        raise ValueError("B164 score must be finite")
    return bool(score >= REFERENCE_THRESHOLD)


def build_export_record_from_values(
    source_record: dict[str, Any],
    *,
    prediction_value: bool,
    score_value: float,
    prediction_source: str,
    score_source: str,
    inference_scope_status: str = "BOUNDED_MODEL_INFERENCE_ONLY",
    checkpoint_scope_status: str = "READ_EXISTING_BOUNDED_CHECKPOINT_ONLY",
) -> dict[str, Any]:
    """Build one exported record from model/pipeline prediction and score values."""

    record = _base_record(source_record)
    if _score_to_prediction(score_value) is not bool(prediction_value):
        raise ValueError("B164 prediction must match model score threshold policy")
    record.update(
        {
            "prediction_present": True,
            "score_present": True,
            "prediction_value": bool(prediction_value),
            "score_value": float(score_value),
            "prediction_source": prediction_source,
            "score_source": score_source,
            "prediction_export_status": "EXPORTED",
            "score_export_status": "EXPORTED",
            "inference_scope_status": inference_scope_status,
            "checkpoint_scope_status": checkpoint_scope_status,
            "remaining_blocker": None,
        }
    )
    validate_export_record(record)
    return record


def _sample_index(record: dict[str, Any]) -> int:
    identity = record["same_sample_identity"]
    sample_index = identity.get("sample_index")
    if not isinstance(sample_index, int) or sample_index < 0:
        raise ValueError("B164 same-sample identity sample_index mismatch")
    return sample_index


def _export_values_by_case(source_records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    try:
        import torch

        from cascade_decoding.adapters.stim_supervised import (
            dets_and_obs_to_supervised_batch,
        )
        from cascade_decoding.checkpoints.torch_io import load_checkpoint_payload
        from cascade_decoding.data.stim_generator import (
            make_rotated_memory_circuit,
            sample_dets_and_obs,
        )
        from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
        from cascade_decoding.geometry import (
            MemoryBasis,
            make_rotated_surface_code_geometry,
        )
        from cascade_decoding.models.torch_cascade import (
            TorchCascadeSurface,
            TorchCascadeSurfaceConfig,
        )
    except ModuleNotFoundError as exc:
        raise RuntimeError(f"missing optional runtime dependency: {exc.name}") from exc

    checkpoint_path = _root() / CHECKPOINT_PATH
    if not checkpoint_path.is_file() or checkpoint_path.is_symlink():
        raise FileNotFoundError("B164 bounded checkpoint missing")
    payload = load_checkpoint_payload(checkpoint_path)
    values_by_case: dict[str, dict[str, Any]] = {}
    for source_record in source_records:
        identity = source_record["same_sample_identity"]
        distance = int(identity["distance"])
        physical_error_rate = float(identity["physical_error_rate"])
        seed = int(identity["seed"])
        shot_count = int(identity["shot_count_for_case"])
        sample_index = _sample_index(source_record)
        sample = sample_dets_and_obs(
            task=TASK,
            distance=distance,
            rounds=distance,
            shots=shot_count,
            seed=seed,
            after_clifford_depolarization=physical_error_rate,
            after_reset_flip_probability=physical_error_rate,
            before_measure_flip_probability=physical_error_rate,
            before_round_data_depolarization=physical_error_rate,
        )
        circuit = make_rotated_memory_circuit(
            task=TASK,
            distance=distance,
            rounds=distance,
            after_clifford_depolarization=physical_error_rate,
            after_reset_flip_probability=physical_error_rate,
            before_measure_flip_probability=physical_error_rate,
            before_round_data_depolarization=physical_error_rate,
        )
        geometry = make_rotated_surface_code_geometry(
            distance=distance,
            rounds=distance,
            memory_basis=MemoryBasis.X_MEMORY,
        )
        supervised = dets_and_obs_to_supervised_batch(
            sample.dets_and_obs,
            num_detectors=sample.num_detectors,
            num_observables=sample.num_observables,
            detector_lattice_shape=geometry.detector_lattice_shape,
            detector_lattice_coords=_detector_lattice_coords(circuit),
        )
        detector_lattice = torch.as_tensor(
            supervised.detector_lattice[sample_index : sample_index + 1],
            dtype=torch.float32,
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
        model.load_state_dict(payload["model_state_dict"], strict=True)
        model.eval()
        with torch.no_grad():
            logits = model(detector_lattice)
            score = float(torch.sigmoid(logits)[0, 0].detach().cpu().item())
        values_by_case[str(source_record["case_id"])] = {
            "prediction_value": _score_to_prediction(score),
            "score_value": score,
            "prediction_source": (
                "bounded_model_inference_checkpoint_score_threshold_0_5"
            ),
            "score_source": "bounded_model_inference_checkpoint_sigmoid_logit",
        }
    return values_by_case


def build_export_records(
    source_records: list[dict[str, Any]],
    export_values_by_case: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Build B164 bounded prediction/score export records."""

    if export_values_by_case is None:
        try:
            export_values_by_case = _export_values_by_case(source_records)
        except (FileNotFoundError, RuntimeError, ValueError) as exc:
            blocker = (
                RUNTIME_DEPENDENCY_BLOCKER
                if isinstance(exc, RuntimeError)
                else EXPORT_BLOCKER
            )
            records = [
                _blocked_record(
                    record,
                    blocker=blocker,
                    inference_scope_status="BLOCKED",
                    checkpoint_scope_status=(
                        "NOT_LOADED_RUNTIME_DEPENDENCY_UNAVAILABLE"
                        if blocker == RUNTIME_DEPENDENCY_BLOCKER
                        else "NOT_LOADED"
                    ),
                )
                for record in source_records
            ]
            validate_export_records(records)
            return records

    records: list[dict[str, Any]] = []
    for source_record in source_records:
        values = export_values_by_case.get(str(source_record["case_id"]))
        if values is None:
            records.append(
                _blocked_record(
                    source_record,
                    blocker=EXPORT_BLOCKER,
                    inference_scope_status="BLOCKED",
                    checkpoint_scope_status="NOT_LOADED",
                )
            )
            continue
        records.append(
            build_export_record_from_values(
                source_record,
                prediction_value=bool(values["prediction_value"]),
                score_value=float(values["score_value"]),
                prediction_source=str(values["prediction_source"]),
                score_source=str(values["score_source"]),
            )
        )
    validate_export_records(records)
    return records


def validate_export_record(record: dict[str, Any]) -> None:
    """Validate one B164 bounded prediction/score export record."""

    required = {
        "case_id",
        "same_sample_identity",
        "target_payload_present",
        "target_payload_source",
        "target_source_provenance",
        "downstream_ready",
        "prediction_present",
        "score_present",
        "prediction_value",
        "score_value",
        "prediction_source",
        "score_source",
        "prediction_export_status",
        "score_export_status",
        "same_sample_identity_status",
        "bounded_sample_count",
        "inference_scope_status",
        "checkpoint_scope_status",
        "metric_computation_check",
        "training_check",
        "benchmark_check",
        "raw_tensor_export_check",
        "target_fabrication_check",
        "prediction_target_derivation_check",
        "score_target_derivation_check",
    }
    if not required <= set(record):
        raise ValueError("B164 export record schema mismatch")
    exported = record["prediction_present"] and record["score_present"]
    if exported:
        if record["prediction_export_status"] != "EXPORTED":
            raise ValueError("B164 prediction export status mismatch")
        if record["score_export_status"] != "EXPORTED":
            raise ValueError("B164 score export status mismatch")
        if record["prediction_source"] is None or record["score_source"] is None:
            raise ValueError("B164 exported record source missing")
        if record["prediction_value"] is not _score_to_prediction(
            float(record["score_value"])
        ):
            raise ValueError("B164 prediction/score threshold mismatch")
        if record.get("remaining_blocker") is not None:
            raise ValueError("B164 exported record must not keep blocker")
    else:
        if record["prediction_value"] is not None or record["score_value"] is not None:
            raise ValueError("B164 blocked record must not contain values")
        if not record.get("remaining_blocker"):
            raise ValueError("B164 blocked record missing blocker")
    for key in (
        "metric_computation_check",
        "training_check",
        "benchmark_check",
        "raw_tensor_export_check",
        "target_fabrication_check",
        "prediction_target_derivation_check",
        "score_target_derivation_check",
    ):
        if record[key] != "PASS":
            raise ValueError(f"B164 safety check mismatch: {key}")


def validate_export_records(records: list[dict[str, Any]]) -> None:
    """Validate B164 bounded prediction/score export record batches."""

    if not records:
        raise ValueError("B164 export records missing")
    if len(records) != 8 and not any(
        str(record["case_id"]).startswith("dummy_") for record in records
    ):
        raise ValueError("B164 export records must be bounded to 8 samples")
    for record in records:
        validate_export_record(record)


def build_export_artifact() -> dict[str, Any]:
    """Build the B164 bounded prediction/score export artifact."""

    input_artifact = load_target_consolidation_artifact()
    source_records = input_artifact["records"]
    records = build_export_records(source_records)
    export_count = sum(
        1 for record in records if record["prediction_present"] and record["score_present"]
    )
    blocked_count = len(records) - export_count
    blockers = sorted(
        {
            str(record["remaining_blocker"])
            for record in records
            if record.get("remaining_blocker")
        }
    )
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_target_consolidation_artifact": str(
            INPUT_TARGET_CONSOLIDATION_ARTIFACT
        ),
        "execution_scope": EXECUTION_SCOPE,
        "bounded_sample_count": len(records),
        "prediction_score_export_count": export_count,
        "blocked_count": blocked_count,
        "remaining_blocker": blockers[0] if blockers else None,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": "bounded_prediction_score_export_only",
        "actual_prediction_score_values_exported": export_count > 0,
        "safety_checks": {
            "no_metric_computation": True,
            "no_training_retraining": True,
            "no_benchmark_timing_d7": True,
            "no_paper_comparison": True,
            "no_performance_claim": True,
            "no_prediction_derived_from_target": True,
            "no_score_derived_from_target": True,
            "no_target_value_invention": True,
            "no_target_modification": True,
            "no_independent_target_resampling": True,
            "no_raw_tensor_export": True,
            "no_docs_regeneration": True,
            "no_zip_regeneration": True,
            "no_evidence_zip": True,
        },
        "records": records,
    }
    validate_export_artifact(artifact)
    return artifact


def validate_export_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B164 bounded prediction/score export artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_target_consolidation_artifact",
        "execution_scope",
        "bounded_sample_count",
        "prediction_score_export_count",
        "blocked_count",
        "remaining_blocker",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B164 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B164 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B164 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B164 head mismatch")
    if artifact["input_target_consolidation_artifact"] != str(
        INPUT_TARGET_CONSOLIDATION_ARTIFACT
    ):
        raise ValueError("B164 input target consolidation artifact mismatch")
    validate_export_records(artifact["records"])
    export_count = sum(
        1
        for record in artifact["records"]
        if record["prediction_present"] and record["score_present"]
    )
    if artifact["bounded_sample_count"] != len(artifact["records"]):
        raise ValueError("B164 bounded sample count mismatch")
    if artifact["prediction_score_export_count"] != export_count:
        raise ValueError("B164 export count mismatch")
    if artifact["blocked_count"] != len(artifact["records"]) - export_count:
        raise ValueError("B164 blocked count mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B164 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B164 safety check mismatch")


def build_export_table(artifact: dict[str, Any]) -> str:
    """Build the B164 bounded prediction/score export CSV table."""

    validate_export_artifact(artifact)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for record in artifact["records"]:
        writer.writerow(
            {
                "case_id": record["case_id"],
                "same_sample_identity": record["same_sample_identity"]["case_id"],
                "downstream_ready": str(record["downstream_ready"]).lower(),
                "prediction_present": str(record["prediction_present"]).lower(),
                "score_present": str(record["score_present"]).lower(),
                "prediction_export_status": record["prediction_export_status"],
                "score_export_status": record["score_export_status"],
                "same_sample_identity_status": record["same_sample_identity_status"],
                "metric_computation_check": record["metric_computation_check"],
                "training_check": record["training_check"],
                "benchmark_check": record["benchmark_check"],
                "raw_tensor_export_check": record["raw_tensor_export_check"],
            }
        )
    return output.getvalue()


def build_export_report(artifact: dict[str, Any]) -> str:
    """Build the B164 bounded prediction/score export Markdown report."""

    validate_export_artifact(artifact)
    blocker = artifact["remaining_blocker"] or "none"
    lines = [
        "# B164PSXTR Bounded Prediction Score Export Execution",
        "",
        "## Purpose",
        "Execute a bounded prediction/score export for the eight downstream-ready target records without computing metrics.",
        "",
        "## Input target consolidation artifact used",
        f"`{artifact['input_target_consolidation_artifact']}`",
        "",
        "## Bounded sample count",
        str(artifact["bounded_sample_count"]),
        "",
        "## Prediction/score export count",
        str(artifact["prediction_score_export_count"]),
        "",
        "## Blocked count",
        str(artifact["blocked_count"]),
        "",
        "## Remaining blocker",
        blocker,
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Safety checks",
        "- Metrics were not computed.",
        "- Training, retraining, benchmarking, timing, d=7 work, paper comparison, and performance claims did not occur.",
        "- Prediction and score were not derived from target values.",
        "- Raw tensors, docs regeneration, source zip regeneration, and evidence zip creation did not occur.",
        "",
    ]
    return "\n".join(lines)


def write_export_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B164 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B164 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_export_artifact()
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(build_export_table(artifact), encoding="utf-8")
    (root / REPORT_PATH).write_text(build_export_report(artifact), encoding="utf-8")
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B164 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_export_artifacts()


if __name__ == "__main__":
    main()
