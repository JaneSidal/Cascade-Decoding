"""Controlled B135PSXTR target/gt_obs source binding repair."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_target_gt_obs_source_binding_repair_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b134psxtr_target_gt_obs_source_binding_repair_approval_gate"
)
APPROVAL_AUDIT: Final[str] = "Audit-110PSXTR"
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-111PSXTR"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = "descriptive_only_no_claim"

SOURCE_POST_RETRY_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b133psxdi_post_retry_unavailable_diagnosis"
)
SOURCE_POST_RETRY_DIAGNOSIS_AUDIT: Final[str] = "Audit-109PSXDI"
SOURCE_POST_RETRY_DIAGNOSIS_COMMIT: Final[str] = (
    "dbbffa97e05e9b630e2879cf121dcfb51e037315"
)
SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE: Final[str] = (
    "target_gt_obs_source_binding_repair_approval"
)
SOURCE_RETRY_AFTER_REPAIR_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
SOURCE_RETRY_AFTER_REPAIR_AUDIT: Final[str] = "Audit-107PSXRE"
SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_probe_to_gated_integration_repair"
)
SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT: Final[int] = 8
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b129psxir_probe_to_gated_inference_only_integration_repair"
)
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-105PSXIR"
SOURCE_CAPTURE_POLICY: Final[str] = (
    "controlled_b127psxpc_probe_reference_capture_for_gated_integration"
)
SOURCE_CAPTURE_AUDIT: Final[str] = "Audit-103PSXPC"
SOURCE_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison"
)
SOURCE_DIAGNOSIS_AUDIT: Final[str] = "Audit-101PSXDI-R1"
SOURCE_RETRY_POLICY: Final[str] = (
    "controlled_b123psxri_followup_retry_after_source_repair_execution"
)
SOURCE_RETRY_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_followup_source_repair"
)
SOURCE_RETRY_JSONL_RECORD_COUNT: Final[int] = 8
BOUNDED_MLP_HEAD_TRAINING_POLICY: Final[str] = "deferred_not_approved"
SCORE_PREDICTION_REPAIR_POLICY: Final[str] = "deferred_not_approved"
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 109
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 112

REPAIR_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json"
)
REPAIR_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/target_gt_obs_source_binding_repair_table.csv"
)
REPAIR_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/target_gt_obs_source_binding_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    REPAIR_JSON_PATH,
    REPAIR_TABLE_PATH,
    REPAIR_REPORT_PATH,
)

B133_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_post_retry_unavailable_diagnosis.json"),
    Path("artifacts/tables/post_retry_unavailable_diagnosis_table.csv"),
    Path("artifacts/reports/post_retry_unavailable_diagnosis_report.md"),
)
B131_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_retry_after_probe_to_gated_integration_repair_records.jsonl"
    ),
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_retry_after_probe_to_gated_integration_repair_summary.json"
    ),
    Path("artifacts/tables/retry_after_probe_to_gated_integration_repair_availability_table.csv"),
    Path("artifacts/reports/retry_after_probe_to_gated_integration_repair_report.md"),
)
B129_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_probe_to_gated_integration_repair.json"),
    Path("artifacts/tables/probe_to_gated_integration_repair_table.csv"),
    Path("artifacts/reports/probe_to_gated_integration_repair_report.md"),
)
B127_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json"),
    Path("artifacts/tables/probe_reference_capture_for_gated_integration_table.csv"),
    Path("artifacts/reports/probe_reference_capture_for_gated_integration_report.md"),
)
B125_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json"
    ),
    Path("artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv"),
    Path(
        "artifacts/reports/"
        "followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md"
    ),
)
B123_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json"),
    Path("artifacts/tables/followup_retry_after_source_repair_availability_table.csv"),
    Path("artifacts/reports/followup_retry_after_source_repair_report.md"),
)
APPROVED_READ_ONLY_ARTIFACT_INPUTS: Final[tuple[Path, ...]] = (
    B133_ARTIFACTS
    + B131_ARTIFACTS
    + B129_ARTIFACTS
    + B127_ARTIFACTS
    + B125_ARTIFACTS
    + B123_ARTIFACTS
)
APPROVED_SOURCE_INPUTS: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_post_retry_unavailable_diagnosis.py",
    "src/cascade_decoding/evaluation/controlled_retry_after_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/controlled_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/post_retry_unavailable_diagnosis_approval.py",
    "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
)
APPROVED_SOURCE_MODIFICATION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/controlled_retry_after_probe_to_gated_integration_repair.py",
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
APPROVED_CHECKPOINT_EXISTENCE_ONLY: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)

TARGET_SOURCE_ALIASES: Final[tuple[str, ...]] = (
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
)
SOURCE_CANDIDATE_PRIORITY: Final[tuple[str, ...]] = (
    "target_value_if_available",
    "gt_obs_if_available",
    "logical_observable_target_if_available",
)
REPAIR_DOMAIN_IDS: Final[tuple[str, ...]] = (
    "target_gt_obs_value_source_inventory_domain",
    "logical_observable_alias_mapping_domain",
    "target_source_candidate_priority_domain",
    "target_bridge_binding_contract_domain",
    "target_unavailable_reason_preservation_domain",
    "same_sample_target_alignment_domain",
    "record_writer_target_field_schema_domain",
    "future_retry_target_binding_readiness_domain",
    "score_prediction_non_goal_boundary_domain",
)
REPAIR_DOMAIN_FIELDS: Final[tuple[str, ...]] = (
    "domain_id",
    "repair_question",
    "evidence_from_b133",
    "evidence_from_b131",
    "evidence_from_b129",
    "approved_source_inputs",
    "approved_artifact_inputs",
    "implemented_change",
    "validation_requirements",
    "non_goals",
    "claim_boundary",
    "recommended_followup",
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "repair_domain",
    "affected_target_path",
    "evidence_from_b133",
    "evidence_from_b131",
    "implemented_change_type",
    "future_retry_relevance",
    "pipeline_correctness_only",
    "no_claim_boundary",
)
FORBIDDEN_TABLE_COLUMNS: Final[set[str]] = {
    "accuracy",
    "precision",
    "recall",
    "f1",
    "failure_fraction",
    "logical_error_rate",
    "ler",
    "speed",
    "latency",
    "throughput",
    "best_threshold_as_production",
    "model_better_than_baseline",
    "model_worse_than_baseline",
}
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Approval boundary",
    "## B133 diagnosis input",
    "## B131 retry-after-repair input",
    "## B129 repair input",
    "## B127 capture input",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Target/gt_obs source binding repair domains",
    "## Source-level changes",
    "## Target candidate source inventory",
    "## Logical observable alias mapping",
    "## Same-sample target alignment",
    "## Future retry readiness",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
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
    "no_target_repair_success_guarantee_claim",
)
FORBIDDEN_CLAIM_PHRASES: Final[tuple[str, ...]] = (
    "probe proves performance",
    "probe proves decoder quality",
    "model outperforms baseline",
    "baseline outperforms model",
    "latency advantage",
    "throughput advantage",
    "benchmark superiority",
    "paper comparison succeeded",
    "paper reproduction succeeded",
    "reproduces paper",
    "matches paper",
    "performance improved",
    "performance regressed",
    "target repair guarantees success",
    "target repair proves success",
    "threshold optimization succeeded",
    "optimal threshold selected",
    "production threshold selected",
)


@dataclass(frozen=True)
class TargetBindingCandidate:
    """Fixed target/gt_obs candidate field for future retry consumption."""

    field_name: str
    canonical_alias: str
    priority: int
    value_kind: str
    same_sample_required: bool = True

    def as_dict(self) -> dict[str, Any]:
        return {
            "field_name": self.field_name,
            "canonical_alias": self.canonical_alias,
            "priority": self.priority,
            "value_kind": self.value_kind,
            "same_sample_required": self.same_sample_required,
            "materialized_by_b135": False,
            "claim_boundary": CLAIM_BOUNDARY,
        }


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
            raise FileNotFoundError("approved input artifact is missing")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError("B135PSXTR artifacts already exist")


def get_controlled_target_gt_obs_source_binding_repair_policy() -> dict[str, Any]:
    """Return fixed B135PSXTR policy metadata without artifact I/O."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "approval_audit": APPROVAL_AUDIT,
        "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
        "source_post_retry_diagnosis_audit": SOURCE_POST_RETRY_DIAGNOSIS_AUDIT,
        "source_post_retry_diagnosis_commit": SOURCE_POST_RETRY_DIAGNOSIS_COMMIT,
        "source_post_retry_diagnosis_primary_next_gate": (
            SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE
        ),
        "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
        "source_retry_after_repair_export_record_mode": (
            SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
        ),
        "source_retry_after_repair_jsonl_record_count": (
            SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
        ),
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_capture_policy": SOURCE_CAPTURE_POLICY,
        "source_capture_audit": SOURCE_CAPTURE_AUDIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "unavailable_state_is_not_decoder_failure": True,
        "bounded_mlp_head_training_policy": BOUNDED_MLP_HEAD_TRAINING_POLICY,
        "score_prediction_repair_policy": SCORE_PREDICTION_REPAIR_POLICY,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
    }


def validate_target_gt_obs_source_binding_repair_approval() -> dict[str, Any]:
    """Validate B134PSXTR approval metadata and return it."""

    from cascade_decoding.evaluation.target_gt_obs_source_binding_repair_approval import (
        get_target_gt_obs_source_binding_repair_approval_metadata,
        validate_target_gt_obs_source_binding_repair_approval_metadata,
    )

    metadata = get_target_gt_obs_source_binding_repair_approval_metadata()
    validate_target_gt_obs_source_binding_repair_approval_metadata(metadata)
    expected = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "selected_next_gate": "target_gt_obs_source_binding_repair_approval",
        "future_execution_policy": ARTIFACT_POLICY,
        "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
        "source_post_retry_diagnosis_audit": SOURCE_POST_RETRY_DIAGNOSIS_AUDIT,
        "source_post_retry_diagnosis_commit": SOURCE_POST_RETRY_DIAGNOSIS_COMMIT,
        "source_post_retry_diagnosis_primary_next_gate": (
            SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE
        ),
        "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
        "source_retry_after_repair_audit": SOURCE_RETRY_AFTER_REPAIR_AUDIT,
        "source_retry_after_repair_export_record_mode": (
            SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
        ),
        "source_retry_after_repair_jsonl_record_count": (
            SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
        ),
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_capture_policy": SOURCE_CAPTURE_POLICY,
        "source_capture_audit": SOURCE_CAPTURE_AUDIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "current_artifact_inventory": PRE_GENERATION_ARTIFACT_COUNT,
        "future_expected_artifact_inventory": POST_GENERATION_ARTIFACT_COUNT,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"B134PSXTR approval mismatch: {key}")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B134PSXTR generated artifact path mismatch")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in APPROVED_READ_ONLY_ARTIFACT_INPUTS
    ]:
        raise ValueError("B134PSXTR read-only input mismatch")
    if metadata["future_static_source_inspection_scope"] != list(APPROVED_SOURCE_INPUTS):
        raise ValueError("B134PSXTR source inspection scope mismatch")
    if metadata["future_source_modification_scope"] != list(
        APPROVED_SOURCE_MODIFICATION_SCOPE
    ):
        raise ValueError("B134PSXTR source modification scope mismatch")
    forbidden = metadata["future_forbidden_operations"]
    for key, value in forbidden.items():
        if value is not False:
            raise ValueError(f"B134PSXTR approved forbidden operation: {key}")
    return metadata


def load_and_validate_b133_post_retry_diagnosis_artifacts() -> dict[str, Any]:
    """Validate B133 post-retry diagnosis artifacts."""

    _require_files(B133_ARTIFACTS)
    diagnosis = _read_json(B133_ARTIFACTS[0])
    if diagnosis.get("artifact_policy") != SOURCE_POST_RETRY_DIAGNOSIS_POLICY:
        raise ValueError("B133 diagnosis policy mismatch")
    if (
        diagnosis.get("source_retry_after_repair_export_record_mode")
        != SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    ):
        raise ValueError("B133 retry-after-repair mode mismatch")
    if diagnosis.get("source_retry_after_repair_jsonl_record_count") != 8:
        raise ValueError("B133 retry-after-repair count mismatch")
    recommended = diagnosis.get("recommended_next_gates")
    if not recommended:
        raise ValueError("B133 recommended next gates missing")
    recommended_gate_values = {
        item.get("recommended_next_gate") if isinstance(item, dict) else item
        for item in recommended
    }
    if SOURCE_POST_RETRY_DIAGNOSIS_PRIMARY_NEXT_GATE not in recommended_gate_values:
        raise ValueError("B133 primary next gate missing")
    return {"diagnosis": diagnosis}


def load_and_validate_b131_retry_after_repair_artifacts() -> dict[str, Any]:
    """Validate B131 retry-after-repair artifacts."""

    _require_files(B131_ARTIFACTS)
    records = _read_jsonl(B131_ARTIFACTS[0])
    if len(records) != SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT:
        raise ValueError("B131 JSONL count mismatch")
    summary = _read_json(B131_ARTIFACTS[1])
    if summary.get("artifact_policy") != SOURCE_RETRY_AFTER_REPAIR_POLICY:
        raise ValueError("B131 policy mismatch")
    if (
        summary.get("retry_after_repair_export_record_mode")
        != SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    ):
        raise ValueError("B131 export mode mismatch")
    return {"records": records, "summary": summary}


def load_and_validate_b129_repair_artifacts() -> dict[str, Any]:
    """Validate B129 probe-to-gated repair artifacts."""

    _require_files(B129_ARTIFACTS)
    repair = _read_json(B129_ARTIFACTS[0])
    if repair.get("artifact_policy") != SOURCE_REPAIR_POLICY:
        raise ValueError("B129 repair policy mismatch")
    if not isinstance(repair.get("implemented_integration_changes"), dict):
        raise ValueError("B129 repair changes missing")
    return {"repair": repair}


def load_and_validate_b127_capture_artifacts() -> dict[str, Any]:
    """Validate B127 capture artifacts."""

    _require_files(B127_ARTIFACTS)
    capture = _read_json(B127_ARTIFACTS[0])
    if capture.get("artifact_policy") != SOURCE_CAPTURE_POLICY:
        raise ValueError("B127 capture policy mismatch")
    return {"capture": capture}


def load_and_validate_b125_diagnosis_artifacts() -> dict[str, Any]:
    """Validate B125 diagnosis artifacts."""

    _require_files(B125_ARTIFACTS)
    diagnosis = _read_json(B125_ARTIFACTS[0])
    if diagnosis.get("artifact_policy") != SOURCE_DIAGNOSIS_POLICY:
        raise ValueError("B125 diagnosis policy mismatch")
    if diagnosis.get("source_retry_export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("B125 retry mode mismatch")
    return {"diagnosis": diagnosis}


def load_and_validate_b123_retry_artifacts() -> dict[str, Any]:
    """Validate B123 retry artifacts."""

    _require_files(B123_ARTIFACTS)
    records = _read_jsonl(B123_ARTIFACTS[0])
    if len(records) != SOURCE_RETRY_JSONL_RECORD_COUNT:
        raise ValueError("B123 JSONL count mismatch")
    summary = _read_json(B123_ARTIFACTS[1])
    if summary.get("export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("B123 retry mode mismatch")
    return {"records": records, "summary": summary}


def build_target_candidate_source_inventory() -> dict[str, Any]:
    """Define fixed target/gt_obs candidate sources for future retry."""

    candidates = [
        TargetBindingCandidate("target_value_if_available", "target_value", 1, "logical_bit"),
        TargetBindingCandidate("gt_obs_if_available", "gt_obs", 2, "logical_bit"),
        TargetBindingCandidate(
            "logical_observable_target_if_available",
            "logical_observable_target",
            3,
            "logical_bit",
        ),
    ]
    return {
        "inventory_id": "target_gt_obs_source_candidate_inventory_v0",
        "candidate_fields": [candidate.as_dict() for candidate in candidates],
        "candidate_count": len(candidates),
        "materialized_by_b135": False,
        "no_target_values_invented": True,
        "future_retry_must_select_first_available_candidate": True,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_logical_observable_alias_mapping() -> dict[str, Any]:
    """Define logical observable / gt_obs alias mapping."""

    return {
        "mapping_id": "logical_observable_gt_obs_alias_mapping_v0",
        "canonical_target_field": "target_value_if_available",
        "aliases": {
            "target_value_if_available": "target_value",
            "gt_obs_if_available": "gt_obs",
            "logical_observable_target_if_available": "logical_observable_target",
        },
        "accepted_source_aliases": list(TARGET_SOURCE_ALIASES),
        "num_observables_assumption": "single_logical_observable_surface_memory_context",
        "same_sample_required": True,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_target_source_candidate_priority() -> dict[str, Any]:
    """Define deterministic target source candidate priority order."""

    return {
        "priority_id": "target_source_candidate_priority_v0",
        "ordered_candidate_fields": list(SOURCE_CANDIDATE_PRIORITY),
        "priority_policy": "first_available_same_sample_candidate",
        "missing_candidate_policy": "preserve_structured_unavailable_reason",
        "score_or_prediction_sources": "closed_not_approved",
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_target_unavailable_reason_preservation() -> dict[str, Any]:
    """Define structured unavailable reason preservation for target fields."""

    return {
        "preservation_id": "target_unavailable_reason_preservation_v0",
        "reason_format": "list_of_dict_records",
        "required_reason_keys": ["reason_code", "field", "detail"],
        "fallback_reason_template": {
            "reason_code": "target_gt_obs_source_candidate_unavailable",
            "field": "target_value_if_available",
            "detail": "No approved same-sample target/gt_obs candidate was materialized.",
        },
        "unavailable_state_is_not_decoder_failure": True,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_same_sample_target_alignment() -> dict[str, Any]:
    """Define same-sample target alignment metadata for future retry."""

    return {
        "alignment_id": "same_sample_target_alignment_v0",
        "required_identity_fields": [
            "case_id",
            "sample_index",
            "distance",
            "physical_error_rate",
            "seed",
            "shot_count_for_case",
        ],
        "independent_resampling": "forbidden",
        "fixed_seed_case_scope_preserved": True,
        "target_and_score_same_sample_required": True,
        "materialized_by_b135": False,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_record_writer_target_field_schema() -> dict[str, Any]:
    """Define target fields future retry records may expose."""

    return {
        "schema_id": "record_writer_target_field_schema_v0",
        "allowed_target_fields": [
            "target_available",
            "target_value_if_available",
            "gt_obs_if_available",
            "logical_observable_target_if_available",
            "missing_target_reason_if_unavailable",
            "unavailable_field_reasons",
        ],
        "raw_tensor_export": False,
        "record_writer_must_not_invent_target": True,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_future_retry_target_binding_readiness() -> dict[str, Any]:
    """Define readiness contract for separately approved future retry."""

    return {
        "readiness_id": "future_retry_target_binding_readiness_v0",
        "target_binding_contract_available": True,
        "target_values_materialized": False,
        "retry_executed_by_b135": False,
        "future_retry_requires_separate_approval": True,
        "recommended_next_gate": "retry_after_target_binding_repair_approval",
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_implemented_target_gt_obs_source_binding_changes() -> dict[str, Any]:
    """Build pure source-level target/gt_obs binding hooks."""

    return {
        "target_candidate_source_inventory": build_target_candidate_source_inventory(),
        "logical_observable_alias_mapping": build_logical_observable_alias_mapping(),
        "target_source_candidate_priority": build_target_source_candidate_priority(),
        "target_unavailable_reason_preservation": (
            build_target_unavailable_reason_preservation()
        ),
        "same_sample_target_alignment": build_same_sample_target_alignment(),
        "record_writer_target_field_schema": build_record_writer_target_field_schema(),
        "future_retry_target_binding_readiness": (
            build_future_retry_target_binding_readiness()
        ),
    }


def _domain_change_for(domain_id: str, changes: dict[str, Any]) -> dict[str, Any]:
    mapping = {
        "target_gt_obs_value_source_inventory_domain": changes[
            "target_candidate_source_inventory"
        ],
        "logical_observable_alias_mapping_domain": changes[
            "logical_observable_alias_mapping"
        ],
        "target_source_candidate_priority_domain": changes[
            "target_source_candidate_priority"
        ],
        "target_bridge_binding_contract_domain": {
            "contract_id": "target_bridge_binding_contract_v0",
            "candidate_inventory": changes["target_candidate_source_inventory"],
            "alias_mapping": changes["logical_observable_alias_mapping"],
            "candidate_priority": changes["target_source_candidate_priority"],
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_unavailable_reason_preservation_domain": changes[
            "target_unavailable_reason_preservation"
        ],
        "same_sample_target_alignment_domain": changes["same_sample_target_alignment"],
        "record_writer_target_field_schema_domain": changes[
            "record_writer_target_field_schema"
        ],
        "future_retry_target_binding_readiness_domain": changes[
            "future_retry_target_binding_readiness"
        ],
        "score_prediction_non_goal_boundary_domain": {
            "boundary_id": "score_prediction_non_goal_boundary_v0",
            "score_prediction_repair_policy": SCORE_PREDICTION_REPAIR_POLICY,
            "bounded_mlp_head_training_policy": BOUNDED_MLP_HEAD_TRAINING_POLICY,
            "claim_boundary": CLAIM_BOUNDARY,
        },
    }
    return mapping[domain_id]


def build_target_gt_obs_source_binding_repair_domains() -> list[dict[str, Any]]:
    """Build B135 repair domains with exact approved field shape."""

    changes = build_implemented_target_gt_obs_source_binding_changes()
    artifact_inputs = [str(path) for path in APPROVED_READ_ONLY_ARTIFACT_INPUTS]
    domains: list[dict[str, Any]] = []
    for domain_id in REPAIR_DOMAIN_IDS:
        domains.append(
            {
                "domain_id": domain_id,
                "repair_question": f"how B135 defines {domain_id} for future retry",
                "evidence_from_b133": "B133 selected target_gt_obs_source_binding_repair_approval as primary next gate.",
                "evidence_from_b131": "B131 retry-after-repair records kept target_available false.",
                "evidence_from_b129": "B129 target bridge existed but no target value was materialized.",
                "approved_source_inputs": list(APPROVED_SOURCE_INPUTS),
                "approved_artifact_inputs": artifact_inputs,
                "implemented_change": _domain_change_for(domain_id, changes),
                "validation_requirements": [
                    "no_target_values_invented",
                    "same_sample_alignment_preserved",
                    "retry_requires_separate_approval",
                    "descriptive_only_no_claim",
                ],
                "non_goals": [
                    "score_prediction_repair",
                    "model_inference",
                    "checkpoint_loading",
                    "metric_computation",
                ],
                "claim_boundary": CLAIM_BOUNDARY,
                "recommended_followup": "retry_after_target_binding_repair_approval",
            }
        )
    return domains


def build_target_gt_obs_source_binding_repair_artifact() -> dict[str, Any]:
    """Build the controlled B135 JSON artifact."""

    validate_target_gt_obs_source_binding_repair_approval()
    load_and_validate_b133_post_retry_diagnosis_artifacts()
    load_and_validate_b131_retry_after_repair_artifacts()
    load_and_validate_b129_repair_artifacts()
    load_and_validate_b127_capture_artifacts()
    load_and_validate_b125_diagnosis_artifacts()
    load_and_validate_b123_retry_artifacts()
    changes = build_implemented_target_gt_obs_source_binding_changes()
    artifact = {
        **get_controlled_target_gt_obs_source_binding_repair_policy(),
        "approved_post_retry_diagnosis_inputs": [str(path) for path in B133_ARTIFACTS],
        "approved_retry_after_repair_inputs": [str(path) for path in B131_ARTIFACTS],
        "approved_repair_inputs": [str(path) for path in B129_ARTIFACTS],
        "approved_capture_inputs": [str(path) for path in B127_ARTIFACTS],
        "approved_diagnosis_inputs": [str(path) for path in B125_ARTIFACTS],
        "approved_retry_inputs": [str(path) for path in B123_ARTIFACTS],
        "approved_source_inputs": list(APPROVED_SOURCE_INPUTS),
        "approved_source_modification_scope": list(APPROVED_SOURCE_MODIFICATION_SCOPE),
        "target_gt_obs_source_binding_domains": (
            build_target_gt_obs_source_binding_repair_domains()
        ),
        "implemented_target_gt_obs_source_binding_changes": changes,
        "target_candidate_source_inventory": changes["target_candidate_source_inventory"],
        "logical_observable_alias_mapping": changes["logical_observable_alias_mapping"],
        "target_source_candidate_priority": changes["target_source_candidate_priority"],
        "target_unavailable_reason_preservation": changes[
            "target_unavailable_reason_preservation"
        ],
        "same_sample_target_alignment": changes["same_sample_target_alignment"],
        "future_retry_target_binding_readiness": changes[
            "future_retry_target_binding_readiness"
        ],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "required_next_audit": REQUIRED_NEXT_AUDIT,
        "recommended_next_gates": ["retry_after_target_binding_repair_approval"],
        "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    }
    validate_target_gt_obs_source_binding_repair_artifact(artifact)
    return artifact


def validate_target_gt_obs_source_binding_repair_artifact(
    artifact: dict[str, Any],
) -> None:
    """Validate the B135 JSON artifact."""

    policy = get_controlled_target_gt_obs_source_binding_repair_policy()
    for key, value in policy.items():
        if artifact.get(key) != value:
            raise ValueError(f"B135 policy mismatch: {key}")
    if artifact.get("required_next_audit") != REQUIRED_NEXT_AUDIT:
        raise ValueError("B135 required next audit mismatch")
    if artifact.get("generated_artifact_paths") != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B135 generated artifact paths mismatch")
    if artifact.get("approved_source_inputs") != list(APPROVED_SOURCE_INPUTS):
        raise ValueError("B135 approved source inputs mismatch")
    if artifact.get("approved_source_modification_scope") != list(
        APPROVED_SOURCE_MODIFICATION_SCOPE
    ):
        raise ValueError("B135 source modification scope mismatch")
    domains = artifact.get("target_gt_obs_source_binding_domains")
    if not isinstance(domains, list) or len(domains) != len(REPAIR_DOMAIN_IDS):
        raise ValueError("B135 repair domain count mismatch")
    if tuple(domain["domain_id"] for domain in domains) != REPAIR_DOMAIN_IDS:
        raise ValueError("B135 repair domain id mismatch")
    required_domain_fields = set(REPAIR_DOMAIN_FIELDS)
    for domain in domains:
        if set(domain) != required_domain_fields:
            raise ValueError("B135 repair domain schema mismatch")
        if domain["claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("B135 repair domain claim boundary mismatch")
    changes = artifact.get("implemented_target_gt_obs_source_binding_changes")
    if not isinstance(changes, dict):
        raise ValueError("B135 implemented changes missing")
    for key in (
        "target_candidate_source_inventory",
        "logical_observable_alias_mapping",
        "target_source_candidate_priority",
        "target_unavailable_reason_preservation",
        "same_sample_target_alignment",
        "record_writer_target_field_schema",
        "future_retry_target_binding_readiness",
    ):
        if key not in changes:
            raise ValueError(f"B135 implemented change missing: {key}")
    if artifact["target_candidate_source_inventory"] != changes[
        "target_candidate_source_inventory"
    ]:
        raise ValueError("B135 target inventory mismatch")
    if artifact["logical_observable_alias_mapping"] != changes[
        "logical_observable_alias_mapping"
    ]:
        raise ValueError("B135 alias mapping mismatch")
    if artifact["target_source_candidate_priority"] != changes[
        "target_source_candidate_priority"
    ]:
        raise ValueError("B135 target priority mismatch")
    if artifact["same_sample_target_alignment"] != changes[
        "same_sample_target_alignment"
    ]:
        raise ValueError("B135 same-sample alignment mismatch")
    if artifact["future_retry_target_binding_readiness"][
        "future_retry_requires_separate_approval"
    ] is not True:
        raise ValueError("B135 future retry approval boundary mismatch")
    if artifact["future_retry_target_binding_readiness"]["retry_executed_by_b135"] is not False:
        raise ValueError("B135 must not execute retry")
    for claim in CLOSED_CLAIMS:
        if artifact.get("closed_claims", {}).get(claim) is not True:
            raise ValueError(f"B135 closed claim missing: {claim}")
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))


def build_target_gt_obs_source_binding_repair_table(artifact: dict[str, Any]) -> str:
    """Build B135 CSV table text."""

    validate_target_gt_obs_source_binding_repair_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for domain in artifact["target_gt_obs_source_binding_domains"]:
        row = {
            "repair_domain": domain["domain_id"],
            "affected_target_path": _affected_target_path(domain["domain_id"]),
            "evidence_from_b133": "primary_target_gt_obs_binding_gate",
            "evidence_from_b131": "target_available_false",
            "implemented_change_type": "source_level_target_binding_contract",
            "future_retry_relevance": domain["recommended_followup"],
            "pipeline_correctness_only": "true",
            "no_claim_boundary": CLAIM_BOUNDARY,
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    table = "\n".join(lines) + "\n"
    validate_target_gt_obs_source_binding_repair_table(table)
    return table


def validate_target_gt_obs_source_binding_repair_table(text: str) -> None:
    """Validate B135 CSV table text."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0].keys()) != list(CSV_COLUMNS):
        raise ValueError("B135 table columns mismatch")
    if len(rows) != len(REPAIR_DOMAIN_IDS):
        raise ValueError("B135 table row count mismatch")
    if FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys()):
        raise ValueError("B135 forbidden table column present")
    if tuple(row["repair_domain"] for row in rows) != REPAIR_DOMAIN_IDS:
        raise ValueError("B135 table domain order mismatch")
    for row in rows:
        if row["pipeline_correctness_only"] != "true":
            raise ValueError("B135 table pipeline flag mismatch")
        if row["no_claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("B135 table claim boundary mismatch")
    _assert_no_forbidden_claim_language(text)


def build_target_gt_obs_source_binding_repair_report(artifact: dict[str, Any]) -> str:
    """Build B135 report text."""

    validate_target_gt_obs_source_binding_repair_artifact(artifact)
    lines = [
        "# Controlled target/gt_obs source binding repair report",
        "",
        "## Scope",
        "Repository-internal descriptive-only/no-claim scope.",
        "B135 defines target/gt_obs source binding hooks for future retry.",
        "",
        "## Approval boundary",
        "B134PSXTR approval is the controlling input.",
        "Audit-110PSXTR audited the B134PSXTR approval.",
        "",
        "## B133 diagnosis input",
        "B133 selected target/gt_obs source binding as the primary next gate.",
        "",
        "## B131 retry-after-repair input",
        "B131 stayed in per-case unavailable mode with target fields unavailable.",
        "",
        "## B129 repair input",
        "B129 provided a target bridge surface without materialized target values.",
        "",
        "## B127 capture input",
        "B127 capture artifacts are read-only context.",
        "",
        "## B125 diagnosis input",
        "B125 diagnosis artifacts are read-only context.",
        "",
        "## B123 retry context",
        "B123 stayed in per-case unavailable mode.",
        "",
        "## Target/gt_obs source binding repair domains",
    ]
    for domain in artifact["target_gt_obs_source_binding_domains"]:
        lines.append(f"Repair domain: {domain['domain_id']}.")
    lines.extend(
        [
            "",
            "## Source-level changes",
            "Pure target/gt_obs binding contracts were added for inventory, aliases, priority, unavailable reasons, record-writer target fields, and future retry readiness.",
            "",
            "## Target candidate source inventory",
            "Candidate target fields are fixed and no target values are invented by B135.",
            "",
            "## Logical observable alias mapping",
            "target_value_if_available, gt_obs_if_available, and logical_observable_target_if_available are mapped as accepted same-sample aliases.",
            "",
            "## Same-sample target alignment",
            "Future retry must preserve case/sample identity and must not independently resample.",
            "",
            "## Future retry readiness",
            "Future retry requires separate approval after Audit-111PSXTR.",
            "",
            "## What remains closed",
            "No retry/export/materialization was run.",
            "No per-sample export was run.",
            "No model inference was run.",
            "No checkpoint was loaded or deserialized.",
            "No Stim/PyMatching/torch execution was run.",
            "No training/retraining was run.",
            "No bounded MLP-head training was run.",
            "No threshold sweep, calibration, benchmark/evaluation, timing, or d=7 was run.",
            "No score or prediction repair was approved.",
            "No paper comparison was opened.",
            "No performance, model accuracy, checkpoint performance, lower/higher LER, model-vs-baseline better/worse, statistical significance, speedup, threshold optimization, production threshold, or target repair success guarantee claim is established.",
            "",
            "## Required next audit",
            "Audit-111PSXTR is required next audit after B135PSXTR.",
            "",
            "## Closed claims",
        ]
    )
    for claim in CLOSED_CLAIMS:
        lines.append(f"{claim}: true.")
    report = "\n".join(lines) + "\n"
    validate_target_gt_obs_source_binding_repair_report(report)
    return report


def validate_target_gt_obs_source_binding_repair_report(text: str) -> None:
    """Validate B135 report text."""

    if not text.startswith("# Controlled target/gt_obs source binding repair report\n"):
        raise ValueError("B135 report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"B135 report missing section: {section}")
    required_phrases = (
        "B134PSXTR approval is the controlling input.",
        "Audit-110PSXTR audited the B134PSXTR approval.",
        "B133 selected target/gt_obs source binding as the primary next gate.",
        "B131 stayed in per-case unavailable mode with target fields unavailable.",
        "no target values are invented by B135",
        "Future retry requires separate approval after Audit-111PSXTR.",
        "No retry/export/materialization was run.",
        "No model inference was run.",
        "No checkpoint was loaded or deserialized.",
        "No Stim/PyMatching/torch execution was run.",
        "No score or prediction repair was approved.",
        "No paper comparison was opened.",
        "No performance, model accuracy, checkpoint performance, lower/higher LER, model-vs-baseline better/worse, statistical significance, speedup, threshold optimization, production threshold, or target repair success guarantee claim is established.",
        "Audit-111PSXTR is required next audit after B135PSXTR.",
    )
    for phrase in required_phrases:
        if phrase not in text:
            raise ValueError(f"B135 report missing phrase: {phrase}")
    _assert_no_forbidden_claim_language(text)


def write_target_gt_obs_source_binding_repair_artifacts() -> dict[str, list[str]]:
    """Write exactly three approved B135 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B135PSXTR requires pre-generation artifact inventory 109")
    _validate_future_artifacts_absent()
    if (_root() / OPTIONAL_DEBUG_CHECKPOINT_PATH).exists():
        raise ValueError("optional debug checkpoint must remain absent")
    (_root() / APPROVED_CHECKPOINT_EXISTENCE_ONLY).exists()
    artifact = build_target_gt_obs_source_binding_repair_artifact()
    table = build_target_gt_obs_source_binding_repair_table(artifact)
    report = build_target_gt_obs_source_binding_repair_report(artifact)
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / REPAIR_JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / REPAIR_TABLE_PATH).write_text(table, encoding="utf-8")
    (root / REPAIR_REPORT_PATH).write_text(report, encoding="utf-8")
    validate_target_gt_obs_source_binding_repair_generated_files()
    return {"generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS]}


def validate_target_gt_obs_source_binding_repair_generated_files() -> None:
    """Validate all generated B135 artifacts."""

    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        if not (root / path).is_file() or (root / path).is_symlink():
            raise FileNotFoundError("B135 artifact is missing")
    artifact = json.loads((root / REPAIR_JSON_PATH).read_text(encoding="utf-8"))
    validate_target_gt_obs_source_binding_repair_artifact(artifact)
    validate_target_gt_obs_source_binding_repair_table(
        (root / REPAIR_TABLE_PATH).read_text(encoding="utf-8")
    )
    validate_target_gt_obs_source_binding_repair_report(
        (root / REPAIR_REPORT_PATH).read_text(encoding="utf-8")
    )
    if (_root() / OPTIONAL_DEBUG_CHECKPOINT_PATH).exists():
        raise ValueError("optional debug checkpoint must remain absent")
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B135PSXTR expected post-generation artifact inventory 112")


def _affected_target_path(domain_id: str) -> str:
    mapping = {
        "target_gt_obs_value_source_inventory_domain": "target_candidate_source_inventory",
        "logical_observable_alias_mapping_domain": "logical_observable_alias_mapping",
        "target_source_candidate_priority_domain": "target_source_candidate_priority",
        "target_bridge_binding_contract_domain": "target_bridge_binding_contract",
        "target_unavailable_reason_preservation_domain": (
            "target_unavailable_reason_preservation"
        ),
        "same_sample_target_alignment_domain": "same_sample_target_alignment",
        "record_writer_target_field_schema_domain": "record_writer_target_field_schema",
        "future_retry_target_binding_readiness_domain": (
            "future_retry_target_binding_readiness"
        ),
        "score_prediction_non_goal_boundary_domain": (
            "score_prediction_non_goal_boundary"
        ),
    }
    return mapping[domain_id]


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in FORBIDDEN_CLAIM_PHRASES:
        if phrase.lower() in lowered:
            raise ValueError(f"forbidden claim language present: {phrase}")


def main() -> int:
    write_target_gt_obs_source_binding_repair_artifacts()
    print("controlled target gt obs source binding repair written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
