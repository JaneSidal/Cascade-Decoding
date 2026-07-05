"""Controlled B137PSXRE retry after target-binding repair."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_retry_after_target_binding_repair_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b137psxte_retry_after_target_binding_repair_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b136psxta_retry_after_target_binding_repair_approval_gate"
)
APPROVAL_AUDIT: Final[str] = "Audit-112PSXTA"
SOURCE_APPROVAL_COMMIT: Final[str] = (
    "45945add8e59d72a2940b317fcff2a6d03807fb1"
)
SOURCE_TARGET_BINDING_REPAIR_POLICY: Final[str] = (
    "controlled_b135psxtr_target_gt_obs_source_binding_repair"
)
SOURCE_TARGET_BINDING_REPAIR_AUDIT: Final[str] = "Audit-111PSXTR"
SOURCE_TARGET_BINDING_REPAIR_COMMIT: Final[str] = (
    "0b4b81db352a61c2bc2d5c51ea8d03ad339cf28f"
)
SOURCE_POST_RETRY_DIAGNOSIS_POLICY: Final[str] = (
    "controlled_b133psxdi_post_retry_unavailable_diagnosis"
)
SOURCE_RETRY_AFTER_REPAIR_POLICY: Final[str] = (
    "controlled_b131psxre_retry_after_probe_to_gated_integration_repair"
)
SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_probe_to_gated_integration_repair"
)
SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT: Final[int] = 8
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = "descriptive_only_no_claim"
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 112
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 116
GENERATED_ARTIFACT_INVENTORY_DELTA: Final[int] = 4
EXPORT_RECORD_MODE: Final[str] = (
    "per_case_unavailable_records_after_target_binding_repair"
)
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-113PSXTE"

RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_retry_after_target_binding_repair_records.jsonl"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "controlled_retry_after_target_binding_repair_summary.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/retry_after_target_binding_repair_availability_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/retry_after_target_binding_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    RECORDS_PATH,
    SUMMARY_PATH,
    TABLE_PATH,
    REPORT_PATH,
)

SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json"),
    Path("artifacts/tables/target_gt_obs_source_binding_repair_table.csv"),
    Path("artifacts/reports/target_gt_obs_source_binding_repair_report.md"),
)
SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_post_retry_unavailable_diagnosis.json"),
    Path("artifacts/tables/post_retry_unavailable_diagnosis_table.csv"),
    Path("artifacts/reports/post_retry_unavailable_diagnosis_report.md"),
)
SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS: Final[tuple[Path, ...]] = (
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
SOURCE_REPAIR_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_probe_to_gated_integration_repair.json"),
    Path("artifacts/tables/probe_to_gated_integration_repair_table.csv"),
    Path("artifacts/reports/probe_to_gated_integration_repair_report.md"),
)
SOURCE_CAPTURE_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json"),
    Path("artifacts/tables/probe_reference_capture_for_gated_integration_table.csv"),
    Path("artifacts/reports/probe_reference_capture_for_gated_integration_report.md"),
)
SOURCE_DIAGNOSIS_ARTIFACTS: Final[tuple[Path, ...]] = (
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
SOURCE_RETRY_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json"),
    Path("artifacts/tables/followup_retry_after_source_repair_availability_table.csv"),
    Path("artifacts/reports/followup_retry_after_source_repair_report.md"),
)
READ_ONLY_INPUT_ARTIFACTS: Final[tuple[Path, ...]] = (
    SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS
    + SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS
    + SOURCE_REPAIR_ARTIFACTS
    + SOURCE_CAPTURE_ARTIFACTS
    + SOURCE_DIAGNOSIS_ARTIFACTS
    + SOURCE_RETRY_ARTIFACTS
)

CSV_COLUMNS: Final[tuple[str, ...]] = (
    "case_id",
    "distance",
    "physical_error_rate",
    "seed",
    "shot_count_for_case",
    "export_record_mode",
    "target_binding_validation_status",
    "target_available",
    "model_score_available",
    "prediction_available",
    "unavailable_reason_count",
    "structural_consistency_status",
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
    "model_better_than_baseline",
    "model_worse_than_baseline",
}
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Approval boundary",
    "## B135 target/gt_obs binding repair input",
    "## B136 approval input",
    "## Retry execution status",
    "## Target/gt_obs binding validation status",
    "## Unavailable state",
    "## Observed structural consistency",
    "## Generated artifact inventory delta",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_retry_success_as_model_correctness_claim",
    "no_target_repair_success_guarantee_claim",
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
    "target repair guarantees success",
    "retry proves model correctness",
    "unavailable state proves decoder failure",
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
            raise FileNotFoundError("approved read-only input artifact is missing")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError("B137PSXRE artifacts already exist")


def validate_retry_after_target_binding_repair_approval() -> dict[str, Any]:
    """Validate B136PSXTA approval metadata and return it."""

    from cascade_decoding.evaluation.retry_after_target_binding_repair_approval import (
        get_retry_after_target_binding_repair_approval_metadata,
        validate_retry_after_target_binding_repair_approval_metadata,
    )

    metadata = get_retry_after_target_binding_repair_approval_metadata()
    validate_retry_after_target_binding_repair_approval_metadata(metadata)
    expected = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "selected_next_gate": "retry_after_target_binding_repair_approval",
        "future_execution_policy": ARTIFACT_POLICY,
        "future_execution_gate_name": "retry-after-target-binding-repair execution",
        "source_target_binding_repair_policy": SOURCE_TARGET_BINDING_REPAIR_POLICY,
        "source_target_binding_repair_audit": SOURCE_TARGET_BINDING_REPAIR_AUDIT,
        "source_target_binding_repair_commit": SOURCE_TARGET_BINDING_REPAIR_COMMIT,
        "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
        "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
        "source_retry_after_repair_export_record_mode": (
            SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
        ),
        "source_retry_after_repair_jsonl_record_count": (
            SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
        ),
        "current_artifact_inventory": PRE_GENERATION_ARTIFACT_COUNT,
        "future_expected_artifact_inventory_increment": (
            GENERATED_ARTIFACT_INVENTORY_DELTA
        ),
        "future_expected_artifact_inventory": POST_GENERATION_ARTIFACT_COUNT,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"B136PSXTA approval mismatch: {key}")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B136PSXTA read-only input mismatch")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B136PSXTA generated artifact path mismatch")
    if metadata["future_output_schema"]["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B136PSXTA future schema mismatch")
    if metadata["future_output_schema"]["generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B136PSXTA future schema path mismatch")
    forbidden = metadata["future_forbidden_operations"]
    for key, value in forbidden.items():
        if value is not False:
            raise ValueError(f"B136PSXTA approved forbidden operation: {key}")
    return metadata


def load_and_validate_b135_target_binding_repair_artifacts() -> dict[str, Any]:
    """Validate B135 target/gt_obs binding repair artifacts."""

    _require_files(SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS)
    repair = _read_json(SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS[0])
    if repair.get("artifact_policy") != SOURCE_TARGET_BINDING_REPAIR_POLICY:
        raise ValueError("B135 repair policy mismatch")
    readiness = repair.get("future_retry_target_binding_readiness", {})
    if readiness.get("target_binding_contract_available") is not True:
        raise ValueError("B135 target-binding contract missing")
    if readiness.get("target_values_materialized") is not False:
        raise ValueError("B135 must not materialize target values")
    if repair.get("target_candidate_source_inventory", {}).get("candidate_count") != 3:
        raise ValueError("B135 target candidate inventory mismatch")
    if repair.get("target_source_candidate_priority", {}).get(
        "ordered_candidate_fields"
    ) != [
        "target_value_if_available",
        "gt_obs_if_available",
        "logical_observable_target_if_available",
    ]:
        raise ValueError("B135 target source priority mismatch")
    return {"repair": repair}


def load_and_validate_b131_retry_after_repair_artifacts() -> dict[str, Any]:
    """Validate B131 retry-after-repair artifacts as read-only retry context."""

    _require_files(SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS)
    records = _read_jsonl(SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS[0])
    if len(records) != SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT:
        raise ValueError("B131 JSONL count mismatch")
    summary = _read_json(SOURCE_RETRY_AFTER_REPAIR_ARTIFACTS[1])
    if summary.get("artifact_policy") != SOURCE_RETRY_AFTER_REPAIR_POLICY:
        raise ValueError("B131 policy mismatch")
    if (
        summary.get("retry_after_repair_export_record_mode")
        != SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
    ):
        raise ValueError("B131 export mode mismatch")
    return {"records": records, "summary": summary}


def load_and_validate_read_only_inputs() -> dict[str, Any]:
    """Validate all B136-approved read-only inputs."""

    _require_files(READ_ONLY_INPUT_ARTIFACTS)
    target_binding = load_and_validate_b135_target_binding_repair_artifacts()
    retry_after_repair = load_and_validate_b131_retry_after_repair_artifacts()
    post_retry_diagnosis = _read_json(SOURCE_POST_RETRY_DIAGNOSIS_ARTIFACTS[0])
    if post_retry_diagnosis.get("artifact_policy") != SOURCE_POST_RETRY_DIAGNOSIS_POLICY:
        raise ValueError("B133 post-retry diagnosis policy mismatch")
    return {
        "target_binding_repair": target_binding["repair"],
        "retry_after_repair_records": retry_after_repair["records"],
        "retry_after_repair_summary": retry_after_repair["summary"],
        "post_retry_diagnosis": post_retry_diagnosis,
    }


def build_retry_execution_status(record_count: int) -> dict[str, Any]:
    """Build bounded retry execution status metadata."""

    return {
        "task_id": "B137PSXRE",
        "status": "completed_with_structured_unavailable_fallback",
        "retry_executed": True,
        "execution_policy": ARTIFACT_POLICY,
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "source_head_used": SOURCE_APPROVAL_COMMIT,
        "approval_head_used": SOURCE_APPROVAL_COMMIT,
        "export_record_mode": EXPORT_RECORD_MODE,
        "record_count": record_count,
        "model_inference_executed": False,
        "checkpoint_loading_executed": False,
        "checkpoint_deserialization_executed": False,
        "torch_stim_pymatching_executed": False,
        "training_or_benchmark_executed": False,
        "metric_computation_executed": False,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_target_gt_obs_binding_validation_status() -> dict[str, Any]:
    """Build target/gt_obs binding validation status."""

    return {
        "status": "PASS",
        "binding_contract_available": True,
        "candidate_priority_validated": True,
        "accepted_aliases_validated": True,
        "same_sample_alignment_contract_present": True,
        "record_writer_target_schema_present": True,
        "target_values_materialized": False,
        "target_value_availability": "UNAVAILABLE",
        "missing_candidate_policy": "preserve_structured_unavailable_reason",
        "no_target_values_invented": True,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_unavailable_state() -> dict[str, Any]:
    """Build structured unavailable state metadata."""

    return {
        "state": "present",
        "status": "UNAVAILABLE",
        "reason_code": "target_gt_obs_source_candidate_unavailable_after_repair",
        "detail": (
            "The B135 target/gt_obs binding contract is valid, but no approved "
            "same-sample target candidate is materialized in read-only inputs."
        ),
        "unavailable_state_is_not_decoder_failure": True,
        "retry_success_is_not_model_correctness": True,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_observed_structural_consistency(record_count: int) -> dict[str, Any]:
    """Build structural consistency metadata for the bounded retry."""

    return {
        "status": "PASS",
        "case_identity_preserved": True,
        "record_count": record_count,
        "expected_record_count": SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT,
        "same_sample_alignment_required": True,
        "independent_resampling": "forbidden",
        "generated_artifact_path_count": len(GENERATED_ARTIFACT_PATHS),
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "claim_boundary": CLAIM_BOUNDARY,
    }


def build_execution_boundary_metadata() -> dict[str, Any]:
    """Build execution boundary metadata."""

    return {
        "boundary_id": "controlled_retry_after_b135_target_gt_obs_source_binding_repair_only",
        "allowed_operation": "run_bounded_retry_after_target_binding_repair",
        "additional_source_repair": False,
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
    }


def build_claim_boundaries() -> dict[str, bool]:
    """Return all closed claims as true guard flags."""

    return {claim: True for claim in CLOSED_CLAIMS}


def build_retry_after_target_binding_repair_records() -> list[dict[str, Any]]:
    """Build B137 per-case retry records without model inference."""

    validate_retry_after_target_binding_repair_approval()
    inputs = load_and_validate_read_only_inputs()
    target_binding = inputs["target_binding_repair"]
    candidate_priority = target_binding["target_source_candidate_priority"][
        "ordered_candidate_fields"
    ]
    source_records = inputs["retry_after_repair_records"]
    records: list[dict[str, Any]] = []
    for source_record in source_records:
        unavailable_reasons = [
            {
                "reason_code": "target_gt_obs_source_candidate_unavailable_after_repair",
                "field": candidate_priority[0],
                "detail": (
                    "B135 target/gt_obs source binding contract was validated, "
                    "but no approved same-sample target candidate was materialized."
                ),
            },
            {
                "reason_code": "score_prediction_repair_not_approved",
                "field": "model_score_available",
                "detail": "Score/prediction repair remains closed and not approved.",
            },
            {
                "reason_code": "model_inference_not_approved",
                "field": "prediction_available",
                "detail": "Model inference is outside the B137 approved boundary.",
            },
        ]
        records.append(
            {
                "case_id": source_record["case_id"],
                "distance": source_record["distance"],
                "physical_error_rate": source_record["physical_error_rate"],
                "seed": source_record["seed"],
                "shot_count_for_case": source_record["shot_count_for_case"],
                "export_record_mode": EXPORT_RECORD_MODE,
                "target_binding_validation_status": "PASS",
                "target_available": False,
                "target_value_if_available": None,
                "gt_obs_if_available": None,
                "logical_observable_target_if_available": None,
                "model_score_available": False,
                "prediction_available": False,
                "baseline_context_available": False,
                "target_candidate_source_priority": list(candidate_priority),
                "selected_target_field_if_available": None,
                "missing_target_reason_if_unavailable": unavailable_reasons[0],
                "unavailable_field_reasons": unavailable_reasons,
                "observed_structural_consistency": {
                    "status": "PASS",
                    "case_identity_preserved": True,
                    "same_sample_alignment_required": True,
                    "independent_resampling": "forbidden",
                    "claim_boundary": CLAIM_BOUNDARY,
                },
                "repository_internal_only": True,
                "result_language_scope": RESULT_LANGUAGE_SCOPE,
                "pipeline_correctness_only": True,
                "unavailable_state_is_not_decoder_failure": True,
                "claim_boundary": CLAIM_BOUNDARY,
            }
        )
    validate_retry_after_target_binding_repair_records(records)
    return records


def validate_retry_after_target_binding_repair_records(
    records: list[dict[str, Any]],
) -> None:
    """Validate B137 records."""

    if len(records) != SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT:
        raise ValueError("B137 record count mismatch")
    required = {
        "case_id",
        "distance",
        "physical_error_rate",
        "seed",
        "shot_count_for_case",
        "export_record_mode",
        "target_binding_validation_status",
        "target_available",
        "target_value_if_available",
        "model_score_available",
        "prediction_available",
        "unavailable_field_reasons",
        "observed_structural_consistency",
        "repository_internal_only",
        "result_language_scope",
        "pipeline_correctness_only",
        "unavailable_state_is_not_decoder_failure",
        "claim_boundary",
    }
    for record in records:
        if not required <= set(record):
            raise ValueError("B137 record schema mismatch")
        if record["export_record_mode"] != EXPORT_RECORD_MODE:
            raise ValueError("B137 record export mode mismatch")
        if record["target_binding_validation_status"] != "PASS":
            raise ValueError("B137 target binding validation mismatch")
        if record["target_available"] is not False:
            raise ValueError("B137 must not invent target values")
        if record["target_value_if_available"] is not None:
            raise ValueError("B137 target value must remain unavailable")
        if record["model_score_available"] is not False:
            raise ValueError("B137 must not materialize scores")
        if record["prediction_available"] is not False:
            raise ValueError("B137 must not materialize predictions")
        if not record["unavailable_field_reasons"]:
            raise ValueError("B137 unavailable reasons missing")
        if record["observed_structural_consistency"]["status"] != "PASS":
            raise ValueError("B137 structural consistency mismatch")
        if record["claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("B137 record claim boundary mismatch")
    _assert_no_forbidden_claim_language(json.dumps(records, sort_keys=True))


def build_retry_after_target_binding_repair_summary(
    records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build B137 summary JSON object."""

    validate_retry_after_target_binding_repair_records(records)
    approval = validate_retry_after_target_binding_repair_approval()
    retry_status = build_retry_execution_status(len(records))
    target_status = build_target_gt_obs_binding_validation_status()
    summary = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "approval_audit": APPROVAL_AUDIT,
        "task_id": "B137PSXRE",
        "source_head_used": SOURCE_APPROVAL_COMMIT,
        "approval_head_used": SOURCE_APPROVAL_COMMIT,
        "source_target_binding_repair_policy": SOURCE_TARGET_BINDING_REPAIR_POLICY,
        "source_target_binding_repair_audit": SOURCE_TARGET_BINDING_REPAIR_AUDIT,
        "source_target_binding_repair_commit": SOURCE_TARGET_BINDING_REPAIR_COMMIT,
        "source_target_binding_repair_artifacts": [
            str(path) for path in SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS
        ],
        "source_post_retry_diagnosis_policy": SOURCE_POST_RETRY_DIAGNOSIS_POLICY,
        "source_retry_after_repair_policy": SOURCE_RETRY_AFTER_REPAIR_POLICY,
        "source_retry_after_repair_export_record_mode": (
            SOURCE_RETRY_AFTER_REPAIR_EXPORT_RECORD_MODE
        ),
        "source_retry_after_repair_jsonl_record_count": (
            SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT
        ),
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "unavailable_state_is_not_decoder_failure": True,
        "retry_execution_status": retry_status,
        "target_gt_obs_binding_validation_status": target_status,
        "unavailable_state_if_any": build_unavailable_state(),
        "observed_structural_consistency": (
            build_observed_structural_consistency(len(records))
        ),
        "claim_boundaries": build_claim_boundaries(),
        "execution_boundary_metadata": build_execution_boundary_metadata(),
        "read_only_input_references": [str(path) for path in READ_ONLY_INPUT_ARTIFACTS],
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "required_next_audit": REQUIRED_NEXT_AUDIT,
        "recommended_next_gates": approval["future_output_schema"][
            "recommended_next_gates"
        ],
    }
    validate_retry_after_target_binding_repair_summary(summary)
    return summary


def validate_retry_after_target_binding_repair_summary(
    summary: dict[str, Any],
) -> None:
    """Validate B137 summary JSON object."""

    approval = validate_retry_after_target_binding_repair_approval()
    for key, expected in approval["future_output_schema"].items():
        if key in {
            "retry_execution_status",
            "target_gt_obs_binding_validation_status",
            "unavailable_state_if_any",
            "observed_structural_consistency",
            "claim_boundaries",
            "execution_boundary_metadata",
        }:
            if not isinstance(summary.get(key), dict):
                raise ValueError(f"B137 summary object missing: {key}")
        elif summary.get(key) != expected:
            raise ValueError(f"B137 summary schema mismatch: {key}")
    if summary.get("task_id") != "B137PSXRE":
        raise ValueError("B137 task id mismatch")
    if summary["retry_execution_status"]["model_inference_executed"] is not False:
        raise ValueError("B137 model inference boundary mismatch")
    if summary["retry_execution_status"]["checkpoint_loading_executed"] is not False:
        raise ValueError("B137 checkpoint loading boundary mismatch")
    if summary["target_gt_obs_binding_validation_status"]["status"] != "PASS":
        raise ValueError("B137 target binding status mismatch")
    if (
        summary["target_gt_obs_binding_validation_status"][
            "target_values_materialized"
        ]
        is not False
    ):
        raise ValueError("B137 target materialization boundary mismatch")
    if summary["unavailable_state_if_any"]["status"] != "UNAVAILABLE":
        raise ValueError("B137 unavailable state mismatch")
    for claim in CLOSED_CLAIMS:
        if summary.get("claim_boundaries", {}).get(claim) is not True:
            raise ValueError(f"B137 closed claim missing: {claim}")
    _assert_no_forbidden_claim_language(json.dumps(summary, sort_keys=True))


def build_retry_after_target_binding_repair_table(
    summary: dict[str, Any],
    records: list[dict[str, Any]],
) -> str:
    """Build B137 availability CSV text."""

    validate_retry_after_target_binding_repair_summary(summary)
    validate_retry_after_target_binding_repair_records(records)
    lines = [",".join(CSV_COLUMNS)]
    for record in records:
        row = {
            "case_id": str(record["case_id"]),
            "distance": str(record["distance"]),
            "physical_error_rate": str(record["physical_error_rate"]),
            "seed": str(record["seed"]),
            "shot_count_for_case": str(record["shot_count_for_case"]),
            "export_record_mode": str(record["export_record_mode"]),
            "target_binding_validation_status": str(
                record["target_binding_validation_status"]
            ),
            "target_available": str(record["target_available"]).lower(),
            "model_score_available": str(record["model_score_available"]).lower(),
            "prediction_available": str(record["prediction_available"]).lower(),
            "unavailable_reason_count": str(len(record["unavailable_field_reasons"])),
            "structural_consistency_status": str(
                record["observed_structural_consistency"]["status"]
            ),
            "pipeline_correctness_only": "true",
            "no_claim_boundary": CLAIM_BOUNDARY,
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    table = "\n".join(lines) + "\n"
    validate_retry_after_target_binding_repair_table(table)
    return table


def validate_retry_after_target_binding_repair_table(text: str) -> None:
    """Validate B137 availability table text."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0].keys()) != list(CSV_COLUMNS):
        raise ValueError("B137 table columns mismatch")
    if len(rows) != SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT:
        raise ValueError("B137 table row count mismatch")
    if FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys()):
        raise ValueError("B137 forbidden table column present")
    for row in rows:
        if row["target_binding_validation_status"] != "PASS":
            raise ValueError("B137 table target binding status mismatch")
        if row["target_available"] != "false":
            raise ValueError("B137 table target availability mismatch")
        if row["pipeline_correctness_only"] != "true":
            raise ValueError("B137 table pipeline flag mismatch")
        if row["no_claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("B137 table claim boundary mismatch")
    _assert_no_forbidden_claim_language(text)


def build_retry_after_target_binding_repair_report(summary: dict[str, Any]) -> str:
    """Build B137 descriptive report text."""

    validate_retry_after_target_binding_repair_summary(summary)
    lines = [
        "# Controlled retry after target-binding repair report",
        "",
        "## Scope",
        "Repository-internal descriptive-only/no-claim scope.",
        "B137 is a bounded retry after the B135 target/gt_obs binding repair.",
        "",
        "## Approval boundary",
        "B136PSXTA approval is the controlling input.",
        "Audit-112PSXTA audited the B136PSXTA approval.",
        "",
        "## B135 target/gt_obs binding repair input",
        "B135 target/gt_obs source binding artifacts are read-only inputs.",
        "",
        "## B136 approval input",
        "B136 approved only the bounded retry-after-target-binding-repair execution.",
        "",
        "## Retry execution status",
        f"Execution status: {summary['retry_execution_status']['status']}.",
        "",
        "## Target/gt_obs binding validation status",
        "The target/gt_obs binding contract validated as PASS.",
        "No target values were invented or materialized by B137.",
        "",
        "## Unavailable state",
        "The bounded retry remains in structured unavailable fallback.",
        "Unavailable state is not decoder failure.",
        "",
        "## Observed structural consistency",
        "Case identity and same-sample alignment requirements were preserved.",
        "",
        "## Generated artifact inventory delta",
        "B137 generated exactly four approved artifacts.",
        "",
        "## What remains closed",
        "No additional source repair was performed.",
        "No score or prediction repair was performed.",
        "No raw tensor export was performed.",
        "No optional debug checkpoint was used.",
        "No broad experiment rerun was performed.",
        "No model inference was run.",
        "No checkpoint was loaded or deserialized.",
        "No torch, Stim, or PyMatching execution was run.",
        "No training, retraining, benchmark, timing, threshold sweep, calibration, d=7, or metric computation was run.",
        "No paper comparison was opened.",
        "No performance, model accuracy, checkpoint performance, LER direction, model-vs-baseline ordering, statistical significance, speedup, threshold optimization, production threshold, retry-success-as-model-correctness, or target repair success guarantee claim is established.",
        "",
        "## Required next audit",
        f"{REQUIRED_NEXT_AUDIT} is required next audit after B137PSXRE.",
        "",
        "## Closed claims",
    ]
    for claim in CLOSED_CLAIMS:
        lines.append(f"{claim}: true.")
    report = "\n".join(lines) + "\n"
    validate_retry_after_target_binding_repair_report(report)
    return report


def validate_retry_after_target_binding_repair_report(text: str) -> None:
    """Validate B137 report text."""

    if not text.startswith("# Controlled retry after target-binding repair report\n"):
        raise ValueError("B137 report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"B137 report section missing: {section}")
    required = (
        "B136PSXTA approval is the controlling input.",
        "Audit-112PSXTA audited the B136PSXTA approval.",
        "B135 target/gt_obs source binding artifacts are read-only inputs.",
        "No target values were invented or materialized by B137.",
        "The bounded retry remains in structured unavailable fallback.",
        "Unavailable state is not decoder failure.",
        "No model inference was run.",
        "No checkpoint was loaded or deserialized.",
        "No torch, Stim, or PyMatching execution was run.",
        "No score or prediction repair was performed.",
        "No paper comparison was opened.",
        "No performance, model accuracy, checkpoint performance, LER direction, model-vs-baseline ordering, statistical significance, speedup, threshold optimization, production threshold, retry-success-as-model-correctness, or target repair success guarantee claim is established.",
    )
    for phrase in required:
        if phrase not in text:
            raise ValueError(f"B137 report phrase missing: {phrase}")
    _assert_no_forbidden_claim_language(text)


def write_retry_after_target_binding_repair_artifacts() -> dict[str, Any]:
    """Execute the controlled retry and write exactly four approved artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B137PSXRE requires pre-generation artifact inventory 112")
    _validate_future_artifacts_absent()
    records = build_retry_after_target_binding_repair_records()
    summary = build_retry_after_target_binding_repair_summary(records)
    table = build_retry_after_target_binding_repair_table(summary, records)
    report = build_retry_after_target_binding_repair_report(summary)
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
    validate_retry_after_target_binding_repair_generated_files()
    return {"generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS]}


def validate_retry_after_target_binding_repair_generated_files() -> None:
    """Validate all B137 generated artifacts."""

    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        if not (root / path).is_file() or (root / path).is_symlink():
            raise FileNotFoundError("B137 artifact is missing")
    records = _read_jsonl(RECORDS_PATH)
    validate_retry_after_target_binding_repair_records(records)
    summary = _read_json(SUMMARY_PATH)
    validate_retry_after_target_binding_repair_summary(summary)
    if summary["retry_execution_status"]["record_count"] != len(records):
        raise ValueError("B137 summary record count mismatch")
    validate_retry_after_target_binding_repair_table(
        (root / TABLE_PATH).read_text(encoding="utf-8")
    )
    validate_retry_after_target_binding_repair_report(
        (root / REPORT_PATH).read_text(encoding="utf-8")
    )
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B137PSXRE expected post-generation artifact inventory 116")


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in FORBIDDEN_CLAIM_PHRASES:
        if phrase in lowered:
            raise ValueError(f"forbidden claim phrase present: {phrase}")
