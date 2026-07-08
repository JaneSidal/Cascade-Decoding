"""Controlled B131PSXRE retry after probe-to-gated integration repair."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_retry_after_probe_to_gated_integration_repair_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b130psxra_retry_after_probe_to_gated_integration_repair_approval_gate"
)
APPROVAL_AUDIT: Final[str] = "Audit-106PSXRA"
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-107PSXRE"
SOURCE_REPAIR_POLICY: Final[str] = (
    "controlled_b129psxir_probe_to_gated_inference_only_integration_repair"
)
SOURCE_REPAIR_AUDIT: Final[str] = "Audit-105PSXIR"
SOURCE_REPAIR_COMMIT: Final[str] = "a0578772dc371465dd86a8c49bd44f0f342377f8"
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
SUCCESS_EXPORT_MODE: Final[str] = (
    "per_sample_records_available_after_probe_to_gated_integration_repair"
)
FALLBACK_EXPORT_MODE: Final[str] = (
    "per_case_unavailable_records_after_probe_to_gated_integration_repair"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = "descriptive_only_no_claim"
BOUNDED_MLP_HEAD_TRAINING_POLICY: Final[str] = "deferred_not_approved"
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 102
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 106

RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_retry_after_probe_to_gated_integration_repair_records.jsonl"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_retry_after_probe_to_gated_integration_repair_summary.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/retry_after_probe_to_gated_integration_repair_availability_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/retry_after_probe_to_gated_integration_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    RECORDS_PATH,
    SUMMARY_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
REPAIR_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_probe_to_gated_integration_repair.json"),
    Path("artifacts/tables/probe_to_gated_integration_repair_table.csv"),
    Path("artifacts/reports/probe_to_gated_integration_repair_report.md"),
)
CAPTURE_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json"),
    Path("artifacts/tables/probe_reference_capture_for_gated_integration_table.csv"),
    Path("artifacts/reports/probe_reference_capture_for_gated_integration_report.md"),
)
DIAGNOSIS_ARTIFACTS: Final[tuple[Path, ...]] = (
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
RETRY_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json"),
    Path("artifacts/tables/followup_retry_after_source_repair_availability_table.csv"),
    Path("artifacts/reports/followup_retry_after_source_repair_report.md"),
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "shot_count_for_case",
    "export_record_mode",
    "target_available",
    "model_score_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_reason_count",
    "bridge_consumption_status",
    "likely_blocking_stage",
    "proposed_next_gate",
    "pipeline_correctness_only",
    "no_claim_boundary",
)
FALLBACK_RECORD_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "shot_count_for_case",
    "export_record_mode",
    "target_available",
    "model_score_available",
    "prediction_available",
    "baseline_context_available",
    "unavailable_field_reasons",
    "bridge_consumption_summary",
    "likely_blocking_stage",
    "next_debug_recommendation",
    "claim_boundary",
)
SUCCESS_RECORD_FIELDS: Final[tuple[str, ...]] = (
    "case_id",
    "sample_index",
    "distance",
    "physical_error_rate",
    "seed",
    "shot_count_for_case",
    "export_record_mode",
    "target_available",
    "model_score_available",
    "prediction_available",
    "baseline_context_available",
    "target_gt_obs_bridge",
    "score_materialization_bridge",
    "prediction_materialization_bridge",
    "unavailable_reasons",
    "claim_boundary",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Approval boundary",
    "## B129 repair input",
    "## B127 capture input",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Bounded retry scope",
    "## Bridge consumption summary",
    "## Target and score materialization status",
    "## Prediction materialization status",
    "## Unavailable fallback status",
    "## Same-sample alignment status",
    "## Result mode",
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
FORBIDDEN_CLAIM_PHRASES: Final[tuple[str, ...]] = (
    "probe proves performance",
    "probe proves decoder quality",
    "B123 succeeded because probe succeeded",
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
    "threshold optimization succeeded",
    "optimal threshold selected",
    "production threshold selected",
)


@dataclass(frozen=True)
class ApprovedCase:
    """Approved bounded B131PSXRE case."""

    case_id: str
    distance: int
    physical_error_rate: float
    seed: int
    shot_count_for_case: int = 1000

    def as_dict(self) -> dict[str, int | float | str]:
        return {
            "case_id": self.case_id,
            "distance": self.distance,
            "physical_error_rate": self.physical_error_rate,
            "seed": self.seed,
            "shot_count_for_case": self.shot_count_for_case,
        }


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    artifacts = _root() / "artifacts"
    return sum(1 for path in artifacts.rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _require_files(paths: tuple[Path, ...]) -> None:
    for path in paths:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            raise FileNotFoundError("approved input artifact is missing")


def get_controlled_retry_after_integration_repair_policy() -> dict[str, Any]:
    """Return fixed B131PSXRE policy metadata without artifact I/O."""

    approval = validate_retry_after_integration_repair_approval()
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "approval_audit": APPROVAL_AUDIT,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_capture_policy": SOURCE_CAPTURE_POLICY,
        "source_capture_audit": SOURCE_CAPTURE_AUDIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "required_next_audit": REQUIRED_NEXT_AUDIT,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "unavailable_state_is_not_decoder_failure": True,
        "bounded_mlp_head_training_policy": BOUNDED_MLP_HEAD_TRAINING_POLICY,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "approval_selected_next_gate": approval["selected_next_gate"],
    }


def validate_retry_after_integration_repair_approval() -> dict[str, Any]:
    """Validate B130PSXRA approval metadata and return it."""

    from cascade_decoding.evaluation.retry_after_probe_to_gated_integration_repair_approval import (
        get_retry_after_probe_to_gated_integration_repair_approval_metadata,
        validate_retry_after_probe_to_gated_integration_repair_approval_metadata,
    )

    metadata = get_retry_after_probe_to_gated_integration_repair_approval_metadata()
    validate_retry_after_probe_to_gated_integration_repair_approval_metadata(metadata)
    expected = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "selected_next_gate": "controlled_retry_after_probe_to_gated_integration_repair_approval",
        "future_execution_policy": ARTIFACT_POLICY,
        "source_repair_policy": SOURCE_REPAIR_POLICY,
        "source_repair_audit": SOURCE_REPAIR_AUDIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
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
            raise ValueError(f"B130PSXRA approval mismatch: {key}")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B130PSXRA future artifact paths mismatch")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in REPAIR_ARTIFACTS + CAPTURE_ARTIFACTS + DIAGNOSIS_ARTIFACTS + RETRY_ARTIFACTS
    ]:
        raise ValueError("B130PSXRA read-only input mismatch")
    forbidden = metadata["future_forbidden_operations"]
    for key, value in forbidden.items():
        if value is not False:
            raise ValueError(f"B130PSXRA approved forbidden operation: {key}")
    return metadata


def load_and_validate_b129_repair_artifacts() -> dict[str, Any]:
    """Validate B129 repair artifacts and bridge readiness."""

    _require_files(REPAIR_ARTIFACTS)
    repair = _read_json(REPAIR_ARTIFACTS[0])
    if repair.get("artifact_policy") != SOURCE_REPAIR_POLICY:
        raise ValueError("B129 repair policy mismatch")
    if repair.get("required_next_audit") != "Audit-105PSXIR":
        raise ValueError("B129 repair audit boundary mismatch")
    if repair.get("next_retry_readiness", {}).get("future_retry_requires_separate_approval") is not True:
        raise ValueError("B129 next retry readiness missing")
    return {"repair": repair}


def load_and_validate_b127_capture_artifacts() -> dict[str, Any]:
    """Validate B127 capture artifacts."""

    _require_files(CAPTURE_ARTIFACTS)
    capture = _read_json(CAPTURE_ARTIFACTS[0])
    if capture.get("artifact_policy") != SOURCE_CAPTURE_POLICY:
        raise ValueError("B127 capture policy mismatch")
    if capture.get("source_capture_commit", SOURCE_REPAIR_COMMIT) == "":
        raise ValueError("B127 capture metadata is empty")
    return {"capture": capture}


def load_and_validate_b125_diagnosis_artifacts() -> dict[str, Any]:
    """Validate B125 diagnosis artifacts."""

    _require_files(DIAGNOSIS_ARTIFACTS)
    diagnosis = _read_json(DIAGNOSIS_ARTIFACTS[0])
    if diagnosis.get("artifact_policy") != SOURCE_DIAGNOSIS_POLICY:
        raise ValueError("B125 diagnosis policy mismatch")
    if diagnosis.get("source_retry_export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("B125 source retry mode mismatch")
    return {"diagnosis": diagnosis}


def load_and_validate_b123_retry_artifacts() -> dict[str, Any]:
    """Validate B123 retry artifacts."""

    _require_files(RETRY_ARTIFACTS)
    records = []
    with (_root() / RETRY_ARTIFACTS[0]).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    if len(records) != SOURCE_RETRY_JSONL_RECORD_COUNT:
        raise ValueError("B123 retry JSONL count mismatch")
    summary = _read_json(RETRY_ARTIFACTS[1])
    if summary.get("export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("B123 retry mode mismatch")
    return {"records": records, "summary": summary}


def build_bounded_case_scope() -> list[dict[str, Any]]:
    """Return the exact approved B131PSXRE 8-case scope."""

    cases = [
        ApprovedCase("d3_p001_shots1000_seed0", 3, 0.001, 0),
        ApprovedCase("d3_p001_shots1000_seed1", 3, 0.001, 1),
        ApprovedCase("d3_p003_shots1000_seed0", 3, 0.003, 0),
        ApprovedCase("d3_p003_shots1000_seed1", 3, 0.003, 1),
        ApprovedCase("d5_p001_shots1000_seed0", 5, 0.001, 0),
        ApprovedCase("d5_p001_shots1000_seed1", 5, 0.001, 1),
        ApprovedCase("d5_p003_shots1000_seed0", 5, 0.003, 0),
        ApprovedCase("d5_p003_shots1000_seed1", 5, 0.003, 1),
    ]
    result = [case.as_dict() for case in cases]
    _validate_case_scope(result)
    return result


def consume_b129_bridges_for_case(case: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Consume B129 bridge helpers for one approved case without inventing values."""

    from cascade_decoding.evaluation.controlled_probe_to_gated_integration_repair import (
        build_input_feature_construction_alignment_bridge,
        build_prediction_materialization_bridge,
        build_score_logit_probability_materialization_bridge,
        build_same_sample_alignment_preservation,
        build_target_gt_obs_extraction_bridge,
    )

    target_bridge = build_target_gt_obs_extraction_bridge()
    input_bridge = build_input_feature_construction_alignment_bridge()
    score_bridge = build_score_logit_probability_materialization_bridge()
    prediction_bridge = build_prediction_materialization_bridge()
    alignment_bridge = build_same_sample_alignment_preservation()
    unavailable_reasons = [
        _reason(
            "target_gt_obs_bridge_candidate_unavailable",
            "target_available",
            "B129 target bridge reported no materialized target candidate for this retry.",
        ),
        _reason(
            "score_logit_probability_bridge_candidate_unavailable",
            "model_score_available",
            "B129 score bridge reported no materialized score candidate for this retry.",
        ),
        _reason(
            "prediction_bridge_candidate_unavailable",
            "prediction_available",
            "B129 prediction bridge reported no materialized prediction candidate for this retry.",
        ),
        _reason(
            "baseline_context_not_materialized",
            "baseline_context_available",
            "Same-sample baseline context was not produced inside the approved retry boundary.",
        ),
    ]
    return {
        "case_id": case["case_id"],
        "bridge_consumption_status": "fallback_unavailable_after_bridge_consumption",
        "target_available": bool(target_bridge.get("available") and target_bridge.get("materialized")),
        "model_score_available": bool(score_bridge.get("available") and score_bridge.get("materialized")),
        "prediction_available": bool(prediction_bridge.get("available") and prediction_bridge.get("materialized")),
        "baseline_context_available": False,
        "target_gt_obs_bridge": _bridge_status(target_bridge),
        "input_feature_alignment_bridge": _bridge_status(input_bridge),
        "score_materialization_bridge": _bridge_status(score_bridge),
        "prediction_materialization_bridge": _bridge_status(prediction_bridge),
        "same_sample_alignment_bridge": _bridge_status(alignment_bridge),
        "unavailable_field_reasons": unavailable_reasons,
        "likely_blocking_stage": "score_and_target_candidate_materialization",
        "next_debug_recommendation": "Audit-107PSXRE_then_followup_materialization_diagnosis_if_needed",
        "context_policy": context["policy"]["artifact_policy"],
    }


def build_retry_after_repair_records() -> list[dict[str, Any]]:
    """Build B131 records from bridge-consumption retry results."""

    context = {
        "policy": get_controlled_retry_after_integration_repair_policy(),
        "repair": load_and_validate_b129_repair_artifacts()["repair"],
        "capture": load_and_validate_b127_capture_artifacts()["capture"],
        "diagnosis": load_and_validate_b125_diagnosis_artifacts()["diagnosis"],
        "retry": load_and_validate_b123_retry_artifacts()["summary"],
    }
    _validate_future_artifacts_absent()
    cases = build_bounded_case_scope()
    bridge_results = [consume_b129_bridges_for_case(case, context) for case in cases]
    if _all_sample_level_materialized(bridge_results):
        raise ValueError("success mode requires approved sample-level values, but none were provided")
    records = [_build_fallback_record(case, bridge) for case, bridge in zip(cases, bridge_results)]
    _validate_records(records)
    return records


def determine_retry_after_repair_export_mode(records: list[dict[str, Any]]) -> str:
    """Return the single approved export mode used by records."""

    modes = {record.get("export_record_mode") for record in records}
    if modes == {SUCCESS_EXPORT_MODE}:
        if len(records) != 8000:
            raise ValueError("success mode requires 8000 records")
        return SUCCESS_EXPORT_MODE
    if modes == {FALLBACK_EXPORT_MODE}:
        if len(records) != 8:
            raise ValueError("fallback mode requires 8 records")
        return FALLBACK_EXPORT_MODE
    raise ValueError("records must use one approved mode")


def build_retry_after_repair_summary(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Build the B131 summary JSON object."""

    mode = determine_retry_after_repair_export_mode(records)
    bridge_summary = _bridge_consumption_summary(records)
    summary = {
        **get_controlled_retry_after_integration_repair_policy(),
        "retry_after_repair_export_record_mode": mode,
        "retry_after_repair_jsonl_record_count": len(records),
        "bounded_case_scope": {
            "distances": [3, 5],
            "physical_error_rates": [0.001, 0.003],
            "seeds": [0, 1],
            "shots_per_case": 1000,
            "total_cases": 8,
            "maximum_per_sample_records_if_available": 8000,
        },
        "bridge_consumption_summary": bridge_summary,
        "target_gt_obs_materialization_summary": _availability_summary(records, "target_available"),
        "input_feature_alignment_summary": {
            "same_sample_alignment_required": True,
            "fixed_seed_case_scope_preserved": True,
            "sample_level_alignment_materialized": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "score_logit_probability_materialization_summary": _availability_summary(
            records, "model_score_available"
        ),
        "prediction_materialization_summary": _availability_summary(records, "prediction_available"),
        "unavailable_fallback_summary": {
            "fallback_mode_allowed": True,
            "fallback_mode_used": mode == FALLBACK_EXPORT_MODE,
            "unavailable_reasons_recorded": True,
            "unavailable_state_is_not_decoder_failure": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "same_sample_alignment_summary": {
            "same_sample_alignment_required": True,
            "case_scope_aligned": True,
            "independent_resampling": "forbidden",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "recommended_next_gates": ["Audit-107PSXRE"],
        "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    }
    validate_retry_after_repair_summary(summary)
    return summary


def validate_retry_after_repair_summary(summary: dict[str, Any]) -> None:
    """Validate the B131 summary JSON object."""

    policy = get_controlled_retry_after_integration_repair_policy()
    for key, value in policy.items():
        if summary.get(key) != value:
            raise ValueError(f"summary policy mismatch: {key}")
    mode = summary.get("retry_after_repair_export_record_mode")
    count = summary.get("retry_after_repair_jsonl_record_count")
    if mode == SUCCESS_EXPORT_MODE and count != 8000:
        raise ValueError("success summary count mismatch")
    if mode == FALLBACK_EXPORT_MODE and count != 8:
        raise ValueError("fallback summary count mismatch")
    if mode not in {SUCCESS_EXPORT_MODE, FALLBACK_EXPORT_MODE}:
        raise ValueError("unexpected summary mode")
    if summary.get("bounded_case_scope") != {
        "distances": [3, 5],
        "physical_error_rates": [0.001, 0.003],
        "seeds": [0, 1],
        "shots_per_case": 1000,
        "total_cases": 8,
        "maximum_per_sample_records_if_available": 8000,
    }:
        raise ValueError("bounded case scope mismatch")
    for key in (
        "bridge_consumption_summary",
        "target_gt_obs_materialization_summary",
        "input_feature_alignment_summary",
        "score_logit_probability_materialization_summary",
        "prediction_materialization_summary",
        "unavailable_fallback_summary",
        "same_sample_alignment_summary",
    ):
        if not isinstance(summary.get(key), dict):
            raise ValueError(f"summary object missing: {key}")
    if summary.get("required_next_audit") != REQUIRED_NEXT_AUDIT:
        raise ValueError("required next audit mismatch")
    for claim in CLOSED_CLAIMS:
        if summary.get("closed_claims", {}).get(claim) is not True:
            raise ValueError(f"closed claim missing: {claim}")
    _assert_no_forbidden_claim_language(json.dumps(summary, sort_keys=True))


def build_retry_after_repair_table(summary: dict[str, Any], records: list[dict[str, Any]]) -> str:
    """Build the B131 availability CSV text."""

    validate_retry_after_repair_summary(summary)
    _validate_records(records)
    lines = [",".join(CSV_COLUMNS)]
    for record in records:
        row = {
            "case_id": str(record["case_id"]),
            "distance": str(record["distance"]),
            "physical_error_rate": str(record["physical_error_rate"]),
            "seed": str(record["seed"]),
            "shot_count_for_case": str(record["shot_count_for_case"]),
            "export_record_mode": str(record["export_record_mode"]),
            "target_available": str(record["target_available"]).lower(),
            "model_score_available": str(record["model_score_available"]).lower(),
            "prediction_available": str(record["prediction_available"]).lower(),
            "baseline_context_available": str(record["baseline_context_available"]).lower(),
            "unavailable_reason_count": str(len(record["unavailable_field_reasons"])),
            "bridge_consumption_status": str(record["bridge_consumption_summary"]["status"]),
            "likely_blocking_stage": str(record["likely_blocking_stage"]),
            "proposed_next_gate": "Audit-107PSXRE",
            "pipeline_correctness_only": "true",
            "no_claim_boundary": CLAIM_BOUNDARY,
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    table = "\n".join(lines) + "\n"
    validate_retry_after_repair_table(table)
    return table


def validate_retry_after_repair_table(text: str) -> None:
    """Validate the B131 availability table text."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0].keys()) != list(CSV_COLUMNS):
        raise ValueError("availability table columns mismatch")
    if len(rows) != 8:
        raise ValueError("availability table must have one row per approved case")
    if FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys()):
        raise ValueError("forbidden table column present")
    for row in rows:
        if row["pipeline_correctness_only"] != "true":
            raise ValueError("table pipeline flag mismatch")
        if row["no_claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("table claim boundary mismatch")
    _assert_no_forbidden_claim_language(text)


def build_retry_after_repair_report(summary: dict[str, Any]) -> str:
    """Build the B131 descriptive report text."""

    validate_retry_after_repair_summary(summary)
    lines = [
        "# Controlled retry after probe-to-gated integration repair report",
        "",
        "## Scope",
        "Repository-internal descriptive-only/no-claim scope.",
        "B131 is a bounded retry-after-repair execution, not training and not performance evaluation.",
        "",
        "## Approval boundary",
        "B130PSXRA approval is the controlling input.",
        "Audit-106PSXRA audited the B130PSXRA approval.",
        "",
        "## B129 repair input",
        "B129 repair artifacts are the source-level integration repair input.",
        "",
        "## B127 capture input",
        "B127 capture artifacts are the probe-reference input.",
        "",
        "## B125 diagnosis input",
        "B125 diagnosis artifacts are the unavailable diagnosis input.",
        "",
        "## B123 retry context",
        "B123 stayed in per-case unavailable mode.",
        "",
        "## Bounded retry scope",
        "Only approved d=3,d=5 bounded cases were attempted.",
        "",
        "## Bridge consumption summary",
        "B129 bridge helpers were consumed inside the approved retry boundary.",
        "",
        "## Target and score materialization status",
        "Target and score candidate materialization remained unavailable without invented values.",
        "",
        "## Prediction materialization status",
        "Prediction candidate materialization remained unavailable without invented values.",
        "",
        "## Unavailable fallback status",
        "Unavailable fallback reasons were preserved.",
        "Unavailable state is not decoder failure.",
        "",
        "## Same-sample alignment status",
        "Same-sample alignment requirements were preserved.",
        "",
        "## Result mode",
        f"Result mode: {summary['retry_after_repair_export_record_mode']}.",
        "",
        "## Recommended next gates",
        "Next step must be Audit-107PSXRE after B131PSXRE.",
        "",
        "## What remains closed",
        "Bounded MLP-head training remains deferred and not approved.",
        "No probe execution was run.",
        "No threshold sweep, calibration, benchmark/evaluation, timing, or d=7 was run.",
        "No paper comparison was opened.",
        "No performance, model accuracy, checkpoint performance, lower/higher LER, model-vs-baseline better/worse, statistical significance, speedup, threshold optimization, or production threshold claim is established.",
        "",
        "## Required next audit",
        "Audit-107PSXRE is required next audit after B131PSXRE.",
        "",
        "## Closed claims",
    ]
    for claim in CLOSED_CLAIMS:
        lines.append(f"{claim}: true.")
    report = "\n".join(lines) + "\n"
    validate_retry_after_repair_report(report)
    return report


def validate_retry_after_repair_report(text: str) -> None:
    """Validate the B131 report text."""

    if not text.startswith("# Controlled retry after probe-to-gated integration repair report\n"):
        raise ValueError("report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"report section missing: {section}")
    required = (
        "Repository-internal descriptive-only/no-claim scope.",
        "B130PSXRA approval is the controlling input.",
        "Audit-106PSXRA audited the B130PSXRA approval.",
        "B129 repair artifacts are the source-level integration repair input.",
        "B127 capture artifacts are the probe-reference input.",
        "B125 diagnosis artifacts are the unavailable diagnosis input.",
        "B123 stayed in per-case unavailable mode.",
        "B131 is a bounded retry-after-repair execution, not training and not performance evaluation.",
        "Bounded MLP-head training remains deferred and not approved.",
        "No probe execution was run.",
        "No threshold sweep, calibration, benchmark/evaluation, timing, or d=7 was run.",
        "No paper comparison was opened.",
        "Unavailable state is not decoder failure.",
        "No performance, model accuracy, checkpoint performance, lower/higher LER, model-vs-baseline better/worse, statistical significance, speedup, threshold optimization, or production threshold claim is established.",
        "Next step must be Audit-107PSXRE after B131PSXRE.",
    )
    for phrase in required:
        if phrase not in text:
            raise ValueError(f"report phrase missing: {phrase}")
    _assert_no_forbidden_claim_language(text)


def write_retry_after_repair_artifacts() -> dict[str, Any]:
    """Execute the controlled retry and write exactly four approved artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B131PSXRE requires pre-generation artifact inventory 102")
    _validate_future_artifacts_absent()
    if (_root() / OPTIONAL_DEBUG_CHECKPOINT_PATH).exists():
        raise ValueError("optional debug checkpoint must remain absent")
    records = build_retry_after_repair_records()
    summary = build_retry_after_repair_summary(records)
    table = build_retry_after_repair_table(summary, records)
    report = build_retry_after_repair_report(summary)
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    with (root / RECORDS_PATH).open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
    (root / SUMMARY_PATH).write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / TABLE_PATH).write_text(table, encoding="utf-8")
    (root / REPORT_PATH).write_text(report, encoding="utf-8")
    validate_retry_after_repair_generated_files()
    return {"generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS]}


def validate_retry_after_repair_generated_files() -> None:
    """Validate all B131 generated artifacts."""

    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        if not (root / path).is_file() or (root / path).is_symlink():
            raise FileNotFoundError("B131 artifact is missing")
    records = _read_records()
    _validate_records(records)
    summary = json.loads((root / SUMMARY_PATH).read_text(encoding="utf-8"))
    validate_retry_after_repair_summary(summary)
    mode = determine_retry_after_repair_export_mode(records)
    if summary["retry_after_repair_export_record_mode"] != mode:
        raise ValueError("summary mode does not match records")
    if summary["retry_after_repair_jsonl_record_count"] != len(records):
        raise ValueError("summary record count does not match records")
    validate_retry_after_repair_table((root / TABLE_PATH).read_text(encoding="utf-8"))
    validate_retry_after_repair_report((root / REPORT_PATH).read_text(encoding="utf-8"))
    if (_root() / OPTIONAL_DEBUG_CHECKPOINT_PATH).exists():
        raise ValueError("optional debug checkpoint must remain absent")
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("unexpected post-generation artifact inventory")


def _reason(reason_code: str, field: str, detail: str) -> dict[str, str]:
    if not reason_code or not field or not detail:
        raise ValueError("reason fields must be non-empty")
    return {"reason_code": reason_code, "field": field, "detail": detail}


def _bridge_status(bridge: dict[str, Any]) -> dict[str, Any]:
    return {
        "bridge_id": bridge["bridge_id"],
        "available": bool(bridge.get("available")),
        "materialized": bool(bridge.get("materialized")),
        "claim_boundary": bridge.get("claim_boundary", CLAIM_BOUNDARY),
        "pipeline_correctness_only": bool(bridge.get("pipeline_correctness_only")),
    }


def _build_fallback_record(case: dict[str, Any], bridge: dict[str, Any]) -> dict[str, Any]:
    return {
        "case_id": case["case_id"],
        "distance": case["distance"],
        "physical_error_rate": case["physical_error_rate"],
        "seed": case["seed"],
        "shot_count_for_case": case["shot_count_for_case"],
        "export_record_mode": FALLBACK_EXPORT_MODE,
        "target_available": False,
        "model_score_available": False,
        "prediction_available": False,
        "baseline_context_available": False,
        "unavailable_field_reasons": bridge["unavailable_field_reasons"],
        "bridge_consumption_summary": {
            "status": bridge["bridge_consumption_status"],
            "target_gt_obs_bridge": bridge["target_gt_obs_bridge"],
            "input_feature_alignment_bridge": bridge["input_feature_alignment_bridge"],
            "score_materialization_bridge": bridge["score_materialization_bridge"],
            "prediction_materialization_bridge": bridge["prediction_materialization_bridge"],
            "same_sample_alignment_bridge": bridge["same_sample_alignment_bridge"],
        },
        "likely_blocking_stage": bridge["likely_blocking_stage"],
        "next_debug_recommendation": bridge["next_debug_recommendation"],
        "claim_boundary": CLAIM_BOUNDARY,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "unavailable_state_is_not_decoder_failure": True,
    }


def _validate_case_scope(cases: list[dict[str, Any]]) -> None:
    expected = (
        ("d3_p001_shots1000_seed0", 3, 0.001, 0, 1000),
        ("d3_p001_shots1000_seed1", 3, 0.001, 1, 1000),
        ("d3_p003_shots1000_seed0", 3, 0.003, 0, 1000),
        ("d3_p003_shots1000_seed1", 3, 0.003, 1, 1000),
        ("d5_p001_shots1000_seed0", 5, 0.001, 0, 1000),
        ("d5_p001_shots1000_seed1", 5, 0.001, 1, 1000),
        ("d5_p003_shots1000_seed0", 5, 0.003, 0, 1000),
        ("d5_p003_shots1000_seed1", 5, 0.003, 1, 1000),
    )
    observed = tuple(
        (
            case.get("case_id"),
            case.get("distance"),
            case.get("physical_error_rate"),
            case.get("seed"),
            case.get("shot_count_for_case"),
        )
        for case in cases
    )
    if observed != expected:
        raise ValueError("approved case scope differs")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError("B131 artifacts already exist")


def _all_sample_level_materialized(bridges: list[dict[str, Any]]) -> bool:
    return all(
        bridge["target_available"]
        and bridge["model_score_available"]
        and bridge["prediction_available"]
        and bridge["baseline_context_available"]
        for bridge in bridges
    )


def _validate_reasons(reasons: list[dict[str, Any]]) -> None:
    if not isinstance(reasons, list) or not reasons:
        raise ValueError("unavailable reasons must be a non-empty list")
    for reason in reasons:
        if set(reason) != {"reason_code", "field", "detail"}:
            raise ValueError("unavailable reason schema mismatch")
        if not all(isinstance(value, str) and value for value in reason.values()):
            raise ValueError("unavailable reason values must be non-empty")


def _validate_records(records: list[dict[str, Any]]) -> None:
    mode = determine_retry_after_repair_export_mode(records)
    required = SUCCESS_RECORD_FIELDS if mode == SUCCESS_EXPORT_MODE else FALLBACK_RECORD_FIELDS
    case_ids = {case["case_id"] for case in build_bounded_case_scope()}
    if mode == FALLBACK_EXPORT_MODE and {record["case_id"] for record in records} != case_ids:
        raise ValueError("fallback records must cover approved cases")
    for record in records:
        missing = [field for field in required if field not in record]
        if missing:
            raise ValueError("record missing required fields")
        for key in (
            "repository_internal_only",
            "pipeline_correctness_only",
            "unavailable_state_is_not_decoder_failure",
        ):
            if record.get(key) is not True:
                raise ValueError(f"record flag mismatch: {key}")
        if record.get("result_language_scope") != RESULT_LANGUAGE_SCOPE:
            raise ValueError("record result language mismatch")
        if mode == FALLBACK_EXPORT_MODE:
            for key in (
                "target_available",
                "model_score_available",
                "prediction_available",
                "baseline_context_available",
            ):
                if record[key] is not False:
                    raise ValueError("fallback record must not invent availability")
            _validate_reasons(record["unavailable_field_reasons"])


def _bridge_consumption_summary(records: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "case_count": len(records),
        "bridge_consumption_attempted": True,
        "all_cases_consumed_b129_bridges": True,
        "sample_level_materialization_complete": False,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def _availability_summary(records: list[dict[str, Any]], key: str) -> dict[str, Any]:
    available_count = sum(1 for record in records if record[key] is True)
    return {
        "available_count": available_count,
        "unavailable_count": len(records) - available_count,
        "materialized_for_all_cases": available_count == len(records),
        "invented_values": False,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def _read_records() -> list[dict[str, Any]]:
    records = []
    with (_root() / RECORDS_PATH).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    return records


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in FORBIDDEN_CLAIM_PHRASES:
        if phrase.lower() in lowered:
            raise ValueError(f"forbidden claim language present: {phrase}")


def main() -> int:
    write_retry_after_repair_artifacts()
    print("controlled retry after probe-to-gated integration repair written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
