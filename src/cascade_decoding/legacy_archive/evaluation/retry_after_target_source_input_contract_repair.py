"""Controlled B148 retry after target-source input-contract repair."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "retry_after_target_source_input_contract_repair_summary_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b148psxtr_retry_after_target_source_input_contract_repair_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b147psxta_retry_after_target_source_input_contract_repair_approval_gate"
)
TASK_ID: Final[str] = "B148PSXTR"
SOURCE_HEAD_USED: Final[str] = "8bbcb097c1c1054702e5107deb459d769f166086"
APPROVAL_HEAD_USED: Final[str] = SOURCE_HEAD_USED
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = RESULT_LANGUAGE_SCOPE
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 128
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 132
GENERATED_ARTIFACT_INVENTORY_DELTA: Final[int] = 4
EXPORT_RECORD_MODE: Final[str] = (
    "per_case_retry_after_target_source_input_contract_repair"
)
RECOMMENDED_NEXT_GATE: Final[str] = (
    "supervised_batch_target_payload_capture_approval"
)
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-124PSXRE"

RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "retry_after_target_source_input_contract_repair_records.jsonl"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "retry_after_target_source_input_contract_repair_summary.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/retry_after_target_source_input_contract_repair_availability_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/retry_after_target_source_input_contract_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    RECORDS_PATH,
    SUMMARY_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "target_available",
    "gt_obs_available",
    "selected_target_field_if_available",
    "target_source_provenance_status",
    "same_sample_identity_status",
    "unavailable_reason_codes",
    "boundary_status",
    "next_action_implication",
)
REQUIRED_RECORD_KEYS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "shot_count_for_case",
    "export_record_mode",
    "target_binding_validation_status",
    "target_available",
    "gt_obs_available",
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
    "selected_target_field_if_available",
    "target_source_provenance",
    "same_sample_identity",
    "unavailable_field_reasons",
    "observed_structural_consistency",
    "repository_internal_only",
    "result_language_scope",
    "pipeline_correctness_only",
    "unavailable_state_is_not_decoder_failure",
    "claim_boundary",
)
FORBIDDEN_RECORD_KEYS: Final[set[str]] = {
    "accuracy",
    "confusion_matrix",
    "failure_fraction",
    "f1",
    "ler",
    "logical_error_rate",
    "model_score",
    "model_score_available",
    "model_score_if_available",
    "pred_obs",
    "prediction",
    "prediction_available",
    "prediction_if_available",
    "precision",
    "recall",
    "score",
    "score_if_available",
    "statistical_significance",
}
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_target_source_availability_as_model_correctness_claim",
    "no_target_materialization_as_model_correctness_claim",
    "no_retry_success_as_model_correctness_claim",
    "no_repair_success_guarantee_beyond_bounded_validation_claim",
    "no_model_accuracy_claim",
    "no_checkpoint_performance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with (_root() / path).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    return records


def _require_files(paths: list[str]) -> None:
    for path in paths:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            raise FileNotFoundError(f"approved B148 input missing: {path}")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B148 artifact already exists: {path}")


def validate_b147_approval() -> dict[str, Any]:
    """Validate B147 approval metadata and return it."""

    from cascade_decoding.evaluation.retry_after_target_source_input_contract_repair_approval import (
        get_retry_after_target_source_input_contract_repair_approval_metadata,
        validate_retry_after_target_source_input_contract_repair_approval_metadata,
    )

    metadata = (
        get_retry_after_target_source_input_contract_repair_approval_metadata()
    )
    validate_retry_after_target_source_input_contract_repair_approval_metadata(
        metadata
    )
    if metadata["future_execution_policy"] != ARTIFACT_POLICY:
        raise ValueError("B147 future execution policy mismatch")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B147 generated artifact path mismatch")
    if metadata["future_output_schema"]["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B147 output schema mismatch")
    if metadata["future_expected_artifact_inventory"] != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B147 artifact inventory mismatch")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B147 approved a forbidden operation")
    return metadata


def load_read_only_inputs(approval: dict[str, Any]) -> dict[str, Any]:
    """Load only approved B147 read-only artifacts."""

    read_only = list(approval["future_read_only_artifact_inputs"])
    static_inputs = list(approval["future_static_metadata_inputs"])
    _require_files(read_only + static_inputs)
    b146 = _read_json(
        Path(
            "artifacts/per_sample_diagnostics/"
            "retry_record_target_source_input_contract_repair.json"
        )
    )
    b144 = _read_json(
        Path("artifacts/per_sample_diagnostics/same_sample_target_source_path.json")
    )
    b142 = _read_json(
        Path("artifacts/per_sample_diagnostics/target_materialization_contract_repair.json")
    )
    b139 = _read_json(
        Path(
            "artifacts/per_sample_diagnostics/"
            "post_retry_target_binding_unavailable_diagnosis.json"
        )
    )
    b137_records = _read_jsonl(
        Path(
            "artifacts/per_sample_diagnostics/"
            "controlled_retry_after_target_binding_repair_records.jsonl"
        )
    )
    b137_summary = _read_json(
        Path(
            "artifacts/per_sample_diagnostics/"
            "controlled_retry_after_target_binding_repair_summary.json"
        )
    )
    b135 = _read_json(
        Path(
            "artifacts/per_sample_diagnostics/"
            "controlled_target_gt_obs_source_binding_repair.json"
        )
    )
    if b146.get("artifact_policy") != (
        "controlled_b146psxta_retry_record_target_source_input_contract_repair_execution"
    ):
        raise ValueError("B146 input contract repair policy mismatch")
    if b146["input_contract_status_after"]["status"] != "PRESENT":
        raise ValueError("B146 repaired input contract is not present")
    if b144["same_sample_identity_policy"]["status"] != "PASS":
        raise ValueError("B144 same-sample policy mismatch")
    if b142["artifact_policy"] != (
        "controlled_b142psxtr_target_materialization_contract_repair"
    ):
        raise ValueError("B142 policy mismatch")
    if b139["artifact_policy"] != (
        "controlled_b139psxdi_post_retry_target_binding_unavailable_diagnosis"
    ):
        raise ValueError("B139 policy mismatch")
    if b137_summary["artifact_policy"] != (
        "controlled_b137psxte_retry_after_target_binding_repair_execution"
    ):
        raise ValueError("B137 policy mismatch")
    if b135["artifact_policy"] != (
        "controlled_b135psxtr_target_gt_obs_source_binding_repair"
    ):
        raise ValueError("B135 policy mismatch")
    return {
        "b146": b146,
        "b144": b144,
        "b142": b142,
        "b139": b139,
        "b137_records": b137_records,
        "b137_summary": b137_summary,
        "b135": b135,
        "read_only_inputs": read_only,
    }


def _provenance_status(record: dict[str, Any]) -> str:
    if record["target_available"] is not True:
        return "UNKNOWN"
    return "PASS" if record.get("target_source_provenance") else "FAIL"


def _same_sample_identity_status(record: dict[str, Any]) -> str:
    if record["target_available"] is not True:
        return "UNKNOWN"
    identity = record.get("same_sample_identity")
    if isinstance(identity, dict) and identity.get("same_sample") is True:
        return "PASS"
    return "FAIL"


def build_retry_records() -> list[dict[str, Any]]:
    """Build B148 retry records without inference, scores, predictions, or metrics."""

    from cascade_decoding.evaluation.controlled_retry_after_target_binding_repair import (
        build_retry_after_target_binding_repair_records,
    )

    source_records = build_retry_after_target_binding_repair_records()
    records: list[dict[str, Any]] = []
    for source_record in source_records:
        unavailable_reasons = source_record.get("unavailable_field_reasons", [])
        if source_record.get("target_available") is False and not unavailable_reasons:
            unavailable_reasons = [
                {
                    "reason_code": "approved_same_sample_target_payload_absent_in_current_inputs",
                    "field": "target_value_if_available",
                    "detail": (
                        "No approved same-sample target payload value is present "
                        "in the current read-only retry source record."
                    ),
                }
            ]
        record = {
            "case_id": source_record["case_id"],
            "distance": source_record["distance"],
            "physical_error_rate": source_record["physical_error_rate"],
            "seed": source_record["seed"],
            "shot_count_for_case": source_record["shot_count_for_case"],
            "export_record_mode": EXPORT_RECORD_MODE,
            "target_binding_validation_status": source_record[
                "target_binding_validation_status"
            ],
            "target_available": source_record["target_available"],
            "gt_obs_available": source_record["gt_obs_available"],
            "target_value_if_available": source_record["target_value_if_available"],
            "gt_obs_if_available": source_record["gt_obs_if_available"],
            "logical_observable_target_if_available": source_record[
                "logical_observable_target_if_available"
            ],
            "selected_target_field_if_available": source_record[
                "selected_target_field_if_available"
            ],
            "target_source_provenance": source_record.get("target_source_provenance"),
            "same_sample_identity": source_record.get("same_sample_identity"),
            "unavailable_field_reasons": unavailable_reasons,
            "observed_structural_consistency": source_record[
                "observed_structural_consistency"
            ],
            "repository_internal_only": True,
            "result_language_scope": RESULT_LANGUAGE_SCOPE,
            "pipeline_correctness_only": True,
            "unavailable_state_is_not_decoder_failure": True,
            "claim_boundary": CLAIM_BOUNDARY,
        }
        records.append(record)
    validate_retry_records(records)
    return records


def validate_retry_records(records: list[dict[str, Any]]) -> None:
    """Validate B148 retry records."""

    if len(records) != 8:
        raise ValueError("B148 record count mismatch")
    required = set(REQUIRED_RECORD_KEYS)
    for record in records:
        if set(record) != required:
            raise ValueError("B148 record schema mismatch")
        if FORBIDDEN_RECORD_KEYS & set(record):
            raise ValueError("B148 introduced score, prediction, or metric fields")
        if record["export_record_mode"] != EXPORT_RECORD_MODE:
            raise ValueError("B148 export mode mismatch")
        if record["target_binding_validation_status"] != "PASS":
            raise ValueError("B148 target binding validation mismatch")
        target_available = record["target_available"]
        gt_obs_available = record["gt_obs_available"]
        target_value = record["target_value_if_available"]
        gt_obs_value = record["gt_obs_if_available"]
        selected = record["selected_target_field_if_available"]
        if target_available is True:
            if target_value is None or selected is None:
                raise ValueError("B148 target availability/value mismatch")
            if not record["target_source_provenance"]:
                raise ValueError("B148 provenance missing with target value")
            if not record["same_sample_identity"]:
                raise ValueError("B148 same-sample identity missing with target value")
        elif target_available is False:
            if target_value is not None or selected is not None:
                raise ValueError("B148 unavailable target carries a value")
            if not record["unavailable_field_reasons"]:
                raise ValueError("B148 unavailable target lacks structured reasons")
        else:
            raise ValueError("B148 target availability must be boolean")
        if gt_obs_available is True and gt_obs_value is None:
            raise ValueError("B148 gt_obs availability/value mismatch")
        if gt_obs_available is False and gt_obs_value is not None:
            raise ValueError("B148 gt_obs unavailable carries value")
        if record["observed_structural_consistency"]["status"] != "PASS":
            raise ValueError("B148 structural consistency mismatch")
        if record["repository_internal_only"] is not True:
            raise ValueError("B148 repository-internal flag mismatch")
        if record["pipeline_correctness_only"] is not True:
            raise ValueError("B148 pipeline flag mismatch")
        if record["unavailable_state_is_not_decoder_failure"] is not True:
            raise ValueError("B148 unavailable-state guard mismatch")
        if record["claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("B148 claim boundary mismatch")


def _count_reason_codes(records: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        for reason in record["unavailable_field_reasons"]:
            code = str(reason.get("reason_code", "unknown"))
            counts[code] = counts.get(code, 0) + 1
    return dict(sorted(counts.items()))


def _count_selected_fields(records: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        field = record["selected_target_field_if_available"]
        key = "none" if field is None else str(field)
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))


def _build_forbidden_actions_preserved() -> dict[str, bool]:
    return {
        "invent_target_values": False,
        "derive_target_from_prediction": False,
        "derive_target_from_model_scores": False,
        "model_inference": False,
        "checkpoint_loading": False,
        "checkpoint_deserialization": False,
        "torch_execution": False,
        "stim_execution": False,
        "pymatching_execution": False,
        "training": False,
        "retraining": False,
        "benchmark_timing_d7": False,
        "metric_computation": False,
        "ler_computation": False,
        "accuracy_computation": False,
        "confusion_metric_computation": False,
        "statistical_significance": False,
        "paper_comparison": False,
        "performance_claim": False,
        "score_prediction_repair": False,
        "raw_tensor_export": False,
        "optional_debug_checkpoint_usage": False,
        "broad_experiment_rerun": False,
    }


def _build_execution_boundary_metadata() -> dict[str, Any]:
    boundary = _build_forbidden_actions_preserved()
    boundary.update(
        {
            "boundary_id": "b148_retry_after_target_source_input_contract_repair_only",
            "allowed_operation": (
                "run_bounded_retry_after_b146_repaired_input_contract"
            ),
            "retry_execution": True,
            "export_materialization": "approved_b148_artifacts_only",
            "claim_boundary": CLAIM_BOUNDARY,
        }
    )
    return boundary


def build_retry_summary(
    records: list[dict[str, Any]],
    approval: dict[str, Any],
    inputs: dict[str, Any],
) -> dict[str, Any]:
    """Build B148 retry summary JSON."""

    validate_retry_records(records)
    target_available_count = sum(1 for record in records if record["target_available"])
    gt_obs_available_count = sum(1 for record in records if record["gt_obs_available"])
    provenance_status = "PASS" if target_available_count else "UNKNOWN"
    identity_status = "PASS" if target_available_count else "UNKNOWN"
    payload_status = "PRESENT" if target_available_count else "MISSING"
    actual_materialized = bool(target_available_count or gt_obs_available_count)
    recommended_next_gate = (
        "bounded_prediction_score_materialization_approval"
        if actual_materialized
        else RECOMMENDED_NEXT_GATE
    )
    summary = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "task_id": TASK_ID,
        "source_head_used": SOURCE_HEAD_USED,
        "approval_head_used": APPROVAL_HEAD_USED,
        "read_only_input_references": approval["future_read_only_artifact_inputs"],
        "retry_execution_status": {
            "status": "completed_with_structured_unavailable_fallback",
            "retry_executed": True,
            "execution_policy": ARTIFACT_POLICY,
            "approval_policy": SOURCE_APPROVAL_POLICY,
            "export_record_mode": EXPORT_RECORD_MODE,
            "record_count": len(records),
            "model_inference_executed": False,
            "checkpoint_loading_executed": False,
            "checkpoint_deserialization_executed": False,
            "torch_stim_pymatching_executed": False,
            "training_or_benchmark_executed": False,
            "metric_computation_executed": False,
            "score_prediction_repair_executed": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "input_contract_status": {
            "status": inputs["b146"]["input_contract_status_after"]["status"],
            "source_artifact": (
                "artifacts/per_sample_diagnostics/"
                "retry_record_target_source_input_contract_repair.json"
            ),
            "record_builder_target_input_fields": inputs["b146"][
                "record_builder_target_input_fields"
            ],
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "same_sample_target_source_policy": {
            "status": inputs["b144"]["same_sample_identity_policy"]["status"],
            "same_sample_required": True,
            "independent_resampling": "forbidden",
            "target_source_not_prediction_derived": True,
            "target_source_not_score_derived": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_source_payload_status": {
            "status": payload_status,
            "approved_payload_present": actual_materialized,
            "payload_values_materialized": actual_materialized,
            "reason_if_missing": (
                "current read-only retry records still do not carry approved "
                "same-sample target payload values"
                if not actual_materialized
                else None
            ),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_source_provenance_status": {
            "status": provenance_status,
            "required_when_target_value_present": True,
            "materialized_target_record_count": target_available_count,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "same_sample_identity_status": {
            "status": identity_status,
            "required_when_target_value_present": True,
            "same_sample_identity_required": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "record_count": len(records),
        "target_available_count": target_available_count,
        "gt_obs_available_count": gt_obs_available_count,
        "target_unavailable_count": len(records) - target_available_count,
        "gt_obs_unavailable_count": len(records) - gt_obs_available_count,
        "selected_target_field_counts": _count_selected_fields(records),
        "unavailable_reason_counts": _count_reason_codes(records),
        "actual_target_values_materialized": actual_materialized,
        "target_value_fabrication_check": {
            "status": "PASS",
            "no_target_value_invented": True,
            "target_not_prediction_derived": True,
            "target_not_score_derived": True,
            "json_safe_values_only": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "forbidden_actions_preserved": _build_forbidden_actions_preserved(),
        "claim_boundaries": {claim: True for claim in CLOSED_CLAIMS},
        "execution_boundary_metadata": _build_execution_boundary_metadata(),
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "recommended_next_gate": recommended_next_gate,
        "required_next_audit": REQUIRED_NEXT_AUDIT,
    }
    validate_retry_summary(summary)
    return summary


def validate_retry_summary(summary: dict[str, Any]) -> None:
    """Validate B148 retry summary JSON."""

    required = {
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "retry_execution_status",
        "input_contract_status",
        "same_sample_target_source_policy",
        "target_source_payload_status",
        "target_source_provenance_status",
        "same_sample_identity_status",
        "record_count",
        "target_available_count",
        "gt_obs_available_count",
        "target_unavailable_count",
        "gt_obs_unavailable_count",
        "selected_target_field_counts",
        "unavailable_reason_counts",
        "actual_target_values_materialized",
        "target_value_fabrication_check",
        "forbidden_actions_preserved",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "recommended_next_gate",
    }
    if not required <= set(summary):
        raise ValueError("B148 summary schema mismatch")
    if summary["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B148 schema version mismatch")
    if summary["artifact_policy"] != ARTIFACT_POLICY:
        raise ValueError("B148 artifact policy mismatch")
    if summary["source_approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("B148 source approval policy mismatch")
    if summary["task_id"] != TASK_ID:
        raise ValueError("B148 task id mismatch")
    if summary["input_contract_status"]["status"] != "PRESENT":
        raise ValueError("B148 input contract status mismatch")
    if summary["same_sample_target_source_policy"]["status"] != "PASS":
        raise ValueError("B148 same-sample policy mismatch")
    if summary["record_count"] != 8:
        raise ValueError("B148 summary record count mismatch")
    if (
        summary["target_available_count"] + summary["target_unavailable_count"]
        != summary["record_count"]
    ):
        raise ValueError("B148 target availability counts mismatch")
    if (
        summary["gt_obs_available_count"] + summary["gt_obs_unavailable_count"]
        != summary["record_count"]
    ):
        raise ValueError("B148 gt_obs availability counts mismatch")
    if summary["target_value_fabrication_check"]["status"] != "PASS":
        raise ValueError("B148 fabrication check mismatch")
    for key, value in summary["forbidden_actions_preserved"].items():
        if value is not False:
            raise ValueError(f"B148 forbidden action opened: {key}")
    for key, value in summary["execution_boundary_metadata"].items():
        if key in {
            "boundary_id",
            "allowed_operation",
            "retry_execution",
            "export_materialization",
            "claim_boundary",
        }:
            continue
        if value is not False:
            raise ValueError(f"B148 execution boundary opened: {key}")
    for claim in CLOSED_CLAIMS:
        if summary["claim_boundaries"].get(claim) is not True:
            raise ValueError(f"B148 closed claim missing: {claim}")
    if summary["generated_artifact_inventory_delta"] != GENERATED_ARTIFACT_INVENTORY_DELTA:
        raise ValueError("B148 artifact delta mismatch")
    if summary["generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B148 generated artifact path mismatch")


def build_availability_table(
    summary: dict[str, Any],
    records: list[dict[str, Any]],
) -> str:
    """Build B148 availability CSV table."""

    validate_retry_summary(summary)
    validate_retry_records(records)
    lines: list[str] = []
    writer = csv.DictWriter(_ListSink(lines), fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for record in records:
        reason_codes = [
            str(reason.get("reason_code", "unknown"))
            for reason in record["unavailable_field_reasons"]
        ]
        writer.writerow(
            {
                "case_id": record["case_id"],
                "target_available": str(record["target_available"]).lower(),
                "gt_obs_available": str(record["gt_obs_available"]).lower(),
                "selected_target_field_if_available": (
                    record["selected_target_field_if_available"] or ""
                ),
                "target_source_provenance_status": _provenance_status(record),
                "same_sample_identity_status": _same_sample_identity_status(record),
                "unavailable_reason_codes": "|".join(reason_codes),
                "boundary_status": CLAIM_BOUNDARY,
                "next_action_implication": summary["recommended_next_gate"],
            }
        )
    table = "".join(lines)
    validate_availability_table(table, summary)
    return table


class _ListSink:
    def __init__(self, lines: list[str]) -> None:
        self._lines = lines

    def write(self, text: str) -> None:
        self._lines.append(text)


def validate_availability_table(text: str, summary: dict[str, Any]) -> None:
    """Validate B148 availability CSV."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0].keys()) != list(CSV_COLUMNS):
        raise ValueError("B148 table column mismatch")
    if len(rows) != summary["record_count"]:
        raise ValueError("B148 table row count mismatch")
    for row in rows:
        if row["target_available"] not in {"true", "false"}:
            raise ValueError("B148 table target availability mismatch")
        if row["gt_obs_available"] not in {"true", "false"}:
            raise ValueError("B148 table gt_obs availability mismatch")
        if row["boundary_status"] != CLAIM_BOUNDARY:
            raise ValueError("B148 table boundary mismatch")
        if row["next_action_implication"] != summary["recommended_next_gate"]:
            raise ValueError("B148 table next action mismatch")


def build_retry_report(summary: dict[str, Any]) -> str:
    """Build B148 descriptive report."""

    validate_retry_summary(summary)
    lines = [
        "# Retry after target-source input-contract repair report",
        "",
        "## Scope",
        "B148 executes only the bounded retry after the B146 input-contract repair.",
        "The output is repository-internal and descriptive-only/no-claim.",
        "",
        "## Read-only inputs",
    ]
    for path in summary["read_only_input_references"]:
        lines.append(f"- {path}")
    lines.extend(
        [
            "",
            "## Repaired input contract status",
            f"Input contract status: {summary['input_contract_status']['status']}.",
            "",
            "## Target payload status",
            f"Target source payload status: {summary['target_source_payload_status']['status']}.",
            f"Actual target values materialized: {str(summary['actual_target_values_materialized']).lower()}.",
            "",
            "## Same-sample provenance validation",
            f"Target source provenance status: {summary['target_source_provenance_status']['status']}.",
            f"Same-sample identity status: {summary['same_sample_identity_status']['status']}.",
            "",
            "## Availability counts",
            f"Record count: {summary['record_count']}.",
            f"Target available count: {summary['target_available_count']}.",
            f"gt_obs available count: {summary['gt_obs_available_count']}.",
            f"Target unavailable count: {summary['target_unavailable_count']}.",
            f"gt_obs unavailable count: {summary['gt_obs_unavailable_count']}.",
            "",
            "## Unavailable reason counts",
        ]
    )
    for reason_code, count in summary["unavailable_reason_counts"].items():
        lines.append(f"- {reason_code}: {count}")
    lines.extend(
        [
            "",
            "## Actual target value materialization result",
            "No target value was invented or derived from predictions or model scores.",
            (
                "Current approved read-only retry inputs still do not carry "
                "same-sample target payload values."
                if not summary["actual_target_values_materialized"]
                else "Approved same-sample target payload values were materialized."
            ),
            "",
            "## Forbidden actions preserved",
            "Model inference, checkpoint loading, torch, Stim, PyMatching, training, retraining, benchmark, timing, metric computation, score/prediction repair, paper comparison, raw tensor export, optional debug checkpoint usage, docs regeneration, and zip regeneration remained closed.",
            "",
            "## Claim boundaries",
            "Unavailable state is not decoder failure or model failure.",
            "Target source availability is not model correctness.",
            "Target materialization is not model correctness.",
            "No LER, accuracy, statistical, speed, or paper claim is made.",
            "",
            "## Recommended next gate",
            f"{summary['recommended_next_gate']}.",
            f"{REQUIRED_NEXT_AUDIT} is required before the next gate.",
        ]
    )
    report = "\n".join(lines) + "\n"
    validate_retry_report(report, summary)
    return report


def validate_retry_report(text: str, summary: dict[str, Any]) -> None:
    """Validate B148 report text."""

    required_sections = (
        "## Scope",
        "## Read-only inputs",
        "## Repaired input contract status",
        "## Target payload status",
        "## Same-sample provenance validation",
        "## Availability counts",
        "## Unavailable reason counts",
        "## Actual target value materialization result",
        "## Forbidden actions preserved",
        "## Claim boundaries",
        "## Recommended next gate",
    )
    for section in required_sections:
        if section not in text:
            raise ValueError(f"B148 report section missing: {section}")
    for phrase in (
        "No target value was invented",
        "Unavailable state is not decoder failure or model failure.",
        summary["recommended_next_gate"],
        REQUIRED_NEXT_AUDIT,
    ):
        if phrase not in text:
            raise ValueError(f"B148 report phrase missing: {phrase}")


def write_retry_after_target_source_input_contract_repair_artifacts() -> dict[str, Any]:
    """Execute B148 bounded retry artifact generation."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B148PSXRE requires pre-generation artifact inventory 128")
    _validate_future_artifacts_absent()
    approval = validate_b147_approval()
    inputs = load_read_only_inputs(approval)
    records = build_retry_records()
    summary = build_retry_summary(records, approval, inputs)
    table = build_availability_table(summary, records)
    report = build_retry_report(summary)
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / RECORDS_PATH).write_text(
        "".join(json.dumps(record, sort_keys=True) + "\n" for record in records),
        encoding="utf-8",
    )
    (root / SUMMARY_PATH).write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(table, encoding="utf-8")
    (root / REPORT_PATH).write_text(report, encoding="utf-8")
    validate_retry_after_target_source_input_contract_repair_generated_files()
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B148PSXRE artifact inventory must be 132")
    return summary


def validate_retry_after_target_source_input_contract_repair_generated_files() -> None:
    """Validate generated B148 artifacts."""

    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        if not (root / path).is_file():
            raise FileNotFoundError(f"B148 generated artifact missing: {path}")
    records = _read_jsonl(RECORDS_PATH)
    validate_retry_records(records)
    summary = _read_json(SUMMARY_PATH)
    validate_retry_summary(summary)
    validate_availability_table((root / TABLE_PATH).read_text(encoding="utf-8"), summary)
    validate_retry_report((root / REPORT_PATH).read_text(encoding="utf-8"), summary)


def main() -> None:
    write_retry_after_target_source_input_contract_repair_artifacts()


if __name__ == "__main__":
    main()


__all__ = [
    "ARTIFACT_POLICY",
    "GENERATED_ARTIFACT_PATHS",
    "SCHEMA_VERSION",
    "build_availability_table",
    "build_retry_records",
    "build_retry_report",
    "build_retry_summary",
    "validate_b147_approval",
    "validate_retry_after_target_source_input_contract_repair_generated_files",
    "validate_retry_records",
    "validate_retry_summary",
    "write_retry_after_target_source_input_contract_repair_artifacts",
]
