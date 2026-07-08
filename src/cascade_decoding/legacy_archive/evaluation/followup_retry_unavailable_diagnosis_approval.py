"""B124PSXRD approval gate for B125PSXDI follow-up retry unavailable diagnosis."""

from __future__ import annotations

import copy
from typing import Final


_APPROVAL_METADATA: Final[dict] = {
    "approval_policy": "controlled_b124psxrd_followup_retry_unavailable_diagnosis_approval_gate",
    "approval_scope": "repository_internal_followup_retry_unavailable_diagnosis_approval_only",
    "future_execution_policy": "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
    "future_execution_module": "cascade_decoding.evaluation.controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
    "future_execution_smoke": "scripts/smoke/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison_smoke.py",
    "result_language_scope": "descriptive_only_no_claim",
    "repository_internal_only": True,
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "paper_outcome_value_usage": "forbidden",
    "source_retry_policy": "controlled_b123psxri_followup_retry_after_source_repair_execution",
    "source_retry_audit": "Audit-100PSXRI",
    "source_retry_commit": "67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3",
    "source_retry_export_record_mode": "per_case_unavailable_records_after_followup_source_repair",
    "source_retry_jsonl_record_count": 8,
    "source_retry_maximum_approved_total_per_sample_records": 8000,
    "source_repair_policy": "controlled_b121psxri_followup_source_repair_implementation",
    "source_repair_audit": "Audit-098PSXRI",
    "source_repair_commit": "5f5095890f5b65e50112a455d9f796c5c5189e25",
    "source_diagnosis_policy": "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution",
    "source_diagnosis_audit": "Audit-096PSXDI-R2",
    "source_diagnosis_commit": "00c0f501fff9902a5f86486a83702c933a1029bd",
    "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
    "probe_context_commit_short": "2694b35",
    "probe_context_subject": "chore: add weighted BCE MLP head 8-case robustness probe",
    "probe_context_tracked_script": "scripts/probe/weighted_bce_mlp_head_8case_probe.py",
    "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
    "future_docs_or_zip_changes": "forbidden",
    "future_diagnosis_scope": "controlled_followup_retry_unavailable_diagnosis_with_probe_success_path_comparison",
    "approved_operations": {
        "retry": False,
        "materialization": False,
        "model_inference": False,
        "checkpoint_loading": False,
        "checkpoint_deserialization": False,
        "stim_execution": False,
        "pymatching_execution": False,
        "torch_execution": False,
        "probe_execution": False,
        "b123_rerun": False,
        "training_retraining": False,
        "threshold_sweep": False,
        "calibration": False,
        "benchmark_evaluation": False,
        "timing_performance_measurement": False,
        "d7_cases": False,
        "paper_comparison": False,
        "performance_interpretation": False,
        "production_threshold_selection": False,
        "performance_claims": False,
        "model_accuracy_claims": False,
        "checkpoint_performance_claims": False,
    },
    "future_generated_artifact_paths": [
        "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
        "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
        "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
    ],
    "future_artifact_inventory_increment": 3,
    "current_artifact_inventory": 93,
    "expected_future_artifact_inventory": 96,
    "future_read_only_artifact_inputs": [
        "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json",
        "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
        "artifacts/reports/followup_retry_after_source_repair_report.md",
        "artifacts/per_sample_diagnostics/controlled_followup_source_repair_after_unavailable_diagnosis.json",
        "artifacts/reports/followup_source_repair_after_unavailable_diagnosis_report.md",
        "artifacts/per_sample_diagnostics/controlled_post_repair_per_sample_export_unavailable_diagnosis.json",
        "artifacts/tables/post_repair_per_sample_export_unavailable_reason_table.csv",
        "artifacts/reports/post_repair_per_sample_export_unavailable_diagnosis_report.md",
    ],
    "future_probe_artifact_inputs_if_present": [
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_summary.json",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_metrics.csv",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_best_by_case.csv",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_confusion_table.csv",
    ],
    "future_static_source_inspection_scope": [
        "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
        "src/cascade_decoding/evaluation/controlled_followup_source_repair_after_unavailable_diagnosis.py",
        "src/cascade_decoding/evaluation/followup_retry_after_source_repair_approval.py",
        "src/cascade_decoding/evaluation/followup_retry_unavailable_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_unavailable_diagnosis.py",
        "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
        "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
        "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
        "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
        "scripts/probe/weighted_bce_mlp_head_8case_probe.py",
    ],
    "future_probe_success_path_comparison_scope": [
        "how_probe_obtained_target_labels",
        "how_b123_attempted_target_gt_obs_materialization",
        "whether_b123_target_available_was_false_and_why",
        "how_probe_produced_score_logit_probability",
        "how_b123_attempted_model_score_materialization",
        "whether_b123_model_score_available_was_false_and_why",
        "how_probe_produced_threshold_prediction",
        "how_b123_attempted_prediction_materialization",
        "whether_b123_prediction_available_was_false_and_why",
        "whether_probe_used_case_local_mlp_head_training",
        "whether_b123_was_inference_only_against_approved_bounded_checkpoint",
        "whether_gated_integration_requires_bounded_mlp_head_training_approval_or_inference_only_path",
        "whether_probe_and_gated_pipeline_use_comparable_input_features",
        "whether_probe_and_gated_pipeline_use_comparable_target_definitions",
        "whether_probe_and_gated_pipeline_use_compatible_record_schemas",
        "whether_branch_head_lineage_or_script_availability_prevents_direct_reuse",
        "whether_probe_script_is_present_on_current_gated_head",
        "whether_integration_should_use_probe_as_read_only_reference_or_reimplement_gated_materialization",
        "whether_same_sample_alignment_constraints_are_stricter_in_b123_than_probe",
        "whether_b123_unavailable_fallback_is_blocking_because_of_missing_checkpoint_dependency_model_binding_adapter_target_score_prediction_or_alignment",
    ],
    "future_diagnosis_json_schema": {
        "required_keys": [
            "schema_version",
            "artifact_policy",
            "source_approval_policy",
            "source_retry_policy",
            "source_retry_commit",
            "source_retry_audit",
            "source_retry_export_record_mode",
            "source_retry_jsonl_record_count",
            "source_repair_policy",
            "source_repair_audit",
            "source_diagnosis_policy",
            "source_diagnosis_audit",
            "probe_context_policy",
            "probe_context_interpretation",
            "repository_internal_only",
            "result_language_scope",
            "pipeline_correctness_only",
            "weak_checkpoint_context",
            "unavailable_state_is_not_decoder_failure",
            "paper_comparison_scope",
            "paper_reproduction_scope",
            "paper_outcome_value_usage",
            "approval_policy",
            "future_execution_policy",
            "approved_retry_inputs",
            "approved_repair_inputs",
            "approved_diagnosis_inputs",
            "approved_probe_reference_inputs",
            "approved_probe_reference_inputs_absence_reason",
            "approved_source_inputs",
            "approved_probe_source_inputs",
            "approved_probe_source_inputs_absence_reason",
            "b123_unavailable_reasons_by_case",
            "b123_unavailable_record_analysis",
            "probe_success_path_summary",
            "probe_to_gated_path_comparison",
            "probe_success_path_comparison",
            "integration_gap_hypotheses",
            "recommended_next_gates",
            "recommended_next_approval",
            "generated_artifact_paths",
            "artifact_inventory_before",
            "artifact_inventory_after_expected",
            "closed_claims",
            "no_model_vs_baseline_better_worse_claim",
            "no_speedup_latency_throughput_claim",
            "no_lower_higher_ler_claim",
            "no_threshold_optimization_success_claim",
            "no_production_threshold_selection_claim",
        ],
        "required_field_values": {
            "schema_version": "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison_v0",
            "artifact_policy": "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
            "source_approval_policy": "controlled_b124psxrd_followup_retry_unavailable_diagnosis_approval_gate",
            "source_retry_policy": "controlled_b123psxri_followup_retry_after_source_repair_execution",
            "source_retry_commit": "67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3",
            "source_retry_audit": "Audit-100PSXRI",
            "source_retry_export_record_mode": "per_case_unavailable_records_after_followup_source_repair",
            "source_retry_jsonl_record_count": 8,
            "source_repair_policy": "controlled_b121psxri_followup_source_repair_implementation",
            "source_repair_audit": "Audit-098PSXRI",
            "source_diagnosis_policy": "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution",
            "source_diagnosis_audit": "Audit-096PSXDI-R2",
            "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
            "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
            "repository_internal_only": True,
            "result_language_scope": "descriptive_only_no_claim",
            "pipeline_correctness_only": True,
            "weak_checkpoint_context": True,
            "unavailable_state_is_not_decoder_failure": True,
            "paper_comparison_scope": "closed",
            "paper_reproduction_scope": "closed",
            "paper_outcome_value_usage": "forbidden",
        },
    },
    "future_comparison_table_schema": {
        "required_columns": [
            "case_id",
            "b123_export_record_mode",
            "b123_target_available",
            "b123_model_score_available",
            "b123_prediction_available",
            "b123_baseline_context_available",
            "b123_unavailable_reason_count",
            "probe_reference_available",
            "probe_target_path_observed",
            "probe_score_path_observed",
            "probe_prediction_path_observed",
            "probe_training_included",
            "gated_training_allowed",
            "likely_blocking_stage",
            "proposed_next_gate",
            "pipeline_correctness_only",
            "weak_checkpoint_context",
        ],
    },
    "future_report_schema": {
        "required_sections": [
            "approval_policy",
            "source_retry_state",
            "b123_unavailable_reason_summary",
            "probe_success_path_comparison",
            "recommended_next_approval",
            "claim_boundary",
        ],
        "required_closed_claims": [
            "no_model_vs_baseline_better_worse_claim",
            "no_speedup_latency_throughput_claim",
            "no_lower_higher_ler_claim",
            "no_threshold_optimization_success_claim",
            "no_production_threshold_selection_claim",
        ],
    },
    "future_no_claim_boundary": {
        "no_model_vs_baseline_better_worse_claim": True,
        "no_speedup_latency_throughput_claim": True,
        "no_lower_higher_ler_claim": True,
        "no_threshold_optimization_success_claim": True,
        "no_production_threshold_selection_claim": True,
        "no_model_accuracy_claim": True,
        "no_checkpoint_performance_claim": True,
        "no_paper_outcome_values": True,
        "no_paper_comparison": True,
        "no_performance_interpretation": True,
        "no_decoder_failure_from_unavailable_state": True,
        "no_repository_performance_claim": True,
        "no_statistical_significance_claim": True,
    },
}

_REQUIRED_POLICY_FIELDS: Final[tuple[str, ...]] = (
    "approval_policy",
    "approval_scope",
    "future_execution_policy",
    "future_execution_module",
    "future_execution_smoke",
    "result_language_scope",
    "repository_internal_only",
    "paper_comparison_scope",
    "paper_reproduction_scope",
    "paper_outcome_value_usage",
    "source_retry_policy",
    "source_retry_audit",
    "source_retry_commit",
    "source_retry_export_record_mode",
    "source_retry_jsonl_record_count",
    "source_retry_maximum_approved_total_per_sample_records",
    "source_repair_policy",
    "source_repair_audit",
    "source_repair_commit",
    "source_diagnosis_policy",
    "source_diagnosis_audit",
    "source_diagnosis_commit",
    "probe_context_policy",
    "probe_context_commit_short",
    "probe_context_subject",
    "probe_context_tracked_script",
    "probe_context_interpretation",
    "future_docs_or_zip_changes",
    "future_diagnosis_scope",
)

_FORBIDDEN_OPERATIONS: Final[tuple[str, ...]] = (
    "retry",
    "materialization",
    "model_inference",
    "checkpoint_loading",
    "checkpoint_deserialization",
    "stim_execution",
    "pymatching_execution",
    "torch_execution",
    "probe_execution",
    "b123_rerun",
    "training_retraining",
    "threshold_sweep",
    "calibration",
    "benchmark_evaluation",
    "timing_performance_measurement",
    "d7_cases",
    "paper_comparison",
    "performance_interpretation",
    "production_threshold_selection",
    "performance_claims",
    "model_accuracy_claims",
    "checkpoint_performance_claims",
)


def get_followup_retry_unavailable_diagnosis_approval_metadata() -> dict:
    return copy.deepcopy(_APPROVAL_METADATA)


def validate_followup_retry_unavailable_diagnosis_approval_metadata(
    metadata: dict,
) -> None:
    expected = _APPROVAL_METADATA

    for field in _REQUIRED_POLICY_FIELDS:
        if metadata.get(field) != expected[field]:
            raise ValueError(f"approval metadata field mismatch: {field}")

    ops = metadata.get("approved_operations")
    if not isinstance(ops, dict):
        raise ValueError("approved_operations must be a dict")
    if set(ops.keys()) != set(_FORBIDDEN_OPERATIONS):
        raise ValueError("approved_operations keys differ from expected")
    for op in _FORBIDDEN_OPERATIONS:
        if ops.get(op) is not False:
            raise ValueError(f"forbidden operation must not be approved: {op}")

    if metadata.get("future_generated_artifact_paths") != expected["future_generated_artifact_paths"]:
        raise ValueError("future generated artifact paths differ")

    if metadata.get("future_artifact_inventory_increment") != 3:
        raise ValueError("future artifact inventory increment differs")
    if metadata.get("current_artifact_inventory") != 93:
        raise ValueError("current artifact inventory differs")
    if metadata.get("expected_future_artifact_inventory") != 96:
        raise ValueError("expected future artifact inventory differs")

    if metadata.get("future_read_only_artifact_inputs") != expected["future_read_only_artifact_inputs"]:
        raise ValueError("future read-only artifact inputs differ")

    if metadata.get("future_static_source_inspection_scope") != expected["future_static_source_inspection_scope"]:
        raise ValueError("future static source inspection scope differs")

    if metadata.get("future_probe_success_path_comparison_scope") != expected["future_probe_success_path_comparison_scope"]:
        raise ValueError("probe-success-path comparison scope differs")

    if metadata.get("future_diagnosis_json_schema") != expected["future_diagnosis_json_schema"]:
        raise ValueError("future diagnosis JSON schema differs")
    if metadata.get("future_comparison_table_schema") != expected["future_comparison_table_schema"]:
        raise ValueError("future comparison table schema differs")
    if metadata.get("future_report_schema") != expected["future_report_schema"]:
        raise ValueError("future report schema differs")

    if metadata.get("future_no_claim_boundary") != expected["future_no_claim_boundary"]:
        raise ValueError("future no-claim boundary differs")

    if metadata.get("paper_outcome_value_usage") != "forbidden":
        raise ValueError("paper outcome value usage must be forbidden")
    if metadata.get("paper_comparison_scope") != "closed":
        raise ValueError("paper comparison scope must be closed")
    if metadata.get("paper_reproduction_scope") != "closed":
        raise ValueError("paper reproduction scope must be closed")
    if metadata.get("repository_internal_only") is not True:
        raise ValueError("repository_internal_only must be True")
    if metadata.get("result_language_scope") != "descriptive_only_no_claim":
        raise ValueError("result language scope must be descriptive_only_no_claim")
    if metadata.get("future_docs_or_zip_changes") != "forbidden":
        raise ValueError("future docs or zip changes must be forbidden")
