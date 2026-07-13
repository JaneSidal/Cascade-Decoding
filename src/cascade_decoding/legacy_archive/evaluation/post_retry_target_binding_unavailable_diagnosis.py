"""Controlled B139PSXDI post-retry target-binding unavailable diagnosis."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "post_retry_target_binding_unavailable_diagnosis_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b139psxdi_post_retry_target_binding_unavailable_diagnosis"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b138psxdi_post_retry_target_binding_unavailable_diagnosis_approval_gate"
)
APPROVAL_AUDIT: Final[str] = "Audit-114PSXDI"
SOURCE_APPROVAL_COMMIT: Final[str] = (
    "8c0e245fbca362a24f0134617e053a213d59fc50"
)
SOURCE_B137_POLICY: Final[str] = (
    "controlled_b137psxte_retry_after_target_binding_repair_execution"
)
SOURCE_B137_COMMIT: Final[str] = "796b927130dcc2938174e96bf5c7e4d74e191464"
SOURCE_B135_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = "descriptive_only_no_claim"
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 116
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 119
GENERATED_ARTIFACT_INVENTORY_DELTA: Final[int] = 3
RECOMMENDED_NEXT_GATE: Final[str] = (
    "target_materialization_contract_diagnosis_approval"
)
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-115PSXDI"

DIAGNOSIS_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "post_retry_target_binding_unavailable_diagnosis.json"
)
DIAGNOSIS_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/post_retry_target_binding_unavailable_diagnosis_table.csv"
)
DIAGNOSIS_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/post_retry_target_binding_unavailable_diagnosis_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    DIAGNOSIS_JSON_PATH,
    DIAGNOSIS_TABLE_PATH,
    DIAGNOSIS_REPORT_PATH,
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
B138_APPROVAL_SOURCES: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py"),
)
B136_APPROVAL_SOURCES: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py"),
)
B134_APPROVAL_SOURCES: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py"),
)
STATIC_SOURCE_INPUTS: Final[tuple[Path, ...]] = (
    B138_APPROVAL_SOURCES + B136_APPROVAL_SOURCES + B134_APPROVAL_SOURCES
)
PRIOR_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_post_retry_unavailable_diagnosis.json"),
    Path("artifacts/tables/post_retry_unavailable_diagnosis_table.csv"),
    Path("artifacts/reports/post_retry_unavailable_diagnosis_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_retry_after_probe_to_gated_integration_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_retry_after_probe_to_gated_integration_repair_summary.json"),
    Path("artifacts/tables/retry_after_probe_to_gated_integration_repair_availability_table.csv"),
    Path("artifacts/reports/retry_after_probe_to_gated_integration_repair_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_probe_to_gated_integration_repair.json"),
    Path("artifacts/tables/probe_to_gated_integration_repair_table.csv"),
    Path("artifacts/reports/probe_to_gated_integration_repair_report.md"),
    Path("artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json"),
    Path("artifacts/tables/probe_reference_capture_for_gated_integration_table.csv"),
    Path("artifacts/reports/probe_reference_capture_for_gated_integration_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json"),
    Path("artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv"),
    Path("artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json"),
    Path("artifacts/tables/followup_retry_after_source_repair_availability_table.csv"),
    Path("artifacts/reports/followup_retry_after_source_repair_report.md"),
)
READ_ONLY_INPUTS: Final[tuple[Path, ...]] = (
    B137_ARTIFACTS + B135_ARTIFACTS + PRIOR_ARTIFACTS
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "candidate_cause",
    "status",
    "evidence_artifact_or_source",
    "evidence_field_path",
    "rationale",
    "next_action_implication",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Read-only inputs",
    "## Observed B137 state",
    "## Diagnosis findings",
    "## Ruled-in causes",
    "## Ruled-out causes",
    "## Remaining unknowns",
    "## Claim boundaries",
    "## Recommended next gate",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_unavailable_state_as_metric_failure_claim",
    "no_retry_success_as_model_correctness_claim",
    "no_target_repair_success_guarantee_claim",
    "no_diagnosis_completeness_guarantee_claim",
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
    "unavailable state proves metric failure",
    "retry proves model correctness",
    "target repair guarantees success",
    "diagnosis is complete",
    "model " + "outperforms baseline",
    "baseline " + "outperforms model",
    "paper comparison " + "succeeded",
    "paper reproduction " + "succeeded",
    "reproduces " + "paper",
    "matches " + "paper",
    "performance " + "improved",
    "performance " + "regressed",
    "latency " + "advantage",
    "throughput " + "advantage",
    "lower " + "ler",
    "higher " + "ler",
    "accuracy " + "improved",
    "threshold optimization succeeded",
    "production threshold selected",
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
            raise FileNotFoundError("approved read-only input is missing")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError("B139PSXDI artifacts already exist")


def validate_b138_approval() -> dict[str, Any]:
    """Validate B138 approval metadata and return it."""

    from cascade_decoding.evaluation.post_retry_target_binding_unavailable_diagnosis_approval import (
        get_post_retry_target_binding_unavailable_diagnosis_approval_metadata,
        validate_post_retry_target_binding_unavailable_diagnosis_approval_metadata,
    )

    metadata = get_post_retry_target_binding_unavailable_diagnosis_approval_metadata()
    validate_post_retry_target_binding_unavailable_diagnosis_approval_metadata(metadata)
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B138 generated artifact paths mismatch")
    if metadata["future_output_schema"]["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B138 future schema version mismatch")
    if metadata["future_expected_artifact_inventory"] != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B138 future artifact inventory mismatch")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B138 approved a forbidden operation")
    return metadata


def load_static_inputs() -> dict[str, Any]:
    """Load only approved static artifacts and source metadata."""

    _require_files(READ_ONLY_INPUTS)
    b137_records = _read_jsonl(B137_ARTIFACTS[0])
    b137_summary = _read_json(B137_ARTIFACTS[1])
    b135_repair = _read_json(B135_ARTIFACTS[0])
    if b137_summary.get("artifact_policy") != SOURCE_B137_POLICY:
        raise ValueError("B137 policy mismatch")
    if b135_repair.get("artifact_policy") != SOURCE_B135_POLICY:
        raise ValueError("B135 policy mismatch")
    if len(b137_records) != 8:
        raise ValueError("B137 record count mismatch")
    return {
        "b137_records": b137_records,
        "b137_summary": b137_summary,
        "b135_repair": b135_repair,
    }


def build_evidence_references() -> list[dict[str, str]]:
    """Return fixed evidence references for the diagnosis."""

    return [
        {
            "evidence_id": "b137_summary_target_unavailable",
            "artifact_or_source": str(B137_ARTIFACTS[1]),
            "field_path": "target_gt_obs_binding_validation_status.target_value_availability",
            "observed_value": "UNAVAILABLE",
        },
        {
            "evidence_id": "b137_records_target_null",
            "artifact_or_source": str(B137_ARTIFACTS[0]),
            "field_path": "records[*].target_value_if_available",
            "observed_value": "null for all bounded records",
        },
        {
            "evidence_id": "b137_records_gt_obs_null",
            "artifact_or_source": str(B137_ARTIFACTS[0]),
            "field_path": "records[*].gt_obs_if_available",
            "observed_value": "null for all bounded records",
        },
        {
            "evidence_id": "b135_contract_not_materialized",
            "artifact_or_source": str(B135_ARTIFACTS[0]),
            "field_path": "future_retry_target_binding_readiness.target_values_materialized",
            "observed_value": "false",
        },
        {
            "evidence_id": "b137_binding_pass",
            "artifact_or_source": str(B137_ARTIFACTS[1]),
            "field_path": "target_gt_obs_binding_validation_status.status",
            "observed_value": "PASS",
        },
        {
            "evidence_id": "b137_no_model_paths",
            "artifact_or_source": str(B137_ARTIFACTS[1]),
            "field_path": "execution_boundary_metadata",
            "observed_value": "model/checkpoint/metric/training paths false",
        },
    ]


def build_unavailable_reason_candidates() -> list[dict[str, Any]]:
    """Build candidate causes with diagnosis status."""

    return [
        {
            "candidate_cause": "target_candidate_values_not_materialized_in_b137_records",
            "status": "ruled_in",
            "evidence_ids": [
                "b137_summary_target_unavailable",
                "b137_records_target_null",
                "b137_records_gt_obs_null",
            ],
            "rationale": (
                "B137 validated the binding contract but all bounded records keep "
                "target_value_if_available and gt_obs_if_available unavailable."
            ),
            "next_action_implication": RECOMMENDED_NEXT_GATE,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        {
            "candidate_cause": "b135_contract_defined_without_value_materialization",
            "status": "ruled_in",
            "evidence_ids": ["b135_contract_not_materialized"],
            "rationale": (
                "B135 defined candidate fields, aliases, priority, and unavailable "
                "reason preservation, while explicitly not materializing target values."
            ),
            "next_action_implication": RECOMMENDED_NEXT_GATE,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        {
            "candidate_cause": "target_binding_schema_failure",
            "status": "ruled_out",
            "evidence_ids": ["b137_binding_pass"],
            "rationale": "B137 reports target/gt_obs binding validation status PASS.",
            "next_action_implication": "do_not_repair_binding_schema_from_this_evidence",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        {
            "candidate_cause": "decoder_or_model_failure",
            "status": "ruled_out",
            "evidence_ids": ["b137_no_model_paths"],
            "rationale": (
                "B137 did not run model inference, checkpoint loading, or metrics, "
                "so unavailable target state is not evidence of decoder/model failure."
            ),
            "next_action_implication": "do_not_open_model_performance_claim",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        {
            "candidate_cause": "upstream_same_sample_target_materialization_path_missing",
            "status": "unknown",
            "evidence_ids": [
                "b137_records_target_null",
                "b135_contract_not_materialized",
            ],
            "rationale": (
                "Static artifacts show missing materialized target candidates, but "
                "the approved evidence does not identify the upstream source path "
                "that should provide same-sample gt_obs values."
            ),
            "next_action_implication": RECOMMENDED_NEXT_GATE,
            "claim_boundary": CLAIM_BOUNDARY,
        },
    ]


def build_diagnosis_artifact() -> dict[str, Any]:
    """Build the B139 diagnosis JSON artifact."""

    approval = validate_b138_approval()
    inputs = load_static_inputs()
    b137_summary = inputs["b137_summary"]
    b137_records = inputs["b137_records"]
    b135_repair = inputs["b135_repair"]
    candidates = build_unavailable_reason_candidates()
    ruled_in = [item for item in candidates if item["status"] == "ruled_in"]
    ruled_out = [item for item in candidates if item["status"] == "ruled_out"]
    unknowns = [item for item in candidates if item["status"] == "unknown"]
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "task_id": "B139PSXDI",
        "source_head_used": SOURCE_APPROVAL_COMMIT,
        "approval_head_used": SOURCE_APPROVAL_COMMIT,
        "read_only_input_references": [str(path) for path in READ_ONLY_INPUTS],
        "static_source_input_references": [str(path) for path in STATIC_SOURCE_INPUTS],
        "diagnosis_execution_status": {
            "status": "completed_static_artifact_level_only",
            "diagnosis_executed": True,
            "retry_execution": False,
            "export_materialization": False,
            "per_sample_export": False,
            "model_inference": False,
            "checkpoint_loading": False,
            "torch_stim_pymatching": False,
            "training_benchmark_timing": False,
            "metric_computation": False,
            "source_repair": False,
            "score_prediction_repair": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_value_state": {
            "state": "UNAVAILABLE",
            "available": False,
            "all_b137_records_target_value_null": all(
                record.get("target_value_if_available") is None for record in b137_records
            ),
            "evidence_reference": "b137_records_target_null",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "gt_obs_value_state": {
            "state": "UNAVAILABLE",
            "available": False,
            "all_b137_records_gt_obs_null": all(
                record.get("gt_obs_if_available") is None for record in b137_records
            ),
            "evidence_reference": "b137_records_gt_obs_null",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_gt_obs_binding_validation_status_from_b137": (
            b137_summary["target_gt_obs_binding_validation_status"]
        ),
        "b135_target_binding_readiness": (
            b135_repair["future_retry_target_binding_readiness"]
        ),
        "unavailable_reason_candidates": candidates,
        "evidence_references": build_evidence_references(),
        "ruled_in_causes": ruled_in,
        "ruled_out_causes": ruled_out,
        "remaining_unknowns": unknowns,
        "recommended_next_gate": {
            "gate_name": RECOMMENDED_NEXT_GATE,
            "gate_type": "approval_only",
            "rationale": (
                "The next bounded gate should inspect how same-sample target or "
                "gt_obs values become materialized for retry records."
            ),
            "execute_now": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "claim_boundaries": {claim: True for claim in CLOSED_CLAIMS},
        "execution_boundary_metadata": {
            "boundary_id": "controlled_static_artifact_diagnosis_after_b135_and_b137",
            "static_artifact_level_only": True,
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
            "source_repair": False,
            "score_prediction_repair": False,
            "raw_tensor_export": False,
            "optional_debug_checkpoint_usage": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "required_next_audit": REQUIRED_NEXT_AUDIT,
        "approval_future_schema": approval["future_output_schema"],
    }
    validate_diagnosis_artifact(artifact)
    return artifact


def validate_diagnosis_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B139 diagnosis JSON artifact."""

    required_keys = {
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "static_source_input_references",
        "diagnosis_execution_status",
        "target_value_state",
        "gt_obs_value_state",
        "target_gt_obs_binding_validation_status_from_b137",
        "unavailable_reason_candidates",
        "evidence_references",
        "ruled_in_causes",
        "ruled_out_causes",
        "remaining_unknowns",
        "recommended_next_gate",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "generated_artifact_paths",
    }
    if not required_keys <= set(artifact):
        raise ValueError("B139 diagnosis schema missing required fields")
    if artifact["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B139 schema version mismatch")
    if artifact["artifact_policy"] != ARTIFACT_POLICY:
        raise ValueError("B139 policy mismatch")
    if artifact["target_value_state"]["state"] != "UNAVAILABLE":
        raise ValueError("B139 target state mismatch")
    if artifact["static_source_input_references"] != [
        str(path) for path in STATIC_SOURCE_INPUTS
    ]:
        raise ValueError("B139 static source input reference mismatch")
    if artifact["gt_obs_value_state"]["state"] != "UNAVAILABLE":
        raise ValueError("B139 gt_obs state mismatch")
    if artifact["target_gt_obs_binding_validation_status_from_b137"]["status"] != "PASS":
        raise ValueError("B139 B137 binding status mismatch")
    if not artifact["ruled_in_causes"]:
        raise ValueError("B139 ruled-in causes missing")
    if not artifact["ruled_out_causes"]:
        raise ValueError("B139 ruled-out causes missing")
    if not artifact["remaining_unknowns"]:
        raise ValueError("B139 remaining unknowns missing")
    if artifact["recommended_next_gate"]["gate_name"] != RECOMMENDED_NEXT_GATE:
        raise ValueError("B139 recommended next gate mismatch")
    if artifact["generated_artifact_inventory_delta"] != GENERATED_ARTIFACT_INVENTORY_DELTA:
        raise ValueError("B139 artifact inventory delta mismatch")
    if artifact["generated_artifact_paths"] != [str(path) for path in GENERATED_ARTIFACT_PATHS]:
        raise ValueError("B139 generated artifact path mismatch")
    for key, value in artifact["execution_boundary_metadata"].items():
        if key in {"boundary_id", "claim_boundary"}:
            continue
        if key == "static_artifact_level_only":
            if value is not True:
                raise ValueError("B139 static-only boundary mismatch")
        elif value is not False:
            raise ValueError(f"B139 forbidden boundary opened: {key}")
    for claim in CLOSED_CLAIMS:
        if artifact["claim_boundaries"].get(claim) is not True:
            raise ValueError(f"B139 closed claim missing: {claim}")
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))


def build_diagnosis_table(artifact: dict[str, Any]) -> str:
    """Build the B139 diagnosis CSV table."""

    validate_diagnosis_artifact(artifact)
    evidence_by_id = {
        item["evidence_id"]: item for item in artifact["evidence_references"]
    }
    lines = [",".join(CSV_COLUMNS)]
    for candidate in artifact["unavailable_reason_candidates"]:
        first_evidence = evidence_by_id[candidate["evidence_ids"][0]]
        row = {
            "candidate_cause": candidate["candidate_cause"],
            "status": candidate["status"],
            "evidence_artifact_or_source": first_evidence["artifact_or_source"],
            "evidence_field_path": first_evidence["field_path"],
            "rationale": candidate["rationale"],
            "next_action_implication": candidate["next_action_implication"],
        }
        lines.append(",".join(_csv_cell(row[column]) for column in CSV_COLUMNS))
    table = "\n".join(lines) + "\n"
    validate_diagnosis_table(table)
    return table


def validate_diagnosis_table(text: str) -> None:
    """Validate B139 diagnosis table text."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0].keys()) != list(CSV_COLUMNS):
        raise ValueError("B139 diagnosis table columns mismatch")
    statuses = {row["status"] for row in rows}
    if not {"ruled_in", "ruled_out", "unknown"} <= statuses:
        raise ValueError("B139 diagnosis table status coverage mismatch")
    _assert_no_forbidden_claim_language(text)


def build_diagnosis_report(artifact: dict[str, Any]) -> str:
    """Build the B139 diagnosis report markdown."""

    validate_diagnosis_artifact(artifact)
    lines = [
        "# Post-retry target-binding unavailable diagnosis report",
        "",
        "## Scope",
        "Repository-internal descriptive-only/no-claim static artifact diagnosis.",
        "B139 diagnoses why target values remain unavailable after B135 and B137.",
        "",
        "## Read-only inputs",
        "B137 retry artifacts, B135 target/gt_obs binding artifacts, approval metadata, and prior diagnosis/repair/retry artifacts were used as read-only evidence.",
        "",
        "## Observed B137 state",
        "B137 retry-after-target-binding-repair executed inside the bounded approval.",
        "B137 target/gt_obs binding validation status was PASS.",
        "Target value state remains UNAVAILABLE.",
        "gt_obs value state remains UNAVAILABLE.",
        "UNAVAILABLE is not decoder failure, model failure, or metric failure.",
        "",
        "## Diagnosis findings",
        "The bounded evidence supports a target-materialization gap rather than a target-binding schema failure.",
        "No LER, accuracy, or performance conclusion is available from this diagnosis.",
        "",
        "## Ruled-in causes",
    ]
    for cause in artifact["ruled_in_causes"]:
        lines.append(f"{cause['candidate_cause']}: {cause['rationale']}")
    lines.extend(["", "## Ruled-out causes"])
    for cause in artifact["ruled_out_causes"]:
        lines.append(f"{cause['candidate_cause']}: {cause['rationale']}")
    lines.extend(["", "## Remaining unknowns"])
    for cause in artifact["remaining_unknowns"]:
        lines.append(f"{cause['candidate_cause']}: {cause['rationale']}")
    lines.extend(
        [
            "",
            "## Claim boundaries",
            "No unavailable-state-as-decoder-failure claim is made.",
            "No unavailable-state-as-model-failure claim is made.",
            "No unavailable-state-as-metric-failure claim is made.",
            "No model accuracy, checkpoint performance, LER direction, model-vs-baseline ordering, statistical significance, speedup, paper comparison, or reproduction claim is made.",
            "",
            "## Recommended next gate",
            f"{artifact['recommended_next_gate']['gate_name']}",
        ]
    )
    report = "\n".join(lines) + "\n"
    validate_diagnosis_report(report)
    return report


def validate_diagnosis_report(text: str) -> None:
    """Validate B139 diagnosis report text."""

    if not text.startswith("# Post-retry target-binding unavailable diagnosis report\n"):
        raise ValueError("B139 report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"B139 report section missing: {section}")
    required = (
        "B137 target/gt_obs binding validation status was PASS.",
        "Target value state remains UNAVAILABLE.",
        "gt_obs value state remains UNAVAILABLE.",
        "UNAVAILABLE is not decoder failure, model failure, or metric failure.",
        "No LER, accuracy, or performance conclusion is available from this diagnosis.",
        RECOMMENDED_NEXT_GATE,
    )
    for phrase in required:
        if phrase not in text:
            raise ValueError(f"B139 report phrase missing: {phrase}")
    _assert_no_forbidden_claim_language(text)


def write_post_retry_target_binding_unavailable_diagnosis_artifacts() -> dict[str, Any]:
    """Write exactly three approved B139 diagnosis artifacts."""

    validate_b138_approval()
    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B139PSXDI requires pre-generation artifact inventory 116")
    _validate_future_artifacts_absent()
    artifact = build_diagnosis_artifact()
    table = build_diagnosis_table(artifact)
    report = build_diagnosis_report(artifact)
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / DIAGNOSIS_JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / DIAGNOSIS_TABLE_PATH).write_text(table, encoding="utf-8")
    (root / DIAGNOSIS_REPORT_PATH).write_text(report, encoding="utf-8")
    validate_post_retry_target_binding_unavailable_diagnosis_generated_files()
    return {"generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS]}


def validate_post_retry_target_binding_unavailable_diagnosis_generated_files() -> None:
    """Validate generated B139 artifacts."""

    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        if not (root / path).is_file() or (root / path).is_symlink():
            raise FileNotFoundError("B139 diagnosis artifact is missing")
    artifact = _read_json(DIAGNOSIS_JSON_PATH)
    validate_diagnosis_artifact(artifact)
    validate_diagnosis_table((root / DIAGNOSIS_TABLE_PATH).read_text(encoding="utf-8"))
    validate_diagnosis_report((root / DIAGNOSIS_REPORT_PATH).read_text(encoding="utf-8"))
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B139PSXDI expected post-generation artifact inventory 119")


def _csv_cell(value: object) -> str:
    text = str(value)
    if "," in text or '"' in text:
        return '"' + text.replace('"', '""') + '"'
    return text


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in FORBIDDEN_CLAIM_PHRASES:
        if phrase in lowered:
            raise ValueError(f"forbidden claim phrase present: {phrase}")
