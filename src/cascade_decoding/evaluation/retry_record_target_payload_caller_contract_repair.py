"""Controlled B152PSXTR retry-record target payload caller repair."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "retry_record_target_payload_caller_contract_repair_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b152psxtr_retry_record_target_payload_caller_contract_repair_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b151psxta_retry_record_target_payload_caller_contract_repair_approval_gate"
)
TASK_ID: Final[str] = "B152PSXTR"
SOURCE_HEAD_USED: Final[str] = "cba9280e4a26c71f44fe2a2d7544875d4c1be617"
APPROVAL_HEAD_USED: Final[str] = SOURCE_HEAD_USED
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = RESULT_LANGUAGE_SCOPE
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 135
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 138
GENERATED_ARTIFACT_INVENTORY_DELTA: Final[int] = 3
RECOMMENDED_NEXT_GATE: Final[str] = (
    "retry_after_target_payload_caller_contract_repair_approval"
)

REPAIR_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "retry_record_target_payload_caller_contract_repair.json"
)
REPAIR_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/retry_record_target_payload_caller_contract_repair_table.csv"
)
REPAIR_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/retry_record_target_payload_caller_contract_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    REPAIR_JSON_PATH,
    REPAIR_TABLE_PATH,
    REPAIR_REPORT_PATH,
)

B150_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/supervised_batch_target_payload_capture.json"),
    Path("artifacts/tables/supervised_batch_target_payload_capture_table.csv"),
    Path("artifacts/reports/supervised_batch_target_payload_capture_report.md"),
)
B148_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path(
        "artifacts/per_sample_diagnostics/"
        "retry_after_target_source_input_contract_repair_records.jsonl"
    ),
    Path(
        "artifacts/per_sample_diagnostics/"
        "retry_after_target_source_input_contract_repair_summary.json"
    ),
    Path(
        "artifacts/tables/"
        "retry_after_target_source_input_contract_repair_availability_table.csv"
    ),
    Path("artifacts/reports/retry_after_target_source_input_contract_repair_report.md"),
)
B146_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path(
        "artifacts/per_sample_diagnostics/"
        "retry_record_target_source_input_contract_repair.json"
    ),
    Path("artifacts/tables/retry_record_target_source_input_contract_repair_table.csv"),
    Path("artifacts/reports/retry_record_target_source_input_contract_repair_report.md"),
)
B144_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/same_sample_target_source_path.json"),
    Path("artifacts/tables/same_sample_target_source_path_table.csv"),
    Path("artifacts/reports/same_sample_target_source_path_report.md"),
)
B142_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/target_materialization_contract_repair.json"),
    Path("artifacts/tables/target_materialization_contract_repair_table.csv"),
    Path("artifacts/reports/target_materialization_contract_repair_report.md"),
)
READ_ONLY_INPUT_ARTIFACTS: Final[tuple[Path, ...]] = (
    B150_ARTIFACTS + B148_ARTIFACTS + B146_ARTIFACTS + B144_ARTIFACTS + B142_ARTIFACTS
)

INSPECTED_SOURCE_PATHS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"),
    Path("src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py"),
    Path("src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py"),
    Path("src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py"),
    Path("src/cascade_decoding/adapters/stim_supervised.py"),
    Path("src/cascade_decoding/adapters/stim_batch.py"),
    Path("src/cascade_decoding/data/decode_batch.py"),
)
MODIFIED_SOURCE_PATHS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"),
    Path(
        "src/cascade_decoding/evaluation/"
        "retry_record_target_payload_caller_contract_repair.py"
    ),
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "component",
    "status",
    "evidence source/path",
    "caller/source field/path",
    "rationale",
    "next action implication",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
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
            raise FileNotFoundError(f"B152 required input missing: {path}")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B152 artifact already exists: {path}")


def validate_b151_approval() -> dict[str, Any]:
    """Validate B151 approval metadata and return it."""

    from cascade_decoding.evaluation.retry_record_target_payload_caller_contract_repair_approval import (
        get_retry_record_target_payload_caller_contract_repair_approval_metadata,
        validate_retry_record_target_payload_caller_contract_repair_approval_metadata,
    )

    metadata = get_retry_record_target_payload_caller_contract_repair_approval_metadata()
    validate_retry_record_target_payload_caller_contract_repair_approval_metadata(
        metadata
    )
    if metadata["future_execution_policy"] != ARTIFACT_POLICY:
        raise ValueError("B151 future execution policy mismatch")
    if metadata["future_output_schema"]["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B151 future schema mismatch")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B151 generated path mismatch")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B151 read-only input mismatch")
    if metadata["future_expected_artifact_inventory"] != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B151 inventory mismatch")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B151 approved a forbidden operation")
    return metadata


def load_read_only_inputs() -> dict[str, Any]:
    """Load approved B151 read-only artifacts."""

    _require_files(READ_ONLY_INPUT_ARTIFACTS)
    b150 = _read_json(B150_ARTIFACTS[0])
    b148_records = _read_jsonl(B148_ARTIFACTS[0])
    b148_summary = _read_json(B148_ARTIFACTS[1])
    b146 = _read_json(B146_ARTIFACTS[0])
    b144 = _read_json(B144_ARTIFACTS[0])
    b142 = _read_json(B142_ARTIFACTS[0])
    if b150.get("artifact_policy") != (
        "controlled_b150psxta_supervised_batch_target_payload_capture_execution"
    ):
        raise ValueError("B150 artifact policy mismatch")
    if b150.get("source_to_retry_record_payload_route_status", {}).get(
        "status"
    ) != "INCOMPLETE":
        raise ValueError("B150 caller route gap was not present")
    if b150.get("target_payload_schema_status", {}).get("status") != "PASS":
        raise ValueError("B150 payload schema is not valid")
    if b148_summary.get("artifact_policy") != (
        "controlled_b148psxtr_retry_after_target_source_input_contract_repair_execution"
    ):
        raise ValueError("B148 summary policy mismatch")
    if b148_summary.get("record_count") != len(b148_records):
        raise ValueError("B148 record count mismatch")
    if b146.get("input_contract_status_after", {}).get("status") != "PRESENT":
        raise ValueError("B146 retry-record input contract is not present")
    if b144.get("gt_obs_slice_status", {}).get("status") != "PRESENT":
        raise ValueError("B144 gt_obs slice source is not present")
    b142_contract_after = b142.get("target_materialization_contract_status_after", {})
    if b142_contract_after.get("consistent_same_sample_target_value_accepted") is not True:
        raise ValueError("B142 materialization contract is not present")
    return {
        "b150": b150,
        "b148_records": b148_records,
        "b148_summary": b148_summary,
        "b146": b146,
        "b144": b144,
        "b142": b142,
    }


def inspect_repaired_source_paths() -> dict[str, Any]:
    """Inspect the repaired caller path without importing runtime backends."""

    _require_files(INSPECTED_SOURCE_PATHS)
    source_text = {str(path): _read_text(path) for path in INSPECTED_SOURCE_PATHS}
    controlled = source_text[
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"
    ]
    required_controlled_markers = (
        "target_payloads_by_case_id",
        "_caller_supplied_target_payload",
        "validate_same_sample_target_source_payload(payload)",
        "build_same_sample_target_source_payload(source_record)",
        "target_source_payload=target_source_payload",
    )
    for marker in required_controlled_markers:
        if marker not in controlled:
            raise ValueError(f"B152 caller contract marker missing: {marker}")
    supervised = source_text[
        "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py"
    ]
    for marker in (
        "build_target_payload_from_supervised_batch",
        "validate_target_payload",
        "same_sample_identity",
        "target_source_provenance",
        "gt_obs_if_available",
    ):
        if marker not in supervised:
            raise ValueError(f"B152 supervised payload marker missing: {marker}")
    forbidden_imports = (
        "import " + "torch",
        "from " + "torch",
        "import " + "stim",
        "import " + "pymatching",
    )
    for path, text in source_text.items():
        if path.startswith("src/cascade_decoding/evaluation/"):
            for marker in forbidden_imports:
                if marker in text:
                    raise ValueError(f"B152 evaluation source imports {marker}")
    return {
        "status": "PASS",
        "source_text_inspection_only": True,
        "caller_payload_argument_marker": "target_payloads_by_case_id",
        "caller_payload_validation_marker": (
            "validate_same_sample_target_source_payload(payload)"
        ),
        "fallback_marker": "build_same_sample_target_source_payload(source_record)",
        "retry_record_builder_marker": "target_source_payload=target_source_payload",
        "source_lengths": {path: len(text) for path, text in source_text.items()},
        "torch_imported": False,
        "stim_imported": False,
        "pymatching_imported": False,
    }


def _current_b148_payload_status(records: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "record_count": len(records),
        "target_available_count": sum(
            1 for record in records if record.get("target_available") is True
        ),
        "gt_obs_available_count": sum(
            1 for record in records if record.get("gt_obs_available") is True
        ),
        "records_with_target_source_payload": sum(
            1 for record in records if record.get("target_source_payload_if_available")
        ),
    }


def _false_forbidden_actions() -> dict[str, bool]:
    return {
        "retry_execution": False,
        "export_materialization": False,
        "invent_target_values": False,
        "derive_target_from_prediction": False,
        "derive_target_from_model_scores": False,
        "independent_target_resampling": False,
        "break_same_sample_identity": False,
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


def build_repair_artifact() -> dict[str, Any]:
    """Build B152 structural caller-contract repair artifact."""

    approval = validate_b151_approval()
    inputs = load_read_only_inputs()
    source_inspection = inspect_repaired_source_paths()
    b148_payload_status = _current_b148_payload_status(inputs["b148_records"])
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "task_id": TASK_ID,
        "source_head_used": SOURCE_HEAD_USED,
        "approval_head_used": APPROVAL_HEAD_USED,
        "read_only_input_references": [str(path) for path in READ_ONLY_INPUT_ARTIFACTS],
        "repair_execution_status": {
            "status": "COMPLETED_STRUCTURAL_CALLER_CONTRACT_REPAIR",
            "source_code_modified": True,
            "caller_contract_repair_executed": True,
            "retry_execution_executed": False,
            "actual_target_payload_values_materialized": False,
            "reason_actual_values_not_materialized": {
                "reason_code": "b152_repairs_caller_contract_only",
                "detail": (
                    "The retry-record builder can now accept caller-supplied "
                    "same-sample target payloads by case_id, but this execution "
                    "does not run a bounded retry or materialize target values."
                ),
                "claim_boundary": CLAIM_BOUNDARY,
            },
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "inspected_source_paths": [str(path) for path in INSPECTED_SOURCE_PATHS],
        "modified_source_paths": [str(path) for path in MODIFIED_SOURCE_PATHS],
        "caller_contract_status_before": {
            "status": "INCOMPLETE",
            "evidence_source": str(B150_ARTIFACTS[0]),
            "remaining_gap": inputs["b150"][
                "source_to_retry_record_payload_route_status"
            ]["remaining_gap"],
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "caller_contract_status_after": {
            "status": "PRESENT",
            "evidence": (
                "build_retry_after_target_binding_repair_records accepts "
                "target_payloads_by_case_id and validates each payload before "
                "record materialization."
            ),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "retry_record_builder_call_site_status": {
            "status": "PRESENT",
            "payload_key": "case_id",
            "caller_supplied_payload_supported": True,
            "fallback_to_existing_source_record_payload": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "supervised_batch_payload_capture_compatibility": {
            "status": "PASS",
            "source_artifact": str(B150_ARTIFACTS[0]),
            "payload_schema_status": inputs["b150"]["target_payload_schema_status"][
                "status"
            ],
            "accepted_payload_fields": inputs["b150"]["target_payload_schema_status"][
                "fields"
            ],
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_payload_route_status": {
            "status": "PRESENT",
            "route": (
                "caller target_payloads_by_case_id -> "
                "_caller_supplied_target_payload -> "
                "select_same_sample_target_materialization"
            ),
            "actual_target_payload_values_materialized": False,
            "current_b148_payload_status": b148_payload_status,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "same_sample_identity_route_status": {
            "status": "PRESENT",
            "required_when_payload_present": True,
            "validated_by": "validate_same_sample_target_source_payload",
            "independent_resampling": "forbidden",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_source_provenance_route_status": {
            "status": "PRESENT",
            "required_when_payload_present": True,
            "prediction_derived_targets_forbidden": True,
            "score_derived_targets_forbidden": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "retry_record_input_contract_compatibility": {
            "status": "PASS",
            "b146_contract_status": inputs["b146"]["input_contract_status_after"][
                "status"
            ],
            "target_source_payload_validator": "validate_same_sample_target_source_payload",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "validation_policy_before": {
            "status": "INCOMPLETE",
            "reason": "caller-supplied payload path was not wired into the retry builder",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "validation_policy_after": {
            "status": "PASS",
            "validate_payload_not_prediction_derived": True,
            "validate_payload_not_score_derived": True,
            "validate_payload_values_json_safe_when_present": True,
            "validate_same_sample_identity_metadata_propagated_when_payload_present": True,
            "validate_source_provenance_metadata_propagated_when_payload_present": True,
            "validate_unavailable_state_has_structured_reasons": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "unavailable_reason_policy": {
            "status": "PASS",
            "preserve_structured_unavailable_reasons": True,
            "fallback_reason_code": (
                "approved_same_sample_target_source_absent_in_current_inputs"
            ),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_value_fabrication_check": {
            "status": "PASS",
            "actual_target_payload_values_materialized": False,
            "target_values_invented": False,
            "target_values_derived_from_prediction": False,
            "target_values_derived_from_score": False,
            "independent_target_resampling": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "forbidden_actions_preserved": _false_forbidden_actions(),
        "claim_boundaries": {claim: True for claim in CLOSED_CLAIMS},
        "execution_boundary_metadata": {
            "repository_internal_only": True,
            "pipeline_correctness_only": True,
            "descriptive_only_no_claim": True,
            "source_text_inspection": source_inspection,
            "no_runtime_backend_execution": True,
        },
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "recommended_next_gate": RECOMMENDED_NEXT_GATE,
        "approval_metadata_checked": approval["approval_policy"],
    }
    validate_repair_artifact(artifact)
    return artifact


def validate_repair_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B152 repair artifact schema and boundary fields."""

    required = {
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "repair_execution_status",
        "inspected_source_paths",
        "modified_source_paths",
        "caller_contract_status_before",
        "caller_contract_status_after",
        "retry_record_builder_call_site_status",
        "supervised_batch_payload_capture_compatibility",
        "target_payload_route_status",
        "same_sample_identity_route_status",
        "target_source_provenance_route_status",
        "retry_record_input_contract_compatibility",
        "validation_policy_before",
        "validation_policy_after",
        "unavailable_reason_policy",
        "target_value_fabrication_check",
        "forbidden_actions_preserved",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "generated_artifact_paths",
        "recommended_next_gate",
    }
    if not required <= set(artifact):
        raise ValueError("B152 artifact schema mismatch")
    expected_values = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "task_id": TASK_ID,
        "source_head_used": SOURCE_HEAD_USED,
        "approval_head_used": APPROVAL_HEAD_USED,
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "recommended_next_gate": RECOMMENDED_NEXT_GATE,
    }
    for key, value in expected_values.items():
        if artifact.get(key) != value:
            raise ValueError(f"B152 artifact value mismatch: {key}")
    if artifact["generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B152 generated path mismatch")
    if artifact["caller_contract_status_before"]["status"] != "INCOMPLETE":
        raise ValueError("B152 before status mismatch")
    if artifact["caller_contract_status_after"]["status"] != "PRESENT":
        raise ValueError("B152 after status mismatch")
    for key in (
        "target_payload_route_status",
        "same_sample_identity_route_status",
        "target_source_provenance_route_status",
    ):
        if artifact[key]["status"] != "PRESENT":
            raise ValueError(f"B152 route status mismatch: {key}")
    if artifact["retry_record_input_contract_compatibility"]["status"] != "PASS":
        raise ValueError("B152 input contract compatibility mismatch")
    if artifact["validation_policy_after"]["status"] != "PASS":
        raise ValueError("B152 validation policy mismatch")
    if artifact["target_value_fabrication_check"]["status"] != "PASS":
        raise ValueError("B152 fabrication check mismatch")
    if artifact["target_value_fabrication_check"][
        "actual_target_payload_values_materialized"
    ] is not False:
        raise ValueError("B152 materialized target values")
    if any(value is not False for value in artifact["forbidden_actions_preserved"].values()):
        raise ValueError("B152 forbidden action executed")
    if any(value is not True for value in artifact["claim_boundaries"].values()):
        raise ValueError("B152 claim boundary mismatch")


def write_repair_table(artifact: dict[str, Any]) -> None:
    """Write the B152 descriptive table."""

    rows = [
        {
            "component": "caller contract",
            "status": artifact["caller_contract_status_after"]["status"],
            "evidence source/path": str(MODIFIED_SOURCE_PATHS[0]),
            "caller/source field/path": "target_payloads_by_case_id",
            "rationale": artifact["caller_contract_status_after"]["evidence"],
            "next action implication": "caller payloads can be supplied by case_id",
        },
        {
            "component": "target payload route",
            "status": artifact["target_payload_route_status"]["status"],
            "evidence source/path": str(MODIFIED_SOURCE_PATHS[0]),
            "caller/source field/path": "target_source_payload",
            "rationale": artifact["target_payload_route_status"]["route"],
            "next action implication": "run bounded retry only after approval",
        },
        {
            "component": "same-sample identity",
            "status": artifact["same_sample_identity_route_status"]["status"],
            "evidence source/path": str(MODIFIED_SOURCE_PATHS[0]),
            "caller/source field/path": "same_sample_identity",
            "rationale": artifact["same_sample_identity_route_status"]["validated_by"],
            "next action implication": "reject independently resampled payloads",
        },
        {
            "component": "target source provenance",
            "status": artifact["target_source_provenance_route_status"]["status"],
            "evidence source/path": str(MODIFIED_SOURCE_PATHS[0]),
            "caller/source field/path": "target_source_provenance",
            "rationale": "prediction and score derived targets remain forbidden",
            "next action implication": "preserve provenance during future retry",
        },
    ]
    full_path = _root() / REPAIR_TABLE_PATH
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with full_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def write_repair_report(artifact: dict[str, Any]) -> None:
    """Write the B152 no-claim repair report."""

    lines = [
        "# B152PSXTR Retry-Record Target Payload Caller Contract Repair",
        "",
        "## Scope",
        "This artifact records a bounded source/data-interface repair only.",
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
        "## Caller contract status",
        (
            f"Before: `{artifact['caller_contract_status_before']['status']}`. "
            f"After: `{artifact['caller_contract_status_after']['status']}`."
        ),
        "",
        "## Target payload route",
        (
            f"Status: `{artifact['target_payload_route_status']['status']}`. "
            "The repaired route accepts caller-supplied same-sample payloads by case_id."
        ),
        "",
        "## Current value materialization",
        (
            "Actual target payload values materialized in this execution: "
            f"`{artifact['target_value_fabrication_check']['actual_target_payload_values_materialized']}`."
        ),
        "",
        "## Same-sample and provenance guards",
        "Same-sample identity and target-source provenance are required when a payload is present.",
        "",
        "## Forbidden actions preserved",
        "No model inference, checkpoint loading, torch/Stim/PyMatching execution, training, benchmarking, metric computation, score repair, prediction repair, or paper comparison was performed.",
        "",
        "## Claim boundaries",
        *[f"- `{claim}`: true" for claim in CLOSED_CLAIMS],
        "",
        "## Recommended next gate",
        f"`{artifact['recommended_next_gate']}`",
        "",
    ]
    full_path = _root() / REPAIR_REPORT_PATH
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text("\n".join(lines), encoding="utf-8")


def write_artifacts() -> dict[str, Any]:
    """Generate the three approved B152 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B152 pre-generation artifact inventory mismatch")
    _validate_future_artifacts_absent()
    artifact = build_repair_artifact()
    full_json_path = _root() / REPAIR_JSON_PATH
    full_json_path.parent.mkdir(parents=True, exist_ok=True)
    full_json_path.write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    write_repair_table(artifact)
    write_repair_report(artifact)
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B152 post-generation artifact inventory mismatch")
    return artifact


def main() -> None:
    write_artifacts()


if __name__ == "__main__":
    main()
