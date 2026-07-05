"""Controlled B142PSXTR target materialization contract repair execution."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "target_materialization_contract_repair_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b142psxtr_target_materialization_contract_repair"
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b141psxtr_target_materialization_contract_repair_approval_gate"
)
TASK_ID: Final[str] = "B142PSXTR"
SOURCE_HEAD_USED: Final[str] = "d5c5e0d34733fd52b411883896c98d4f6811579c"
APPROVAL_HEAD_USED: Final[str] = SOURCE_HEAD_USED
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = RESULT_LANGUAGE_SCOPE
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 119
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 122
GENERATED_ARTIFACT_INVENTORY_DELTA: Final[int] = 3
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-118PSXTR"

REPAIR_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/target_materialization_contract_repair.json"
)
REPAIR_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/target_materialization_contract_repair_table.csv"
)
REPAIR_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/target_materialization_contract_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    REPAIR_JSON_PATH,
    REPAIR_TABLE_PATH,
    REPAIR_REPORT_PATH,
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
    B139_ARTIFACTS + B137_ARTIFACTS + B135_ARTIFACTS
)
STATIC_SOURCE_INPUTS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/target_materialization_contract_diagnosis_approval.py"),
    Path("src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py"),
    Path("src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py"),
)
MODIFIED_SOURCE_PATHS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"),
)
ALLOWED_TARGET_SOURCE_FIELDS: Final[tuple[str, ...]] = (
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
    "dets_and_obs_observable_slice_if_available",
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "repair component",
    "before status",
    "after status",
    "modified source path",
    "rationale",
    "boundary status",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Read-only inputs",
    "## Source changes",
    "## Validation policy change",
    "## Materialization policy",
    "## Unavailable reason policy",
    "## Forbidden actions preserved",
    "## Claim boundaries",
    "## Recommended next gate",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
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
FORBIDDEN_CLAIM_PHRASES: Final[tuple[str, ...]] = (
    "unavailable state proves decoder failure",
    "unavailable state proves model failure",
    "target materialization proves model correctness",
    "repair guarantees success",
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
            raise FileNotFoundError("approved B142 input is missing")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError("B142PSXTR artifacts already exist")


def validate_b141_approval() -> dict[str, Any]:
    """Validate B141 approval metadata and return it."""

    from cascade_decoding.evaluation.target_materialization_contract_repair_approval import (
        get_target_materialization_contract_repair_approval_metadata,
        validate_target_materialization_contract_repair_approval_metadata,
    )

    metadata = get_target_materialization_contract_repair_approval_metadata()
    validate_target_materialization_contract_repair_approval_metadata(metadata)
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B141 generated artifact paths mismatch")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B141 read-only input mismatch")
    if metadata["future_static_source_inputs"] != [
        str(path) for path in STATIC_SOURCE_INPUTS
    ]:
        raise ValueError("B141 static source input mismatch")
    if metadata["allowed_target_source_fields"] != list(ALLOWED_TARGET_SOURCE_FIELDS):
        raise ValueError("B141 target source field mismatch")
    if metadata["future_output_schema"]["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B141 schema version mismatch")
    if metadata["future_expected_artifact_inventory"] != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B141 artifact inventory mismatch")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B141 approved a forbidden operation")
    return metadata


def load_read_only_inputs() -> dict[str, Any]:
    """Load approved static inputs without mutating prior artifacts."""

    _require_files(READ_ONLY_INPUT_ARTIFACTS + STATIC_SOURCE_INPUTS)
    b139 = _read_json(B139_ARTIFACTS[0])
    b137_records = _read_jsonl(B137_ARTIFACTS[0])
    b137_summary = _read_json(B137_ARTIFACTS[1])
    b135 = _read_json(B135_ARTIFACTS[0])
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
        "b139_diagnosis": b139,
        "b137_records": b137_records,
        "b137_summary": b137_summary,
        "b135_repair": b135,
    }


def inspect_modified_source() -> dict[str, Any]:
    """Inspect the bounded B137 source repair."""

    source_text = (_root() / MODIFIED_SOURCE_PATHS[0]).read_text(encoding="utf-8")
    required_present = (
        "select_same_sample_target_materialization",
        "ALLOWED_TARGET_SOURCE_FIELDS",
        "gt_obs_available",
        "approved_same_sample_target_source_absent_in_current_inputs",
    )
    required_absent = (
        'record["target_available"] is not False',
        'record["target_value_if_available"] is not None',
        "B137 target value must remain unavailable",
    )
    for marker in required_present:
        if marker not in source_text:
            raise ValueError(f"B142 source repair marker missing: {marker}")
    for marker in required_absent:
        if marker in source_text:
            raise ValueError(f"B142 old target restriction remains: {marker}")
    return {
        "source_path": str(MODIFIED_SOURCE_PATHS[0]),
        "selector_present": True,
        "allowed_source_fields_present": True,
        "gt_obs_available_field_present": True,
        "old_unconditional_rejection_removed": True,
        "score_prediction_fields_forbidden": True,
    }


def build_repair_artifact() -> dict[str, Any]:
    """Build the B142 repair artifact."""

    approval = validate_b141_approval()
    inputs = load_read_only_inputs()
    source_status = inspect_modified_source()
    b137_records = inputs["b137_records"]
    current_target_values = [
        record.get("target_value_if_available")
        for record in b137_records
        if record.get("target_value_if_available") is not None
    ]
    current_gt_obs_values = [
        record.get("gt_obs_if_available")
        for record in b137_records
        if record.get("gt_obs_if_available") is not None
    ]
    actual_values_materialized = bool(current_target_values or current_gt_obs_values)
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "task_id": TASK_ID,
        "source_head_used": SOURCE_HEAD_USED,
        "approval_head_used": APPROVAL_HEAD_USED,
        "read_only_input_references": [str(path) for path in READ_ONLY_INPUT_ARTIFACTS],
        "static_source_input_references": [str(path) for path in STATIC_SOURCE_INPUTS],
        "repair_execution_status": {
            "status": "completed_structural_repair_current_inputs_unavailable",
            "repair_executed": True,
            "source_status": source_status,
            "current_input_record_count": len(b137_records),
            "actual_target_values_materialized_in_current_inputs": (
                actual_values_materialized
            ),
            "materialized_target_record_count": len(current_target_values),
            "materialized_gt_obs_record_count": len(current_gt_obs_values),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "modified_source_paths": [str(path) for path in MODIFIED_SOURCE_PATHS],
        "target_materialization_contract_status_before": {
            "target_available_forced_false": True,
            "target_value_forced_null": True,
            "gt_obs_value_forced_null": True,
            "logical_observable_target_forced_null": True,
            "non_null_target_value_rejected_unconditionally": True,
            "source_evidence": str(B137_ARTIFACTS[1]),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_materialization_contract_status_after": {
            "target_available_forced_false": False,
            "target_value_forced_null": False,
            "gt_obs_value_forced_null": False,
            "logical_observable_target_forced_null": False,
            "non_null_target_value_rejected_unconditionally": False,
            "consistent_same_sample_target_value_accepted": True,
            "current_inputs_contain_approved_target_value": actual_values_materialized,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "same_sample_target_source_policy": {
            "policy": "first_available_same_sample_candidate",
            "do_not_invent_target_values": True,
            "do_not_derive_target_from_prediction": True,
            "do_not_derive_target_from_model_scores": True,
            "candidate_priority": inputs["b135_repair"]["target_source_candidate_priority"][
                "ordered_candidate_fields"
            ],
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "allowed_target_source_fields": list(ALLOWED_TARGET_SOURCE_FIELDS),
        "target_value_materialization_policy": {
            "status": "enabled_when_approved_same_sample_value_present",
            "json_safe_values_only": True,
            "current_inputs_materialized_target_value": bool(current_target_values),
            "current_inputs_unavailable_reason": (
                "approved_same_sample_target_source_absent_in_current_inputs"
            ),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "gt_obs_value_materialization_policy": {
            "status": "enabled_when_approved_same_sample_gt_obs_value_present",
            "json_safe_values_only": True,
            "current_inputs_materialized_gt_obs_value": bool(current_gt_obs_values),
            "current_inputs_unavailable_reason": (
                "approved_same_sample_target_source_absent_in_current_inputs"
            ),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "validation_policy_before": {
            "reject_target_available_true": True,
            "reject_non_null_target_value_unconditionally": True,
            "gt_obs_flag_value_consistency_enforced": False,
            "selected_target_field_consistency_enforced": False,
        },
        "validation_policy_after": {
            "reject_target_available_true_with_null_target_value": True,
            "reject_target_available_false_with_non_null_target_value": True,
            "reject_gt_obs_available_true_with_null_gt_obs": True,
            "reject_gt_obs_available_false_with_non_null_gt_obs": True,
            "reject_selected_target_field_whose_value_is_null": True,
            "reject_target_value_derived_from_prediction": True,
            "reject_target_value_derived_from_score": True,
            "reject_invented_target_without_same_sample_evidence": True,
            "accept_consistent_approved_same_sample_target_value": True,
        },
        "unavailable_reason_policy": {
            "preserve_structured_unavailable_reasons": True,
            "reason_code_when_current_inputs_absent": (
                "approved_same_sample_target_source_absent_in_current_inputs"
            ),
            "unavailable_state_is_not_decoder_failure": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "claim_boundaries": {claim: True for claim in CLOSED_CLAIMS},
        "execution_boundary_metadata": {
            "boundary_id": "b142_target_materialization_contract_repair_only",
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
        "required_next_audit": REQUIRED_NEXT_AUDIT,
        "recommended_next_gate_after_audit": (
            "bounded retry-after-target-materialization-repair approval gate"
        ),
        "approval_future_schema": approval["future_output_schema"],
    }
    validate_repair_artifact(artifact)
    return artifact


def validate_repair_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B142 repair artifact."""

    required = {
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "repair_execution_status",
        "modified_source_paths",
        "target_materialization_contract_status_before",
        "target_materialization_contract_status_after",
        "same_sample_target_source_policy",
        "allowed_target_source_fields",
        "target_value_materialization_policy",
        "gt_obs_value_materialization_policy",
        "validation_policy_before",
        "validation_policy_after",
        "unavailable_reason_policy",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
    }
    if not required <= set(artifact):
        raise ValueError("B142 repair artifact schema mismatch")
    if artifact["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B142 schema version mismatch")
    if artifact["artifact_policy"] != ARTIFACT_POLICY:
        raise ValueError("B142 artifact policy mismatch")
    if artifact["source_approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("B142 source approval policy mismatch")
    if artifact["task_id"] != TASK_ID:
        raise ValueError("B142 task id mismatch")
    if artifact["read_only_input_references"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B142 read-only input mismatch")
    if artifact["modified_source_paths"] != [str(path) for path in MODIFIED_SOURCE_PATHS]:
        raise ValueError("B142 modified source path mismatch")
    if artifact["allowed_target_source_fields"] != list(ALLOWED_TARGET_SOURCE_FIELDS):
        raise ValueError("B142 allowed target source mismatch")
    after = artifact["target_materialization_contract_status_after"]
    if after["non_null_target_value_rejected_unconditionally"] is not False:
        raise ValueError("B142 old target rejection remains")
    validation = artifact["validation_policy_after"]
    for key in (
        "reject_target_available_true_with_null_target_value",
        "reject_target_available_false_with_non_null_target_value",
        "reject_gt_obs_available_true_with_null_gt_obs",
        "reject_selected_target_field_whose_value_is_null",
        "reject_target_value_derived_from_prediction",
        "reject_target_value_derived_from_score",
        "reject_invented_target_without_same_sample_evidence",
        "accept_consistent_approved_same_sample_target_value",
    ):
        if validation.get(key) is not True:
            raise ValueError(f"B142 validation policy missing: {key}")
    boundary = artifact["execution_boundary_metadata"]
    for key, value in boundary.items():
        if key in {"boundary_id", "claim_boundary"}:
            continue
        if value is not False:
            raise ValueError(f"B142 forbidden execution opened: {key}")
    for claim in CLOSED_CLAIMS:
        if artifact["claim_boundaries"].get(claim) is not True:
            raise ValueError(f"B142 closed claim missing: {claim}")
    if artifact["generated_artifact_inventory_delta"] != GENERATED_ARTIFACT_INVENTORY_DELTA:
        raise ValueError("B142 artifact delta mismatch")
    if artifact["generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B142 generated artifact path mismatch")
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))


def build_repair_table(artifact: dict[str, Any]) -> str:
    """Build the B142 repair table CSV text."""

    validate_repair_artifact(artifact)
    rows = [
        {
            "repair component": "record builder target selection",
            "before status": "target fields forced unavailable",
            "after status": "approved same-sample fields selected when present",
            "modified source path": str(MODIFIED_SOURCE_PATHS[0]),
            "rationale": "lift only target materialization restriction",
            "boundary status": "no inference or metric execution",
        },
        {
            "repair component": "record validation",
            "before status": "non-null target rejected unconditionally",
            "after status": "flag/value/source consistency enforced",
            "modified source path": str(MODIFIED_SOURCE_PATHS[0]),
            "rationale": "accept only consistent approved target values",
            "boundary status": "score and prediction sources remain closed",
        },
        {
            "repair component": "unavailable reason",
            "before status": "generic target candidate unavailable",
            "after status": "approved source absent in current inputs",
            "modified source path": str(MODIFIED_SOURCE_PATHS[0]),
            "rationale": "preserve unavailable state without inventing values",
            "boundary status": CLAIM_BOUNDARY,
        },
    ]
    from_io: list[str] = []
    writer_target = _CsvListWriter(from_io, CSV_COLUMNS)
    writer_target.writeheader()
    for row in rows:
        writer_target.writerow(row)
    table = "".join(from_io)
    validate_repair_table(table)
    return table


class _CsvListWriter:
    """Tiny csv writer adapter that avoids StringIO imports in smoke-sensitive code."""

    def __init__(self, target: list[str], fieldnames: tuple[str, ...]) -> None:
        self._target = target
        self._writer = csv.DictWriter(self, fieldnames=fieldnames, lineterminator="\n")

    def write(self, text: str) -> None:
        self._target.append(text)

    def writeheader(self) -> None:
        self._writer.writeheader()

    def writerow(self, row: dict[str, str]) -> None:
        self._writer.writerow(row)


def validate_repair_table(text: str) -> None:
    """Validate B142 repair table text."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0]) != list(CSV_COLUMNS):
        raise ValueError("B142 table columns mismatch")
    if len(rows) != 3:
        raise ValueError("B142 table row count mismatch")
    for row in rows:
        if row["modified source path"] != str(MODIFIED_SOURCE_PATHS[0]):
            raise ValueError("B142 table modified source mismatch")
        if not row["boundary status"]:
            raise ValueError("B142 table boundary status missing")
    _assert_no_forbidden_claim_language(text)


def build_repair_report(artifact: dict[str, Any]) -> str:
    """Build the B142 repair report."""

    validate_repair_artifact(artifact)
    materialized = artifact["repair_execution_status"][
        "actual_target_values_materialized_in_current_inputs"
    ]
    lines = [
        "# Target materialization contract repair report",
        "",
        "## Scope",
        "B142 repairs only the controlled target materialization contract.",
        "The scope is repository-internal and descriptive-only/no-claim.",
        "",
        "## Read-only inputs",
        "B139, B137, and B135 artifacts were read as approved inputs.",
        "No prior artifact was mutated.",
        "",
        "## Source changes",
        f"Modified source: {MODIFIED_SOURCE_PATHS[0]}.",
        "The record builder now selects approved same-sample target fields when present.",
        "",
        "## Validation policy change",
        "Validation no longer rejects non-null target_value_if_available unconditionally.",
        "Validation now enforces availability flag, value, and selected source consistency.",
        "",
        "## Materialization policy",
        "Target and gt_obs values may be stored only from approved same-sample source fields.",
        f"Actual target values materialized in current inputs: {str(materialized).lower()}.",
        "",
        "## Unavailable reason policy",
        "When current inputs have no approved same-sample value, the record keeps a structured unavailable reason.",
        "The unavailable reason is approved_same_sample_target_source_absent_in_current_inputs.",
        "",
        "## Forbidden actions preserved",
        "No model inference, checkpoint loading, torch, Stim, PyMatching, training, benchmark, timing, metric computation, score/prediction repair, raw tensor export, paper comparison, or performance claim was opened.",
        "",
        "## Claim boundaries",
        "Unavailable state is not decoder failure or model failure.",
        "Target materialization is not model correctness.",
        "",
        "## Recommended next gate",
        f"{REQUIRED_NEXT_AUDIT} is required next.",
        "After audit, use a bounded retry-after-target-materialization-repair approval gate before metric computation.",
    ]
    report = "\n".join(lines) + "\n"
    validate_repair_report(report)
    return report


def validate_repair_report(text: str) -> None:
    """Validate B142 report text."""

    if not text.startswith("# Target materialization contract repair report\n"):
        raise ValueError("B142 report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"B142 report section missing: {section}")
    required = (
        "Validation no longer rejects non-null target_value_if_available unconditionally.",
        "Target and gt_obs values may be stored only from approved same-sample source fields.",
        "approved_same_sample_target_source_absent_in_current_inputs",
        "No model inference, checkpoint loading, torch, Stim, PyMatching, training, benchmark, timing, metric computation, score/prediction repair, raw tensor export, paper comparison, or performance claim was opened.",
        "Target materialization is not model correctness.",
        REQUIRED_NEXT_AUDIT,
    )
    for phrase in required:
        if phrase not in text:
            raise ValueError(f"B142 report phrase missing: {phrase}")
    _assert_no_forbidden_claim_language(text)


def write_target_materialization_contract_repair_artifacts() -> dict[str, Any]:
    """Execute the bounded B142 repair and write exactly three artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B142PSXTR requires pre-generation artifact inventory 119")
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
    validate_target_materialization_contract_repair_generated_files()
    return {"generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS]}


def validate_target_materialization_contract_repair_generated_files() -> None:
    """Validate all B142 generated artifacts."""

    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        if not (root / path).is_file() or (root / path).is_symlink():
            raise FileNotFoundError("B142 generated artifact is missing")
    artifact = _read_json(REPAIR_JSON_PATH)
    validate_repair_artifact(artifact)
    validate_repair_table((root / REPAIR_TABLE_PATH).read_text(encoding="utf-8"))
    validate_repair_report((root / REPAIR_REPORT_PATH).read_text(encoding="utf-8"))
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B142PSXTR expected post-generation artifact inventory 122")


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in FORBIDDEN_CLAIM_PHRASES:
        if phrase in lowered:
            raise ValueError(f"forbidden claim phrase present: {phrase}")
