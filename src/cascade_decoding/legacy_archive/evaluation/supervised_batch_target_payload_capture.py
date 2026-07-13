"""Controlled B150PSXTA supervised-batch target payload capture execution."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "supervised_batch_target_payload_capture_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b150psxta_supervised_batch_target_payload_capture_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b149psxta_supervised_batch_target_payload_capture_approval_gate"
)
TASK_ID: Final[str] = "B150PSXTA"
SOURCE_HEAD_USED: Final[str] = "afea5f7c8772e09673cd7b8eb74d1f0e1b77f135"
APPROVAL_HEAD_USED: Final[str] = SOURCE_HEAD_USED
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = RESULT_LANGUAGE_SCOPE
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 132
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 135
GENERATED_ARTIFACT_INVENTORY_DELTA: Final[int] = 3
RECOMMENDED_NEXT_GATE: Final[str] = (
    "retry_record_target_payload_caller_contract_repair_approval"
)

CAPTURE_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/supervised_batch_target_payload_capture.json"
)
CAPTURE_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/supervised_batch_target_payload_capture_table.csv"
)
CAPTURE_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/supervised_batch_target_payload_capture_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    CAPTURE_JSON_PATH,
    CAPTURE_TABLE_PATH,
    CAPTURE_REPORT_PATH,
)

READ_ONLY_INPUT_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_summary.json"),
    Path("artifacts/tables/retry_after_target_source_input_contract_repair_availability_table.csv"),
    Path("artifacts/reports/retry_after_target_source_input_contract_repair_report.md"),
    Path("artifacts/per_sample_diagnostics/retry_record_target_source_input_contract_repair.json"),
    Path("artifacts/tables/retry_record_target_source_input_contract_repair_table.csv"),
    Path("artifacts/reports/retry_record_target_source_input_contract_repair_report.md"),
    Path("artifacts/per_sample_diagnostics/same_sample_target_source_path.json"),
    Path("artifacts/tables/same_sample_target_source_path_table.csv"),
    Path("artifacts/reports/same_sample_target_source_path_report.md"),
    Path("artifacts/per_sample_diagnostics/target_materialization_contract_repair.json"),
    Path("artifacts/tables/target_materialization_contract_repair_table.csv"),
    Path("artifacts/reports/target_materialization_contract_repair_report.md"),
    Path("artifacts/per_sample_diagnostics/post_retry_target_binding_unavailable_diagnosis.json"),
    Path("artifacts/tables/post_retry_target_binding_unavailable_diagnosis_table.csv"),
    Path("artifacts/reports/post_retry_target_binding_unavailable_diagnosis_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_summary.json"),
    Path("artifacts/tables/retry_after_target_binding_repair_availability_table.csv"),
    Path("artifacts/reports/retry_after_target_binding_repair_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json"),
    Path("artifacts/tables/target_gt_obs_source_binding_repair_table.csv"),
    Path("artifacts/reports/target_gt_obs_source_binding_repair_report.md"),
)
STATIC_METADATA_INPUTS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/same_sample_target_source_path_approval.py"),
    Path("src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/target_materialization_contract_diagnosis_approval.py"),
    Path("src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py"),
    Path("src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py"),
)
INSPECTED_SOURCE_PATHS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/data/stim_generator.py"),
    Path("src/cascade_decoding/adapters/stim_batch.py"),
    Path("src/cascade_decoding/adapters/stim_supervised.py"),
    Path("src/cascade_decoding/data/decode_batch.py"),
    Path("src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"),
    Path("src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py"),
    Path("src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py"),
    Path("src/cascade_decoding/evaluation/same_sample_target_source_path.py"),
)
MODIFIED_SOURCE_PATHS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py"),
)
TARGET_PAYLOAD_FIELDS: Final[tuple[str, ...]] = (
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
    "dets_and_obs_observable_slice_if_available",
    "selected_target_field_if_available",
    "target_available",
    "gt_obs_available",
    "target_source_provenance",
    "same_sample_identity",
    "num_obs",
    "source_expression",
    "unavailable_reason_if_no_value",
)
ALLOWED_TARGET_FIELDS: Final[tuple[str, ...]] = (
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
    "dets_and_obs_observable_slice_if_available",
)
FORBIDDEN_TARGET_FIELDS: Final[set[str]] = {
    "model_score",
    "model_score_if_available",
    "prediction",
    "prediction_if_available",
    "pred_obs",
    "score",
    "score_if_available",
}
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "component",
    "status",
    "evidence source/path",
    "source field/path",
    "rationale",
    "next action implication",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Read-only inputs",
    "## Inspected source paths",
    "## Modified source paths",
    "## Supervised batch target source findings",
    "## dets_and_obs, num_obs, gt_obs, and logical observable findings",
    "## Target payload schema",
    "## Same-sample identity policy",
    "## Source-to-retry-record payload route status",
    "## Retry record input contract compatibility",
    "## Payload capture result",
    "## Unavailable reason policy",
    "## Forbidden actions preserved",
    "## Claim boundaries",
    "## Recommended next gate",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_target_source_availability_as_model_correctness_claim",
    "no_target_payload_capture_as_model_correctness_claim",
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
FORBIDDEN_CLAIM_PHRASES: Final[tuple[str, ...]] = (
    "model outperforms baseline",
    "baseline outperforms model",
    "paper comparison succeeded",
    "paper reproduction succeeded",
    "reproduces paper",
    "matches paper",
    "performance improved",
    "performance regressed",
    "latency advantage",
    "throughput advantage",
    "lower ler",
    "higher ler",
    "accuracy improved",
    "payload capture proves model correctness",
    "target source proves model correctness",
    "retry proves model correctness",
    "unavailable state proves decoder failure",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    artifacts = _root() / "artifacts"
    if not artifacts.exists():
        return 0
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


def _read_text(path: Path) -> str:
    return (_root() / path).read_text(encoding="utf-8")


def _require_files(paths: tuple[Path, ...]) -> None:
    for path in paths:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            raise FileNotFoundError(f"B150 required input missing: {path}")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B150 artifact already exists: {path}")


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in FORBIDDEN_CLAIM_PHRASES:
        if phrase in lowered:
            raise ValueError(f"forbidden claim language present: {phrase}")


def _json_safe_value(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, float):
        if value != value:
            raise ValueError("B150 payload value cannot be NaN")
        return value
    if isinstance(value, (list, tuple)):
        return [_json_safe_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _json_safe_value(item) for key, item in value.items()}
    raise TypeError("B150 payload value is not JSON-safe")


def validate_b149_approval() -> dict[str, Any]:
    """Validate B149 approval metadata and return it."""

    from cascade_decoding.evaluation.supervised_batch_target_payload_capture_approval import (
        get_supervised_batch_target_payload_capture_approval_metadata,
        validate_supervised_batch_target_payload_capture_approval_metadata,
    )

    metadata = get_supervised_batch_target_payload_capture_approval_metadata()
    validate_supervised_batch_target_payload_capture_approval_metadata(metadata)
    if metadata["future_execution_policy"] != ARTIFACT_POLICY:
        raise ValueError("B149 future execution policy mismatch")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B149 generated artifact path mismatch")
    if metadata["future_output_schema"]["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B149 future output schema mismatch")
    if metadata["future_expected_artifact_inventory"] != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B149 future artifact inventory mismatch")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B149 read-only input mismatch")
    if metadata["future_static_metadata_inputs"] != [
        str(path) for path in STATIC_METADATA_INPUTS
    ]:
        raise ValueError("B149 static metadata input mismatch")
    if metadata["future_source_inspection_scope"] != [
        str(path) for path in INSPECTED_SOURCE_PATHS
    ]:
        raise ValueError("B149 source inspection scope mismatch")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B149 approved a forbidden operation")
    return metadata


def load_read_only_inputs(approval: dict[str, Any]) -> dict[str, Any]:
    """Load B149-approved artifacts without mutating prior results."""

    _require_files(READ_ONLY_INPUT_ARTIFACTS + STATIC_METADATA_INPUTS)
    b148_records = _read_jsonl(
        Path(
            "artifacts/per_sample_diagnostics/"
            "retry_after_target_source_input_contract_repair_records.jsonl"
        )
    )
    b148_summary = _read_json(
        Path(
            "artifacts/per_sample_diagnostics/"
            "retry_after_target_source_input_contract_repair_summary.json"
        )
    )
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
    if b148_summary.get("artifact_policy") != (
        "controlled_b148psxtr_retry_after_target_source_input_contract_repair_execution"
    ):
        raise ValueError("B148 summary policy mismatch")
    if b148_summary.get("record_count") != len(b148_records):
        raise ValueError("B148 record count mismatch")
    if b146.get("artifact_policy") != (
        "controlled_b146psxta_retry_record_target_source_input_contract_repair_execution"
    ):
        raise ValueError("B146 artifact policy mismatch")
    if b146.get("input_contract_status_after", {}).get("status") != "PRESENT":
        raise ValueError("B146 repaired input contract is absent")
    if b144.get("artifact_policy") != (
        "controlled_b144psxta_same_sample_target_source_path_repair_execution"
    ):
        raise ValueError("B144 artifact policy mismatch")
    if b144.get("dets_and_obs_source_status", {}).get("status") != "PRESENT":
        raise ValueError("B144 dets_and_obs source absent")
    if b144.get("num_obs_source_status", {}).get("status") != "PRESENT":
        raise ValueError("B144 num_obs source absent")
    if b144.get("gt_obs_slice_status", {}).get("status") != "PRESENT":
        raise ValueError("B144 gt_obs slice absent")
    if b142.get("artifact_policy") != (
        "controlled_b142psxtr_target_materialization_contract_repair"
    ):
        raise ValueError("B142 artifact policy mismatch")
    if approval["future_expected_artifact_inventory"] != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B149 inventory expectation mismatch")
    return {
        "b148_records": b148_records,
        "b148_summary": b148_summary,
        "b146_input_contract": b146,
        "b144_source_path": b144,
        "b142_materialization_contract": b142,
    }


def inspect_source_paths() -> dict[str, Any]:
    """Inspect source text only; never import Stim/torch/PyMatching modules."""

    _require_files(INSPECTED_SOURCE_PATHS)
    source_text = {str(path): _read_text(path) for path in INSPECTED_SOURCE_PATHS}
    required_markers: dict[str, tuple[str, ...]] = {
        "src/cascade_decoding/data/stim_generator.py": (
            "append_observables=True",
            "num_observables=circuit.num_observables",
            "dets_and_obs=dets_and_obs",
        ),
        "src/cascade_decoding/adapters/stim_batch.py": (
            "def split_dets_and_obs",
            "observable_bits = dets_and_obs[:, num_detectors:]",
            "observable_bits.append(list(row[num_detectors:]))",
            "def observable_bits_to_float_labels",
        ),
        "src/cascade_decoding/adapters/stim_supervised.py": (
            "StimSupervisedBatch",
            "gt_obs: object",
            "gt_obs = observable_bits_to_float_labels(observable_bits)",
            "observable_bits=observable_bits",
        ),
        "src/cascade_decoding/data/decode_batch.py": (
            "gt_obs: Any",
            "num_obs: int",
            "sample_ids",
        ),
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py": (
            "build_same_sample_target_source_payload",
            "select_same_sample_target_materialization",
            "target_source_payload_if_available",
            "same_sample_identity",
        ),
        "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py": (
            "RECORD_BUILDER_TARGET_INPUT_FIELDS",
            "target_source_provenance",
            "same_sample_identity",
        ),
        "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py": (
            "target_source_payload_status",
            "same_sample_identity_status",
            "gt_obs_available",
        ),
        "src/cascade_decoding/evaluation/same_sample_target_source_path.py": (
            "dets_and_obs_source_status",
            "num_obs_source_status",
            "gt_obs_slice_status",
        ),
    }
    for path, markers in required_markers.items():
        for marker in markers:
            if marker not in source_text[path]:
                raise ValueError(f"B150 source marker missing: {path}: {marker}")
    forbidden_import_markers = (
        "import " + "torch",
        "from " + "torch",
        "import " + "stim",
        "import " + "pymatching",
    )
    for path, text in source_text.items():
        if path.startswith("src/cascade_decoding/evaluation/"):
            for marker in forbidden_import_markers:
                if marker in text:
                    raise ValueError(f"B150 inspected evaluation source imports {marker}")
    return {
        "status": "PASS",
        "inspected_source_text_only": True,
        "source_marker_validation": "PASS",
        "canonical_target_source_markers": {
            "dets_and_obs_generation": "append_observables=True",
            "num_obs_source": "circuit.num_observables",
            "observable_slice": "dets_and_obs[:, num_detectors:]",
            "gt_obs_label_source": "observable_bits_to_float_labels(observable_bits)",
            "logical_observable_alias": "StimSupervisedBatch.gt_obs",
            "retry_record_payload_contract": "target_source_payload_if_available",
        },
        "source_lengths": {path: len(text) for path, text in source_text.items()},
        "stim_generator_imported": False,
        "torch_imported": False,
        "pymatching_imported": False,
    }


def build_same_sample_identity(
    *,
    case_id: str,
    distance: int | None,
    physical_error_rate: float | None,
    seed: int | None,
    shot_count_for_case: int | None,
    sample_index: int | None,
) -> dict[str, Any]:
    """Build JSON-safe same-sample identity metadata for future callers."""

    return {
        "case_id": case_id,
        "distance": distance,
        "physical_error_rate": physical_error_rate,
        "seed": seed,
        "shot_count_for_case": shot_count_for_case,
        "sample_index": sample_index,
        "same_sample": True,
        "same_row_observable_slice": True,
        "independent_resampling": "forbidden",
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_target_source_provenance(
    *,
    source_path: str,
    source_field_path: str,
    source_expression: str,
    num_obs: int | None,
) -> dict[str, Any]:
    """Build JSON-safe provenance metadata for future captured targets."""

    return {
        "source_path": source_path,
        "source_field_path": source_field_path,
        "source_expression": source_expression,
        "num_obs": num_obs,
        "source_is_prediction_derived": False,
        "source_is_score_derived": False,
        "source_is_same_sample_observable_payload": True,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_target_payload_from_supervised_batch(
    *,
    gt_obs_value: Any | None,
    observable_bits_value: Any | None,
    num_obs: int | None,
    same_sample_identity: dict[str, Any],
    target_source_provenance: dict[str, Any],
) -> dict[str, Any]:
    """Build a future-callable target payload from existing supervised data."""

    gt_obs = _json_safe_value(gt_obs_value)
    observable_slice = _json_safe_value(observable_bits_value)
    logical_target = gt_obs
    target_value = gt_obs
    selected_field = None
    if target_value is not None:
        selected_field = "gt_obs_if_available"
    elif observable_slice is not None:
        target_value = observable_slice
        gt_obs = observable_slice
        logical_target = observable_slice
        selected_field = "dets_and_obs_observable_slice_if_available"
    payload = {
        "target_value_if_available": target_value,
        "gt_obs_if_available": gt_obs,
        "logical_observable_target_if_available": logical_target,
        "dets_and_obs_observable_slice_if_available": observable_slice,
        "selected_target_field_if_available": selected_field,
        "target_available": target_value is not None,
        "gt_obs_available": gt_obs is not None,
        "target_source_provenance": target_source_provenance,
        "same_sample_identity": same_sample_identity,
        "num_obs": num_obs,
        "source_expression": "dets_and_obs[..., -num_obs:]",
        "unavailable_reason_if_no_value": None,
    }
    if payload["target_available"] is False:
        payload["same_sample_identity"] = None
        payload["target_source_provenance"] = None
        payload["unavailable_reason_if_no_value"] = {
            "reason_code": "no_supervised_batch_target_payload_supplied_to_b150_helper",
            "field": "gt_obs_if_available",
            "detail": (
                "The payload schema can accept same-sample gt_obs values, but "
                "this B150 artifact execution did not receive a supervised batch "
                "object from an approved caller route."
            ),
        }
    validate_target_payload(payload)
    return payload


def validate_target_payload(payload: dict[str, Any]) -> None:
    """Validate the B150 JSON-safe target payload contract."""

    if not set(TARGET_PAYLOAD_FIELDS) <= set(payload):
        raise ValueError("B150 target payload schema mismatch")
    for field in FORBIDDEN_TARGET_FIELDS:
        if field in payload:
            raise ValueError("B150 payload contains forbidden score/prediction field")
    for field in ALLOWED_TARGET_FIELDS:
        _json_safe_value(payload.get(field))
    target_available = payload["target_available"]
    gt_obs_available = payload["gt_obs_available"]
    target_value = payload["target_value_if_available"]
    gt_obs = payload["gt_obs_if_available"]
    selected_field = payload["selected_target_field_if_available"]
    if target_available is not True and target_available is not False:
        raise ValueError("B150 target availability must be boolean")
    if gt_obs_available is not True and gt_obs_available is not False:
        raise ValueError("B150 gt_obs availability must be boolean")
    if target_available is True and target_value is None:
        raise ValueError("B150 target availability/value mismatch")
    if target_available is False and target_value is not None:
        raise ValueError("B150 target availability/value mismatch")
    if gt_obs_available is True and gt_obs is None:
        raise ValueError("B150 gt_obs availability/value mismatch")
    if gt_obs_available is False and gt_obs is not None:
        raise ValueError("B150 gt_obs availability/value mismatch")
    if target_available is True:
        if selected_field not in ALLOWED_TARGET_FIELDS:
            raise ValueError("B150 selected target field is not approved")
        if payload.get(selected_field) is None:
            raise ValueError("B150 selected target field is null")
        provenance = payload.get("target_source_provenance")
        identity = payload.get("same_sample_identity")
        if not isinstance(provenance, dict):
            raise ValueError("B150 provenance missing for available target")
        if provenance.get("source_is_prediction_derived") is not False:
            raise ValueError("B150 target is prediction-derived")
        if provenance.get("source_is_score_derived") is not False:
            raise ValueError("B150 target is score-derived")
        if not isinstance(identity, dict):
            raise ValueError("B150 same-sample identity missing")
        if identity.get("same_sample") is not True:
            raise ValueError("B150 same-sample identity mismatch")
        if identity.get("independent_resampling") != "forbidden":
            raise ValueError("B150 independent resampling mismatch")
    if target_available is False:
        if selected_field is not None:
            raise ValueError("B150 unavailable payload cannot select a target field")
        if not payload.get("unavailable_reason_if_no_value"):
            raise ValueError("B150 unavailable payload reason missing")


def _current_payload_value_status(records: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "record_count": len(records),
        "target_available_count": sum(1 for record in records if record.get("target_available") is True),
        "gt_obs_available_count": sum(1 for record in records if record.get("gt_obs_available") is True),
        "target_unavailable_count": sum(1 for record in records if record.get("target_available") is False),
        "gt_obs_unavailable_count": sum(1 for record in records if record.get("gt_obs_available") is False),
        "records_with_target_source_payload": sum(
            1 for record in records if record.get("target_source_payload_if_available")
        ),
    }


def build_capture_artifact() -> dict[str, Any]:
    """Build the B150 capture artifact without executing data generation."""

    approval = validate_b149_approval()
    inputs = load_read_only_inputs(approval)
    source_inspection = inspect_source_paths()
    retry_value_status = _current_payload_value_status(inputs["b148_records"])
    unavailable_reason = {
        "reason_code": "supervised_batch_payload_not_supplied_to_retry_record_caller",
        "missing_boundary": "caller_route_from_supervised_batch_to_retry_record_payload",
        "detail": (
            "The canonical gt_obs source and retry-record input contract are "
            "present, but the approved read-only B148 records still do not carry "
            "same-sample supervised-batch payload values."
        ),
        "claim_boundary": CLAIM_BOUNDARY,
    }
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "task_id": TASK_ID,
        "source_head_used": SOURCE_HEAD_USED,
        "approval_head_used": APPROVAL_HEAD_USED,
        "read_only_input_references": [str(path) for path in READ_ONLY_INPUT_ARTIFACTS],
        "static_metadata_input_references": [str(path) for path in STATIC_METADATA_INPUTS],
        "capture_execution_status": {
            "status": "COMPLETED_STRUCTURAL_CAPTURE_ENABLEMENT",
            "capture_execution_performed": True,
            "source_text_inspection_only_for_canonical_data_path": True,
            "source_code_modified": True,
            "actual_target_values_materialized_in_this_execution": False,
            "reason_actual_values_not_materialized": unavailable_reason,
            "current_retry_value_status": retry_value_status,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "inspected_source_paths": [str(path) for path in INSPECTED_SOURCE_PATHS],
        "modified_source_paths": [str(path) for path in MODIFIED_SOURCE_PATHS],
        "supervised_batch_target_source_status": {
            "status": "PRESENT",
            "source_path": "src/cascade_decoding/adapters/stim_supervised.py",
            "source_field_path": "StimSupervisedBatch.gt_obs",
            "evidence": "gt_obs = observable_bits_to_float_labels(observable_bits)",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "dets_and_obs_payload_status": {
            "status": "PRESENT",
            "source_path": "src/cascade_decoding/data/stim_generator.py",
            "source_field_path": "StimSampleBatch.dets_and_obs",
            "evidence": "sampler.sample(..., append_observables=True)",
            "imported_or_executed": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "num_obs_payload_status": {
            "status": "PRESENT",
            "source_path": "src/cascade_decoding/data/stim_generator.py",
            "source_field_path": "StimSampleBatch.num_observables / DecodeBatch.num_obs",
            "evidence": "num_observables=circuit.num_observables",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "gt_obs_slice_payload_status": {
            "status": "PRESENT",
            "source_path": "src/cascade_decoding/adapters/stim_batch.py",
            "source_field_path": "observable_bits = dets_and_obs[:, num_detectors:]",
            "source_expression": "dets_and_obs[..., -num_obs:]",
            "conversion": "observable_bits_to_float_labels(observable_bits)",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "logical_observable_target_payload_status": {
            "status": "PRESENT_AS_GT_OBS_ALIAS",
            "source_field_path": "StimSupervisedBatch.gt_obs / DecodeBatch.gt_obs",
            "target_alias": "logical_observable_target_if_available",
            "prediction_or_score_derived": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_payload_schema_status": {
            "status": "PASS",
            "fields": list(TARGET_PAYLOAD_FIELDS),
            "json_safe_values_only": True,
            "prediction_derived_targets_forbidden": True,
            "score_derived_targets_forbidden": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "same_sample_identity_policy": {
            "status": "PASS",
            "same_row_observable_slice_required": True,
            "case_seed_shot_identity_required": True,
            "sample_index_required_when_payload_present": True,
            "independent_resampling": "forbidden",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "source_to_retry_record_payload_route_status": {
            "status": "INCOMPLETE",
            "canonical_source_path_present": True,
            "payload_schema_present": True,
            "retry_record_input_contract_present": True,
            "current_read_only_records_contain_payload": False,
            "remaining_gap": (
                "No approved caller currently passes StimSupervisedBatch.gt_obs "
                "or the dets_and_obs observable slice into the retry-record "
                "target_source_payload input."
            ),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "retry_record_input_contract_compatibility": {
            "status": "PASS",
            "b146_contract_status": "PRESENT",
            "accepted_target_fields": list(ALLOWED_TARGET_FIELDS),
            "payload_can_be_validated_by_b150_schema": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "payload_capture_readiness": {
            "status": "NOT_READY_ROUTE_INCOMPLETE",
            "schema_ready": True,
            "source_ready": True,
            "same_sample_policy_ready": True,
            "caller_route_ready": False,
            "actual_target_values_materialized": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "payload_capture_result": {
            "status": "STRUCTURAL_ONLY",
            "result": "STRUCTURAL_ONLY",
            "target_available_count": 0,
            "gt_obs_available_count": 0,
            "actual_payload_values_captured": False,
            "unavailable_reason": unavailable_reason,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_value_fabrication_check": {
            "status": "PASS",
            "target_values_invented": False,
            "target_derived_from_prediction": False,
            "target_derived_from_score": False,
            "independent_resampling": False,
            "raw_tensor_export": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "unavailable_reason_policy": {
            "status": "PASS",
            "structured_unavailable_reason_required": True,
            "current_unavailable_reason": unavailable_reason,
            "unavailable_state_is_not_decoder_failure": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "forbidden_actions_preserved": {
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
            "independent_target_resampling": False,
            "break_same_sample_identity": False,
            "docs_changes": False,
            "zip_regeneration": False,
        },
        "claim_boundaries": {claim: True for claim in CLOSED_CLAIMS},
        "execution_boundary_metadata": {
            "boundary_id": "b150_supervised_batch_target_payload_capture_execution",
            "allowed_operation": "bounded_static_source_capture_structural_enablement",
            "source_text_inspection_only_for_canonical_data_path": True,
            "actual_supervised_batch_payload_values_materialized": False,
            "score_prediction_repair": False,
            "raw_tensor_export": False,
            "optional_debug_checkpoint_usage": False,
            "broad_experiment_rerun": False,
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
            "paper_comparison": False,
            "performance_claim": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "source_inspection_summary": source_inspection,
        "approval_future_schema": approval["future_output_schema"],
        "recommended_next_gate": RECOMMENDED_NEXT_GATE,
    }
    validate_capture_artifact(artifact)
    return artifact


def validate_capture_artifact(artifact: dict[str, Any]) -> None:
    """Validate B150 JSON artifact schema and boundaries."""

    required = {
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "capture_execution_status",
        "inspected_source_paths",
        "modified_source_paths",
        "supervised_batch_target_source_status",
        "dets_and_obs_payload_status",
        "num_obs_payload_status",
        "gt_obs_slice_payload_status",
        "logical_observable_target_payload_status",
        "target_payload_schema_status",
        "same_sample_identity_policy",
        "source_to_retry_record_payload_route_status",
        "retry_record_input_contract_compatibility",
        "payload_capture_readiness",
        "payload_capture_result",
        "target_value_fabrication_check",
        "unavailable_reason_policy",
        "forbidden_actions_preserved",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "generated_artifact_paths",
        "recommended_next_gate",
    }
    if not required <= set(artifact):
        raise ValueError("B150 artifact schema mismatch")
    if artifact["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B150 schema version mismatch")
    if artifact["artifact_policy"] != ARTIFACT_POLICY:
        raise ValueError("B150 artifact policy mismatch")
    if artifact["source_approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("B150 approval policy mismatch")
    if artifact["task_id"] != TASK_ID:
        raise ValueError("B150 task id mismatch")
    if artifact["source_head_used"] != SOURCE_HEAD_USED:
        raise ValueError("B150 source head mismatch")
    if artifact["read_only_input_references"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B150 read-only input mismatch")
    if artifact["inspected_source_paths"] != [str(path) for path in INSPECTED_SOURCE_PATHS]:
        raise ValueError("B150 inspected source path mismatch")
    if artifact["modified_source_paths"] != [str(path) for path in MODIFIED_SOURCE_PATHS]:
        raise ValueError("B150 modified source path mismatch")
    expected_statuses = {
        "supervised_batch_target_source_status": "PRESENT",
        "dets_and_obs_payload_status": "PRESENT",
        "num_obs_payload_status": "PRESENT",
        "gt_obs_slice_payload_status": "PRESENT",
        "logical_observable_target_payload_status": "PRESENT_AS_GT_OBS_ALIAS",
        "target_payload_schema_status": "PASS",
        "same_sample_identity_policy": "PASS",
        "source_to_retry_record_payload_route_status": "INCOMPLETE",
        "retry_record_input_contract_compatibility": "PASS",
        "payload_capture_readiness": "NOT_READY_ROUTE_INCOMPLETE",
        "payload_capture_result": "STRUCTURAL_ONLY",
        "target_value_fabrication_check": "PASS",
        "unavailable_reason_policy": "PASS",
    }
    for key, expected in expected_statuses.items():
        if artifact[key]["status"] != expected:
            raise ValueError(f"B150 status mismatch: {key}")
    if any(value is not False for value in artifact["forbidden_actions_preserved"].values()):
        raise ValueError("B150 forbidden action was not preserved")
    if any(value is not True for value in artifact["claim_boundaries"].values()):
        raise ValueError("B150 claim boundary mismatch")
    if artifact["generated_artifact_inventory_delta"] != GENERATED_ARTIFACT_INVENTORY_DELTA:
        raise ValueError("B150 artifact inventory delta mismatch")
    if artifact["generated_artifact_paths"] != [str(path) for path in GENERATED_ARTIFACT_PATHS]:
        raise ValueError("B150 generated artifact path mismatch")
    if artifact["recommended_next_gate"] != RECOMMENDED_NEXT_GATE:
        raise ValueError("B150 recommended next gate mismatch")
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))


def build_capture_table(artifact: dict[str, Any]) -> list[dict[str, str]]:
    """Build CSV rows summarizing B150 source/capture state."""

    validate_capture_artifact(artifact)
    return [
        {
            "component": "supervised_batch_target_source",
            "status": artifact["supervised_batch_target_source_status"]["status"],
            "evidence source/path": "src/cascade_decoding/adapters/stim_supervised.py",
            "source field/path": "StimSupervisedBatch.gt_obs",
            "rationale": "gt_obs is derived from observable_bits in existing supervised batch code.",
            "next action implication": "Use this field as the same-sample target payload source when caller route exists.",
        },
        {
            "component": "dets_and_obs_payload",
            "status": artifact["dets_and_obs_payload_status"]["status"],
            "evidence source/path": "src/cascade_decoding/data/stim_generator.py",
            "source field/path": "StimSampleBatch.dets_and_obs",
            "rationale": "Stim samples are configured with appended observable bits.",
            "next action implication": "Observable tail can be sliced using num_obs without creating targets.",
        },
        {
            "component": "gt_obs_slice",
            "status": artifact["gt_obs_slice_payload_status"]["status"],
            "evidence source/path": "src/cascade_decoding/adapters/stim_batch.py",
            "source field/path": "observable_bits = dets_and_obs[:, num_detectors:]",
            "rationale": "Observable tail columns are the canonical gt_obs source.",
            "next action implication": "Preserve same-row identity when routing payload into retry records.",
        },
        {
            "component": "target_payload_schema",
            "status": artifact["target_payload_schema_status"]["status"],
            "evidence source/path": "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py",
            "source field/path": "TARGET_PAYLOAD_FIELDS",
            "rationale": "Schema accepts only gt_obs/logical-observable/observable-slice target fields.",
            "next action implication": "Future caller repair can pass JSON-safe values through this schema.",
        },
        {
            "component": "source_to_retry_record_route",
            "status": artifact["source_to_retry_record_payload_route_status"]["status"],
            "evidence source/path": "B148 read-only records",
            "source field/path": "target_source_payload_if_available",
            "rationale": "Current records still contain no supervised-batch payload values.",
            "next action implication": RECOMMENDED_NEXT_GATE,
        },
    ]


def build_capture_report(artifact: dict[str, Any]) -> str:
    """Build B150 report markdown."""

    validate_capture_artifact(artifact)
    lines = [
        "# B150PSXTA supervised-batch target payload capture",
        "",
        "## Scope",
        "This bounded execution structurally enables same-sample target payload capture from supervised-batch/data-generation paths. It does not run inference, sampling, metrics, training, timing, or checkpoint loading.",
        "",
        "## Read-only inputs",
        *[f"- `{path}`" for path in artifact["read_only_input_references"]],
        "",
        "## Inspected source paths",
        *[f"- `{path}`" for path in artifact["inspected_source_paths"]],
        "",
        "## Modified source paths",
        *[f"- `{path}`" for path in artifact["modified_source_paths"]],
        "",
        "## Supervised batch target source findings",
        "The supervised batch source is present at `StimSupervisedBatch.gt_obs`; it is derived from observable bits in `dets_and_obs_to_supervised_batch`.",
        "",
        "## dets_and_obs, num_obs, gt_obs, and logical observable findings",
        "`dets_and_obs` is generated with appended observables, `num_obs` is carried by the sample contract, and `gt_obs` is the observable tail converted to labels. The logical observable target is treated only as the approved `gt_obs` alias.",
        "",
        "## Target payload schema",
        "The schema accepts `target_value_if_available`, `gt_obs_if_available`, `logical_observable_target_if_available`, and `dets_and_obs_observable_slice_if_available`. Prediction and score fields remain closed.",
        "",
        "## Same-sample identity policy",
        "A captured payload must preserve case, seed, shot-count, and sample identity metadata. Independent resampling is forbidden.",
        "",
        "## Source-to-retry-record payload route status",
        f"Status: `{artifact['source_to_retry_record_payload_route_status']['status']}`. The remaining gap is the caller route from supervised-batch payload to retry-record input.",
        "",
        "## Retry record input contract compatibility",
        "The B146 retry-record input contract is present and compatible with the B150 payload schema.",
        "",
        "## Payload capture result",
        f"Result: `{artifact['payload_capture_result']['status']}`. No target values were fabricated or materialized by this execution.",
        "",
        "## Unavailable reason policy",
        f"Reason code: `{artifact['unavailable_reason_policy']['current_unavailable_reason']['reason_code']}`.",
        "",
        "## Forbidden actions preserved",
        *[
            f"- `{key}`: {value}"
            for key, value in artifact["forbidden_actions_preserved"].items()
        ],
        "",
        "## Claim boundaries",
        *[f"- `{key}`: {value}" for key, value in artifact["claim_boundaries"].items()],
        "",
        "## Recommended next gate",
        f"`{artifact['recommended_next_gate']}`",
        "",
    ]
    report = "\n".join(lines)
    for section in REPORT_SECTIONS:
        if section not in report:
            raise ValueError(f"B150 report section missing: {section}")
    _assert_no_forbidden_claim_language(report)
    return report


def validate_generated_files() -> dict[str, Any]:
    """Validate the generated B150 files."""

    for path in GENERATED_ARTIFACT_PATHS:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            raise FileNotFoundError(f"B150 generated file missing: {path}")
    artifact = _read_json(CAPTURE_JSON_PATH)
    validate_capture_artifact(artifact)
    with (_root() / CAPTURE_TABLE_PATH).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("B150 table is empty")
    if tuple(rows[0].keys()) != CSV_COLUMNS:
        raise ValueError("B150 table columns mismatch")
    report = (_root() / CAPTURE_REPORT_PATH).read_text(encoding="utf-8")
    for section in REPORT_SECTIONS:
        if section not in report:
            raise ValueError(f"B150 report section missing: {section}")
    _assert_no_forbidden_claim_language(report)
    return {
        "artifact": artifact,
        "table_rows": rows,
        "report": report,
    }


def write_supervised_batch_target_payload_capture_artifacts() -> dict[str, Any]:
    """Write exactly the approved B150 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B150 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_capture_artifact()
    rows = build_capture_table(artifact)
    report = build_capture_report(artifact)
    for path in GENERATED_ARTIFACT_PATHS:
        (_root() / path).parent.mkdir(parents=True, exist_ok=True)
    (_root() / CAPTURE_JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (_root() / CAPTURE_TABLE_PATH).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    (_root() / CAPTURE_REPORT_PATH).write_text(report, encoding="utf-8")
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B150 post-generation artifact inventory mismatch")
    return validate_generated_files()


def main() -> None:
    write_supervised_batch_target_payload_capture_artifacts()


__all__ = [
    "ARTIFACT_POLICY",
    "CAPTURE_JSON_PATH",
    "CAPTURE_REPORT_PATH",
    "CAPTURE_TABLE_PATH",
    "SCHEMA_VERSION",
    "build_same_sample_identity",
    "build_target_payload_from_supervised_batch",
    "build_target_source_provenance",
    "validate_capture_artifact",
    "validate_generated_files",
    "validate_target_payload",
    "write_supervised_batch_target_payload_capture_artifacts",
]


if __name__ == "__main__":
    main()
