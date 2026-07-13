"""Controlled B113PSXDI unavailable-state diagnosis artifacts."""

import copy
import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_per_sample_export_retry_unavailable_diagnosis_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b113psxdi_per_sample_export_retry_unavailable_state_diagnosis_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b112psxd_per_sample_export_retry_unavailable_diagnosis_approval_gate"
)
SOURCE_APPROVAL_COMMIT: Final[str] = "03997161294257cdfaa716ba3f0aaba4fc48b329"
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b111psxi_per_sample_export_retry_after_data_interface_recovery_execution"
)
SOURCE_RETRY_COMMIT: Final[str] = "a7d673674507894825df44830c02b005c3892c6f"
SOURCE_RETRY_AUDIT: Final[str] = "Audit-088PSXI"
SOURCE_RETRY_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_recovery"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_per_sample_export_retry_unavailable_diagnosis.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md"
)
RETRY_RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl"
)
RETRY_SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json"
)
RETRY_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/per_sample_export_retry_availability_table.csv"
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
APPROVED_ARTIFACT_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_summary.json",
    "artifacts/tables/per_sample_export_retry_availability_table.csv",
    "artifacts/reports/per_sample_export_retry_after_recovery_report.md",
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json",
    "artifacts/reports/data_interface_recovery_implementation_report.md",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json",
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_result_interpretation.json",
    "artifacts/reports/per_sample_export_data_interface_recovery_plan.md",
    "artifacts/data_interface/controlled_data_interface_inspection.json",
    "artifacts/reports/data_interface_recovery_inspection_report.md",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json",
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json",
)
APPROVED_SOURCE_INSPECTION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/"
    "controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_score_target_export_execution.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_inspection.py",
    "src/cascade_decoding/evaluation/"
    "per_sample_export_retry_after_data_interface_recovery_approval.py",
    "src/cascade_decoding/evaluation/"
    "per_sample_export_retry_unavailable_diagnosis_approval.py",
)
DIAGNOSIS_DOMAINS: Final[tuple[str, ...]] = (
    "unavailable_reason_taxonomy_domain",
    "retry_record_mode_consistency_domain",
    "model_score_probability_blocker_domain",
    "target_gt_obs_blocker_domain",
    "prediction_materialization_blocker_domain",
    "same_sample_baseline_context_blocker_domain",
    "downstream_readiness_blocker_domain",
    "targeted_repair_recommendation_domain",
)
DIAGNOSIS_DOMAIN_KEYS: Final[frozenset[str]] = frozenset(
    (
        "domain_id",
        "diagnosis_goal",
        "approved_inputs",
        "observed_unavailable_fields",
        "likely_blocker_categories",
        "evidence_kind",
        "non_goals",
        "claim_boundary",
        "recommended_followup",
    )
)
ALLOWED_BLOCKER_CATEGORIES: Final[tuple[str, ...]] = (
    "recovery_contract_not_connected_to_export_runtime",
    "model_output_accessor_unavailable",
    "checkpoint_model_binding_unavailable",
    "target_gt_obs_accessor_unavailable",
    "prediction_materialization_accessor_unavailable",
    "same_sample_baseline_accessor_unavailable",
    "source_export_module_still_uses_unavailable_fallback",
    "downstream_readiness_blocked_by_missing_score_target_prediction",
    "insufficient_runtime_adapter_for_materialization",
    "requires_targeted_repair_before_retry",
)
TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "blocker_category",
    "affected_field_group",
    "affected_case_count",
    "evidence_kind",
    "recommended_followup",
    "claim_boundary",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled per-sample export retry unavailable-state diagnosis report",
    "## Scope",
    "## Source retry result",
    "## Diagnosis inputs",
    "## Diagnosis domains",
    "## Unavailable reason taxonomy",
    "## Model score/probability blocker diagnosis",
    "## Target and gt_obs blocker diagnosis",
    "## Prediction materialization blocker diagnosis",
    "## Same-sample baseline blocker diagnosis",
    "## Downstream readiness blocker diagnosis",
    "## Targeted repair recommendations",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
    "no_decoder_failure_claim_from_unavailable_state",
    "no_raw_tensor_export_claim",
)
RECOMMENDED_NEXT_GATES: Final[tuple[str, ...]] = (
    "B114PSXR_targeted_interface_repair_approval",
    "targeted_repair_execution_after_approval",
    "per_sample_export_retry_after_targeted_repair",
)


@dataclass(frozen=True)
class ReasonTaxonomyEntry:
    """A bounded unavailable reason category."""

    field_group: str
    blocker_categories: tuple[str, ...]
    affected_field_group: str
    recommended_followup: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "field_group": self.field_group,
            "blocker_categories": list(self.blocker_categories),
            "affected_field_group": self.affected_field_group,
            "recommended_followup": self.recommended_followup,
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        }


def get_controlled_unavailable_diagnosis_policy() -> dict[str, Any]:
    """Return fixed B113PSXDI policy metadata without writing artifacts."""

    metadata = validate_unavailable_diagnosis_approval()
    return {
        "schema_version": "controlled_unavailable_diagnosis_policy_v0",
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "approved_artifact_inputs": list(APPROVED_ARTIFACT_INPUTS),
        "approved_source_inspection_scope": list(APPROVED_SOURCE_INSPECTION_SCOPE),
        "diagnosis_domains": list(DIAGNOSIS_DOMAINS),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "closed_claims": list(CLOSED_CLAIMS),
    }


def validate_unavailable_diagnosis_approval() -> dict[str, Any]:
    """Validate B112PSXD approval metadata and return a copy."""

    from cascade_decoding.evaluation.per_sample_export_retry_unavailable_diagnosis_approval import (
        get_per_sample_export_retry_unavailable_diagnosis_approval_metadata,
        validate_per_sample_export_retry_unavailable_diagnosis_approval_metadata,
    )

    metadata = get_per_sample_export_retry_unavailable_diagnosis_approval_metadata()
    validate_per_sample_export_retry_unavailable_diagnosis_approval_metadata(metadata)
    if metadata["approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("unexpected approval policy")
    if metadata["future_execution_policy"] != ARTIFACT_POLICY:
        raise ValueError("unexpected future execution policy")
    if metadata["source_retry_policy"] != SOURCE_RETRY_POLICY:
        raise ValueError("unexpected source retry policy")
    if metadata["source_retry_commit"] != SOURCE_RETRY_COMMIT:
        raise ValueError("unexpected source retry commit")
    if metadata["source_retry_export_record_mode"] != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("unexpected source retry export record mode")
    if tuple(metadata["future_read_only_artifact_inputs"]) != APPROVED_ARTIFACT_INPUTS:
        raise ValueError("unexpected read-only artifact input list")
    if tuple(metadata["future_source_inspection_scope"]) != APPROVED_SOURCE_INSPECTION_SCOPE:
        raise ValueError("unexpected source inspection scope")
    if tuple(metadata["future_generated_artifact_paths"]) != tuple(
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ):
        raise ValueError("unexpected generated artifact paths")
    return copy.deepcopy(metadata)


def load_retry_unavailable_records() -> list[dict[str, Any]]:
    """Load B111PSXI unavailable records without materializing new samples."""

    if not RETRY_RECORDS_PATH.is_file():
        raise FileNotFoundError(str(RETRY_RECORDS_PATH))
    records = [
        json.loads(line)
        for line in RETRY_RECORDS_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    validate_retry_unavailable_records(records)
    return records


def validate_retry_unavailable_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate retry records and summarize unavailable fields."""

    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("expected eight unavailable retry records")
    field_group_counts: dict[str, int] = {}
    case_ids: list[str] = []
    for record in records:
        if record.get("export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
            raise ValueError("unexpected export record mode")
        if record.get("distance") == 7:
            raise ValueError("d=7 record is outside the approved scope")
        case_ids.append(str(record.get("case_id")))
        for flag in (
            "model_score_available",
            "target_available",
            "prediction_available",
            "baseline_context_available",
        ):
            if record.get(flag) is not False:
                raise ValueError(f"{flag} must remain unavailable")
        reasons = record.get("unavailable_field_reasons")
        if not isinstance(reasons, list) or not reasons:
            raise ValueError("unavailable reasons must be a non-empty list")
        for reason in reasons:
            if set(reason) != {"field_group", "field_name", "reason"}:
                raise ValueError("unexpected unavailable reason schema")
            category = classify_unavailable_reason(reason)
            if category not in ALLOWED_BLOCKER_CATEGORIES:
                raise ValueError("unexpected blocker category")
            group = str(reason["field_group"])
            field_group_counts[group] = field_group_counts.get(group, 0) + 1
    expected_groups = (
        "model_score",
        "target",
        "prediction",
        "baseline_context",
        "downstream_readiness",
    )
    for group in expected_groups:
        if field_group_counts.get(group) != 8:
            raise ValueError(f"unexpected unavailable reason count for {group}")
    return {
        "record_count": len(records),
        "case_ids": case_ids,
        "export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "field_group_counts": field_group_counts,
    }


def load_retry_summary() -> dict[str, Any]:
    """Load the B111PSXI retry summary."""

    summary = json.loads(RETRY_SUMMARY_PATH.read_text(encoding="utf-8"))
    validate_retry_summary_for_diagnosis(summary)
    return summary


def validate_retry_summary_for_diagnosis(summary: dict[str, Any]) -> None:
    """Validate B111PSXI retry summary fields needed for diagnosis."""

    if summary.get("artifact_policy") != SOURCE_RETRY_POLICY:
        raise ValueError("unexpected retry artifact policy")
    if summary.get("export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("unexpected retry export mode")
    if summary.get("approved_case_count") != 8:
        raise ValueError("unexpected approved case count")
    if 7 in summary.get("approved_distances", []):
        raise ValueError("d=7 must remain outside this retry")
    if summary.get("repository_internal_only") is not True:
        raise ValueError("retry summary must be repository-internal only")
    if summary.get("result_language_scope") != RESULT_LANGUAGE_SCOPE:
        raise ValueError("retry summary must remain descriptive-only")
    readiness = summary.get("downstream_readiness", {})
    for key in (
        "threshold_ready",
        "confusion_ready",
        "calibration_ready",
        "paired_ready",
    ):
        if readiness.get(key) is not False:
            raise ValueError(f"{key} must remain blocked")


def load_retry_availability_table() -> list[dict[str, str]]:
    """Load the B111PSXI availability table."""

    with RETRY_TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    validate_retry_availability_table_for_diagnosis(rows)
    return rows


def validate_retry_availability_table_for_diagnosis(rows: list[dict[str, str]]) -> None:
    """Validate the retry availability table without using metric values."""

    if len(rows) != 8:
        raise ValueError("expected eight retry availability rows")
    for row in rows:
        if row.get("export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
            raise ValueError("unexpected table export mode")
        if row.get("model_score_available") != "False":
            raise ValueError("model score availability changed")
        if row.get("target_available") != "False":
            raise ValueError("target availability changed")
        if row.get("prediction_available") != "False":
            raise ValueError("prediction availability changed")
        if row.get("baseline_context_available") != "False":
            raise ValueError("baseline context availability changed")


def build_unavailable_reason_taxonomy() -> dict[str, Any]:
    """Build the bounded unavailable reason taxonomy."""

    entries = (
        ReasonTaxonomyEntry(
            "model_score",
            (
                "model_output_accessor_unavailable",
                "checkpoint_model_binding_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            "model_score_probability",
            "implement_model_output_accessor_or_adapter",
        ),
        ReasonTaxonomyEntry(
            "target",
            (
                "target_gt_obs_accessor_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            "target_gt_obs",
            "implement_target_gt_obs_accessor_or_adapter",
        ),
        ReasonTaxonomyEntry(
            "prediction",
            (
                "prediction_materialization_accessor_unavailable",
                "downstream_readiness_blocked_by_missing_score_target_prediction",
            ),
            "prediction_materialization",
            "implement_prediction_materialization_adapter",
        ),
        ReasonTaxonomyEntry(
            "baseline_context",
            (
                "same_sample_baseline_accessor_unavailable",
                "insufficient_runtime_adapter_for_materialization",
            ),
            "same_sample_baseline_context",
            "implement_same_sample_baseline_context_adapter",
        ),
        ReasonTaxonomyEntry(
            "downstream_readiness",
            (
                "downstream_readiness_blocked_by_missing_score_target_prediction",
                "requires_targeted_repair_before_retry",
            ),
            "downstream_readiness",
            "retry_per_sample_export_after_targeted_repair",
        ),
    )
    return {
        "taxonomy_policy": "bounded_static_reason_taxonomy",
        "allowed_blocker_categories": list(ALLOWED_BLOCKER_CATEGORIES),
        "entries": [entry.as_dict() for entry in entries],
    }


def classify_unavailable_reason(reason: dict[str, Any]) -> str:
    """Classify an unavailable reason into the first bounded category."""

    field_group = reason.get("field_group")
    if field_group == "model_score":
        return "model_output_accessor_unavailable"
    if field_group == "target":
        return "target_gt_obs_accessor_unavailable"
    if field_group == "prediction":
        return "prediction_materialization_accessor_unavailable"
    if field_group == "baseline_context":
        return "same_sample_baseline_accessor_unavailable"
    if field_group == "downstream_readiness":
        return "downstream_readiness_blocked_by_missing_score_target_prediction"
    return "requires_targeted_repair_before_retry"


def inspect_approved_sources_statically() -> dict[str, Any]:
    """Inspect only approved source files for static contract markers."""

    observations: dict[str, Any] = {
        "inspection_policy": "approved_source_scope_static_marker_presence_only",
        "source_files": {},
        "optional_debug_checkpoint_present": OPTIONAL_DEBUG_CHECKPOINT_PATH.exists(),
    }
    for path_text in APPROVED_SOURCE_INSPECTION_SCOPE:
        path = Path(path_text)
        if not path.is_file():
            raise FileNotFoundError(path_text)
        text = path.read_text(encoding="utf-8")
        observations["source_files"][path_text] = {
            "exists": True,
            "declares_unavailable_reason": "UNAVAILABLE_REASON" in text,
            "declares_score_contract": "model_score" in text,
            "declares_target_contract": "gt_obs" in text or "target" in text,
            "declares_prediction_contract": "prediction" in text,
            "declares_baseline_contract": "baseline" in text,
            "declares_retry_mode": SOURCE_RETRY_EXPORT_RECORD_MODE in text,
            "uses_unavailable_fallback_marker": "unavailable" in text,
        }
    if observations["optional_debug_checkpoint_present"]:
        raise ValueError("optional debug checkpoint must remain absent")
    return observations


def build_diagnosis_domains(
    records_validation: dict[str, Any], source_observations: dict[str, Any]
) -> list[dict[str, Any]]:
    """Build approved diagnosis-domain records from B112PSXD metadata."""

    del records_validation, source_observations
    metadata = validate_unavailable_diagnosis_approval()
    domains = copy.deepcopy(metadata["future_diagnosis_domains"])
    _validate_diagnosis_domain_records(domains)
    return domains


def build_blocker_classification(
    records_validation: dict[str, Any], source_observations: dict[str, Any]
) -> dict[str, Any]:
    """Build bounded blocker classification without claiming root cause."""

    field_counts = records_validation["field_group_counts"]
    categories = {
        "recovery_contract_not_connected_to_export_runtime": {
            "affected_field_group": "all_materialization_fields",
            "affected_case_count": records_validation["record_count"],
            "evidence_kind": "static_retry_unavailable_mode",
        },
        "model_output_accessor_unavailable": {
            "affected_field_group": "model_score_probability",
            "affected_case_count": field_counts.get("model_score", 0),
            "evidence_kind": "unavailable_reason_records",
        },
        "checkpoint_model_binding_unavailable": {
            "affected_field_group": "model_score_probability",
            "affected_case_count": field_counts.get("model_score", 0),
            "evidence_kind": "source_contract_marker_observation",
        },
        "target_gt_obs_accessor_unavailable": {
            "affected_field_group": "target_gt_obs",
            "affected_case_count": field_counts.get("target", 0),
            "evidence_kind": "unavailable_reason_records",
        },
        "prediction_materialization_accessor_unavailable": {
            "affected_field_group": "prediction_materialization",
            "affected_case_count": field_counts.get("prediction", 0),
            "evidence_kind": "unavailable_reason_records",
        },
        "same_sample_baseline_accessor_unavailable": {
            "affected_field_group": "same_sample_baseline_context",
            "affected_case_count": field_counts.get("baseline_context", 0),
            "evidence_kind": "unavailable_reason_records",
        },
        "source_export_module_still_uses_unavailable_fallback": {
            "affected_field_group": "all_materialization_fields",
            "affected_case_count": records_validation["record_count"],
            "evidence_kind": "approved_source_marker_observation",
        },
        "downstream_readiness_blocked_by_missing_score_target_prediction": {
            "affected_field_group": "downstream_readiness",
            "affected_case_count": field_counts.get("downstream_readiness", 0),
            "evidence_kind": "downstream_readiness_flags",
        },
        "insufficient_runtime_adapter_for_materialization": {
            "affected_field_group": "score_target_prediction_baseline",
            "affected_case_count": records_validation["record_count"],
            "evidence_kind": "static_contract_gap_diagnosis",
        },
        "requires_targeted_repair_before_retry": {
            "affected_field_group": "next_gate",
            "affected_case_count": records_validation["record_count"],
            "evidence_kind": "bounded_static_diagnosis_summary",
        },
    }
    if set(categories) != set(ALLOWED_BLOCKER_CATEGORIES):
        raise ValueError("blocker classification must use the allowed categories")
    return {
        "classification_policy": "bounded_likely_blocker_categories_no_claim",
        "source_observation_policy": source_observations["inspection_policy"],
        "categories": categories,
        "claim_boundary": RESULT_LANGUAGE_SCOPE,
    }


def build_downstream_readiness_diagnosis(
    records_validation: dict[str, Any],
) -> dict[str, Any]:
    """Build static downstream-readiness diagnosis."""

    record_count = records_validation["record_count"]
    return {
        "downstream_threshold_ready": False,
        "downstream_confusion_ready": False,
        "downstream_calibration_ready": False,
        "downstream_paired_ready": False,
        "blocked_case_count": record_count,
        "blocking_field_groups": [
            "model_score",
            "target",
            "prediction",
            "baseline_context",
        ],
        "readiness_policy": "blocked_until_targeted_repair_and_retry",
        "claim_boundary": RESULT_LANGUAGE_SCOPE,
    }


def build_targeted_repair_recommendations(
    blocker_classification: dict[str, Any],
) -> list[dict[str, Any]]:
    """Build the required targeted repair recommendation list."""

    del blocker_classification
    followups = (
        (
            "connect_recovery_contracts_to_export_runtime",
            "recovery_contract_not_connected_to_export_runtime",
        ),
        ("implement_model_output_accessor_or_adapter", "model_output_accessor_unavailable"),
        ("implement_target_gt_obs_accessor_or_adapter", "target_gt_obs_accessor_unavailable"),
        (
            "implement_prediction_materialization_adapter",
            "prediction_materialization_accessor_unavailable",
        ),
        (
            "implement_same_sample_baseline_context_adapter",
            "same_sample_baseline_accessor_unavailable",
        ),
        (
            "retry_per_sample_export_after_targeted_repair",
            "requires_targeted_repair_before_retry",
        ),
    )
    return [
        {
            "recommendation_id": recommendation_id,
            "blocker_category": blocker_category,
            "approval_required": True,
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        }
        for recommendation_id, blocker_category in followups
    ]


def build_controlled_unavailable_diagnosis_artifact() -> dict[str, Any]:
    """Build the B113PSXDI diagnosis artifact."""

    policy = get_controlled_unavailable_diagnosis_policy()
    records = load_retry_unavailable_records()
    records_validation = validate_retry_unavailable_records(records)
    summary = load_retry_summary()
    load_retry_availability_table()
    source_observations = inspect_approved_sources_statically()
    domains = build_diagnosis_domains(records_validation, source_observations)
    blockers = build_blocker_classification(records_validation, source_observations)
    downstream = build_downstream_readiness_diagnosis(records_validation)
    recommendations = build_targeted_repair_recommendations(blockers)
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "approved_artifact_inputs": list(APPROVED_ARTIFACT_INPUTS),
        "approved_source_inspection_scope": list(APPROVED_SOURCE_INSPECTION_SCOPE),
        "diagnosis_domains": domains,
        "unavailable_reason_taxonomy": build_unavailable_reason_taxonomy(),
        "observed_unavailable_state": {
            "export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
            "unavailable_record_count": records_validation["record_count"],
            "model_score_available": False,
            "target_available": False,
            "prediction_available": False,
            "baseline_context_available": False,
            "downstream_threshold_ready": False,
            "downstream_confusion_ready": False,
            "downstream_calibration_ready": False,
            "downstream_paired_ready": False,
        },
        "per_case_diagnosis_summary": {
            "summary_policy": "per_case_unavailable_field_group_summary_no_metrics",
            "case_count": records_validation["record_count"],
            "case_ids": records_validation["case_ids"],
            "field_group_counts": records_validation["field_group_counts"],
            "source_retry_approved_case_count": summary["approved_case_count"],
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        },
        "blocker_classification": blockers,
        "downstream_readiness_diagnosis": downstream,
        "targeted_repair_recommendations": recommendations,
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "closed_claims": list(CLOSED_CLAIMS),
        "generated_artifact_paths": policy["generated_artifact_paths"],
        "source_observations": source_observations,
    }
    validate_controlled_unavailable_diagnosis_artifact(artifact)
    return artifact


def validate_controlled_unavailable_diagnosis_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B113PSXDI diagnosis artifact."""

    required = {
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "source_approval_commit",
        "source_retry_policy",
        "source_retry_commit",
        "source_retry_audit",
        "source_retry_export_record_mode",
        "repository_internal_only",
        "result_language_scope",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "approved_artifact_inputs",
        "approved_source_inspection_scope",
        "diagnosis_domains",
        "unavailable_reason_taxonomy",
        "observed_unavailable_state",
        "per_case_diagnosis_summary",
        "blocker_classification",
        "downstream_readiness_diagnosis",
        "targeted_repair_recommendations",
        "recommended_next_gates",
        "closed_claims",
        "generated_artifact_paths",
        "source_observations",
    }
    if set(artifact) != required:
        raise ValueError("unexpected diagnosis artifact schema")
    expected_values = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_commit": SOURCE_RETRY_COMMIT,
        "source_retry_audit": SOURCE_RETRY_AUDIT,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
    }
    for key, expected in expected_values.items():
        if artifact.get(key) != expected:
            raise ValueError(f"unexpected {key}")
    if artifact["repository_internal_only"] is not True:
        raise ValueError("artifact must remain repository-internal only")
    if tuple(artifact["approved_artifact_inputs"]) != APPROVED_ARTIFACT_INPUTS:
        raise ValueError("approved artifact inputs differ")
    if tuple(artifact["approved_source_inspection_scope"]) != APPROVED_SOURCE_INSPECTION_SCOPE:
        raise ValueError("approved source inspection scope differs")
    if tuple(domain["domain_id"] for domain in artifact["diagnosis_domains"]) != DIAGNOSIS_DOMAINS:
        raise ValueError("diagnosis domains differ")
    _validate_diagnosis_domain_records(artifact["diagnosis_domains"])
    observed = artifact["observed_unavailable_state"]
    expected_observed = {
        "export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "unavailable_record_count": 8,
        "model_score_available": False,
        "target_available": False,
        "prediction_available": False,
        "baseline_context_available": False,
        "downstream_threshold_ready": False,
        "downstream_confusion_ready": False,
        "downstream_calibration_ready": False,
        "downstream_paired_ready": False,
    }
    if observed != expected_observed:
        raise ValueError("observed unavailable state differs")
    if set(artifact["blocker_classification"]["categories"]) != set(ALLOWED_BLOCKER_CATEGORIES):
        raise ValueError("blocker category set differs")
    required_recommendations = {
        "connect_recovery_contracts_to_export_runtime",
        "implement_model_output_accessor_or_adapter",
        "implement_target_gt_obs_accessor_or_adapter",
        "implement_prediction_materialization_adapter",
        "implement_same_sample_baseline_context_adapter",
        "retry_per_sample_export_after_targeted_repair",
    }
    observed_recommendations = {
        item["recommendation_id"]
        for item in artifact["targeted_repair_recommendations"]
    }
    if not required_recommendations.issubset(observed_recommendations):
        raise ValueError("missing targeted repair recommendation")
    if not set(RECOMMENDED_NEXT_GATES).issubset(set(artifact["recommended_next_gates"])):
        raise ValueError("missing recommended next gate")
    if tuple(artifact["closed_claims"]) != CLOSED_CLAIMS:
        raise ValueError("closed claims differ")


def _validate_diagnosis_domain_records(domains: list[dict[str, Any]]) -> None:
    """Validate B112PSXD-approved diagnosis-domain records."""

    if not isinstance(domains, list):
        raise ValueError("diagnosis domains must be a list")
    if tuple(domain.get("domain_id") for domain in domains) != DIAGNOSIS_DOMAINS:
        raise ValueError("diagnosis domain IDs differ")
    for domain in domains:
        if set(domain) != DIAGNOSIS_DOMAIN_KEYS:
            raise ValueError("unexpected diagnosis domain schema")
        if domain["claim_boundary"] != RESULT_LANGUAGE_SCOPE:
            raise ValueError("diagnosis domain claim boundary must be no-claim")
        for category in domain["likely_blocker_categories"]:
            if category not in ALLOWED_BLOCKER_CATEGORIES:
                raise ValueError("unexpected likely blocker category")


def write_unavailable_reason_table(artifact: dict[str, Any]) -> None:
    """Write the unavailable reason table."""

    TABLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    categories = artifact["blocker_classification"]["categories"]
    with TABLE_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=TABLE_COLUMNS)
        writer.writeheader()
        for category in ALLOWED_BLOCKER_CATEGORIES:
            row = categories[category]
            writer.writerow(
                {
                    "blocker_category": category,
                    "affected_field_group": row["affected_field_group"],
                    "affected_case_count": row["affected_case_count"],
                    "evidence_kind": row["evidence_kind"],
                    "recommended_followup": _followup_for_category(category),
                    "claim_boundary": RESULT_LANGUAGE_SCOPE,
                }
            )


def build_unavailable_diagnosis_report(artifact: dict[str, Any]) -> str:
    """Build the diagnosis report text."""

    recommendations = "\n".join(
        f"- {item['recommendation_id']}"
        for item in artifact["targeted_repair_recommendations"]
    )
    domains = "\n".join(f"- {domain}" for domain in DIAGNOSIS_DOMAINS)
    closed = "\n".join(f"- {claim}" for claim in CLOSED_CLAIMS)
    return (
        "# Controlled per-sample export retry unavailable-state diagnosis report\n\n"
        "## Scope\n"
        "This repository-internal report is descriptive-only and no-claim. It is "
        "controlled by B112PSXD and diagnoses the B111PSXI unavailable retry state "
        "using static artifact and source-contract inspection only.\n\n"
        "## Source retry result\n"
        "B111PSXI produced per_case_unavailable_records_after_recovery. The "
        "unavailable state is not decoder failure and is not repository performance.\n\n"
        "## Diagnosis inputs\n"
        "Only B112PSXD-approved artifacts and approved source files are read. No "
        "per-sample export, model inference, checkpoint load, checkpoint "
        "deserialization, Stim, PyMatching, torch, threshold sweep, calibration, "
        "training, retraining, evaluation, timing, or d=7 execution is performed.\n\n"
        "## Diagnosis domains\n"
        f"{domains}\n\n"
        "## Unavailable reason taxonomy\n"
        "Unavailable reason groups are mapped to bounded blocker categories. The "
        "mapping is descriptive and does not establish decoder quality.\n\n"
        "## Model score/probability blocker diagnosis\n"
        "Model score and probability fields remain unavailable in the approved "
        "retry records. Targeted model-output accessor repair is required before "
        "another retry.\n\n"
        "## Target and gt_obs blocker diagnosis\n"
        "Target and gt_obs fields remain unavailable in the approved retry records. "
        "Target accessor repair is required before another retry.\n\n"
        "## Prediction materialization blocker diagnosis\n"
        "Prediction materialization remains unavailable because score and target "
        "materialization is not ready. Prediction adapter repair is required before "
        "another retry.\n\n"
        "## Same-sample baseline blocker diagnosis\n"
        "Same-sample baseline context remains unavailable in the approved retry "
        "records. Baseline context adapter repair is required before another retry.\n\n"
        "## Downstream readiness blocker diagnosis\n"
        "Downstream threshold, confusion, calibration, and paired diagnostics remain "
        "closed until score, target, prediction, and same-sample baseline context "
        "records are available.\n\n"
        "## Targeted repair recommendations\n"
        f"{recommendations}\n\n"
        "## What remains closed\n"
        "Paper comparison, paper reproduction, raw tensor export, checkpoint "
        "inspection, model execution, threshold selection, calibration, timing, and "
        "performance measurement remain closed. Targeted repair is required before "
        "retry.\n\n"
        "## Required next audit\n"
        "Audit-090PSXDI is required next.\n\n"
        "## Closed claims\n"
        f"{closed}\n"
    )


def validate_unavailable_diagnosis_report(text: str) -> None:
    """Validate report sections and required boundary language."""

    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"missing report section: {section}")
    required_phrases = (
        "repository-internal report is descriptive-only and no-claim",
        "controlled by B112PSXD",
        "per_case_unavailable_records_after_recovery",
        "unavailable state is not decoder failure",
        "not repository performance",
        "No per-sample export",
        "model inference",
        "checkpoint load",
        "Stim",
        "PyMatching",
        "torch",
        "threshold sweep",
        "calibration",
        "training",
        "retraining",
        "evaluation",
        "timing",
        "d=7",
        "Targeted repair is required before retry",
        "Audit-090PSXDI is required next",
    )
    for phrase in required_phrases:
        if phrase not in text:
            raise ValueError(f"missing report phrase: {phrase}")


def write_controlled_unavailable_diagnosis_artifacts() -> dict[str, Any]:
    """Write all B113PSXDI artifacts."""

    artifact = build_controlled_unavailable_diagnosis_artifact()
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    write_unavailable_reason_table(artifact)
    report = build_unavailable_diagnosis_report(artifact)
    validate_unavailable_diagnosis_report(report)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(report, encoding="utf-8")
    validate_controlled_unavailable_diagnosis_generated_files()
    return artifact


def validate_controlled_unavailable_diagnosis_generated_files() -> None:
    """Validate generated B113PSXDI files."""

    if not all(path.is_file() for path in GENERATED_ARTIFACT_PATHS):
        raise ValueError("missing generated B113PSXDI artifact")
    artifact = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    validate_controlled_unavailable_diagnosis_artifact(artifact)
    with TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if tuple(rows[0].keys()) != TABLE_COLUMNS:
        raise ValueError("unexpected unavailable reason table columns")
    if len(rows) != len(ALLOWED_BLOCKER_CATEGORIES):
        raise ValueError("unexpected unavailable reason table row count")
    forbidden_columns = {
        "accuracy",
        "precision",
        "recall",
        "f1",
        "failure_fraction",
        "logical_error_rate",
        "speed",
        "latency",
        "throughput",
        "score",
        "probability",
        "target",
        "prediction",
        "baseline_prediction",
    }
    for column in rows[0]:
        if column in forbidden_columns:
            raise ValueError("forbidden metric column in unavailable reason table")
    validate_unavailable_diagnosis_report(REPORT_PATH.read_text(encoding="utf-8"))


def _followup_for_category(category: str) -> str:
    mapping = {
        "recovery_contract_not_connected_to_export_runtime": (
            "connect_recovery_contracts_to_export_runtime"
        ),
        "model_output_accessor_unavailable": "implement_model_output_accessor_or_adapter",
        "checkpoint_model_binding_unavailable": "implement_model_output_accessor_or_adapter",
        "target_gt_obs_accessor_unavailable": "implement_target_gt_obs_accessor_or_adapter",
        "prediction_materialization_accessor_unavailable": (
            "implement_prediction_materialization_adapter"
        ),
        "same_sample_baseline_accessor_unavailable": (
            "implement_same_sample_baseline_context_adapter"
        ),
        "source_export_module_still_uses_unavailable_fallback": (
            "connect_recovery_contracts_to_export_runtime"
        ),
        "downstream_readiness_blocked_by_missing_score_target_prediction": (
            "retry_per_sample_export_after_targeted_repair"
        ),
        "insufficient_runtime_adapter_for_materialization": (
            "connect_recovery_contracts_to_export_runtime"
        ),
        "requires_targeted_repair_before_retry": (
            "retry_per_sample_export_after_targeted_repair"
        ),
    }
    return mapping[category]


def main() -> int:
    write_controlled_unavailable_diagnosis_artifacts()
    print("controlled per-sample export retry unavailable diagnosis written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "get_controlled_unavailable_diagnosis_policy",
    "validate_unavailable_diagnosis_approval",
    "load_retry_unavailable_records",
    "validate_retry_unavailable_records",
    "load_retry_summary",
    "validate_retry_summary_for_diagnosis",
    "load_retry_availability_table",
    "validate_retry_availability_table_for_diagnosis",
    "build_unavailable_reason_taxonomy",
    "classify_unavailable_reason",
    "inspect_approved_sources_statically",
    "build_diagnosis_domains",
    "build_blocker_classification",
    "build_downstream_readiness_diagnosis",
    "build_targeted_repair_recommendations",
    "build_controlled_unavailable_diagnosis_artifact",
    "validate_controlled_unavailable_diagnosis_artifact",
    "write_unavailable_reason_table",
    "build_unavailable_diagnosis_report",
    "validate_unavailable_diagnosis_report",
    "write_controlled_unavailable_diagnosis_artifacts",
    "validate_controlled_unavailable_diagnosis_generated_files",
]
