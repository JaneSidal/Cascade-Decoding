"""Controlled B161PSXTR prediction/score reference availability repair."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B161PSXTR"
STATUS: Final[str] = "completed_prediction_score_reference_availability_repair"
CURRENT_HEAD: Final[str] = "3695cc443993bb76b683600b1449f5008c7e4f08"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
AVAILABILITY_REPAIR_SCOPE: Final[str] = (
    "prediction_score_reference_availability_repair_from_existing_retry_export_records"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 159
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 162
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_METRIC_BUNDLE_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/metric_input_bundle_wiring.json"
)
PREDICTION_SCORE_REFERENCE_SOURCES: Final[tuple[Path, ...]] = (
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_followup_retry_after_source_repair_records.jsonl"
    ),
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_per_sample_score_target_records.jsonl"
    ),
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "prediction_score_reference_availability_repair.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/prediction_score_reference_availability_repair_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/prediction_score_reference_availability_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "prediction_reference_available",
    "score_reference_available",
    "prediction_score_reference_availability_status",
    "metric_inputs_ready_before_availability_repair",
    "metric_inputs_ready_after_availability_repair",
    "metric_blocker_after_availability_repair",
    "prediction_invention_check",
    "score_invention_check",
    "prediction_score_repair_check",
    "metric_computation_check",
    "inference_check",
)
UNAVAILABLE_BLOCKER: Final[str] = "prediction_score_references_unavailable"
PARTIAL_BLOCKER: Final[str] = "prediction_or_score_reference_partially_unavailable"


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in (_root() / path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B161 artifact already exists: {path}")


def _canonical_case_id(case_id: str) -> str:
    if case_id.startswith("per_sample_"):
        return case_id[len("per_sample_") :]
    return case_id


def load_b160_metric_input_bundle_artifact() -> dict[str, Any]:
    """Load and validate the B160 metric input bundle artifact."""

    full_path = _root() / INPUT_METRIC_BUNDLE_ARTIFACT
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError("B161 input metric bundle artifact missing")
    artifact = _read_json(INPUT_METRIC_BUNDLE_ARTIFACT)
    if artifact.get("gate_id") != "B160PSXTR":
        raise ValueError("B161 input gate mismatch")
    if artifact.get("status") != "completed_metric_input_bundle_wiring":
        raise ValueError("B161 input metric bundle status mismatch")
    if artifact.get("actual_metrics_computed") is not False:
        raise ValueError("B161 input must not have computed metrics")
    if artifact.get("metric_ready_count") != 0:
        raise ValueError("B161 input metric-ready count mismatch")
    if artifact.get("metric_blocked_count") != 8:
        raise ValueError("B161 input metric-blocked count mismatch")
    records = artifact.get("records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("B161 input metric bundle record count mismatch")
    for record in records:
        if record.get("target_payload_present") is not True:
            raise ValueError("B161 input target payload missing")
        if record.get("downstream_ready") is not True:
            raise ValueError("B161 input downstream target readiness mismatch")
        if record.get("prediction_reference_status") != "UNAVAILABLE_REFERENCE":
            raise ValueError("B161 input prediction reference status mismatch")
        if record.get("score_reference_status") != "UNAVAILABLE_REFERENCE":
            raise ValueError("B161 input score reference status mismatch")
        if record.get("metric_input_bundle_ready") is not False:
            raise ValueError("B161 input metric bundle unexpectedly ready")
        for key in (
            "fabrication_check",
            "prediction_score_derivation_check",
            "independent_resampling_check",
            "inference_check",
            "checkpoint_check",
            "torch_stim_pymatching_check",
            "metric_computation_check",
            "score_prediction_repair_check",
            "raw_tensor_export_check",
        ):
            if record.get(key) != "PASS":
                raise ValueError(f"B161 input safety check mismatch: {key}")
    return artifact


def load_prediction_score_reference_candidates() -> list[dict[str, Any]]:
    """Load existing prediction/score candidate references without changing them."""

    candidates: list[dict[str, Any]] = []
    for path in PREDICTION_SCORE_REFERENCE_SOURCES:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            continue
        for record in _read_jsonl(path):
            case_id = record.get("case_id")
            if isinstance(case_id, str):
                candidate = dict(record)
                candidate["_reference_source"] = str(path)
                candidate["_canonical_case_id"] = _canonical_case_id(case_id)
                candidates.append(candidate)
    return candidates


def _references_by_case_id(
    candidates: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    by_case_id: dict[str, list[dict[str, Any]]] = {}
    for candidate in candidates:
        by_case_id.setdefault(candidate["_canonical_case_id"], []).append(candidate)
    return by_case_id


def _prediction_available(candidate: dict[str, Any]) -> bool:
    return (
        candidate.get("prediction_available") is True
        or candidate.get("model_prediction_available") is True
    )


def _score_available(candidate: dict[str, Any]) -> bool:
    return (
        candidate.get("model_score_available") is True
        or candidate.get("score_available") is True
    )


def _availability_for_case(
    case_id: str,
    references_by_case: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    candidates = references_by_case.get(case_id, [])
    prediction_sources = [
        candidate["_reference_source"]
        for candidate in candidates
        if _prediction_available(candidate)
    ]
    score_sources = [
        candidate["_reference_source"]
        for candidate in candidates
        if _score_available(candidate)
    ]
    prediction_available = bool(prediction_sources)
    score_available = bool(score_sources)
    return {
        "prediction_reference_available": prediction_available,
        "score_reference_available": score_available,
        "prediction_reference_source": prediction_sources[0] if prediction_sources else None,
        "score_reference_source": score_sources[0] if score_sources else None,
        "candidate_reference_count": len(candidates),
    }


def build_availability_repair_records(
    metric_bundle_records: list[dict[str, Any]],
    reference_candidates: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build B161 availability repair records without inventing references."""

    references_by_case = _references_by_case_id(reference_candidates)
    records: list[dict[str, Any]] = []
    for source_record in metric_bundle_records:
        case_id = source_record["case_id"]
        availability = _availability_for_case(case_id, references_by_case)
        prediction_available = availability["prediction_reference_available"]
        score_available = availability["score_reference_available"]
        metric_ready_after = bool(
            source_record["downstream_ready"] and prediction_available and score_available
        )
        if metric_ready_after:
            availability_status = "AVAILABLE_FROM_EXISTING_REFERENCES"
            blocker_after = None
        elif prediction_available or score_available:
            availability_status = "PARTIALLY_AVAILABLE_EXISTING_REFERENCES"
            blocker_after = PARTIAL_BLOCKER
        else:
            availability_status = "UNAVAILABLE_IN_EXISTING_REFERENCES"
            blocker_after = UNAVAILABLE_BLOCKER
        record = {
            "case_id": case_id,
            "same_sample_identity": source_record["same_sample_identity"],
            "target_payload_present": source_record["target_payload_present"],
            "target_payload_source": source_record["target_payload_source"],
            "target_source_provenance": source_record["target_source_provenance"],
            "downstream_ready": source_record["downstream_ready"],
            "prediction_record_present": source_record["prediction_record_present"],
            "prediction_source": source_record["prediction_source"],
            "prediction_reference_available": prediction_available,
            "score_reference_available": score_available,
            "prediction_reference_source": availability["prediction_reference_source"],
            "score_reference_source": availability["score_reference_source"],
            "prediction_reference_status": (
                "AVAILABLE_REFERENCE" if prediction_available else "UNAVAILABLE_REFERENCE"
            ),
            "score_reference_status": (
                "AVAILABLE_REFERENCE" if score_available else "UNAVAILABLE_REFERENCE"
            ),
            "prediction_score_reference_availability_status": availability_status,
            "metric_inputs_ready_before_availability_repair": source_record[
                "metric_input_bundle_ready"
            ],
            "metric_inputs_ready_after_availability_repair": metric_ready_after,
            "metric_blocker_before_availability_repair": source_record[
                "metric_blocker"
            ],
            "metric_blocker_after_availability_repair": blocker_after,
            "candidate_reference_count": availability["candidate_reference_count"],
            "fabrication_check": source_record["fabrication_check"],
            "prediction_invention_check": "PASS",
            "score_invention_check": "PASS",
            "prediction_score_derivation_check": source_record[
                "prediction_score_derivation_check"
            ],
            "independent_resampling_check": source_record[
                "independent_resampling_check"
            ],
            "prediction_score_repair_check": "PASS",
            "metric_computation_check": "PASS",
            "inference_check": "PASS",
            "checkpoint_check": "PASS",
            "torch_stim_pymatching_check": "PASS",
            "raw_tensor_export_check": "PASS",
        }
        records.append(record)
    validate_availability_repair_records(records)
    return records


def validate_availability_repair_records(records: list[dict[str, Any]]) -> None:
    """Validate B161 prediction/score availability repair records."""

    required = {
        "case_id",
        "same_sample_identity",
        "target_payload_present",
        "target_payload_source",
        "target_source_provenance",
        "downstream_ready",
        "prediction_record_present",
        "prediction_source",
        "prediction_reference_available",
        "score_reference_available",
        "prediction_reference_source",
        "score_reference_source",
        "prediction_reference_status",
        "score_reference_status",
        "prediction_score_reference_availability_status",
        "metric_inputs_ready_before_availability_repair",
        "metric_inputs_ready_after_availability_repair",
        "metric_blocker_before_availability_repair",
        "metric_blocker_after_availability_repair",
        "fabrication_check",
        "prediction_invention_check",
        "score_invention_check",
        "prediction_score_repair_check",
        "metric_computation_check",
        "inference_check",
        "checkpoint_check",
        "torch_stim_pymatching_check",
        "raw_tensor_export_check",
    }
    if not records:
        raise ValueError("B161 records missing")
    for record in records:
        if not required <= set(record):
            raise ValueError("B161 record schema mismatch")
        if record["target_payload_present"] is not True:
            raise ValueError("B161 target payload missing")
        if record["downstream_ready"] is not True:
            raise ValueError("B161 downstream target readiness mismatch")
        if record["metric_inputs_ready_before_availability_repair"] is not False:
            raise ValueError("B161 before readiness mismatch")
        if record["prediction_reference_available"] and (
            record["prediction_reference_source"] is None
        ):
            raise ValueError("B161 prediction source missing for available reference")
        if record["score_reference_available"] and (
            record["score_reference_source"] is None
        ):
            raise ValueError("B161 score source missing for available reference")
        expected_ready = bool(
            record["prediction_reference_available"]
            and record["score_reference_available"]
        )
        if record["metric_inputs_ready_after_availability_repair"] is not expected_ready:
            raise ValueError("B161 after readiness mismatch")
        if expected_ready:
            if record["metric_blocker_after_availability_repair"] is not None:
                raise ValueError("B161 ready record must not keep blocker")
            if record["prediction_score_reference_availability_status"] != (
                "AVAILABLE_FROM_EXISTING_REFERENCES"
            ):
                raise ValueError("B161 ready availability status mismatch")
        else:
            if not record["metric_blocker_after_availability_repair"]:
                raise ValueError("B161 blocked record missing blocker")
        for key in (
            "fabrication_check",
            "prediction_invention_check",
            "score_invention_check",
            "prediction_score_repair_check",
            "metric_computation_check",
            "inference_check",
            "checkpoint_check",
            "torch_stim_pymatching_check",
            "raw_tensor_export_check",
        ):
            if record[key] != "PASS":
                raise ValueError(f"B161 record check mismatch: {key}")


def build_availability_repair_artifact() -> dict[str, Any]:
    """Build the B161 prediction/score availability repair JSON artifact."""

    metric_bundle = load_b160_metric_input_bundle_artifact()
    candidates = load_prediction_score_reference_candidates()
    records = build_availability_repair_records(metric_bundle["records"], candidates)
    metric_ready_count_before = metric_bundle["metric_ready_count"]
    metric_blocked_count_before = metric_bundle["metric_blocked_count"]
    metric_ready_count_after = sum(
        1 for record in records if record["metric_inputs_ready_after_availability_repair"]
    )
    metric_blocked_count_after = len(records) - metric_ready_count_after
    availability_repaired_count = sum(
        1
        for record in records
        if record["prediction_score_reference_availability_status"]
        == "AVAILABLE_FROM_EXISTING_REFERENCES"
    )
    remaining_blocker = (
        None if metric_blocked_count_after == 0 else UNAVAILABLE_BLOCKER
    )
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_metric_bundle_artifact": str(INPUT_METRIC_BUNDLE_ARTIFACT),
        "prediction_score_reference_sources": [
            str(path) for path in PREDICTION_SCORE_REFERENCE_SOURCES
        ],
        "availability_repair_scope": AVAILABILITY_REPAIR_SCOPE,
        "metric_ready_count_before": metric_ready_count_before,
        "metric_ready_count_after": metric_ready_count_after,
        "metric_blocked_count_before": metric_blocked_count_before,
        "metric_blocked_count_after": metric_blocked_count_after,
        "availability_repaired_count": availability_repaired_count,
        "remaining_blocker": remaining_blocker,
        "candidate_reference_count": len(candidates),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "availability_repair_call_chain": (
            "B160 metric input bundle JSON -> existing prediction/score "
            "reference sources -> B161 availability repair builder -> "
            "prediction/score availability repair records"
        ),
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": (
            "prediction_score_reference_availability_repair_only"
        ),
        "safety_checks": {
            "no_prediction_invention": True,
            "no_score_invention": True,
            "no_prediction_repair": True,
            "no_score_repair": True,
            "no_target_value_invention": True,
            "no_target_derived_from_prediction_score": True,
            "no_independent_target_resampling": True,
            "no_model_inference": True,
            "no_checkpoint_loading_deserialization": True,
            "no_torch_stim_pymatching_execution": True,
            "no_metric_computation": True,
            "no_training_retraining_benchmark_timing_d7": True,
            "no_paper_comparison": True,
            "no_performance_claim": True,
            "no_raw_tensor_export": True,
            "no_docs_regeneration": True,
            "no_zip_regeneration": True,
            "no_evidence_zip": True,
        },
        "records": records,
    }
    validate_availability_repair_artifact(artifact)
    return artifact


def validate_availability_repair_artifact(artifact: dict[str, Any]) -> None:
    """Validate B161 availability repair artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_metric_bundle_artifact",
        "prediction_score_reference_sources",
        "availability_repair_scope",
        "metric_ready_count_before",
        "metric_ready_count_after",
        "metric_blocked_count_before",
        "metric_blocked_count_after",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B161 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B161 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B161 status mismatch")
    if artifact["current_head"] != CURRENT_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B161 head mismatch")
    if artifact["input_metric_bundle_artifact"] != str(INPUT_METRIC_BUNDLE_ARTIFACT):
        raise ValueError("B161 input artifact mismatch")
    validate_availability_repair_records(artifact["records"])
    after_ready = sum(
        1
        for record in artifact["records"]
        if record["metric_inputs_ready_after_availability_repair"]
    )
    if artifact["metric_ready_count_after"] != after_ready:
        raise ValueError("B161 metric-ready count mismatch")
    if artifact["metric_blocked_count_after"] != len(artifact["records"]) - after_ready:
        raise ValueError("B161 metric-blocked count mismatch")
    if artifact["actual_metrics_computed"] is not False:
        raise ValueError("B161 metric computation status mismatch")
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B161 safety check mismatch")


def build_availability_repair_table(artifact: dict[str, Any]) -> str:
    """Build B161 CSV table."""

    validate_availability_repair_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for record in artifact["records"]:
        row = {
            "case_id": str(record["case_id"]),
            "same_sample_identity": str(record["same_sample_identity"]["case_id"]),
            "prediction_reference_available": str(
                record["prediction_reference_available"]
            ).lower(),
            "score_reference_available": str(
                record["score_reference_available"]
            ).lower(),
            "prediction_score_reference_availability_status": str(
                record["prediction_score_reference_availability_status"]
            ),
            "metric_inputs_ready_before_availability_repair": str(
                record["metric_inputs_ready_before_availability_repair"]
            ).lower(),
            "metric_inputs_ready_after_availability_repair": str(
                record["metric_inputs_ready_after_availability_repair"]
            ).lower(),
            "metric_blocker_after_availability_repair": str(
                record["metric_blocker_after_availability_repair"]
            ),
            "prediction_invention_check": str(record["prediction_invention_check"]),
            "score_invention_check": str(record["score_invention_check"]),
            "prediction_score_repair_check": str(
                record["prediction_score_repair_check"]
            ),
            "metric_computation_check": str(record["metric_computation_check"]),
            "inference_check": str(record["inference_check"]),
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    return "\n".join(lines) + "\n"


def build_availability_repair_report(artifact: dict[str, Any]) -> str:
    """Build B161 Markdown report."""

    validate_availability_repair_artifact(artifact)
    blocker = artifact["remaining_blocker"] or "none"
    lines = [
        "# B161PSXTR Prediction Score Reference Availability Repair",
        "",
        "## Purpose",
        "Repair prediction/score reference availability from existing retry/export records without creating or repairing prediction or score values.",
        "",
        "## B160 input artifact used",
        f"`{artifact['input_metric_bundle_artifact']}`",
        "",
        "## Prediction/score reference source candidates inspected",
        *[f"- `{path}`" for path in artifact["prediction_score_reference_sources"]],
        "",
        "## Availability repaired count",
        str(artifact["availability_repaired_count"]),
        "",
        "## Metric-ready count before",
        str(artifact["metric_ready_count_before"]),
        "",
        "## Metric-ready count after",
        str(artifact["metric_ready_count_after"]),
        "",
        "## Metric-blocked count before",
        str(artifact["metric_blocked_count_before"]),
        "",
        "## Metric-blocked count after",
        str(artifact["metric_blocked_count_after"]),
        "",
        "## Remaining blocker",
        blocker,
        "",
        "## Generated artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Safety checks",
        "No predictions or scores were invented, no predictions or scores were repaired, no metrics were computed, no model inference/checkpoint/torch/Stim/PyMatching occurred, and no docs/zip/evidence zip was generated.",
        "No target values were invented, no independent target resampling occurred, no raw tensor export occurred, and no paper comparison or performance claim occurred.",
        "",
    ]
    return "\n".join(lines)


def write_availability_repair_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B161 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B161 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_availability_repair_artifact()
    table = build_availability_repair_table(artifact)
    report = build_availability_repair_report(artifact)
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(table, encoding="utf-8")
    (root / REPORT_PATH).write_text(report, encoding="utf-8")
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B161 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_availability_repair_artifacts()


if __name__ == "__main__":
    main()
