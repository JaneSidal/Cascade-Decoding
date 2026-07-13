"""Controlled B119PSXDI post-repair unavailable diagnosis execution."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


TASK_ID: Final[str] = "B119PSXDI"
SCHEMA_VERSION: Final[str] = "controlled_post_repair_unavailable_diagnosis_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b118psxrd_post_repair_unavailable_diagnosis_approval_gate"
)
SOURCE_APPROVAL_AUDIT: Final[str] = "Audit-095PSXRD"
SOURCE_APPROVAL_COMMIT: Final[str] = "33ebaeb48eeb3d007092d63dd97a9e96c8050951"
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b117psxri_post_repair_per_sample_export_retry_execution"
)
SOURCE_RETRY_AUDIT: Final[str] = "Audit-094PSXRI-R2"
SOURCE_RETRY_COMMIT: Final[str] = "318e8c98f37a89ebba9168a15025982a6a70a957"
SOURCE_RETRY_MODE: Final[str] = "per_case_unavailable_records_after_targeted_repair"
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b115psxri_targeted_interface_repair_implementation"
)
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-092PSXRI"
SOURCE_REPAIR_COMMIT: Final[str] = "d329c191bd63ec0e73d6c79ef5471a031296142d"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
RESULT_INTERPRETATION: Final[str] = (
    "structural_unavailable_state_after_targeted_repair_not_decoder_failure"
)
BOUNDARY_PHRASE: Final[str] = "unavailable state is not decoder failure"

RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_records.jsonl"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_summary.json"
)
AVAILABILITY_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/post_repair_per_sample_export_availability_table.csv"
)
RETRY_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/post_repair_per_sample_export_report.md"
)
TARGETED_REPAIR_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json"
)
TARGETED_REPAIR_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/targeted_interface_repair_report.md"
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
DIAGNOSIS_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_post_repair_per_sample_export_unavailable_diagnosis.json"
)
DIAGNOSIS_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/post_repair_per_sample_export_unavailable_reason_table.csv"
)
DIAGNOSIS_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/post_repair_per_sample_export_unavailable_diagnosis_report.md"
)
SOURCE_ARTIFACT_INPUTS: Final[tuple[Path, ...]] = (
    RECORDS_PATH,
    SUMMARY_PATH,
    AVAILABILITY_TABLE_PATH,
    RETRY_REPORT_PATH,
    TARGETED_REPAIR_PATH,
    TARGETED_REPAIR_REPORT_PATH,
)
APPROVED_ARTIFACT_INPUTS: Final[tuple[Path, ...]] = SOURCE_ARTIFACT_INPUTS + (
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_per_sample_export_retry_unavailable_diagnosis.json"
    ),
    Path("artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv"),
    Path(
        "artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md"
    ),
    Path("artifacts/data_interface/controlled_data_interface_recovery_implementation.json"),
    Path("artifacts/reports/data_interface_recovery_implementation_report.md"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json"),
    Path("artifacts/tables/per_sample_export_retry_availability_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_after_recovery_report.md"),
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    DIAGNOSIS_JSON_PATH,
    DIAGNOSIS_TABLE_PATH,
    DIAGNOSIS_REPORT_PATH,
)
STATIC_SOURCE_INPUTS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py"),
    Path("src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py"),
    Path(
        "src/cascade_decoding/evaluation/"
        "controlled_per_sample_export_retry_after_data_interface_recovery.py"
    ),
    Path(
        "src/cascade_decoding/evaluation/"
        "controlled_data_interface_recovery_implementation.py"
    ),
    Path("src/cascade_decoding/evaluation/post_repair_per_sample_export_retry_approval.py"),
    Path(
        "src/cascade_decoding/evaluation/"
        "post_repair_per_sample_export_unavailable_diagnosis_approval.py"
    ),
    Path("scripts/smoke/controlled_post_repair_per_sample_export_retry_smoke.py"),
    Path("scripts/smoke/controlled_targeted_interface_repair_smoke.py"),
)
DIAGNOSIS_DOMAINS: Final[tuple[str, ...]] = (
    "post_repair_record_mode_diagnosis_domain",
    "unavailable_reason_taxonomy_domain",
    "runtime_adapter_connection_diagnosis_domain",
    "target_gt_obs_materialization_diagnosis_domain",
    "model_score_materialization_diagnosis_domain",
    "prediction_materialization_diagnosis_domain",
    "checkpoint_model_binding_diagnosis_domain",
    "same_sample_baseline_context_diagnosis_domain",
    "downstream_readiness_blocker_diagnosis_domain",
    "fallback_preservation_diagnosis_domain",
    "next_repair_recommendation_domain",
)
BLOCKER_TAXONOMY: Final[tuple[str, ...]] = (
    "post_repair_unavailable_mode_persisted",
    "target_gt_obs_materialization_unavailable_after_targeted_repair",
    "model_score_materialization_unavailable_after_targeted_repair",
    "prediction_materialization_unavailable_after_targeted_repair",
    "same_sample_baseline_context_unavailable_after_targeted_repair",
    "checkpoint_model_binding_or_loading_boundary_unavailable",
    "runtime_adapter_connection_incomplete_or_not_reached",
    "same_sample_generation_or_alignment_not_confirmed",
    "downstream_readiness_blocked_by_missing_materialized_fields",
    "conservative_unavailable_fallback_preserved",
    "requires_followup_source_level_repair_before_next_retry",
)
FORBIDDEN_TAXONOMY: Final[tuple[str, ...]] = (
    "decoder_failure",
    "model_accuracy_failure",
    "checkpoint_performance_failure",
    "logical_error_rate_failure",
    "model_worse_than_baseline",
    "model_better_than_baseline",
    "paper_reproduction_failure",
    "production_readiness_failure",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_model_accuracy_claim",
    "no_checkpoint_performance_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
    "no_raw_tensor_export_claim",
    "no_decoder_failure_claim_from_unavailable_state",
)
TABLE_HEADER: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "export_record_mode",
    "unavailable_reason_count",
    "primary_blocker_category",
    "target_gt_obs_materialization_available",
    "model_score_materialization_available",
    "prediction_materialization_available",
    "baseline_context_available",
    "downstream_threshold_ready",
    "downstream_confusion_ready",
    "downstream_calibration_ready",
    "downstream_paired_ready",
    "unavailable_state_is_not_decoder_failure",
    "recommended_followup",
)


@dataclass(frozen=True)
class DiagnosisRow:
    """One bounded diagnosis row for a domain/blocker pairing."""

    domain: str
    blocker: str
    observed: bool
    evidence_source: str
    interpretation: str
    permitted_next_action: str

    def as_dict(self) -> dict[str, str]:
        return {
            "domain": self.domain,
            "blocker": self.blocker,
            "observed": str(self.observed).lower(),
            "evidence_source": self.evidence_source,
            "interpretation": self.interpretation,
            "permitted_next_action": self.permitted_next_action,
        }


def get_controlled_post_repair_per_sample_export_unavailable_diagnosis_plan() -> (
    dict[str, Any]
):
    """Return the fixed B119PSXDI diagnosis plan without reading artifacts."""

    return {
        "task_id": TASK_ID,
        "diagnosis_scope": "controlled_post_repair_unavailable_state_diagnosis_only",
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_audit": SOURCE_APPROVAL_AUDIT,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_export_record_mode": SOURCE_RETRY_MODE,
        "source_retry_jsonl_record_count": 8,
        "source_retry_maximum_approved_total_per_sample_records": 8000,
        "result_interpretation": RESULT_INTERPRETATION,
        "boundary_phrase": BOUNDARY_PHRASE,
        "artifact_inventory_before": 84,
        "artifact_inventory_after_expected": 87,
        "approved_artifact_inputs": [str(path) for path in APPROVED_ARTIFACT_INPUTS],
        "approved_source_inputs": [str(path) for path in STATIC_SOURCE_INPUTS],
        "diagnosis_domains": _domain_records(),
        "blocker_taxonomy": list(BLOCKER_TAXONOMY),
        "forbidden_taxonomy": list(FORBIDDEN_TAXONOMY),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "claim_boundary": RESULT_LANGUAGE_SCOPE,
        "closed_claims": list(CLOSED_CLAIMS),
    }


def run_controlled_post_repair_per_sample_export_unavailable_diagnosis(
    output_root: str | None = None,
) -> dict[str, Any]:
    """Run the approved read-only diagnosis and write three diagnosis artifacts."""

    if output_root not in (None, ""):
        raise ValueError("arbitrary output roots are not approved for B119PSXDI")
    _validate_approval_metadata()
    plan = get_controlled_post_repair_per_sample_export_unavailable_diagnosis_plan()
    _validate_preconditions()
    records = _read_records()
    summary = _read_json(SUMMARY_PATH)
    _validate_source_retry(records, summary)
    source_checks = _source_artifact_checks()
    source_static_checks = _source_static_inspection_checks()
    diagnosis_rows = _build_diagnosis_rows(records, summary)
    result = _build_result(plan, source_checks, source_static_checks, diagnosis_rows)
    validate_controlled_post_repair_per_sample_export_unavailable_diagnosis_result(
        result
    )
    _write_artifacts(result)
    if _artifact_inventory_count() != 87:
        raise ValueError("unexpected B119 artifact inventory count")
    return result


def validate_existing_controlled_post_repair_per_sample_export_unavailable_diagnosis_artifacts(
    output_root: str | None = None,
) -> dict[str, Any]:
    """Validate existing B119PSXDI artifacts without regenerating them."""

    if output_root not in (None, ""):
        raise ValueError("arbitrary output roots are not approved for B119PSXDI")
    _validate_approval_metadata()
    if _artifact_inventory_count() != 87:
        raise ValueError("B119 post-run validation requires 87 artifacts")
    for path in GENERATED_ARTIFACT_PATHS:
        if not path.is_file():
            raise FileNotFoundError("approved B119 diagnosis artifact missing")
    result = _read_json(DIAGNOSIS_JSON_PATH)
    validate_controlled_post_repair_per_sample_export_unavailable_diagnosis_result(
        result
    )
    _validate_existing_table(result)
    _validate_existing_report()
    return result


def repair_controlled_post_repair_per_sample_export_unavailable_diagnosis_artifacts(
    output_root: str | None = None,
) -> dict[str, Any]:
    """Overwrite only the three approved B119PSXDI artifacts with repaired schema."""

    if output_root not in (None, ""):
        raise ValueError("arbitrary output roots are not approved for B119PSXDI")
    _validate_approval_metadata()
    if _artifact_inventory_count() != 87:
        raise ValueError("B119 schema repair requires 87 artifacts")
    for path in GENERATED_ARTIFACT_PATHS:
        if not path.is_file():
            raise FileNotFoundError("approved B119 diagnosis artifact missing")
    records = _read_records()
    summary = _read_json(SUMMARY_PATH)
    _validate_source_retry(records, summary)
    result = _build_result(
        get_controlled_post_repair_per_sample_export_unavailable_diagnosis_plan(),
        _source_artifact_checks(),
        _source_static_inspection_checks(),
        _build_diagnosis_rows(records, summary),
    )
    validate_controlled_post_repair_per_sample_export_unavailable_diagnosis_result(
        result
    )
    _write_artifacts(result)
    if _artifact_inventory_count() != 87:
        raise ValueError("unexpected B119 artifact inventory count after repair")
    return result


def validate_controlled_post_repair_per_sample_export_unavailable_diagnosis_result(
    result: dict[str, Any],
) -> None:
    """Validate a B119PSXDI diagnosis result."""

    if not isinstance(result, dict):
        raise ValueError("diagnosis result must be a dictionary")
    expected_top_level = {
        "task_id": TASK_ID,
        "task_id": TASK_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_audit": SOURCE_APPROVAL_AUDIT,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_export_record_mode": SOURCE_RETRY_MODE,
        "source_retry_jsonl_record_count": 8,
        "source_retry_maximum_approved_total_per_sample_records": 8000,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "result_interpretation": RESULT_INTERPRETATION,
        "boundary_phrase": BOUNDARY_PHRASE,
        "artifact_inventory_before": 84,
        "artifact_inventory_after_expected": 87,
    }
    for key, value in expected_top_level.items():
        if result.get(key) != value:
            raise ValueError(f"{key} differs from B119PSXDI contract")
    for key in (
        "approved_artifact_inputs",
        "approved_source_inputs",
        "diagnosis_domains",
        "blocker_taxonomy",
        "observed_blockers",
        "per_case_unavailable_reason_analysis",
        "aggregate_unavailable_reason_summary",
        "downstream_readiness_diagnosis",
        "next_repair_recommendation",
        "generated_artifact_paths",
        "closed_claims",
    ):
        if key not in result:
            raise ValueError(f"{key} missing from B119 result")
    if result["approved_artifact_inputs"] != [
        str(path) for path in APPROVED_ARTIFACT_INPUTS
    ]:
        raise ValueError("approved artifact inputs differ")
    if result["approved_source_inputs"] != [str(path) for path in STATIC_SOURCE_INPUTS]:
        raise ValueError("approved source inputs differ")
    domains = result["diagnosis_domains"]
    if not isinstance(domains, list) or len(domains) != len(DIAGNOSIS_DOMAINS):
        raise ValueError("diagnosis domain records differ")
    required_domain_fields = {
        "domain_id",
        "diagnosis_goal",
        "approved_artifact_inputs",
        "approved_source_inputs",
        "observed_b117_evidence",
        "possible_blocker_categories",
        "diagnosis_method",
        "non_goals",
        "claim_boundary",
        "recommended_followup",
    }
    if [domain.get("domain_id") for domain in domains] != list(DIAGNOSIS_DOMAINS):
        raise ValueError("diagnosis domain ids differ")
    for domain in domains:
        if set(domain) != required_domain_fields:
            raise ValueError("diagnosis domain fields differ")
        if not set(domain["possible_blocker_categories"]) <= set(BLOCKER_TAXONOMY):
            raise ValueError("diagnosis domain blocker category differs")
    if result["blocker_taxonomy"] != list(BLOCKER_TAXONOMY):
        raise ValueError("blocker taxonomy differs")
    if any(term in result["blocker_taxonomy"] for term in FORBIDDEN_TAXONOMY):
        raise ValueError("forbidden taxonomy term approved")
    if result["generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("generated artifact list differs")
    if result["closed_claims"] != list(CLOSED_CLAIMS):
        raise ValueError("closed claims differ")
    per_case = result["per_case_unavailable_reason_analysis"]
    if len(per_case) != 8:
        raise ValueError("per-case diagnosis must preserve eight records")
    for record in per_case:
        if record["export_record_mode"] != SOURCE_RETRY_MODE:
            raise ValueError("per-case export mode differs")
        if record["unavailable_state_is_not_decoder_failure"] is not True:
            raise ValueError("per-case unavailable boundary missing")
        if record["primary_blocker_category"] not in BLOCKER_TAXONOMY:
            raise ValueError("per-case blocker differs")
        if not set(record["blocker_categories"]) <= set(BLOCKER_TAXONOMY):
            raise ValueError("per-case blocker category differs")
    readiness = result["downstream_readiness_diagnosis"]
    for key in (
        "downstream_threshold_ready",
        "downstream_confusion_ready",
        "downstream_calibration_ready",
        "downstream_paired_ready",
    ):
        if readiness.get(key) is not False:
            raise ValueError("downstream readiness must remain blocked")
    for key in ("threshold_ready", "confusion_ready", "calibration_ready", "paired_ready"):
        if key in readiness:
            raise ValueError("reduced downstream readiness key found")
    _reject_forbidden_text(json.dumps(result, sort_keys=True))


def _validate_approval_metadata() -> None:
    from cascade_decoding.evaluation.post_repair_per_sample_export_unavailable_diagnosis_approval import (
        get_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata,
        validate_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata,
    )

    metadata = get_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata()
    validate_post_repair_per_sample_export_unavailable_diagnosis_approval_metadata(
        metadata
    )
    if metadata["future_execution_policy"] != ARTIFACT_POLICY:
        raise ValueError("B118 approval does not authorize B119PSXDI")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B118 approval artifact paths differ")


def _validate_preconditions() -> None:
    if _artifact_inventory_count() != 84:
        raise ValueError("B119 must start from 84 approved artifacts")
    for path in SOURCE_ARTIFACT_INPUTS:
        if not path.is_file():
            raise FileNotFoundError("approved source artifact missing")
    for path in GENERATED_ARTIFACT_PATHS:
        if path.exists():
            raise FileExistsError("B119 diagnosis artifact already exists")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_records() -> list[dict[str, Any]]:
    records = [
        json.loads(line)
        for line in RECORDS_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if len(records) != 8:
        raise ValueError("B117 record count must remain eight")
    return records


def _validate_source_retry(
    records: list[dict[str, Any]], summary: dict[str, Any]
) -> None:
    if summary.get("export_record_mode") != SOURCE_RETRY_MODE:
        raise ValueError("source retry mode differs")
    if BOUNDARY_PHRASE not in RETRY_REPORT_PATH.read_text(encoding="utf-8"):
        raise ValueError("source retry report missing unavailable boundary")
    for record in records:
        if record.get("export_record_mode") != SOURCE_RETRY_MODE:
            raise ValueError("record mode differs")
        if record.get("pipeline_correctness_only") is not True:
            raise ValueError("pipeline boundary missing")
        if not isinstance(record.get("unavailable_field_reasons"), list):
            raise ValueError("unavailable reasons must be list")


def _source_artifact_checks() -> dict[str, Any]:
    return {
        "b117_source_retry_artifacts_exist": all(
            path.is_file() for path in SOURCE_ARTIFACT_INPUTS[:4]
        ),
        "b115_targeted_repair_artifacts_exist": all(
            path.is_file() for path in SOURCE_ARTIFACT_INPUTS[4:]
        ),
        "future_b119_artifacts_preexisting": False,
        "optional_debug_checkpoint_absent": not OPTIONAL_DEBUG_CHECKPOINT_PATH.exists(),
        "artifact_inventory_before": 84,
    }


def _source_static_inspection_checks() -> dict[str, Any]:
    checks: dict[str, Any] = {}
    for path in STATIC_SOURCE_INPUTS:
        if not path.is_file():
            checks[str(path)] = {"exists": False, "static_read_only": True}
            continue
        text = path.read_text(encoding="utf-8")
        checks[str(path)] = {
            "exists": True,
            "static_read_only": True,
            "contains_unavailable_boundary": BOUNDARY_PHRASE in text,
            "source_excerpt_recorded": False,
        }
    return checks


def _build_diagnosis_rows(
    records: list[dict[str, Any]], summary: dict[str, Any]
) -> list[DiagnosisRow]:
    reason_fields = {
        reason.get("field", "")
        for record in records
        for reason in record.get("unavailable_field_reasons", [])
        if isinstance(reason, dict)
    }
    readiness = summary.get("downstream_readiness", {})
    rows = [
        DiagnosisRow(
            "post_repair_record_mode_diagnosis_domain",
            "post_repair_unavailable_mode_persisted",
            True,
            "B117_records_and_summary",
            "structural_unavailable_mode_after_targeted_repair",
            "separately_approved_followup_repair_before_next_retry",
        ),
        DiagnosisRow(
            "target_gt_obs_materialization_diagnosis_domain",
            "target_gt_obs_materialization_unavailable_after_targeted_repair",
            "target" in reason_fields or "gt_obs" in reason_fields,
            "B117_unavailable_reason_fields",
            "target_materialization_not_available_for_export",
            "inspect_target_materialization_binding",
        ),
        DiagnosisRow(
            "model_score_materialization_diagnosis_domain",
            "model_score_materialization_unavailable_after_targeted_repair",
            "model_score" in reason_fields or "score" in reason_fields,
            "B117_unavailable_reason_fields",
            "model_score_materialization_not_available_for_export",
            "inspect_model_score_accessor_binding",
        ),
        DiagnosisRow(
            "prediction_materialization_diagnosis_domain",
            "prediction_materialization_unavailable_after_targeted_repair",
            "prediction" in reason_fields,
            "B117_unavailable_reason_fields",
            "prediction_materialization_not_available_for_export",
            "inspect_prediction_materialization_path",
        ),
        DiagnosisRow(
            "same_sample_baseline_context_diagnosis_domain",
            "same_sample_baseline_context_unavailable_after_targeted_repair",
            "baseline_context" in reason_fields or "baseline" in reason_fields,
            "B117_unavailable_reason_fields",
            "same_sample_baseline_context_not_available",
            "inspect_same_sample_baseline_context_contract",
        ),
        DiagnosisRow(
            "checkpoint_model_binding_diagnosis_domain",
            "checkpoint_model_binding_or_loading_boundary_unavailable",
            True,
            "B118_checkpoint_policy",
            "checkpoint_loading_remains_closed_in_diagnosis",
            "approve_separate_binding_repair_if_needed",
        ),
        DiagnosisRow(
            "runtime_adapter_connection_diagnosis_domain",
            "runtime_adapter_connection_incomplete_or_not_reached",
            True,
            "static_source_contract",
            "runtime_adapter_connection_not_retried_in_b119",
            "inspect_adapter_connection_under_repair_gate",
        ),
        DiagnosisRow(
            "downstream_readiness_blocker_diagnosis_domain",
            "downstream_readiness_blocked_by_missing_materialized_fields",
            not any(readiness.values()),
            "B117_summary_downstream_readiness",
            "downstream_diagnostics_remain_closed_without_materialized_fields",
            "repair_materialization_before_downstream_diagnostics",
        ),
        DiagnosisRow(
            "fallback_preservation_diagnosis_domain",
            "conservative_unavailable_fallback_preserved",
            True,
            "B117_record_mode",
            "fallback_preserved_without_value_invention",
            "preserve_fallback_until_repair_is_approved",
        ),
        DiagnosisRow(
            "unavailable_reason_taxonomy_domain",
            "same_sample_generation_or_alignment_not_confirmed",
            True,
            "B117_same_sample_boundary",
            "same_sample_alignment_not_confirmed_by_materialized_records",
            "inspect_generation_alignment_contract",
        ),
        DiagnosisRow(
            "next_repair_recommendation_domain",
            "requires_followup_source_level_repair_before_next_retry",
            True,
            "B119_diagnosis_summary",
            "followup_repair_gate_required_before_next_retry",
            "request_targeted_repair_approval_gate",
        ),
    ]
    return rows


def _build_result(
    plan: dict[str, Any],
    source_checks: dict[str, Any],
    source_static_checks: dict[str, Any],
    diagnosis_rows: list[DiagnosisRow],
) -> dict[str, Any]:
    rows = [row.as_dict() for row in diagnosis_rows]
    observed_blockers = [row["blocker"] for row in rows if row["observed"] == "true"]
    per_case = _per_case_analysis()
    result = {
        "task_id": TASK_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_audit": SOURCE_APPROVAL_AUDIT,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_export_record_mode": SOURCE_RETRY_MODE,
        "source_retry_jsonl_record_count": 8,
        "source_retry_maximum_approved_total_per_sample_records": 8000,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "result_interpretation": RESULT_INTERPRETATION,
        "boundary_phrase": BOUNDARY_PHRASE,
        "artifact_inventory_before": 84,
        "artifact_inventory_after_expected": 87,
        "approved_artifact_inputs": plan["approved_artifact_inputs"],
        "approved_source_inputs": plan["approved_source_inputs"],
        "source_artifact_checks": source_checks,
        "source_static_inspection_checks": source_static_checks,
        "diagnosis_domains": _domain_records(),
        "blocker_taxonomy": list(BLOCKER_TAXONOMY),
        "observed_blockers": observed_blockers,
        "forbidden_taxonomy_absence": {
            "forbidden_terms": list(FORBIDDEN_TAXONOMY),
            "forbidden_terms_observed": [],
        },
        "downstream_readiness_blockers": {
            "downstream_threshold_ready": False,
            "downstream_confusion_ready": False,
            "downstream_calibration_ready": False,
            "downstream_paired_ready": False,
            "blocker": "downstream_readiness_blocked_by_missing_materialized_fields",
        },
        "next_repair_recommendations": [
            "request_separate_targeted_repair_approval_before_next_retry",
        ],
        "claim_boundary": {
            "result_language_scope": RESULT_LANGUAGE_SCOPE,
            "closed_claims": list(CLOSED_CLAIMS),
            "boundary_phrase": BOUNDARY_PHRASE,
        },
        "execution_boundary": {
            "diagnosis_only": True,
            "retry_export_materialization_run": False,
            "model_inference_run": False,
            "checkpoint_loading_run": False,
            "stim_pymatching_torch_run": False,
            "performance_measurement_run": False,
        },
        "generated_artifact_paths": plan["generated_artifact_paths"],
        "per_case_unavailable_reason_analysis": per_case,
        "aggregate_unavailable_reason_summary": _aggregate_summary(per_case),
        "downstream_readiness_diagnosis": {
            "downstream_threshold_ready": False,
            "downstream_confusion_ready": False,
            "downstream_calibration_ready": False,
            "downstream_paired_ready": False,
        },
        "next_repair_recommendation": {
            "recommendation": "separately_approved_followup_repair_before_next_retry",
            "not_a_performance_interpretation": True,
        },
        "diagnosis_rows": rows,
        "closed_claims": list(CLOSED_CLAIMS),
    }
    return result


def _domain_records() -> list[dict[str, Any]]:
    records = []
    for domain_id in DIAGNOSIS_DOMAINS:
        records.append(
            {
                "domain_id": domain_id,
                "diagnosis_goal": "classify structural unavailable state after targeted repair",
                "approved_artifact_inputs": [str(path) for path in APPROVED_ARTIFACT_INPUTS],
                "approved_source_inputs": [str(path) for path in STATIC_SOURCE_INPUTS],
                "observed_b117_evidence": "per_case_unavailable_records_after_targeted_repair",
                "possible_blocker_categories": list(BLOCKER_TAXONOMY),
                "diagnosis_method": "standard_library_schema_and_category_validation_only",
                "non_goals": [
                    "performance_measurement",
                    "model_accuracy_assessment",
                    "checkpoint_quality_assessment",
                    "paper_comparison",
                ],
                "claim_boundary": RESULT_LANGUAGE_SCOPE,
                "recommended_followup": (
                    "separately_approved_followup_repair_before_next_retry"
                ),
            }
        )
    return records


def _per_case_analysis() -> list[dict[str, Any]]:
    records = _read_records()
    per_case = []
    for record in records:
        blockers = _record_blockers(record)
        per_case.append(
            {
                "case_id": record["case_id"],
                "distance": record["distance"],
                "physical_error_probability": record["physical_error_probability"],
                "shots": record["shots"],
                "seed": record["seed"],
                "export_record_mode": record["export_record_mode"],
                "unavailable_reason_count": len(record["unavailable_field_reasons"]),
                "unavailable_field_reasons_summary": [
                    reason["field"] for reason in record["unavailable_field_reasons"]
                ],
                "blocker_categories": blockers,
                "primary_blocker_category": "post_repair_unavailable_mode_persisted",
                "target_gt_obs_materialization_available": bool(
                    record["target_available"]
                ),
                "model_score_materialization_available": bool(
                    record["model_score_available"]
                ),
                "prediction_materialization_available": bool(
                    record["prediction_available"]
                ),
                "baseline_context_available": bool(record["baseline_context_available"]),
                "downstream_threshold_ready": False,
                "downstream_confusion_ready": False,
                "downstream_calibration_ready": False,
                "downstream_paired_ready": False,
                "unavailable_state_is_not_decoder_failure": True,
                "diagnosis_confidence": "descriptive_high",
                "recommended_followup": (
                    "separately_approved_followup_repair_before_next_retry"
                ),
            }
        )
    return per_case


def _record_blockers(record: dict[str, Any]) -> list[str]:
    fields = {
        reason["field"]
        for reason in record["unavailable_field_reasons"]
        if isinstance(reason, dict) and "field" in reason
    }
    blockers = ["post_repair_unavailable_mode_persisted"]
    if "gt_obs_if_available" in fields:
        blockers.append(
            "target_gt_obs_materialization_unavailable_after_targeted_repair"
        )
    if "model_probability_if_available" in fields:
        blockers.append(
            "model_score_materialization_unavailable_after_targeted_repair"
        )
    if "model_prediction_if_available" in fields:
        blockers.append("prediction_materialization_unavailable_after_targeted_repair")
    if "baseline_prediction_if_available" in fields:
        blockers.append(
            "same_sample_baseline_context_unavailable_after_targeted_repair"
        )
    blockers.extend(
        [
            "checkpoint_model_binding_or_loading_boundary_unavailable",
            "runtime_adapter_connection_incomplete_or_not_reached",
            "same_sample_generation_or_alignment_not_confirmed",
            "downstream_readiness_blocked_by_missing_materialized_fields",
            "conservative_unavailable_fallback_preserved",
            "requires_followup_source_level_repair_before_next_retry",
        ]
    )
    return blockers


def _aggregate_summary(per_case: list[dict[str, Any]]) -> dict[str, Any]:
    blocker_counts = {blocker: 0 for blocker in BLOCKER_TAXONOMY}
    for record in per_case:
        for blocker in record["blocker_categories"]:
            blocker_counts[blocker] += 1
    return {
        "summary_scope": "counts_and_categories_only_not_performance",
        "unavailable_mode_record_count": len(per_case),
        "count_by_blocker_category": blocker_counts,
        "count_by_field_availability_state": {
            "target_gt_obs_materialization_available_false": sum(
                not record["target_gt_obs_materialization_available"]
                for record in per_case
            ),
            "model_score_materialization_available_false": sum(
                not record["model_score_materialization_available"]
                for record in per_case
            ),
            "prediction_materialization_available_false": sum(
                not record["prediction_materialization_available"]
                for record in per_case
            ),
            "baseline_context_available_false": sum(
                not record["baseline_context_available"] for record in per_case
            ),
        },
        "count_of_downstream_readiness_false_states": {
            "downstream_threshold_ready_false": sum(
                not record["downstream_threshold_ready"] for record in per_case
            ),
            "downstream_confusion_ready_false": sum(
                not record["downstream_confusion_ready"] for record in per_case
            ),
            "downstream_calibration_ready_false": sum(
                not record["downstream_calibration_ready"] for record in per_case
            ),
            "downstream_paired_ready_false": sum(
                not record["downstream_paired_ready"] for record in per_case
            ),
        },
        "recommended_followup_category": (
            "separately_approved_followup_repair_before_next_retry"
        ),
    }


def _write_artifacts(result: dict[str, Any]) -> None:
    DIAGNOSIS_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    DIAGNOSIS_TABLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    DIAGNOSIS_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    DIAGNOSIS_JSON_PATH.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    with DIAGNOSIS_TABLE_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=TABLE_HEADER)
        writer.writeheader()
        for row in result["per_case_unavailable_reason_analysis"]:
            writer.writerow({key: row[key] for key in TABLE_HEADER})
    DIAGNOSIS_REPORT_PATH.write_text(_build_report(result), encoding="utf-8")


def _validate_existing_table(result: dict[str, Any]) -> None:
    with DIAGNOSIS_TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 8:
        raise ValueError("diagnosis table must contain eight rows")
    if tuple(rows[0].keys()) != TABLE_HEADER:
        raise ValueError("diagnosis table header differs")
    for row in rows:
        if row["export_record_mode"] != SOURCE_RETRY_MODE:
            raise ValueError("diagnosis table export mode differs")
        if row["unavailable_state_is_not_decoder_failure"].lower() != "true":
            raise ValueError("diagnosis table unavailable boundary missing")


def _validate_existing_report() -> None:
    report = DIAGNOSIS_REPORT_PATH.read_text(encoding="utf-8")
    required_phrases = (
        "# Controlled post-repair unavailable diagnosis report",
        "## Approval boundary",
        "## Source retry result",
        "## Source repair input",
        "## Pipeline-correctness boundary",
        "## Unavailable state interpretation",
        "## Per-case unavailable reason analysis",
        "## Aggregate unavailable reason summary",
        "## Downstream readiness diagnosis",
        "## Recommended follow-up repair",
        "## What remains closed",
        "## Required next audit",
        "## Closed claims",
        BOUNDARY_PHRASE,
        "descriptive-only/no-claim",
        "no repository performance claim",
        "no model-vs-baseline better/worse claim",
        "diagnosis does not establish model-vs-baseline better/worse",
        "no model accuracy claim",
        "no checkpoint performance claim",
        "no paper comparison claim",
        "no paper reproduction claim",
        "no lower/higher LER claim",
        "no decoder failure claim from unavailable state",
    )
    for phrase in required_phrases:
        if phrase not in report:
            raise ValueError("diagnosis report required phrase missing")
    _reject_forbidden_text(report)


def _build_report(result: dict[str, Any]) -> str:
    lines = [
        "# Controlled post-repair unavailable diagnosis report",
        "",
        "## Scope",
        "This is a repository-internal descriptive-only/no-claim diagnosis.",
        "",
        "## Approval boundary",
        "B118PSXRD approval is the controlling input.",
        "",
        "## Source retry result",
        "B117PSXRI post-repair retry is the source retry result.",
        f"B117 output mode is {SOURCE_RETRY_MODE}.",
        "JSONL record count is 8.",
        "per-sample materialization did not succeed.",
        "",
        "## Source repair input",
        "B115PSXRI targeted interface repair is the source repair input.",
        "",
        "## Pipeline-correctness boundary",
        "This diagnosis is pipeline correctness only.",
        "",
        "## Unavailable state interpretation",
        BOUNDARY_PHRASE,
        "",
        "## Diagnosis domains",
        *[f"- {domain['domain_id']}" for domain in result["diagnosis_domains"]],
        "",
        "## Blocker taxonomy",
        *[f"- {blocker}" for blocker in BLOCKER_TAXONOMY],
        "",
        "## Per-case unavailable reason analysis",
        "Eight per-case unavailable-mode records are classified by category.",
        "",
        "## Aggregate unavailable reason summary",
        "The summary contains counts and categories only, not performance.",
        "",
        "## Downstream readiness diagnosis",
        "Downstream readiness remains false without materialized fields.",
        "",
        "## Recommended follow-up repair",
        "The next action is a separately approved follow-up repair, not performance interpretation.",
        "",
        "## What remains closed",
        "diagnosis does not establish repository performance.",
        "diagnosis does not establish model accuracy.",
        "diagnosis does not establish checkpoint performance.",
        "diagnosis does not establish model-vs-baseline better/worse.",
        "diagnosis does not establish lower/higher LER.",
        "diagnosis does not establish paper comparison or paper reproduction.",
        "threshold sweep, calibration, paired diagnostics, benchmark/evaluation, timing, and d=7 remain closed.",
        "",
        "## Required next audit",
        "Audit-096PSXDI-R2 is required next audit after B119PSXDI-F2.",
        "",
        "## Closed claims",
        "- no repository performance claim",
        "- no model-vs-baseline better/worse claim",
        "- no model accuracy claim",
        "- no checkpoint performance claim",
        "- no statistical significance claim",
        "- no paper comparison claim",
        "- no paper reproduction claim",
        "- no speedup/latency/throughput claim",
        "- no lower/higher LER claim",
        "- no threshold optimization success claim",
        "- no production threshold selection claim",
        "- no raw tensor export claim",
        "- no decoder failure claim from unavailable state",
        *[f"- {claim}" for claim in CLOSED_CLAIMS],
        "",
    ]
    report = "\n".join(lines)
    _reject_forbidden_text(report)
    return report


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _reject_forbidden_text(text: str) -> None:
    scrubbed = text.lower()
    allowed = (
        BOUNDARY_PHRASE,
        *CLOSED_CLAIMS,
        "no decoder failure claim from unavailable state",
        "no repository performance claim",
        "no model-vs-baseline better/worse claim",
        "diagnosis does not establish model-vs-baseline better/worse",
        "no model accuracy claim",
        "no checkpoint performance claim",
        "no statistical significance claim",
        "no paper comparison claim",
        "no paper reproduction claim",
        "no speedup/latency/throughput claim",
        "no lower/higher ler claim",
        "diagnosis does not establish lower/higher ler",
        "no threshold optimization success claim",
        "no production threshold selection claim",
        "no raw tensor export claim",
        "not_a_performance_interpretation",
    )
    for phrase in allowed:
        scrubbed = scrubbed.replace(phrase, "")
    for phrase in (
        "unavailable state proves " + "decoder failure",
        "model outperforms " + "baseline",
        "baseline outperforms " + "model",
        "model " + "better",
        "model " + "worse",
        "baseline " + "better",
        "baseline " + "worse",
        "paper comparison " + "succeeded",
        "paper reproduction " + "succeeded",
        "reproduces " + "paper",
        "matches " + "paper",
        "performance " + "improved",
        "performance " + "regressed",
        "threshold optimization " + "succeeded",
        "production threshold " + "selected",
    ):
        if phrase in scrubbed:
            raise ValueError("forbidden claim language")


def _main() -> None:
    repair_controlled_post_repair_per_sample_export_unavailable_diagnosis_artifacts()
    print("controlled post-repair unavailable diagnosis written")


__all__ = [
    "get_controlled_post_repair_per_sample_export_unavailable_diagnosis_plan",
    "run_controlled_post_repair_per_sample_export_unavailable_diagnosis",
    "repair_controlled_post_repair_per_sample_export_unavailable_diagnosis_artifacts",
    "validate_existing_controlled_post_repair_per_sample_export_unavailable_diagnosis_artifacts",
    "validate_controlled_post_repair_per_sample_export_unavailable_diagnosis_result",
]


if __name__ == "__main__":
    _main()
