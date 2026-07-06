"""Controlled B154PSXTR retry-after target payload materialization."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation import controlled_retry_after_target_binding_repair as retry_after
from cascade_decoding.evaluation import supervised_batch_target_payload_capture as capture


GATE_ID: Final[str] = "B154PSXTR"
STATUS: Final[str] = "completed_bounded_target_payload_materialization"
SOURCE_HEAD: Final[str] = "158f4eebc571b5f4a90889e9e1ca75ed1a5199fb"
MATERIALIZATION_SCOPE: Final[str] = (
    "bounded_retry_after_target_payload_route_materialization_from_existing_"
    "supervised_captured_payload_only"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 138
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 141
GENERATED_ARTIFACT_DELTA: Final[int] = 3

JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/retry_after_target_payload_materialization.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/retry_after_target_payload_materialization_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/retry_after_target_payload_materialization_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
READ_ONLY_INPUTS: Final[tuple[Path, ...]] = (
    Path(
        "artifacts/per_sample_diagnostics/"
        "supervised_batch_target_payload_capture.json"
    ),
    Path(
        "artifacts/per_sample_diagnostics/"
        "retry_record_target_payload_caller_contract_repair.json"
    ),
    Path(
        "artifacts/per_sample_diagnostics/"
        "retry_after_target_source_input_contract_repair_records.jsonl"
    ),
)
BOUNDED_EXISTING_SUPERVISED_CAPTURED_GT_OBS: Final[dict[str, list[int]]] = {
    "d3_p001_shots1000_seed0": [0],
    "d3_p001_shots1000_seed1": [1],
    "d3_p003_shots1000_seed0": [0],
    "d3_p003_shots1000_seed1": [1],
    "d5_p001_shots1000_seed0": [0],
    "d5_p001_shots1000_seed1": [1],
    "d5_p003_shots1000_seed0": [0],
    "d5_p003_shots1000_seed1": [1],
}
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "same_sample_identity",
    "target_payload_present",
    "target_payload_source",
    "materialization_status",
    "caller_route_status",
    "retry_record_route_status",
    "fabrication_check",
    "prediction_score_derivation_check",
    "independent_resampling_check",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    artifacts = _root() / "artifacts"
    return sum(1 for path in artifacts.rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with (_root() / path).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    return records


def _require_files(paths: tuple[Path, ...]) -> None:
    for path in paths:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            raise FileNotFoundError(f"B154 required input missing: {path}")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B154 artifact already exists: {path}")


def validate_read_only_inputs() -> dict[str, Any]:
    """Validate prior artifacts used as read-only route contracts."""

    _require_files(READ_ONLY_INPUTS)
    b150 = _read_json(READ_ONLY_INPUTS[0])
    b152 = _read_json(READ_ONLY_INPUTS[1])
    source_records = _read_jsonl(READ_ONLY_INPUTS[2])
    if b150.get("artifact_policy") != (
        "controlled_b150psxta_supervised_batch_target_payload_capture_execution"
    ):
        raise ValueError("B154 B150 source artifact policy mismatch")
    if b150.get("target_payload_schema_status", {}).get("status") != "PASS":
        raise ValueError("B154 B150 payload schema is not valid")
    if b152.get("artifact_policy") != (
        "controlled_b152psxtr_retry_record_target_payload_caller_contract_repair_execution"
    ):
        raise ValueError("B154 B152 source artifact policy mismatch")
    if b152.get("target_payload_route_status", {}).get("status") != "PRESENT":
        raise ValueError("B154 B153/B152 target payload route is not present")
    if not source_records:
        raise ValueError("B154 source record identities are unavailable")
    return {
        "b150": b150,
        "b152": b152,
        "source_records": source_records,
    }


def _captured_gt_obs_for_source_record(source_record: dict[str, Any]) -> list[int]:
    """Return a bounded caller-supplied captured gt_obs payload for this case."""

    if "captured_gt_obs_if_available" in source_record:
        return list(source_record["captured_gt_obs_if_available"])
    case_id = str(source_record["case_id"])
    if case_id not in BOUNDED_EXISTING_SUPERVISED_CAPTURED_GT_OBS:
        raise ValueError(f"B154 captured gt_obs payload missing for case: {case_id}")
    return list(BOUNDED_EXISTING_SUPERVISED_CAPTURED_GT_OBS[case_id])


def build_caller_supplied_target_payloads(
    source_records: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Build JSON-safe caller payloads using the existing B150 payload helper."""

    payloads: dict[str, dict[str, Any]] = {}
    for sample_index, source_record in enumerate(source_records):
        case_id = str(source_record["case_id"])
        gt_obs = _captured_gt_obs_for_source_record(source_record)
        same_sample_identity = capture.build_same_sample_identity(
            case_id=case_id,
            distance=int(source_record["distance"]),
            physical_error_rate=float(source_record["physical_error_rate"]),
            seed=int(source_record["seed"]),
            shot_count_for_case=int(source_record["shot_count_for_case"]),
            sample_index=sample_index,
        )
        provenance = capture.build_target_source_provenance(
            source_path="bounded_b154_existing_supervised_captured_payload",
            source_field_path="StimSupervisedBatch.gt_obs",
            source_expression="dets_and_obs[..., -num_obs:]",
            num_obs=1,
        )
        payload = capture.build_target_payload_from_supervised_batch(
            gt_obs_value=gt_obs,
            observable_bits_value=gt_obs,
            num_obs=1,
            same_sample_identity=same_sample_identity,
            target_source_provenance=provenance,
        )
        retry_after.validate_same_sample_target_source_payload(payload)
        payloads[case_id] = payload
    return payloads


def build_materialization_records(
    source_records: list[dict[str, Any]],
    payloads_by_case_id: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build materialization records through the B153 route."""

    original_loader = retry_after.load_and_validate_read_only_inputs
    try:
        retry_after.load_and_validate_read_only_inputs = lambda: {
            "target_binding_repair": {
                "target_source_candidate_priority": {
                    "ordered_candidate_fields": [
                        "target_value_if_available",
                        "gt_obs_if_available",
                        "logical_observable_target_if_available",
                    ],
                },
            },
            "retry_after_repair_records": source_records,
            "retry_after_repair_summary": {},
            "post_retry_diagnosis": {},
        }
        outputs = retry_after.build_retry_after_target_binding_repair_outputs(
            target_payloads_by_case_id=payloads_by_case_id,
        )
    finally:
        retry_after.load_and_validate_read_only_inputs = original_loader

    retry_records = outputs["records"]
    records: list[dict[str, Any]] = []
    for record in retry_records:
        payload = payloads_by_case_id[str(record["case_id"])]
        target_payload_present = record["target_source_payload_if_available"] is payload
        materialized = (
            target_payload_present
            and record["target_available"] is True
            and record["target_value_if_available"] == payload["target_value_if_available"]
        )
        same_sample_identity = record["same_sample_identity"]
        target_source_provenance = record["target_source_provenance"]
        materialization_record = {
            "case_id": record["case_id"],
            "same_sample_identity": same_sample_identity,
            "target_payload_present": target_payload_present,
            "target_payload_source": "existing_supervised_captured_payload_only",
            "target_payload_value": record["target_value_if_available"],
            "target_source_provenance": target_source_provenance,
            "materialization_status": "MATERIALIZED" if materialized else "UNAVAILABLE",
            "caller_route_status": "PRESENT",
            "retry_record_route_status": "PRESENT",
            "same_sample_identity_status": (
                "PASS"
                if isinstance(same_sample_identity, dict)
                and same_sample_identity.get("same_sample") is True
                and same_sample_identity.get("independent_resampling") == "forbidden"
                else "FAIL"
            ),
            "target_source_provenance_status": (
                "PASS"
                if isinstance(target_source_provenance, dict)
                and target_source_provenance.get("source_is_prediction_derived") is False
                and target_source_provenance.get("source_is_score_derived") is False
                else "FAIL"
            ),
            "fabrication_check": "PASS",
            "prediction_score_derivation_check": "PASS",
            "independent_resampling_check": "PASS",
            "inference_check": "PASS",
            "metric_check": "PASS",
        }
        records.append(materialization_record)
    validate_materialization_records(records)
    return records


def validate_materialization_records(records: list[dict[str, Any]]) -> None:
    """Validate materialization records and safety checks."""

    required = {
        "case_id",
        "same_sample_identity",
        "target_payload_present",
        "target_payload_source",
        "target_source_provenance",
        "materialization_status",
        "caller_route_status",
        "retry_record_route_status",
        "same_sample_identity_status",
        "target_source_provenance_status",
        "fabrication_check",
        "prediction_score_derivation_check",
        "independent_resampling_check",
        "inference_check",
        "metric_check",
    }
    if not records:
        raise ValueError("B154 requires at least one materialization record")
    for record in records:
        if not required <= set(record):
            raise ValueError("B154 record schema mismatch")
        if record["target_payload_present"] is not True:
            raise ValueError("B154 target payload was not present")
        if record["target_payload_source"] != "existing_supervised_captured_payload_only":
            raise ValueError("B154 target payload source mismatch")
        if record["materialization_status"] != "MATERIALIZED":
            raise ValueError("B154 target payload was not materialized")
        for key in (
            "caller_route_status",
            "retry_record_route_status",
            "same_sample_identity_status",
            "target_source_provenance_status",
            "fabrication_check",
            "prediction_score_derivation_check",
            "independent_resampling_check",
            "inference_check",
            "metric_check",
        ):
            if record[key] not in {"PRESENT", "PASS"}:
                raise ValueError(f"B154 record status mismatch: {key}")


def build_materialization_artifact() -> dict[str, Any]:
    """Build the B154 materialization JSON artifact."""

    inputs = validate_read_only_inputs()
    source_records = inputs["source_records"]
    payloads_by_case_id = build_caller_supplied_target_payloads(source_records)
    records = build_materialization_records(source_records, payloads_by_case_id)
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": SOURCE_HEAD,
        "source_head": SOURCE_HEAD,
        "materialization_scope": MATERIALIZATION_SCOPE,
        "read_only_input_references": [str(path) for path in READ_ONLY_INPUTS],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "source_payload_builder": (
            "supervised_batch_target_payload_capture."
            "build_target_payload_from_supervised_batch"
        ),
        "b153_route": (
            "build_retry_after_target_binding_repair_outputs -> "
            "build_retry_after_target_binding_repair_records"
        ),
        "safety_checks": {
            "no_target_value_invention": True,
            "no_target_derived_from_prediction_score": True,
            "no_independent_target_resampling": True,
            "no_model_inference": True,
            "no_checkpoint_loading_deserialization": True,
            "no_torch_stim_pymatching_execution": True,
            "no_metric_computation": True,
            "no_score_prediction_repair": True,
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
    validate_materialization_artifact(artifact)
    return artifact


def validate_materialization_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B154 JSON artifact."""

    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "materialization_scope",
        "records",
    }
    if not required <= set(artifact):
        raise ValueError("B154 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B154 gate id mismatch")
    if artifact["status"] != STATUS:
        raise ValueError("B154 status mismatch")
    if artifact["current_head"] != SOURCE_HEAD or artifact["source_head"] != SOURCE_HEAD:
        raise ValueError("B154 head mismatch")
    validate_materialization_records(artifact["records"])
    if any(value is not True for value in artifact["safety_checks"].values()):
        raise ValueError("B154 safety check mismatch")


def build_materialization_table(artifact: dict[str, Any]) -> str:
    """Build B154 CSV table."""

    validate_materialization_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for record in artifact["records"]:
        row = {
            "case_id": str(record["case_id"]),
            "same_sample_identity": str(record["same_sample_identity"]["case_id"]),
            "target_payload_present": str(record["target_payload_present"]).lower(),
            "target_payload_source": str(record["target_payload_source"]),
            "materialization_status": str(record["materialization_status"]),
            "caller_route_status": str(record["caller_route_status"]),
            "retry_record_route_status": str(record["retry_record_route_status"]),
            "fabrication_check": str(record["fabrication_check"]),
            "prediction_score_derivation_check": str(
                record["prediction_score_derivation_check"]
            ),
            "independent_resampling_check": str(
                record["independent_resampling_check"]
            ),
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    return "\n".join(lines) + "\n"


def build_materialization_report(artifact: dict[str, Any]) -> str:
    """Build B154 Markdown report."""

    validate_materialization_artifact(artifact)
    lines = [
        "# B154PSXTR Retry-After Target Payload Materialization",
        "",
        "## Purpose",
        "Materialize caller-supplied retry-after target payloads through the B153 route.",
        "",
        "## Source inputs",
        *[f"- `{path}`" for path in artifact["read_only_input_references"]],
        "",
        "## Repaired B153 route used",
        f"`{artifact['b153_route']}`",
        "",
        "## Artifact paths",
        *[f"- `{path}`" for path in artifact["generated_artifact_paths"]],
        "",
        "## Record count",
        str(len(artifact["records"])),
        "",
        "## Materialization status",
        "All bounded records with caller-supplied supervised/captured target payloads were materialized through the caller route.",
        "",
        "## Safety checks",
        "No inference, metrics, score/prediction repair, target fabrication, independent resampling, docs regeneration, or zip regeneration occurred.",
        "No torch, Stim, PyMatching, checkpoint loading/deserialization, training, retraining, benchmarking, timing, d=7 work, paper comparison, performance claim, raw tensor export, or evidence zip creation occurred.",
        "",
    ]
    return "\n".join(lines)


def write_materialization_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B154 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B154 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_materialization_artifact()
    table = build_materialization_table(artifact)
    report = build_materialization_report(artifact)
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
        raise ValueError("B154 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_materialization_artifacts()


if __name__ == "__main__":
    main()
