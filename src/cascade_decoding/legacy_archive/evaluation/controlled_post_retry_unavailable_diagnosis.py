"""Controlled B133PSXDI post-retry unavailable diagnosis."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_post_retry_unavailable_diagnosis_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b133psxdi_post_retry_unavailable_diagnosis"
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b132psxdi_post_retry_unavailable_diagnosis_approval_gate"
)
APPROVAL_AUDIT: Final[str] = "Audit-108PSXDI"
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-109PSXDI"
SOURCE_RETRY_AFTER_REPAIR_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
SOURCE_RETRY_AFTER_REPAIR_AUDIT: Final[str] = "Audit-107PSXRE"
SOURCE_RETRY_AFTER_REPAIR_COMMIT: Final[str] = (
    "bad5ba39f9a3ea2fe67e727335b5b6128674fd22"
)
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
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = "descriptive_only_no_claim"
BOUNDED_MLP_HEAD_TRAINING_POLICY: Final[str] = "deferred_not_approved"
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 106
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 109

DIAGNOSIS_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_post_retry_unavailable_diagnosis.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/post_retry_unavailable_diagnosis_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/post_retry_unavailable_diagnosis_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    DIAGNOSIS_JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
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
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
APPROVED_CHECKPOINT_EXISTENCE_ONLY: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)

LIKELY_BLOCKING_STAGE_VALUES: Final[tuple[str, ...]] = (
    "target_gt_obs_value_source_missing",
    "input_feature_alignment_incomplete",
    "score_candidate_source_missing",
    "prediction_blocked_by_missing_score",
    "checkpoint_model_binding_unavailable",
    "bridge_value_producer_gap",
    "training_vs_inference_boundary",
    "same_sample_alignment_unverified",
    "unknown_requires_further_diagnosis",
)
RECOMMENDED_NEXT_GATE_VALUES: Final[tuple[str, ...]] = (
    "target_gt_obs_source_binding_repair_approval",
    "score_candidate_source_binding_repair_approval",
    "checkpoint_model_binding_repair_approval",
    "bridge_value_producer_repair_approval",
    "bounded_mlp_head_training_integration_approval",
    "controlled_value_observation_instrumentation_approval",
    "further_post_retry_unavailable_diagnosis_required",
)
DIAGNOSIS_DOMAIN_FIELDS: Final[tuple[str, ...]] = (
    "domain_id",
    "diagnosis_question",
    "evidence_from_b131",
    "evidence_from_b129",
    "evidence_from_prior_artifacts",
    "likely_blocking_stage",
    "recommended_next_gate",
    "non_goals",
    "claim_boundary",
)
RECORD_ANALYSIS_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "source_export_record_mode",
    "target_available",
    "model_score_available",
    "prediction_available",
    "baseline_context_available",
    "bridge_consumption_status",
    "unavailable_field_reasons",
    "likely_blocking_stage",
    "primary_diagnosis_domain",
    "evidence_from_b131",
    "evidence_from_b129",
    "recommended_next_gate",
    "claim_boundary",
)
TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "target_available",
    "model_score_available",
    "prediction_available",
    "bridge_consumption_status",
    "likely_blocking_stage",
    "primary_diagnosis_domain",
    "recommended_next_gate",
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
    "## B131 retry-after-repair input",
    "## B129 repair input",
    "## B127 capture input",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Result mode",
    "## Post-retry unavailable record analysis",
    "## Diagnosis domains",
    "## Bridge blocking stage summary",
    "## Materialization gap summary",
    "## Recommended next gates",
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
)
FORBIDDEN_CLAIM_PHRASE_PARTS: Final[tuple[tuple[str, ...], ...]] = (
    ("probe", "proves", "performance"),
    ("probe", "proves", "decoder", "quality"),
    ("B123", "succeeded", "because", "probe", "succeeded"),
    ("model", "outperforms", "baseline"),
    ("baseline", "outperforms", "model"),
    ("model", "better"),
    ("model", "worse"),
    ("baseline", "better"),
    ("baseline", "worse"),
    ("latency", "advantage"),
    ("throughput", "advantage"),
    ("benchmark", "superiority"),
    ("paper", "comparison", "succeeded"),
    ("paper", "reproduction", "succeeded"),
    ("reproduces", "paper"),
    ("matches", "paper"),
    ("performance", "improved"),
    ("performance", "regressed"),
    ("threshold", "optimization", "succeeded"),
    ("optimal", "threshold", "selected"),
    ("production", "threshold", "selected"),
)


@dataclass(frozen=True)
class DiagnosisDecision:
    """Single bounded diagnosis decision."""

    likely_blocking_stage: str
    primary_diagnosis_domain: str
    recommended_next_gate: str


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


def _require_generated_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError("B133PSXDI artifact already exists")


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for parts in FORBIDDEN_CLAIM_PHRASE_PARTS:
        phrase = " ".join(parts)
        if phrase.lower() in lowered:
            raise ValueError("forbidden claim language found")


def get_controlled_post_retry_unavailable_diagnosis_policy() -> dict[str, Any]:
    """Return fixed B133PSXDI policy metadata without artifact I/O."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "approval_audit": APPROVAL_AUDIT,
        "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
        "source_retry_after_repair_audit": SOURCE_RETRY_AFTER_REPAIR_AUDIT,
        "source_retry_after_repair_commit": SOURCE_RETRY_AFTER_REPAIR_COMMIT,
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
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "approved_retry_after_repair_inputs": [str(path) for path in B131_ARTIFACTS],
        "approved_repair_inputs": [str(path) for path in B129_ARTIFACTS],
        "approved_capture_inputs": [str(path) for path in B127_ARTIFACTS],
        "approved_diagnosis_inputs": [str(path) for path in B125_ARTIFACTS],
        "approved_retry_inputs": [str(path) for path in B123_ARTIFACTS],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "required_next_audit": REQUIRED_NEXT_AUDIT,
        "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    }


def validate_post_retry_unavailable_diagnosis_approval() -> dict[str, Any]:
    """Validate B132PSXDI approval metadata and return it."""

    from cascade_decoding.evaluation.post_retry_unavailable_diagnosis_approval import (
        get_post_retry_unavailable_diagnosis_approval_metadata,
        validate_post_retry_unavailable_diagnosis_approval_metadata,
    )

    metadata = get_post_retry_unavailable_diagnosis_approval_metadata()
    validate_post_retry_unavailable_diagnosis_approval_metadata(metadata)
    expected = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "selected_next_gate": "controlled_post_retry_unavailable_diagnosis_approval",
        "future_execution_policy": ARTIFACT_POLICY,
        "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
        "source_retry_after_repair_audit": SOURCE_RETRY_AFTER_REPAIR_AUDIT,
        "source_retry_after_repair_commit": SOURCE_RETRY_AFTER_REPAIR_COMMIT,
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
        "bounded_mlp_head_training_policy": BOUNDED_MLP_HEAD_TRAINING_POLICY,
        "current_artifact_inventory": PRE_GENERATION_ARTIFACT_COUNT,
        "future_expected_artifact_inventory": POST_GENERATION_ARTIFACT_COUNT,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError("B132PSXDI approval metadata mismatch")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B132PSXDI generated artifact path mismatch")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path)
        for path in B131_ARTIFACTS
        + B129_ARTIFACTS
        + B127_ARTIFACTS
        + B125_ARTIFACTS
        + B123_ARTIFACTS
    ]:
        raise ValueError("B132PSXDI read-only input mismatch")
    for key, value in metadata["future_forbidden_operations"].items():
        if value is not False:
            raise ValueError(f"B132PSXDI approved forbidden operation: {key}")
    return metadata


def load_and_validate_b131_retry_after_repair_artifacts() -> dict[str, Any]:
    """Validate B131 retry-after-repair artifacts."""

    _require_files(B131_ARTIFACTS)
    records = _read_jsonl(B131_ARTIFACTS[0])
    summary = _read_json(B131_ARTIFACTS[1])
    if len(records) != SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT:
        raise ValueError("B131 JSONL record count mismatch")
    if summary.get("artifact_policy") != SOURCE_RETRY_AFTER_REPAIR_POLICY:
        raise ValueError("B131 artifact policy mismatch")
    if summary.get("retry_after_repair_export_record_mode") != (
        SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    ):
        raise ValueError("B131 export mode mismatch")
    if summary.get("retry_after_repair_jsonl_record_count") != len(records):
        raise ValueError("B131 summary record count mismatch")
    for record in records:
        if record.get("export_record_mode") != SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE:
            raise ValueError("B131 record export mode mismatch")
    return {"records": records, "summary": summary}


def load_and_validate_b129_repair_artifacts() -> dict[str, Any]:
    """Validate B129 repair artifacts."""

    _require_files(B129_ARTIFACTS)
    repair = _read_json(B129_ARTIFACTS[0])
    if repair.get("artifact_policy") != SOURCE_REPAIR_POLICY:
        raise ValueError("B129 artifact policy mismatch")
    return {"repair": repair}


def load_and_validate_b127_capture_artifacts() -> dict[str, Any]:
    """Validate B127 capture artifacts."""

    _require_files(B127_ARTIFACTS)
    capture = _read_json(B127_ARTIFACTS[0])
    if capture.get("artifact_policy") != SOURCE_CAPTURE_POLICY:
        raise ValueError("B127 artifact policy mismatch")
    return {"capture": capture}


def load_and_validate_b125_diagnosis_artifacts() -> dict[str, Any]:
    """Validate B125 diagnosis artifacts."""

    _require_files(B125_ARTIFACTS)
    diagnosis = _read_json(B125_ARTIFACTS[0])
    if diagnosis.get("artifact_policy") != SOURCE_DIAGNOSIS_POLICY:
        raise ValueError("B125 artifact policy mismatch")
    return {"diagnosis": diagnosis}


def load_and_validate_b123_retry_artifacts() -> dict[str, Any]:
    """Validate B123 retry artifacts."""

    _require_files(B123_ARTIFACTS)
    records = _read_jsonl(B123_ARTIFACTS[0])
    summary = _read_json(B123_ARTIFACTS[1])
    if len(records) != SOURCE_RETRY_JSONL_RECORD_COUNT:
        raise ValueError("B123 JSONL record count mismatch")
    if summary.get("export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("B123 export mode mismatch")
    return {"records": records, "summary": summary}


def _unavailable_reason_labels(record: dict[str, Any]) -> list[str]:
    labels: list[str] = []
    for field in (
        "target_available",
        "model_score_available",
        "prediction_available",
        "baseline_context_available",
    ):
        if record.get(field) is False:
            labels.append(f"{field}_false_in_b131_record")
    if not labels:
        labels.append("no_unavailable_field_recorded")
    return labels


def _diagnose_record(record: dict[str, Any], summary: dict[str, Any]) -> DiagnosisDecision:
    bridge_summary_text = json.dumps(summary.get("bridge_consumption_summary", {}), sort_keys=True)
    reasons_text = json.dumps(record.get("unavailable_field_reasons", []), sort_keys=True)
    combined = f"{bridge_summary_text} {reasons_text}"
    if "b129_source_repair_does_not_execute_materialization" in combined:
        return DiagnosisDecision(
            "bridge_value_producer_gap",
            "bridge_value_producer_gap_diagnosis",
            "bridge_value_producer_repair_approval",
        )
    if record.get("target_available") is False:
        return DiagnosisDecision(
            "target_gt_obs_value_source_missing",
            "target_gt_obs_value_source_diagnosis",
            "target_gt_obs_source_binding_repair_approval",
        )
    if record.get("model_score_available") is False:
        return DiagnosisDecision(
            "score_candidate_source_missing",
            "score_candidate_source_diagnosis",
            "score_candidate_source_binding_repair_approval",
        )
    if record.get("prediction_available") is False:
        return DiagnosisDecision(
            "prediction_blocked_by_missing_score",
            "prediction_dependency_diagnosis",
            "score_candidate_source_binding_repair_approval",
        )
    if summary.get("input_feature_alignment_summary", {}).get(
        "sample_level_alignment_materialized"
    ) is False:
        return DiagnosisDecision(
            "input_feature_alignment_incomplete",
            "input_feature_alignment_diagnosis",
            "controlled_value_observation_instrumentation_approval",
        )
    return DiagnosisDecision(
        "unknown_requires_further_diagnosis",
        "next_gate_decision_diagnosis",
        "further_post_retry_unavailable_diagnosis_required",
    )


def analyze_post_retry_unavailable_records() -> list[dict[str, Any]]:
    """Analyze B131 fallback unavailable records using recorded evidence only."""

    b131 = load_and_validate_b131_retry_after_repair_artifacts()
    load_and_validate_b129_repair_artifacts()
    records = b131["records"]
    summary = b131["summary"]
    analysis: list[dict[str, Any]] = []
    for record in records:
        decision = _diagnose_record(record, summary)
        analysis.append(
            {
                "case_id": record["case_id"],
                "distance": record["distance"],
                "physical_error_rate": record["physical_error_rate"],
                "seed": record["seed"],
                "source_export_record_mode": record["export_record_mode"],
                "target_available": record["target_available"],
                "model_score_available": record["model_score_available"],
                "prediction_available": record["prediction_available"],
                "baseline_context_available": record["baseline_context_available"],
                "bridge_consumption_status": record["bridge_consumption_summary"]["status"],
                "unavailable_field_reasons": _unavailable_reason_labels(record),
                "likely_blocking_stage": decision.likely_blocking_stage,
                "primary_diagnosis_domain": decision.primary_diagnosis_domain,
                "evidence_from_b131": [
                    "b131_recorded_fallback_unavailable_mode",
                    "b131_recorded_bridge_consumption_summary",
                ],
                "evidence_from_b129": [
                    "b129_repair_artifact_provided_bridge_surface",
                    "b129_materialization_was_not_executed_in_b133",
                ],
                "recommended_next_gate": decision.recommended_next_gate,
                "claim_boundary": CLAIM_BOUNDARY,
            }
        )
    _validate_record_analysis(analysis)
    return analysis


def build_diagnosis_domains() -> list[dict[str, Any]]:
    """Return the exact approved diagnosis domain records."""

    approval = validate_post_retry_unavailable_diagnosis_approval()
    domains = approval["future_diagnosis_domains"]
    for domain in domains:
        if tuple(domain) != DIAGNOSIS_DOMAIN_FIELDS:
            raise ValueError("diagnosis domain field mismatch")
    return domains


def _count_by(records: list[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        value = str(record[key])
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))


def build_bridge_blocking_stage_summary(record_analysis: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize likely bridge blocking stages without performance interpretation."""

    _validate_record_analysis(record_analysis)
    return {
        "summary_kind": "bridge_blocking_stage_summary",
        "record_count": len(record_analysis),
        "likely_blocking_stage_counts": _count_by(record_analysis, "likely_blocking_stage"),
        "unavailable_state_is_not_decoder_failure": True,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_materialization_gap_summary(record_analysis: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize unavailable value-materialization fields."""

    _validate_record_analysis(record_analysis)
    return {
        "summary_kind": "materialization_gap_summary",
        "record_count": len(record_analysis),
        "target_available_false_count": sum(
            1 for record in record_analysis if record["target_available"] is False
        ),
        "model_score_available_false_count": sum(
            1 for record in record_analysis if record["model_score_available"] is False
        ),
        "prediction_available_false_count": sum(
            1 for record in record_analysis if record["prediction_available"] is False
        ),
        "baseline_context_available_false_count": sum(
            1 for record in record_analysis if record["baseline_context_available"] is False
        ),
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_recommended_next_gates(record_analysis: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build a non-claim next-gate recommendation list."""

    _validate_record_analysis(record_analysis)
    gate_counts = _count_by(record_analysis, "recommended_next_gate")
    result = [
        {
            "recommended_next_gate": gate,
            "record_count": count,
            "approval_required_before_execution": True,
            "claim_boundary": CLAIM_BOUNDARY,
        }
        for gate, count in sorted(gate_counts.items(), key=lambda item: (-item[1], item[0]))
    ]
    if not result:
        raise ValueError("recommended next gates must be non-empty")
    return result


def build_post_retry_unavailable_diagnosis_artifact() -> dict[str, Any]:
    """Build the controlled B133PSXDI diagnosis artifact."""

    validate_post_retry_unavailable_diagnosis_approval()
    b131 = load_and_validate_b131_retry_after_repair_artifacts()
    load_and_validate_b129_repair_artifacts()
    load_and_validate_b127_capture_artifacts()
    load_and_validate_b125_diagnosis_artifacts()
    load_and_validate_b123_retry_artifacts()
    analysis = analyze_post_retry_unavailable_records()
    artifact = {
        **get_controlled_post_retry_unavailable_diagnosis_policy(),
        "source_retry_after_repair_summary_mode": b131["summary"][
            "retry_after_repair_export_record_mode"
        ],
        "post_retry_unavailable_record_analysis": analysis,
        "diagnosis_domains": build_diagnosis_domains(),
        "bridge_blocking_stage_summary": build_bridge_blocking_stage_summary(analysis),
        "materialization_gap_summary": build_materialization_gap_summary(analysis),
        "recommended_next_gates": build_recommended_next_gates(analysis),
    }
    validate_post_retry_unavailable_diagnosis_artifact(artifact)
    return artifact


def validate_post_retry_unavailable_diagnosis_artifact(artifact: dict[str, Any]) -> None:
    """Validate the controlled B133PSXDI diagnosis artifact."""

    policy = get_controlled_post_retry_unavailable_diagnosis_policy()
    for key, value in policy.items():
        if artifact.get(key) != value:
            raise ValueError(f"diagnosis artifact policy mismatch: {key}")
    analysis = artifact.get("post_retry_unavailable_record_analysis")
    if not isinstance(analysis, list) or len(analysis) != 8:
        raise ValueError("record analysis must contain exactly 8 records")
    _validate_record_analysis(analysis)
    domains = artifact.get("diagnosis_domains")
    if domains != build_diagnosis_domains():
        raise ValueError("diagnosis domains mismatch")
    if not isinstance(artifact.get("bridge_blocking_stage_summary"), dict):
        raise ValueError("bridge summary missing")
    if not isinstance(artifact.get("materialization_gap_summary"), dict):
        raise ValueError("materialization summary missing")
    recommended = artifact.get("recommended_next_gates")
    if not isinstance(recommended, list) or not recommended:
        raise ValueError("recommended next gates missing")
    if artifact.get("required_next_audit") != REQUIRED_NEXT_AUDIT:
        raise ValueError("required next audit mismatch")
    if artifact["bounded_mlp_head_training_policy"] != BOUNDED_MLP_HEAD_TRAINING_POLICY:
        raise ValueError("bounded MLP-head policy mismatch")
    for claim in CLOSED_CLAIMS:
        if artifact.get("closed_claims", {}).get(claim) is not True:
            raise ValueError(f"closed claim missing: {claim}")
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))


def _validate_record_analysis(records: list[dict[str, Any]]) -> None:
    if len(records) != 8:
        raise ValueError("record analysis count mismatch")
    for record in records:
        if set(record) != set(RECORD_ANALYSIS_FIELDS):
            raise ValueError("record analysis field mismatch")
        if record["source_export_record_mode"] != SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE:
            raise ValueError("record source export mode mismatch")
        if record["likely_blocking_stage"] not in LIKELY_BLOCKING_STAGE_VALUES:
            raise ValueError("unexpected blocking stage")
        if record["recommended_next_gate"] not in RECOMMENDED_NEXT_GATE_VALUES:
            raise ValueError("unexpected next gate")
        if record["primary_diagnosis_domain"] not in {
            domain["domain_id"] for domain in build_diagnosis_domains()
        }:
            raise ValueError("unexpected diagnosis domain")
        if record["claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("record claim boundary mismatch")


def build_post_retry_unavailable_diagnosis_table(artifact: dict[str, Any]) -> str:
    """Build the B133PSXDI diagnosis CSV text."""

    validate_post_retry_unavailable_diagnosis_artifact(artifact)
    rows = []
    for record in artifact["post_retry_unavailable_record_analysis"]:
        rows.append(
            {
                "case_id": record["case_id"],
                "distance": str(record["distance"]),
                "physical_error_rate": str(record["physical_error_rate"]),
                "seed": str(record["seed"]),
                "target_available": str(record["target_available"]).lower(),
                "model_score_available": str(record["model_score_available"]).lower(),
                "prediction_available": str(record["prediction_available"]).lower(),
                "bridge_consumption_status": record["bridge_consumption_status"],
                "likely_blocking_stage": record["likely_blocking_stage"],
                "primary_diagnosis_domain": record["primary_diagnosis_domain"],
                "recommended_next_gate": record["recommended_next_gate"],
                "pipeline_correctness_only": "true",
                "no_claim_boundary": CLAIM_BOUNDARY,
            }
        )
    output = [",".join(TABLE_COLUMNS)]
    for row in rows:
        output.append(",".join(row[column] for column in TABLE_COLUMNS))
    text = "\n".join(output) + "\n"
    validate_post_retry_unavailable_diagnosis_table(text)
    return text


def validate_post_retry_unavailable_diagnosis_table(text: str) -> None:
    """Validate the B133PSXDI diagnosis CSV text."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows:
        raise ValueError("diagnosis table has no rows")
    if tuple(rows[0].keys()) != TABLE_COLUMNS:
        raise ValueError("diagnosis table columns mismatch")
    if len(rows) != 8:
        raise ValueError("diagnosis table row count mismatch")
    if FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys()):
        raise ValueError("forbidden diagnosis table column found")
    for row in rows:
        if row["no_claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("table claim boundary mismatch")
    _assert_no_forbidden_claim_language(text)


def build_post_retry_unavailable_diagnosis_report(artifact: dict[str, Any]) -> str:
    """Build the B133PSXDI diagnosis Markdown report."""

    validate_post_retry_unavailable_diagnosis_artifact(artifact)
    primary_gate = artifact["recommended_next_gates"][0]["recommended_next_gate"]
    lines = [
        "# Controlled post-retry unavailable diagnosis report",
        "",
        "## Scope",
        "This repository-internal report is descriptive-only/no-claim and uses recorded evidence only.",
        "",
        "## Approval boundary",
        "B132PSXDI approval controls this diagnosis, and Audit-108PSXDI audited that approval.",
        "",
        "## B131 retry-after-repair input",
        "B131 retry-after-repair artifacts are the immediate input, and their result mode was per-case unavailable.",
        "",
        "## B129 repair input",
        "B129 repair artifacts are the source-level integration repair input for this diagnosis.",
        "",
        "## B127 capture input",
        "B127 capture artifacts provide the probe-reference input as a reference-only context.",
        "",
        "## B125 diagnosis input",
        "B125 diagnosis artifacts provide the earlier unavailable diagnosis input.",
        "",
        "## B123 retry context",
        "B123 stayed in per-case unavailable mode and is used only as prior recorded context.",
        "",
        "## Result mode",
        "The diagnosis preserves the per-case unavailable artifact mode; unavailable state is not decoder failure.",
        "",
        "## Post-retry unavailable record analysis",
        "The record analysis classifies each approved B131 fallback record by likely blocking stage.",
        "",
        "## Diagnosis domains",
        "The diagnosis domains are the exact B132-approved domains and assign no performance meaning.",
        "",
        "## Bridge blocking stage summary",
        "Bridge blocking stages are summarized from recorded B131 and B129 evidence only.",
        "",
        "## Materialization gap summary",
        "Materialization gaps are summarized for target, score, prediction, and baseline-context availability fields.",
        "",
        "## Recommended next gates",
        f"The primary recommended next gate is `{primary_gate}`, and separate approval is required before execution.",
        "",
        "## What remains closed",
        "No retry rerun, source repair, probe execution, model inference, checkpoint loading or deserialization, Stim/PyMatching/torch execution, training/retraining, threshold sweep, calibration, evaluation, timing, or d=7 run was performed.",
        "Bounded MLP-head training remains deferred and not approved.",
        "No paper comparison was opened.",
        "No repository performance, model accuracy, checkpoint performance, model-vs-baseline direction, LER-direction, statistical, latency, threshold optimization, or production threshold claim is established.",
        "",
        "## Required next audit",
        "Audit-109PSXDI is required before any repair or training-integration approval.",
        "",
        "## Closed claims",
    ]
    lines.extend(f"- `{claim}`" for claim in CLOSED_CLAIMS)
    text = "\n".join(lines) + "\n"
    validate_post_retry_unavailable_diagnosis_report(text)
    return text


def validate_post_retry_unavailable_diagnosis_report(text: str) -> None:
    """Validate the B133PSXDI diagnosis Markdown report."""

    if not text.startswith("# Controlled post-retry unavailable diagnosis report\n"):
        raise ValueError("report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"report section missing: {section}")
    required_phrases = (
        "descriptive-only/no-claim",
        "B132PSXDI approval controls this diagnosis",
        "Audit-108PSXDI audited that approval",
        "B131 retry-after-repair artifacts are the immediate input",
        "result mode was per-case unavailable",
        "B129 repair artifacts are the source-level integration repair input",
        "B127 capture artifacts provide the probe-reference input",
        "B125 diagnosis artifacts provide the earlier unavailable diagnosis input",
        "B123 stayed in per-case unavailable mode",
        "recorded evidence only",
        "No retry rerun",
        "source repair",
        "probe execution",
        "model inference",
        "checkpoint loading or deserialization",
        "Stim/PyMatching/torch execution",
        "training/retraining",
        "Bounded MLP-head training remains deferred and not approved",
        "threshold sweep",
        "calibration",
        "evaluation",
        "timing",
        "d=7",
        "No paper comparison was opened",
        "unavailable state is not decoder failure",
        "Audit-109PSXDI is required",
    )
    for phrase in required_phrases:
        if phrase not in text:
            raise ValueError("report required language missing")
    _assert_no_forbidden_claim_language(text)


def write_post_retry_unavailable_diagnosis_artifacts() -> dict[str, Any]:
    """Write exactly the approved B133PSXDI artifacts."""

    validate_post_retry_unavailable_diagnosis_approval()
    _require_files(B131_ARTIFACTS + B129_ARTIFACTS + B127_ARTIFACTS + B125_ARTIFACTS + B123_ARTIFACTS)
    _require_generated_absent()
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise FileExistsError("optional debug checkpoint must remain absent")
    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("pre-generation artifact inventory mismatch")
    artifact = build_post_retry_unavailable_diagnosis_artifact()
    table = build_post_retry_unavailable_diagnosis_table(artifact)
    report = build_post_retry_unavailable_diagnosis_report(artifact)
    for path in GENERATED_ARTIFACT_PATHS:
        if not (_root() / path).parent.is_dir():
            raise FileNotFoundError("approved artifact parent directory missing")
    (_root() / DIAGNOSIS_JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (_root() / TABLE_PATH).write_text(table, encoding="utf-8")
    (_root() / REPORT_PATH).write_text(report, encoding="utf-8")
    validate_post_retry_unavailable_diagnosis_generated_files()
    return {
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_count": _artifact_count(),
        "primary_recommended_next_gate": artifact["recommended_next_gates"][0][
            "recommended_next_gate"
        ],
    }


def validate_post_retry_unavailable_diagnosis_generated_files() -> None:
    """Validate the generated B133PSXDI files."""

    for path in GENERATED_ARTIFACT_PATHS:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            raise FileNotFoundError("B133PSXDI artifact missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise FileExistsError("optional debug checkpoint must remain absent")
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("post-generation artifact inventory mismatch")
    artifact = _read_json(DIAGNOSIS_JSON_PATH)
    validate_post_retry_unavailable_diagnosis_artifact(artifact)
    validate_post_retry_unavailable_diagnosis_table(
        (_root() / TABLE_PATH).read_text(encoding="utf-8")
    )
    validate_post_retry_unavailable_diagnosis_report(
        (_root() / REPORT_PATH).read_text(encoding="utf-8")
    )


def main() -> int:
    write_post_retry_unavailable_diagnosis_artifacts()
    print("controlled post-retry unavailable diagnosis written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
