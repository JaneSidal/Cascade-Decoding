"""Controlled B129PSXIR probe-to-gated inference-only integration repair."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_probe_to_gated_integration_repair_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b129psxir_probe_to_gated_inference_only_integration_repair"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b128psxir_probe_to_gated_integration_repair_approval_gate"
)
APPROVAL_AUDIT: Final[str] = "Audit-104PSXIR"
REQUIRED_NEXT_AUDIT: Final[str] = "Audit-105PSXIR"
SELECTED_NEXT_GATE: Final[str] = (
    "probe_to_gated_inference_only_integration_repair_approval"
)
DEFERRED_NEXT_GATE: Final[str] = "bounded_mlp_head_training_integration_approval"
SOURCE_CAPTURE_POLICY: Final[str] = (
    "controlled_b127psxpc_probe_reference_capture_for_gated_integration"
)
SOURCE_CAPTURE_AUDIT: Final[str] = "Audit-103PSXPC"
SOURCE_CAPTURE_COMMIT: Final[str] = "13a67fe72bac256e39003628510ecae3659ac193"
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
PROBE_CONTEXT_POLICY: Final[str] = "weighted_bce_mlp_head_8case_probe_reference_only"
PROBE_CONTEXT_INTERPRETATION: Final[str] = (
    "separate_probe_track_reference_only_not_gated_pipeline_success"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = "descriptive_only_no_claim"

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
SOURCE_INPUTS: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_probe_reference_capture_for_gated_integration.py",
    "src/cascade_decoding/evaluation/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.py",
    "src/cascade_decoding/evaluation/controlled_followup_source_repair_after_unavailable_diagnosis.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
    "src/cascade_decoding/evaluation/probe_to_gated_integration_repair_approval.py",
)
SOURCE_MODIFICATION_SCOPE: Final[tuple[str, ...]] = (
    "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
    "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
    "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
    "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
    "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
)
REPAIR_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_probe_to_gated_integration_repair.json"
)
REPAIR_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/probe_to_gated_integration_repair_table.csv"
)
REPAIR_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/probe_to_gated_integration_repair_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    REPAIR_JSON_PATH,
    REPAIR_TABLE_PATH,
    REPAIR_REPORT_PATH,
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
APPROVED_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 99
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 102
RECOMMENDED_NEXT_GATES: Final[tuple[str, ...]] = (
    "Audit-105PSXIR_controlled_probe_to_gated_inference_only_integration_repair_audit",
    "separately_approved_retry_after_repair_approval_gate",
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
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "repair_domain",
    "affected_gated_path",
    "source_capture_basis",
    "source_diagnosis_basis",
    "implemented_change_type",
    "future_retry_relevance",
    "pipeline_correctness_only",
    "no_claim_boundary",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Approval boundary",
    "## B127 capture input",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Probe reference boundary",
    "## Integration repair domains",
    "## Source-level changes",
    "## Unavailable fallback preservation",
    "## Same-sample alignment preservation",
    "## Next retry readiness",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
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
class BridgeAvailability:
    """Pure structured bridge availability record."""

    bridge_id: str
    available: bool
    materialized: bool
    source_basis: str
    gated_field_candidates: tuple[str, ...]
    required_future_inputs: tuple[str, ...]
    unavailable_reasons: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "bridge_id": self.bridge_id,
            "available": self.available,
            "materialized": self.materialized,
            "source_basis": self.source_basis,
            "gated_field_candidates": list(self.gated_field_candidates),
            "required_future_inputs": list(self.required_future_inputs),
            "unavailable_reasons": list(self.unavailable_reasons),
            "claim_boundary": CLAIM_BOUNDARY,
            "pipeline_correctness_only": True,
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
        if not (_root() / path).is_file():
            raise FileNotFoundError(f"approved input missing: {path}")


def _assert_generated_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B129PSXIR artifact already exists: {path}")


def _make_bridge(
    *,
    bridge_id: str,
    source_basis: str,
    gated_field_candidates: tuple[str, ...],
    required_future_inputs: tuple[str, ...],
) -> dict[str, Any]:
    return BridgeAvailability(
        bridge_id=bridge_id,
        available=False,
        materialized=False,
        source_basis=source_basis,
        gated_field_candidates=gated_field_candidates,
        required_future_inputs=required_future_inputs,
        unavailable_reasons=(
            f"{bridge_id}_awaits_future_retry_inputs",
            "b129_source_repair_does_not_execute_materialization",
        ),
    ).as_dict()


def get_controlled_probe_to_gated_integration_repair_policy() -> dict[str, Any]:
    """Return fixed B129PSXIR policy metadata without artifact I/O."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "approval_audit": APPROVAL_AUDIT,
        "required_next_audit": REQUIRED_NEXT_AUDIT,
        "selected_next_gate": SELECTED_NEXT_GATE,
        "deferred_next_gate": DEFERRED_NEXT_GATE,
        "source_capture_policy": SOURCE_CAPTURE_POLICY,
        "source_capture_audit": SOURCE_CAPTURE_AUDIT,
        "source_capture_commit": SOURCE_CAPTURE_COMMIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "probe_context_policy": PROBE_CONTEXT_POLICY,
        "probe_context_interpretation": PROBE_CONTEXT_INTERPRETATION,
        "repository_internal_only": True,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
    }


def validate_probe_to_gated_integration_repair_approval() -> dict[str, Any]:
    """Validate B128PSXIR approval metadata and return it."""

    from cascade_decoding.evaluation.probe_to_gated_integration_repair_approval import (
        get_probe_to_gated_integration_repair_approval_metadata,
        validate_probe_to_gated_integration_repair_approval_metadata,
    )

    metadata = get_probe_to_gated_integration_repair_approval_metadata()
    validate_probe_to_gated_integration_repair_approval_metadata(metadata)
    expected = {
        "approval_policy": SOURCE_APPROVAL_POLICY,
        "selected_next_gate": SELECTED_NEXT_GATE,
        "deferred_next_gate": DEFERRED_NEXT_GATE,
        "future_execution_policy": ARTIFACT_POLICY,
        "source_capture_policy": SOURCE_CAPTURE_POLICY,
        "source_capture_audit": SOURCE_CAPTURE_AUDIT,
        "source_capture_commit": SOURCE_CAPTURE_COMMIT,
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_diagnosis_audit": SOURCE_DIAGNOSIS_AUDIT,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "source_retry_export_record_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "source_retry_jsonl_record_count": SOURCE_RETRY_JSONL_RECORD_COUNT,
        "probe_context_policy": PROBE_CONTEXT_POLICY,
        "probe_context_interpretation": PROBE_CONTEXT_INTERPRETATION,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"B128PSXIR approval mismatch: {key}")
    operations = metadata.get("approved_future_operations", {})
    for key in (
        "probe_execution",
        "b123_rerun",
        "retry_export_materialization",
        "model_inference",
        "checkpoint_loading",
        "checkpoint_deserialization",
        "stim_execution",
        "pymatching_execution",
        "torch_execution",
        "training",
        "retraining",
        "bounded_mlp_head_training_execution",
        "threshold_sweep",
        "calibration",
        "benchmark_evaluation",
        "timing_performance_measurement",
        "d7_cases",
        "raw_tensor_export",
        "paper_comparison",
        "production_threshold_selection",
    ):
        if operations.get(key) is not False:
            raise ValueError(f"B128PSXIR approved forbidden operation: {key}")
    return metadata


def load_and_validate_b127_capture_artifacts() -> dict[str, Any]:
    _require_files(CAPTURE_ARTIFACTS)
    capture = _read_json(CAPTURE_ARTIFACTS[0])
    expected = {
        "artifact_policy": SOURCE_CAPTURE_POLICY,
        "source_approval_policy": "controlled_b126psxga_probe_reference_capture_approval_gate",
        "source_diagnosis_policy": SOURCE_DIAGNOSIS_POLICY,
        "source_retry_policy": SOURCE_RETRY_POLICY,
        "probe_context_policy": PROBE_CONTEXT_POLICY,
        "probe_context_interpretation": PROBE_CONTEXT_INTERPRETATION,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
    }
    for key, value in expected.items():
        if capture.get(key) != value:
            raise ValueError(f"B127 capture mismatch: {key}")
    return {"capture": capture}


def load_and_validate_b125_diagnosis_artifacts() -> dict[str, Any]:
    _require_files(DIAGNOSIS_ARTIFACTS)
    diagnosis = _read_json(DIAGNOSIS_ARTIFACTS[0])
    if diagnosis.get("artifact_policy") != SOURCE_DIAGNOSIS_POLICY:
        raise ValueError("B125 diagnosis policy mismatch")
    if diagnosis.get("source_retry_export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("B125 diagnosis retry mode mismatch")
    return {"diagnosis": diagnosis}


def load_and_validate_b123_retry_artifacts() -> dict[str, Any]:
    _require_files(RETRY_ARTIFACTS)
    records = []
    with (_root() / RETRY_ARTIFACTS[0]).open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    if len(records) != SOURCE_RETRY_JSONL_RECORD_COUNT:
        raise ValueError("B123 retry JSONL count mismatch")
    summary = _read_json(RETRY_ARTIFACTS[1])
    if summary.get("export_record_mode") != SOURCE_RETRY_EXPORT_RECORD_MODE:
        raise ValueError("B123 retry export mode mismatch")
    return {"records": records, "summary": summary}


def build_target_gt_obs_extraction_bridge() -> dict[str, Any]:
    return _make_bridge(
        bridge_id="target_gt_obs_extraction_bridge",
        source_basis="target_label_construction_path",
        gated_field_candidates=(
            "target_value_if_available",
            "gt_obs_if_available",
            "logical_observable_target_if_available",
        ),
        required_future_inputs=("future_retry_case_record", "future_retry_sample_record"),
    )


def build_input_feature_construction_alignment_bridge() -> dict[str, Any]:
    return _make_bridge(
        bridge_id="input_feature_construction_alignment_bridge",
        source_basis="input_feature_construction_path",
        gated_field_candidates=("case_id", "sample_index", "distance", "physical_error_probability", "seed"),
        required_future_inputs=("future_retry_case_identity", "future_retry_sample_identity"),
    )


def build_score_logit_probability_materialization_bridge() -> dict[str, Any]:
    return _make_bridge(
        bridge_id="score_logit_probability_materialization_bridge",
        source_basis="score_logit_probability_path",
        gated_field_candidates=(
            "model_score_available",
            "model_logit_if_available",
            "model_probability_if_available",
            "model_raw_score_if_available",
        ),
        required_future_inputs=("future_model_output_record",),
    )


def build_prediction_materialization_bridge() -> dict[str, Any]:
    return _make_bridge(
        bridge_id="prediction_materialization_bridge",
        source_basis="threshold_prediction_path",
        gated_field_candidates=(
            "model_prediction_available",
            "model_prediction_if_available",
            "model_match_gt_if_available",
            "model_failure_flag_if_available",
        ),
        required_future_inputs=("future_model_score_record", "separately_approved_reference_threshold"),
    )


def build_record_writer_schema_bridge() -> dict[str, Any]:
    return {
        "bridge_id": "record_writer_schema_bridge",
        "available": True,
        "materialized": False,
        "source_basis": "artifact_writer_path",
        "per_sample_required_fields": [
            "export_record_mode",
            "case_id",
            "sample_index",
            "distance",
            "physical_error_probability",
            "shots",
            "seed",
            "model_score_available",
            "model_logit_if_available",
            "model_probability_if_available",
            "model_raw_score_if_available",
            "target_available",
            "target_value_if_available",
            "gt_obs_if_available",
            "model_prediction_available",
            "model_prediction_if_available",
            "unavailable_field_reasons",
        ],
        "per_case_unavailable_required_fields": [
            "export_record_mode",
            "case_id",
            "distance",
            "physical_error_probability",
            "shots",
            "seed",
            "model_score_available",
            "target_available",
            "prediction_available",
            "unavailable_field_reasons",
            "next_debug_recommendation",
        ],
        "unavailable_reason_format": "list_of_dict_records",
        "claim_boundary": CLAIM_BOUNDARY,
        "pipeline_correctness_only": True,
    }


def build_unavailable_fallback_preservation() -> dict[str, Any]:
    return {
        "bridge_id": "unavailable_fallback_preservation",
        "available": True,
        "materialized": False,
        "fallback_mode": SOURCE_RETRY_EXPORT_RECORD_MODE,
        "unavailable_reason_format": "list_of_dict_records",
        "preserved_reason_categories": [
            "target_gt_obs_unavailable",
            "model_score_unavailable",
            "prediction_unavailable",
            "same_sample_alignment_unavailable",
        ],
        "unavailable_state_is_not_decoder_failure": True,
        "claim_boundary": CLAIM_BOUNDARY,
        "pipeline_correctness_only": True,
    }


def build_same_sample_alignment_preservation() -> dict[str, Any]:
    return {
        "bridge_id": "same_sample_alignment_preservation",
        "available": True,
        "materialized": False,
        "required_alignment_fields": [
            "case_id",
            "sample_index",
            "distance",
            "physical_error_probability",
            "shots",
            "seed",
        ],
        "fixed_seed_same_sample_alignment_required": True,
        "sampling_executed": False,
        "claim_boundary": CLAIM_BOUNDARY,
        "pipeline_correctness_only": True,
    }


def build_branch_lineage_reference_preservation() -> dict[str, Any]:
    return {
        "bridge_id": "branch_lineage_reference_preservation",
        "available": True,
        "materialized": False,
        "source_basis": "branch_lineage_availability_status",
        "probe_context_policy": PROBE_CONTEXT_POLICY,
        "probe_context_interpretation": PROBE_CONTEXT_INTERPRETATION,
        "probe_execution": False,
        "probe_success_is_not_gated_pipeline_success": True,
        "claim_boundary": CLAIM_BOUNDARY,
        "pipeline_correctness_only": True,
    }


def build_next_retry_readiness() -> dict[str, Any]:
    return {
        "bridge_id": "next_retry_readiness",
        "available": True,
        "materialized": False,
        "future_retry_hook_points": [
            "target_gt_obs_extraction_bridge",
            "input_feature_construction_alignment_bridge",
            "score_logit_probability_materialization_bridge",
            "prediction_materialization_bridge",
            "record_writer_schema_bridge",
            "unavailable_fallback_preservation",
            "same_sample_alignment_preservation",
        ],
        "future_retry_requires_separate_approval": True,
        "retry_executed": False,
        "claim_boundary": CLAIM_BOUNDARY,
        "pipeline_correctness_only": True,
    }


def build_repair_domains() -> list[dict[str, Any]]:
    bridge_by_domain = {
        "target_gt_obs_extraction_bridge_domain": build_target_gt_obs_extraction_bridge(),
        "input_feature_construction_alignment_domain": build_input_feature_construction_alignment_bridge(),
        "score_logit_probability_materialization_bridge_domain": build_score_logit_probability_materialization_bridge(),
        "prediction_materialization_bridge_domain": build_prediction_materialization_bridge(),
        "record_writer_schema_bridge_domain": build_record_writer_schema_bridge(),
        "unavailable_fallback_preservation_domain": build_unavailable_fallback_preservation(),
        "same_sample_alignment_preservation_domain": build_same_sample_alignment_preservation(),
        "branch_lineage_reference_preservation_domain": build_branch_lineage_reference_preservation(),
        "next_retry_readiness_domain": build_next_retry_readiness(),
    }
    specs = (
        (
            "target_gt_obs_extraction_bridge_domain",
            "expose_target_gt_obs_extraction_for_future_retry",
            "target_label_construction_path",
            "H001 target_gt_obs_extraction",
            ["target_gt_obs_extraction_bridge"],
        ),
        (
            "input_feature_construction_alignment_domain",
            "align_input_feature_construction_for_future_retry",
            "input_feature_construction_path",
            "H001 target_gt_obs_extraction",
            ["input_feature_construction_alignment_bridge"],
        ),
        (
            "score_logit_probability_materialization_bridge_domain",
            "expose_score_logit_probability_materialization_for_future_retry",
            "score_logit_probability_path",
            "H002 model_score_materialization",
            ["score_logit_probability_materialization_bridge"],
        ),
        (
            "prediction_materialization_bridge_domain",
            "expose_prediction_materialization_for_future_retry",
            "threshold_prediction_path",
            "H002 model_score_materialization",
            ["prediction_materialization_bridge"],
        ),
        (
            "record_writer_schema_bridge_domain",
            "preserve_record_writer_schema_for_future_retry",
            "artifact_writer_path",
            "H003 branch_or_lineage_reconciliation",
            ["record_writer_schema_bridge"],
        ),
        (
            "unavailable_fallback_preservation_domain",
            "preserve_unavailable_fallback_reasons_for_future_retry",
            "branch_lineage_availability_status",
            "H003 branch_or_lineage_reconciliation",
            ["unavailable_fallback_preservation"],
        ),
        (
            "same_sample_alignment_preservation_domain",
            "preserve_fixed_seed_same_sample_alignment_for_future_retry",
            "input_feature_construction_path",
            "H004 training_vs_inference_boundary",
            ["same_sample_alignment_preservation"],
        ),
        (
            "branch_lineage_reference_preservation_domain",
            "preserve_probe_reference_lineage_without_probe_execution",
            "branch_lineage_availability_status",
            "H003 branch_or_lineage_reconciliation",
            ["branch_lineage_reference_preservation"],
        ),
        (
            "next_retry_readiness_domain",
            "prepare_future_retry_readiness_without_running_retry",
            "captured_probe_path_summary",
            "H004 training_vs_inference_boundary",
            ["next_retry_readiness"],
        ),
    )
    domains = []
    artifact_inputs = [str(path) for path in CAPTURE_ARTIFACTS + DIAGNOSIS_ARTIFACTS + RETRY_ARTIFACTS]
    for domain_id, goal, capture_basis, diagnosis_basis, changes in specs:
        domains.append(
            {
                "domain_id": domain_id,
                "repair_goal": goal,
                "source_capture_basis": capture_basis,
                "source_diagnosis_basis": diagnosis_basis,
                "approved_source_inputs": list(SOURCE_INPUTS),
                "approved_artifact_inputs": artifact_inputs,
                "allowed_code_changes": list(changes),
                "implemented_change": bridge_by_domain[domain_id],
                "validation_requirements": [
                    "schema_only_no_execution",
                    "no_invented_scores_or_targets",
                    "descriptive_only_no_claim",
                ],
                "non_goals": [
                    "run_retry",
                    "run_model_inference",
                    "run_training",
                    "claim_performance",
                ],
                "claim_boundary": CLAIM_BOUNDARY,
                "recommended_followup": "Audit-105PSXIR_before_retry_after_repair_approval",
            }
        )
    return domains


def build_implemented_integration_changes() -> dict[str, Any]:
    return {
        "target_gt_obs_extraction_bridge": build_target_gt_obs_extraction_bridge(),
        "input_feature_construction_alignment_bridge": build_input_feature_construction_alignment_bridge(),
        "score_logit_probability_materialization_bridge": build_score_logit_probability_materialization_bridge(),
        "prediction_materialization_bridge": build_prediction_materialization_bridge(),
        "record_writer_schema_bridge": build_record_writer_schema_bridge(),
        "unavailable_fallback_preservation": build_unavailable_fallback_preservation(),
        "same_sample_alignment_preservation": build_same_sample_alignment_preservation(),
        "branch_lineage_reference_preservation": build_branch_lineage_reference_preservation(),
        "next_retry_readiness": build_next_retry_readiness(),
    }


def build_probe_to_gated_integration_repair_artifact() -> dict[str, Any]:
    validate_probe_to_gated_integration_repair_approval()
    load_and_validate_b127_capture_artifacts()
    load_and_validate_b125_diagnosis_artifacts()
    load_and_validate_b123_retry_artifacts()
    policy = get_controlled_probe_to_gated_integration_repair_policy()
    changes = build_implemented_integration_changes()
    artifact = {
        **policy,
        "approved_capture_inputs": [str(path) for path in CAPTURE_ARTIFACTS],
        "approved_diagnosis_inputs": [str(path) for path in DIAGNOSIS_ARTIFACTS],
        "approved_retry_inputs": [str(path) for path in RETRY_ARTIFACTS],
        "approved_source_inputs": list(SOURCE_INPUTS),
        "approved_source_modification_scope": list(SOURCE_MODIFICATION_SCOPE),
        "repair_domains": build_repair_domains(),
        "implemented_integration_changes": changes,
        "unavailable_fallback_preservation": changes["unavailable_fallback_preservation"],
        "same_sample_alignment_preservation": changes["same_sample_alignment_preservation"],
        "next_retry_readiness": changes["next_retry_readiness"],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "closed_claims": {claim: True for claim in CLOSED_CLAIMS},
    }
    validate_probe_to_gated_integration_repair_artifact(artifact)
    return artifact


def validate_probe_to_gated_integration_repair_artifact(artifact: dict[str, Any]) -> None:
    if not isinstance(artifact, dict):
        raise ValueError("repair artifact must be a dict")
    policy = get_controlled_probe_to_gated_integration_repair_policy()
    for key, value in policy.items():
        if artifact.get(key) != value:
            raise ValueError(f"repair artifact policy mismatch: {key}")
    if artifact.get("approval_audit") != APPROVAL_AUDIT:
        raise ValueError("approval audit mismatch")
    if artifact.get("required_next_audit") != REQUIRED_NEXT_AUDIT:
        raise ValueError("required next audit mismatch")
    if artifact.get("approved_capture_inputs") != [str(path) for path in CAPTURE_ARTIFACTS]:
        raise ValueError("approved capture inputs mismatch")
    if artifact.get("approved_diagnosis_inputs") != [str(path) for path in DIAGNOSIS_ARTIFACTS]:
        raise ValueError("approved diagnosis inputs mismatch")
    if artifact.get("approved_retry_inputs") != [str(path) for path in RETRY_ARTIFACTS]:
        raise ValueError("approved retry inputs mismatch")
    if artifact.get("approved_source_inputs") != list(SOURCE_INPUTS):
        raise ValueError("approved source inputs mismatch")
    if artifact.get("approved_source_modification_scope") != list(SOURCE_MODIFICATION_SCOPE):
        raise ValueError("approved source modification scope mismatch")
    domains = artifact.get("repair_domains")
    if not isinstance(domains, list) or len(domains) != 9:
        raise ValueError("repair domain count mismatch")
    required_domain_keys = {
        "domain_id",
        "repair_goal",
        "source_capture_basis",
        "source_diagnosis_basis",
        "approved_source_inputs",
        "approved_artifact_inputs",
        "allowed_code_changes",
        "implemented_change",
        "validation_requirements",
        "non_goals",
        "claim_boundary",
        "recommended_followup",
    }
    for domain in domains:
        if set(domain) != required_domain_keys:
            raise ValueError("repair domain schema mismatch")
        if domain["claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("repair domain claim boundary mismatch")
    changes = artifact.get("implemented_integration_changes")
    if not isinstance(changes, dict):
        raise ValueError("implemented changes must be a dict")
    for bridge_id in (
        "target_gt_obs_extraction_bridge",
        "input_feature_construction_alignment_bridge",
        "score_logit_probability_materialization_bridge",
        "prediction_materialization_bridge",
        "record_writer_schema_bridge",
        "unavailable_fallback_preservation",
        "same_sample_alignment_preservation",
        "branch_lineage_reference_preservation",
        "next_retry_readiness",
    ):
        if bridge_id not in changes:
            raise ValueError(f"implemented change missing: {bridge_id}")
    if artifact.get("generated_artifact_paths") != [str(path) for path in GENERATED_ARTIFACT_PATHS]:
        raise ValueError("generated artifact paths mismatch")
    if not artifact.get("recommended_next_gates"):
        raise ValueError("recommended next gates must be non-empty")
    for claim in CLOSED_CLAIMS:
        if artifact.get("closed_claims", {}).get(claim) is not True:
            raise ValueError(f"closed claim missing: {claim}")
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))


def build_probe_to_gated_integration_repair_table(artifact: dict[str, Any]) -> str:
    validate_probe_to_gated_integration_repair_artifact(artifact)
    lines = [",".join(CSV_COLUMNS)]
    for domain in artifact["repair_domains"]:
        row = {
            "repair_domain": domain["domain_id"],
            "affected_gated_path": domain["implemented_change"]["bridge_id"],
            "source_capture_basis": domain["source_capture_basis"],
            "source_diagnosis_basis": domain["source_diagnosis_basis"],
            "implemented_change_type": "source_level_bridge_hook",
            "future_retry_relevance": domain["recommended_followup"],
            "pipeline_correctness_only": "true",
            "no_claim_boundary": CLAIM_BOUNDARY,
        }
        lines.append(",".join(row[column] for column in CSV_COLUMNS))
    return "\n".join(lines) + "\n"


def validate_probe_to_gated_integration_repair_table(text: str) -> None:
    rows = list(csv.DictReader(text.splitlines()))
    if not rows:
        raise ValueError("repair table must have rows")
    if list(rows[0].keys()) != list(CSV_COLUMNS):
        raise ValueError("repair table columns mismatch")
    if FORBIDDEN_TABLE_COLUMNS & set(rows[0].keys()):
        raise ValueError("forbidden table columns present")
    expected_domains = [domain["domain_id"] for domain in build_repair_domains()]
    if [row["repair_domain"] for row in rows] != expected_domains:
        raise ValueError("repair table domain rows mismatch")
    for row in rows:
        if row["pipeline_correctness_only"] != "true":
            raise ValueError("repair table pipeline correctness mismatch")
        if row["no_claim_boundary"] != CLAIM_BOUNDARY:
            raise ValueError("repair table claim boundary mismatch")
    _assert_no_forbidden_claim_language(text)


def build_probe_to_gated_integration_repair_report(artifact: dict[str, Any]) -> str:
    validate_probe_to_gated_integration_repair_artifact(artifact)
    lines = [
        "# Controlled probe-to-gated integration repair report",
        "",
        "## Scope",
        "Repository-internal descriptive-only/no-claim scope.",
        "This is source-level inference-only integration repair.",
        "",
        "## Approval boundary",
        "B128PSXIR approval is the controlling input.",
        "Audit-104PSXIR audited the B128PSXIR approval.",
        "Audit-105PSXIR is the required next audit for B129PSXIR.",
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
        "## Probe reference boundary",
        "Probe context is reference-only and separate from gated pipeline success.",
        "",
        "## Integration repair domains",
    ]
    for domain in artifact["repair_domains"]:
        lines.append(f"Repair domain: {domain['domain_id']}.")
    lines.extend(
        [
            "",
            "## Source-level changes",
            "Pure bridge hooks were added for target/gt_obs, input feature alignment, score/logit/probability, prediction, record writer schema, branch-lineage reference, and next retry readiness.",
            "",
            "## Unavailable fallback preservation",
            "Unavailable fallback list[dict] reasons remain preserved.",
            "",
            "## Same-sample alignment preservation",
            "Fixed-seed same-sample alignment requirements remain preserved.",
            "",
            "## Next retry readiness",
            "Next step must be Audit-105PSXIR before any retry-after-repair approval.",
            "",
            "## What remains closed",
            "Bounded MLP-head training remains deferred.",
            "No probe execution was run.",
            "No B123 rerun was run.",
            "No retry/export/materialization was run.",
            "No model inference was run.",
            "No checkpoint was loaded or deserialized.",
            "No Stim/PyMatching/torch execution was run.",
            "No training/retraining was run.",
            "No bounded MLP-head training was run.",
            "No threshold sweep, calibration, evaluation, timing, or d=7 was run.",
            "No paper comparison was opened.",
            "No performance, model accuracy, checkpoint performance, lower/higher LER, model-vs-baseline better/worse, statistical significance, speedup, threshold optimization, or production threshold claim is established.",
            "",
            "## Required next audit",
            "Audit-105PSXIR is required next audit after B129PSXIR.",
            "",
            "## Closed claims",
        ]
    )
    for claim in CLOSED_CLAIMS:
        lines.append(f"{claim}: true.")
    report = "\n".join(lines) + "\n"
    validate_probe_to_gated_integration_repair_report(report)
    return report


def validate_probe_to_gated_integration_repair_report(text: str) -> None:
    if not text.startswith("# Controlled probe-to-gated integration repair report\n"):
        raise ValueError("repair report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"repair report missing section: {section}")
    required_phrases = (
        "Repository-internal descriptive-only/no-claim scope.",
        "B128PSXIR approval is the controlling input.",
        "Audit-104PSXIR audited the B128PSXIR approval.",
        "Audit-105PSXIR is the required next audit for B129PSXIR.",
        "B127 capture artifacts are the probe-reference input.",
        "B125 diagnosis artifacts are the unavailable diagnosis input.",
        "B123 stayed in per-case unavailable mode.",
        "Probe context is reference-only and separate from gated pipeline success.",
        "This is source-level inference-only integration repair.",
        "Bounded MLP-head training remains deferred.",
        "No probe execution was run.",
        "No B123 rerun was run.",
        "No retry/export/materialization was run.",
        "No model inference was run.",
        "No checkpoint was loaded or deserialized.",
        "No Stim/PyMatching/torch execution was run.",
        "No training/retraining was run.",
        "No bounded MLP-head training was run.",
        "No threshold sweep, calibration, evaluation, timing, or d=7 was run.",
        "No paper comparison was opened.",
        "No performance, model accuracy, checkpoint performance, lower/higher LER, model-vs-baseline better/worse, statistical significance, speedup, threshold optimization, or production threshold claim is established.",
        "Next step must be Audit-105PSXIR before any retry-after-repair approval.",
    )
    for phrase in required_phrases:
        if phrase not in text:
            raise ValueError(f"repair report missing required phrase: {phrase}")
    _assert_no_forbidden_claim_language(text)


def write_probe_to_gated_integration_repair_artifacts() -> dict[str, list[str]]:
    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B129PSXIR requires pre-generation artifact inventory 99")
    _assert_generated_absent()
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    APPROVED_CHECKPOINT_PATH.exists()
    artifact = build_probe_to_gated_integration_repair_artifact()
    table = build_probe_to_gated_integration_repair_table(artifact)
    report = build_probe_to_gated_integration_repair_report(artifact)
    root = _root()
    (root / REPAIR_JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / REPAIR_TABLE_PATH).write_text(table, encoding="utf-8")
    (root / REPAIR_REPORT_PATH).write_text(report, encoding="utf-8")
    validate_probe_to_gated_integration_repair_generated_files()
    return {"generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS]}


def validate_probe_to_gated_integration_repair_generated_files() -> None:
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        if not (root / path).is_file():
            raise FileNotFoundError(f"B129PSXIR artifact missing: {path}")
    artifact = json.loads((root / REPAIR_JSON_PATH).read_text(encoding="utf-8"))
    validate_probe_to_gated_integration_repair_artifact(artifact)
    validate_probe_to_gated_integration_repair_table(
        (root / REPAIR_TABLE_PATH).read_text(encoding="utf-8")
    )
    validate_probe_to_gated_integration_repair_report(
        (root / REPAIR_REPORT_PATH).read_text(encoding="utf-8")
    )
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B129PSXIR expected post-generation artifact inventory 102")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in FORBIDDEN_CLAIM_PHRASES:
        if phrase.lower() in lowered:
            raise ValueError(f"forbidden claim language present: {phrase}")


def main() -> int:
    write_probe_to_gated_integration_repair_artifacts()
    print("controlled probe-to-gated integration repair written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
