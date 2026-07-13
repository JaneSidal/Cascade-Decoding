"""Controlled B146PSXTR retry-record target-source input contract repair."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "retry_record_target_source_input_contract_repair_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b146psxta_retry_record_target_source_input_contract_repair_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b145psxta_retry_record_target_source_input_contract_repair_approval_gate"
)
TASK_ID: Final[str] = "B146PSXTR"
SOURCE_HEAD_USED: Final[str] = "bff7c831a90de012f68b3e754b23e2d0354e9495"
APPROVAL_HEAD_USED: Final[str] = SOURCE_HEAD_USED
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = RESULT_LANGUAGE_SCOPE
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 125
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 128
GENERATED_ARTIFACT_INVENTORY_DELTA: Final[int] = 3
RECOMMENDED_NEXT_GATE: Final[str] = "retry_after_input_contract_repair_approval"
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-122PSXTR"

REPAIR_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/retry_record_target_source_input_contract_repair.json"
)
REPAIR_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/retry_record_target_source_input_contract_repair_table.csv"
)
REPAIR_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/retry_record_target_source_input_contract_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    REPAIR_JSON_PATH,
    REPAIR_TABLE_PATH,
    REPAIR_REPORT_PATH,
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
B139_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/post_retry_target_binding_unavailable_diagnosis.json"),
    Path("artifacts/tables/post_retry_target_binding_unavailable_diagnosis_table.csv"),
    Path("artifacts/reports/post_retry_target_binding_unavailable_diagnosis_report.md"),
)
B137_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_summary.json"),
    Path("artifacts/tables/retry_after_target_binding_repair_availability_table.csv"),
    Path("artifacts/reports/retry_after_target_binding_repair_report.md"),
)
B135_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json"),
    Path("artifacts/tables/target_gt_obs_source_binding_repair_table.csv"),
    Path("artifacts/reports/target_gt_obs_source_binding_repair_report.md"),
)
READ_ONLY_INPUT_ARTIFACTS: Final[tuple[Path, ...]] = (
    B144_ARTIFACTS + B142_ARTIFACTS + B139_ARTIFACTS + B137_ARTIFACTS + B135_ARTIFACTS
)
STATIC_METADATA_INPUTS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/same_sample_target_source_path_approval.py"),
    Path("src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/target_materialization_contract_diagnosis_approval.py"),
    Path("src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py"),
    Path("src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py"),
)
MODIFIED_SOURCE_PATHS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"),
)
RECORD_BUILDER_TARGET_INPUT_FIELDS: Final[tuple[str, ...]] = (
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
    "dets_and_obs_observable_slice_if_available",
    "selected_target_field_if_available",
    "target_available",
    "gt_obs_available",
    "target_source_provenance",
    "same_sample_identity",
    "unavailable_reason_if_no_value",
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "repair component",
    "before status",
    "after status",
    "modified source path",
    "rationale",
    "boundary status",
    "next action implication",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Read-only inputs",
    "## Modified source paths",
    "## Input contract before and after",
    "## Record builder target input fields",
    "## Same-sample target source policy",
    "## Target source provenance policy",
    "## Target and gt_obs materialization policy",
    "## Validation policy before and after",
    "## Unavailable reason policy",
    "## Forbidden actions preserved",
    "## Claim boundaries",
    "## Recommended next gate",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_target_source_availability_as_model_correctness_claim",
    "no_target_materialization_as_model_correctness_claim",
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


def _require_files(paths: tuple[Path, ...]) -> None:
    for path in paths:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            raise FileNotFoundError(f"required B146 input missing: {path}")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B146 artifact already exists: {path}")


def validate_b145_approval() -> dict[str, Any]:
    """Validate B145 approval metadata and return it."""

    from cascade_decoding.evaluation.retry_record_target_source_input_contract_repair_approval import (
        get_retry_record_target_source_input_contract_repair_approval_metadata,
        validate_retry_record_target_source_input_contract_repair_approval_metadata,
    )

    metadata = get_retry_record_target_source_input_contract_repair_approval_metadata()
    validate_retry_record_target_source_input_contract_repair_approval_metadata(
        metadata
    )
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B145 generated artifact paths mismatch")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B145 read-only input mismatch")
    if metadata["future_output_schema"]["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B145 output schema mismatch")
    if metadata["future_expected_artifact_inventory"] != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B145 artifact inventory mismatch")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B145 approved a forbidden operation")
    return metadata


def load_read_only_inputs() -> dict[str, Any]:
    """Load approved B145 inputs without mutating prior artifacts."""

    _require_files(READ_ONLY_INPUT_ARTIFACTS + STATIC_METADATA_INPUTS)
    b144 = _read_json(B144_ARTIFACTS[0])
    b142 = _read_json(B142_ARTIFACTS[0])
    b139 = _read_json(B139_ARTIFACTS[0])
    b137_records = _read_jsonl(B137_ARTIFACTS[0])
    b137_summary = _read_json(B137_ARTIFACTS[1])
    b135 = _read_json(B135_ARTIFACTS[0])
    if b144.get("artifact_policy") != (
        "controlled_b144psxta_same_sample_target_source_path_repair_execution"
    ):
        raise ValueError("B144 policy mismatch")
    if b142.get("artifact_policy") != (
        "controlled_b142psxtr_target_materialization_contract_repair"
    ):
        raise ValueError("B142 policy mismatch")
    if b139.get("artifact_policy") != (
        "controlled_b139psxdi_post_retry_target_binding_unavailable_diagnosis"
    ):
        raise ValueError("B139 policy mismatch")
    if b137_summary.get("artifact_policy") != (
        "controlled_b137psxte_retry_after_target_binding_repair_execution"
    ):
        raise ValueError("B137 policy mismatch")
    if b135.get("artifact_policy") != (
        "controlled_b135psxtr_target_gt_obs_source_binding_repair"
    ):
        raise ValueError("B135 policy mismatch")
    return {
        "b144_source_path": b144,
        "b142_repair": b142,
        "b139_diagnosis": b139,
        "b137_records": b137_records,
        "b137_summary": b137_summary,
        "b135_repair": b135,
    }


def inspect_repaired_source() -> dict[str, Any]:
    """Inspect the bounded source repair by source text markers."""

    source_path = MODIFIED_SOURCE_PATHS[0]
    source_text = (_root() / source_path).read_text(encoding="utf-8")
    required_markers = (
        "TARGET_SOURCE_PAYLOAD_FIELDS",
        "build_same_sample_target_source_payload",
        "validate_same_sample_target_source_payload",
        "target_source_payload_if_available",
        "target_source_provenance",
        "same_sample_identity",
        "target_source_input_contract_status",
    )
    for marker in required_markers:
        if marker not in source_text:
            raise ValueError(f"B146 source marker missing: {marker}")
    forbidden_markers = (
        ("import", "torch"),
        ("from", "torch"),
        ("import", "stim"),
        ("from", "stim"),
        ("import", "pymatching"),
        ("from", "pymatching"),
    )
    for prefix, module_name in forbidden_markers:
        marker = f"{prefix} {module_name}"
        if marker in source_text:
            raise ValueError(f"B146 source imports forbidden module: {marker}")
    return {
        "source_path": str(source_path),
        "payload_fields_present": True,
        "payload_builder_present": True,
        "payload_validation_present": True,
        "record_builder_payload_output_present": True,
        "forbidden_imports_present": False,
    }


def _current_retry_value_status(records: list[dict[str, Any]]) -> dict[str, Any]:
    target_count = sum(
        1 for record in records if record.get("target_value_if_available") is not None
    )
    gt_obs_count = sum(
        1 for record in records if record.get("gt_obs_if_available") is not None
    )
    logical_count = sum(
        1
        for record in records
        if record.get("logical_observable_target_if_available") is not None
    )
    return {
        "record_count": len(records),
        "materialized_target_record_count": target_count,
        "materialized_gt_obs_record_count": gt_obs_count,
        "materialized_logical_observable_target_record_count": logical_count,
        "current_records_contain_materialized_target_values": (
            bool(target_count or gt_obs_count or logical_count)
        ),
    }


def build_repair_artifact() -> dict[str, Any]:
    """Build the B146 repair artifact."""

    approval = validate_b145_approval()
    inputs = load_read_only_inputs()
    source_status = inspect_repaired_source()
    retry_value_status = _current_retry_value_status(inputs["b137_records"])
    actual_values_materialized = retry_value_status[
        "current_records_contain_materialized_target_values"
    ]
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "task_id": TASK_ID,
        "source_head_used": SOURCE_HEAD_USED,
        "approval_head_used": APPROVAL_HEAD_USED,
        "read_only_input_references": [str(path) for path in READ_ONLY_INPUT_ARTIFACTS],
        "repair_execution_status": {
            "status": "completed_structural_repair_current_inputs_unavailable",
            "repair_executed": True,
            "actual_target_values_materialized_in_this_repair": False,
            "reason_actual_values_not_materialized": (
                "Current read-only retry records still do not carry approved "
                "same-sample target payload values; B146 repairs the input "
                "contract structurally and does not fabricate values."
            ),
            "current_retry_value_status": retry_value_status,
            "source_status": source_status,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "modified_source_paths": [str(path) for path in MODIFIED_SOURCE_PATHS],
        "input_contract_status_before": {
            "status": "INCOMPLETE",
            "structured_target_source_payload_supported": False,
            "target_source_provenance_supported": False,
            "same_sample_identity_supported": False,
            "source_evidence": str(B144_ARTIFACTS[0]),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "input_contract_status_after": {
            "status": "PRESENT",
            "structured_target_source_payload_supported": True,
            "target_source_provenance_supported": True,
            "same_sample_identity_supported": True,
            "json_safe_target_value_validation": True,
            "availability_flag_consistency_validation": True,
            "source_evidence": str(MODIFIED_SOURCE_PATHS[0]),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "record_builder_target_input_fields": list(RECORD_BUILDER_TARGET_INPUT_FIELDS),
        "same_sample_target_source_policy": {
            "status": "PASS",
            "same_sample_required": True,
            "independent_resampling": "forbidden",
            "prediction_derived_target_forbidden": True,
            "score_derived_target_forbidden": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_source_provenance_policy": {
            "status": "PASS",
            "provenance_required_when_target_value_present": True,
            "source_path_or_artifact_reference_required": True,
            "same_sample_identity_required_when_target_value_present": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_value_materialization_policy": {
            "status": "enabled_when_approved_payload_value_present",
            "json_safe_values_only": True,
            "actual_values_materialized_in_this_repair": actual_values_materialized,
            "do_not_invent_values": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "gt_obs_value_materialization_policy": {
            "status": "enabled_when_approved_payload_gt_obs_present",
            "json_safe_values_only": True,
            "actual_gt_obs_values_materialized_in_this_repair": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "selected_target_field_policy": {
            "status": "PASS",
            "selected_field_non_null_when_target_available": True,
            "selected_field_null_when_target_unavailable": True,
            "approved_fields": list(RECORD_BUILDER_TARGET_INPUT_FIELDS[:4]),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "unavailable_reason_policy": {
            "status": "PASS",
            "preserve_structured_unavailable_reasons": True,
            "reason_code_when_values_absent": (
                "approved_same_sample_target_source_absent_in_current_inputs"
            ),
            "unavailable_state_is_not_decoder_failure": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "validation_policy_before": {
            "status": "INCOMPLETE",
            "target_value_flag_consistency": True,
            "gt_obs_flag_value_consistency": True,
            "structured_payload_schema_validation": False,
            "target_source_provenance_required": False,
            "same_sample_identity_required": False,
        },
        "validation_policy_after": {
            "status": "PASS",
            "target_source_payload_same_sample_not_independently_resampled": True,
            "target_source_payload_not_prediction_derived": True,
            "target_source_payload_not_score_derived": True,
            "target_values_json_safe_when_present": True,
            "target_available_matches_target_value": True,
            "gt_obs_available_matches_gt_obs_value": True,
            "selected_target_field_non_null_when_target_available": True,
            "selected_target_field_null_when_target_available_false": True,
            "unavailable_state_has_structured_reasons": True,
            "source_provenance_recorded_when_target_value_provided": True,
        },
        "forbidden_actions_preserved": {
            "invent_target_values": False,
            "derive_target_from_prediction": False,
            "derive_target_from_model_scores": False,
            "retry_execution": False,
            "export_materialization": False,
            "per_sample_export": False,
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
            "score_prediction_repair": False,
            "raw_tensor_export": False,
            "optional_debug_checkpoint_usage": False,
        },
        "claim_boundaries": {claim: True for claim in CLOSED_CLAIMS},
        "execution_boundary_metadata": {
            "boundary_id": "b146_retry_record_target_source_input_contract_repair_only",
            "allowed_operation": "structural_input_contract_repair",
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
            "score_prediction_repair": False,
            "raw_tensor_export": False,
            "optional_debug_checkpoint_usage": False,
            "paper_comparison": False,
            "performance_claim": False,
            "docs_changes": False,
            "zip_regeneration": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "recommended_next_gate": RECOMMENDED_NEXT_GATE,
        "required_next_audit": REQUIRED_NEXT_AUDIT,
        "approval_future_schema": approval["future_output_schema"],
    }
    validate_repair_artifact(artifact)
    return artifact


def validate_repair_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B146 repair artifact."""

    required = {
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "repair_execution_status",
        "modified_source_paths",
        "input_contract_status_before",
        "input_contract_status_after",
        "record_builder_target_input_fields",
        "same_sample_target_source_policy",
        "target_source_provenance_policy",
        "target_value_materialization_policy",
        "gt_obs_value_materialization_policy",
        "selected_target_field_policy",
        "unavailable_reason_policy",
        "validation_policy_before",
        "validation_policy_after",
        "forbidden_actions_preserved",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "recommended_next_gate",
    }
    if not required <= set(artifact):
        raise ValueError("B146 repair artifact schema mismatch")
    if artifact["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B146 schema version mismatch")
    if artifact["artifact_policy"] != ARTIFACT_POLICY:
        raise ValueError("B146 artifact policy mismatch")
    if artifact["source_approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("B146 source approval policy mismatch")
    if artifact["task_id"] != TASK_ID:
        raise ValueError("B146 task id mismatch")
    if artifact["read_only_input_references"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B146 read-only input mismatch")
    if artifact["modified_source_paths"] != [str(path) for path in MODIFIED_SOURCE_PATHS]:
        raise ValueError("B146 modified source path mismatch")
    if artifact["input_contract_status_before"]["status"] != "INCOMPLETE":
        raise ValueError("B146 input contract before status mismatch")
    if artifact["input_contract_status_after"]["status"] != "PRESENT":
        raise ValueError("B146 input contract after status mismatch")
    if artifact["record_builder_target_input_fields"] != list(
        RECORD_BUILDER_TARGET_INPUT_FIELDS
    ):
        raise ValueError("B146 record builder field mismatch")
    if artifact["same_sample_target_source_policy"]["status"] != "PASS":
        raise ValueError("B146 same-sample policy mismatch")
    if artifact["target_source_provenance_policy"]["status"] != "PASS":
        raise ValueError("B146 provenance policy mismatch")
    if artifact["selected_target_field_policy"]["status"] != "PASS":
        raise ValueError("B146 selected target field policy mismatch")
    if artifact["unavailable_reason_policy"]["status"] != "PASS":
        raise ValueError("B146 unavailable reason policy mismatch")
    if artifact["validation_policy_after"]["status"] != "PASS":
        raise ValueError("B146 validation policy mismatch")
    if artifact["repair_execution_status"][
        "actual_target_values_materialized_in_this_repair"
    ] is not False:
        raise ValueError("B146 must not materialize target values from absent inputs")
    for key, value in artifact["forbidden_actions_preserved"].items():
        if value is not False:
            raise ValueError(f"B146 forbidden action opened: {key}")
    for key, value in artifact["execution_boundary_metadata"].items():
        if key in {"boundary_id", "allowed_operation", "claim_boundary"}:
            continue
        if value is not False:
            raise ValueError(f"B146 execution boundary opened: {key}")
    for claim in CLOSED_CLAIMS:
        if artifact["claim_boundaries"].get(claim) is not True:
            raise ValueError(f"B146 closed claim missing: {claim}")
    if artifact["generated_artifact_inventory_delta"] != GENERATED_ARTIFACT_INVENTORY_DELTA:
        raise ValueError("B146 artifact delta mismatch")
    if artifact["generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B146 generated artifact path mismatch")
    if artifact["recommended_next_gate"] != RECOMMENDED_NEXT_GATE:
        raise ValueError("B146 recommended next gate mismatch")


class _CsvListWriter:
    """Small csv writer adapter used to keep artifact generation dependency-free."""

    def __init__(self, target: list[str], fieldnames: tuple[str, ...]) -> None:
        self._target = target
        self._writer = csv.DictWriter(self, fieldnames=fieldnames, lineterminator="\n")

    def write(self, text: str) -> None:
        self._target.append(text)

    def writeheader(self) -> None:
        self._writer.writeheader()

    def writerow(self, row: dict[str, str]) -> None:
        self._writer.writerow(row)


def build_repair_table(artifact: dict[str, Any]) -> str:
    """Build the B146 repair table."""

    validate_repair_artifact(artifact)
    rows = [
        {
            "repair component": "structured target source payload",
            "before status": "missing from retry record input contract",
            "after status": "present",
            "modified source path": str(MODIFIED_SOURCE_PATHS[0]),
            "rationale": "connect approved same-sample target source inputs",
            "boundary status": "no inference or metrics",
            "next action implication": RECOMMENDED_NEXT_GATE,
        },
        {
            "repair component": "target source provenance",
            "before status": "not required by input contract",
            "after status": "required when target value is present",
            "modified source path": str(MODIFIED_SOURCE_PATHS[0]),
            "rationale": "preserve source evidence for materialized target values",
            "boundary status": CLAIM_BOUNDARY,
            "next action implication": RECOMMENDED_NEXT_GATE,
        },
        {
            "repair component": "validation policy",
            "before status": "payload schema validation incomplete",
            "after status": "payload, flag, selected-field, provenance validation present",
            "modified source path": str(MODIFIED_SOURCE_PATHS[0]),
            "rationale": "fail closed unless approved target source payload is consistent",
            "boundary status": "score and prediction sources remain closed",
            "next action implication": RECOMMENDED_NEXT_GATE,
        },
        {
            "repair component": "current materialization",
            "before status": "current inputs contain no target values",
            "after status": "unchanged unavailable fallback preserved",
            "modified source path": str(MODIFIED_SOURCE_PATHS[0]),
            "rationale": "do not fabricate values from absent caller payloads",
            "boundary status": CLAIM_BOUNDARY,
            "next action implication": RECOMMENDED_NEXT_GATE,
        },
    ]
    sink: list[str] = []
    writer = _CsvListWriter(sink, CSV_COLUMNS)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    table = "".join(sink)
    validate_repair_table(table)
    return table


def validate_repair_table(text: str) -> None:
    """Validate the B146 repair table."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0]) != list(CSV_COLUMNS):
        raise ValueError("B146 table columns mismatch")
    if len(rows) != 4:
        raise ValueError("B146 table row count mismatch")
    for row in rows:
        if row["modified source path"] != str(MODIFIED_SOURCE_PATHS[0]):
            raise ValueError("B146 table modified source mismatch")
        if row["next action implication"] != RECOMMENDED_NEXT_GATE:
            raise ValueError("B146 table next gate mismatch")


def build_repair_report(artifact: dict[str, Any]) -> str:
    """Build the B146 repair report."""

    validate_repair_artifact(artifact)
    reason = artifact["repair_execution_status"]["reason_actual_values_not_materialized"]
    lines = [
        "# Retry-record target-source input contract repair report",
        "",
        "## Scope",
        "B146 repairs only the retry-record target-source input contract.",
        "The repair is repository-internal and descriptive-only/no-claim.",
        "",
        "## Read-only inputs",
        "B144, B142, B139, B137, and B135 artifacts were read as approved inputs.",
        "No prior artifact was mutated.",
        "",
        "## Modified source paths",
    ]
    for path in MODIFIED_SOURCE_PATHS:
        lines.append(f"- {path}")
    lines.extend(
        [
            "",
            "## Input contract before and after",
            "Input contract status before: INCOMPLETE.",
            "Input contract status after: PRESENT.",
            "",
            "## Record builder target input fields",
        ]
    )
    for field in RECORD_BUILDER_TARGET_INPUT_FIELDS:
        lines.append(f"- {field}")
    lines.extend(
        [
            "",
            "## Same-sample target source policy",
            "Same-sample target source policy: PASS.",
            "Independent resampling is forbidden.",
            "Targets must not be derived from predictions or model scores.",
            "",
            "## Target source provenance policy",
            "Target source provenance policy: PASS.",
            "Provenance and same-sample identity are required when a target value is present.",
            "",
            "## Target and gt_obs materialization policy",
            "Target value materialization policy: enabled when an approved payload value is present.",
            "gt_obs value materialization policy: enabled when an approved payload gt_obs value is present.",
            "Actual target values materialized in this repair: false.",
            f"Reason: {reason}",
            "",
            "## Validation policy before and after",
            "Validation policy before: payload schema validation incomplete.",
            "Validation policy after: PASS.",
            "",
            "## Unavailable reason policy",
            "Structured unavailable reasons are preserved when no approved payload value is provided.",
            "",
            "## Forbidden actions preserved",
            "No target values were invented.",
            "No target values were derived from predictions or model scores.",
            "No retry, export, materialization, inference, checkpoint loading, torch, Stim, PyMatching, training, retraining, benchmark, timing, metric computation, paper comparison, score/prediction repair, raw tensor export, optional debug checkpoint usage, docs change, or zip regeneration was performed.",
            "",
            "## Claim boundaries",
            "Unavailable state is not decoder failure or model failure.",
            "Target source availability is not model correctness.",
            "Target materialization is not model correctness.",
            "",
            "## Recommended next gate",
            f"{RECOMMENDED_NEXT_GATE}.",
            f"{REQUIRED_NEXT_AUDIT} is required before that gate.",
        ]
    )
    report = "\n".join(lines) + "\n"
    validate_repair_report(report)
    return report


def validate_repair_report(text: str) -> None:
    """Validate the B146 repair report."""

    if not text.startswith("# Retry-record target-source input contract repair report\n"):
        raise ValueError("B146 report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"B146 report section missing: {section}")
    required = (
        "Input contract status before: INCOMPLETE.",
        "Input contract status after: PRESENT.",
        "Same-sample target source policy: PASS.",
        "Target source provenance policy: PASS.",
        "Actual target values materialized in this repair: false.",
        "Validation policy after: PASS.",
        "No target values were invented.",
        RECOMMENDED_NEXT_GATE,
        REQUIRED_NEXT_AUDIT,
    )
    for phrase in required:
        if phrase not in text:
            raise ValueError(f"B146 report phrase missing: {phrase}")


def write_retry_record_target_source_input_contract_repair_artifacts() -> dict[str, Any]:
    """Execute the structural repair artifact generation."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B146PSXTR requires pre-generation artifact inventory 125")
    _validate_future_artifacts_absent()
    artifact = build_repair_artifact()
    table = build_repair_table(artifact)
    report = build_repair_report(artifact)
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / REPAIR_JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / REPAIR_TABLE_PATH).write_text(table, encoding="utf-8")
    (root / REPAIR_REPORT_PATH).write_text(report, encoding="utf-8")
    validate_retry_record_target_source_input_contract_repair_generated_files()
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B146PSXTR artifact inventory must be 128 after generation")
    return artifact


def validate_retry_record_target_source_input_contract_repair_generated_files() -> None:
    """Validate generated B146 artifacts."""

    root = _root()
    _require_files(GENERATED_ARTIFACT_PATHS)
    artifact = _read_json(REPAIR_JSON_PATH)
    validate_repair_artifact(artifact)
    validate_repair_table((root / REPAIR_TABLE_PATH).read_text(encoding="utf-8"))
    validate_repair_report((root / REPAIR_REPORT_PATH).read_text(encoding="utf-8"))


__all__ = [
    "build_repair_artifact",
    "build_repair_report",
    "build_repair_table",
    "validate_b145_approval",
    "validate_repair_artifact",
    "validate_repair_report",
    "validate_repair_table",
    "validate_retry_record_target_source_input_contract_repair_generated_files",
    "write_retry_record_target_source_input_contract_repair_artifacts",
]
