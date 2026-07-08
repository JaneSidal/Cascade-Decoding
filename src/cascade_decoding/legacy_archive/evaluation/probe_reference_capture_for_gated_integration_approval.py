"""B126PSXGA approval gate for probe-reference capture."""

from __future__ import annotations

import copy
from typing import Final


_APPROVAL_METADATA: Final[dict] = {
    "approval_policy": "controlled_b126psxga_probe_reference_capture_approval_gate",
    "approval_scope": "repository_internal_probe_reference_capture_approval_only",
    "selected_next_gate": "branch_reconciliation_or_probe_reference_capture_approval",
    "selection_basis": "audited_b125_diagnosis_identified_probe_reference_absence_and_training_vs_inference_gap",
    "future_execution_policy": "controlled_b127psxpc_probe_reference_capture_for_gated_integration",
    "future_execution_module": "cascade_decoding.evaluation.controlled_probe_reference_capture_for_gated_integration",
    "future_execution_smoke": "scripts/smoke/controlled_probe_reference_capture_for_gated_integration_smoke.py",
    "result_language_scope": "descriptive_only_no_claim",
    "repository_internal_only": True,
    "pipeline_correctness_only": True,
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "paper_outcome_value_usage": "forbidden",
    "source_diagnosis_policy": "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
    "source_diagnosis_audit": "Audit-101PSXDI-R1",
    "source_diagnosis_commit": "273d3d710cfa400cfbb7ccf7d8c7382ad330e1aa",
    "source_diagnosis_artifacts": [
        "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
        "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
        "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
    ],
    "source_retry_policy": "controlled_b123psxri_followup_retry_after_source_repair_execution",
    "source_retry_audit": "Audit-100PSXRI",
    "source_retry_commit": "67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3",
    "source_retry_export_record_mode": "per_case_unavailable_records_after_followup_source_repair",
    "source_retry_jsonl_record_count": 8,
    "source_retry_materialized_record_count": 0,
    "source_retry_materialized_record_count_target": 8000,
    "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
    "probe_context_commit_short": "2694b35",
    "probe_context_commit": "2694b35f1c35bbba4150b1bdc1e60f8e57aaca2e",
    "probe_context_subject": "chore: add weighted BCE MLP head 8-case robustness probe",
    "probe_context_tracked_script": "scripts/probe/weighted_bce_mlp_head_8case_probe.py",
    "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
    "future_docs_or_zip_changes": "forbidden",
    "future_capture_scope": "controlled_probe_reference_capture_for_gated_integration_only",
    "future_read_only_artifact_inputs": [
        "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
        "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
        "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
        "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json",
        "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
        "artifacts/reports/followup_retry_after_source_repair_report.md",
    ],
    "future_probe_reference_artifact_inputs_if_present": [
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_summary.json",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_metrics.csv",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_best_by_case.csv",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_confusion_table.csv",
    ],
    "future_probe_source_inputs_if_available": [
        "scripts/probe/weighted_bce_mlp_head_8case_probe.py",
        "2694b35f1c35bbba4150b1bdc1e60f8e57aaca2e:scripts/probe/weighted_bce_mlp_head_8case_probe.py",
    ],
    "future_generated_artifact_paths": [
        "artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json",
        "artifacts/tables/probe_reference_capture_for_gated_integration_table.csv",
        "artifacts/reports/probe_reference_capture_for_gated_integration_report.md",
    ],
    "future_artifact_inventory_increment": 3,
    "current_artifact_inventory": 96,
    "expected_future_artifact_inventory": 99,
    "future_capture_json_schema": {
        "schema_version": "controlled_probe_reference_capture_for_gated_integration_v0",
        "artifact_policy": "controlled_b127psxpc_probe_reference_capture_for_gated_integration",
        "source_approval_policy": "controlled_b126psxga_probe_reference_capture_approval_gate",
        "required_keys": [
            "schema_version",
            "artifact_policy",
            "source_approval_policy",
            "selected_next_gate",
            "source_diagnosis_policy",
            "source_diagnosis_audit",
            "source_diagnosis_commit",
            "source_retry_policy",
            "source_retry_audit",
            "source_retry_export_record_mode",
            "source_retry_jsonl_record_count",
            "probe_context_policy",
            "probe_context_commit",
            "probe_context_interpretation",
            "repository_internal_only",
            "result_language_scope",
            "pipeline_correctness_only",
            "weak_checkpoint_context",
            "paper_comparison_scope",
            "paper_reproduction_scope",
            "paper_outcome_value_usage",
            "approved_diagnosis_inputs",
            "approved_retry_inputs",
            "approved_probe_reference_inputs",
            "approved_probe_source_inputs",
            "probe_reference_availability",
            "captured_probe_path_summary",
            "gated_integration_gap_context",
            "probe_to_gated_integration_requirements",
            "recommended_next_gates",
            "generated_artifact_paths",
            "closed_claims",
        ],
    },
    "future_capture_table_columns": [
        "reference_component",
        "probe_reference_available",
        "gated_gap_hypothesis",
        "captured_structural_observation",
        "integration_relevance",
        "proposed_next_gate",
        "pipeline_correctness_only",
        "no_claim_boundary",
    ],
    "future_capture_report_title": "# Controlled probe reference capture for gated integration report",
    "future_capture_report_sections": [
        "## Scope",
        "## Approval boundary",
        "## B125 diagnosis input",
        "## B123 retry context",
        "## Probe reference context",
        "## Probe reference availability",
        "## Captured probe path summary",
        "## Probe-to-gated integration requirements",
        "## Recommended next gates",
        "## What remains closed",
        "## Required next audit",
        "## Closed claims",
    ],
    "approved_future_operations": {
        "validate_b126_metadata": True,
        "validate_b125_diagnosis_artifacts": True,
        "validate_b123_retry_artifacts": True,
        "read_approved_b125_b123_artifacts": True,
        "check_probe_script_presence": True,
        "check_exact_probe_commit_object_availability": True,
        "static_probe_script_inspection_if_available": True,
        "capture_structural_probe_path_summary": True,
        "generate_approved_b127_artifacts": True,
        "recommend_separately_approved_next_gate": True,
        "probe_execution": False,
        "b123_rerun": False,
        "retry_export_materialization": False,
        "per_sample_export": False,
        "model_inference": False,
        "checkpoint_loading": False,
        "checkpoint_deserialization": False,
        "stim_execution": False,
        "pymatching_execution": False,
        "torch_execution": False,
        "training": False,
        "retraining": False,
        "threshold_sweep": False,
        "calibration": False,
        "benchmark_evaluation": False,
        "timing_performance_measurement": False,
        "d7_cases": False,
        "raw_tensor_export": False,
        "performance_interpretation": False,
        "paper_comparison": False,
        "paper_outcome_value_usage": False,
        "production_threshold_selection": False,
    },
    "closed_claims": {
        "no_repository_performance_claim": True,
        "no_model_vs_baseline_better_worse_claim": True,
        "no_model_accuracy_claim": True,
        "no_checkpoint_performance_claim": True,
        "no_statistical_significance_claim": True,
        "no_paper_comparison_claim": True,
        "no_paper_reproduction_claim": True,
        "no_speedup_latency_throughput_claim": True,
        "no_lower_higher_ler_claim": True,
        "no_threshold_optimization_success_claim": True,
        "no_production_threshold_selection_claim": True,
        "no_raw_tensor_export_claim": True,
        "no_decoder_failure_claim_from_unavailable_state": True,
    },
}

_REQUIRED_POLICY_VALUES: Final[dict] = {
    "approval_policy": "controlled_b126psxga_probe_reference_capture_approval_gate",
    "approval_scope": "repository_internal_probe_reference_capture_approval_only",
    "selected_next_gate": "branch_reconciliation_or_probe_reference_capture_approval",
    "selection_basis": "audited_b125_diagnosis_identified_probe_reference_absence_and_training_vs_inference_gap",
    "future_execution_policy": "controlled_b127psxpc_probe_reference_capture_for_gated_integration",
    "future_execution_module": "cascade_decoding.evaluation.controlled_probe_reference_capture_for_gated_integration",
    "future_execution_smoke": "scripts/smoke/controlled_probe_reference_capture_for_gated_integration_smoke.py",
    "result_language_scope": "descriptive_only_no_claim",
    "paper_comparison_scope": "closed",
    "paper_reproduction_scope": "closed",
    "paper_outcome_value_usage": "forbidden",
    "source_diagnosis_policy": "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
    "source_diagnosis_audit": "Audit-101PSXDI-R1",
    "source_diagnosis_commit": "273d3d710cfa400cfbb7ccf7d8c7382ad330e1aa",
    "source_retry_policy": "controlled_b123psxri_followup_retry_after_source_repair_execution",
    "source_retry_audit": "Audit-100PSXRI",
    "source_retry_commit": "67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3",
    "source_retry_export_record_mode": "per_case_unavailable_records_after_followup_source_repair",
    "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
    "probe_context_commit_short": "2694b35",
    "probe_context_commit": "2694b35f1c35bbba4150b1bdc1e60f8e57aaca2e",
    "probe_context_subject": "chore: add weighted BCE MLP head 8-case robustness probe",
    "probe_context_tracked_script": "scripts/probe/weighted_bce_mlp_head_8case_probe.py",
    "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
    "future_docs_or_zip_changes": "forbidden",
    "future_capture_scope": "controlled_probe_reference_capture_for_gated_integration_only",
}

_FALSE_OPERATION_KEYS: Final[tuple[str, ...]] = (
    "probe_execution",
    "b123_rerun",
    "retry_export_materialization",
    "per_sample_export",
    "model_inference",
    "checkpoint_loading",
    "checkpoint_deserialization",
    "stim_execution",
    "pymatching_execution",
    "torch_execution",
    "training",
    "retraining",
    "threshold_sweep",
    "calibration",
    "benchmark_evaluation",
    "timing_performance_measurement",
    "d7_cases",
    "raw_tensor_export",
    "performance_interpretation",
    "paper_comparison",
    "paper_outcome_value_usage",
    "production_threshold_selection",
)

_TRUE_CLAIM_GUARDS: Final[tuple[str, ...]] = (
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


def get_probe_reference_capture_for_gated_integration_approval_metadata() -> dict:
    """Return fixed B126PSXGA approval metadata."""

    return copy.deepcopy(_APPROVAL_METADATA)


def validate_probe_reference_capture_for_gated_integration_approval_metadata(metadata: dict) -> None:
    """Validate B126PSXGA approval metadata, failing closed on drift."""

    if not isinstance(metadata, dict):
        raise ValueError("approval metadata must be a dict")

    for key, expected in _REQUIRED_POLICY_VALUES.items():
        if metadata.get(key) != expected:
            raise ValueError(f"approval metadata mismatch: {key}")

    if metadata.get("repository_internal_only") is not True:
        raise ValueError("repository_internal_only must be True")
    if metadata.get("pipeline_correctness_only") is not True:
        raise ValueError("pipeline_correctness_only must be True")

    if metadata.get("source_retry_jsonl_record_count") != 8:
        raise ValueError("source retry JSONL record count mismatch")
    if metadata.get("source_retry_materialized_record_count") != 0:
        raise ValueError("source retry materialized record count mismatch")
    if metadata.get("source_retry_materialized_record_count_target") != 8000:
        raise ValueError("source retry materialized record count target mismatch")

    expected_diagnosis = [
        "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
        "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
        "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
    ]
    expected_retry = [
        "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json",
        "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
        "artifacts/reports/followup_retry_after_source_repair_report.md",
    ]
    if metadata.get("source_diagnosis_artifacts") != expected_diagnosis:
        raise ValueError("source diagnosis artifacts mismatch")
    if metadata.get("future_read_only_artifact_inputs") != expected_diagnosis + expected_retry:
        raise ValueError("future read-only artifact inputs mismatch")

    expected_probe_artifacts = [
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_summary.json",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_metrics.csv",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_best_by_case.csv",
        "artifacts/performance/weighted_bce_mlp_head_8case_probe_confusion_table.csv",
    ]
    if metadata.get("future_probe_reference_artifact_inputs_if_present") != expected_probe_artifacts:
        raise ValueError("future probe reference artifact inputs mismatch")

    expected_probe_sources = [
        "scripts/probe/weighted_bce_mlp_head_8case_probe.py",
        "2694b35f1c35bbba4150b1bdc1e60f8e57aaca2e:scripts/probe/weighted_bce_mlp_head_8case_probe.py",
    ]
    if metadata.get("future_probe_source_inputs_if_available") != expected_probe_sources:
        raise ValueError("future probe source inputs mismatch")

    expected_generated = [
        "artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json",
        "artifacts/tables/probe_reference_capture_for_gated_integration_table.csv",
        "artifacts/reports/probe_reference_capture_for_gated_integration_report.md",
    ]
    if metadata.get("future_generated_artifact_paths") != expected_generated:
        raise ValueError("future generated artifact paths mismatch")
    if metadata.get("future_artifact_inventory_increment") != 3:
        raise ValueError("future artifact inventory increment mismatch")
    if metadata.get("current_artifact_inventory") != 96:
        raise ValueError("current artifact inventory mismatch")
    if metadata.get("expected_future_artifact_inventory") != 99:
        raise ValueError("expected future artifact inventory mismatch")

    schema = metadata.get("future_capture_json_schema")
    if not isinstance(schema, dict):
        raise ValueError("future capture JSON schema must be a dict")
    if schema.get("schema_version") != "controlled_probe_reference_capture_for_gated_integration_v0":
        raise ValueError("future capture schema version mismatch")
    if schema.get("artifact_policy") != "controlled_b127psxpc_probe_reference_capture_for_gated_integration":
        raise ValueError("future capture artifact policy mismatch")
    if schema.get("source_approval_policy") != "controlled_b126psxga_probe_reference_capture_approval_gate":
        raise ValueError("future capture source approval policy mismatch")
    required_keys = schema.get("required_keys")
    if not isinstance(required_keys, list) or len(required_keys) != len(set(required_keys)):
        raise ValueError("future capture required keys malformed")
    for key in (
        "approved_diagnosis_inputs",
        "approved_retry_inputs",
        "approved_probe_reference_inputs",
        "approved_probe_source_inputs",
        "probe_reference_availability",
        "captured_probe_path_summary",
        "gated_integration_gap_context",
        "probe_to_gated_integration_requirements",
        "closed_claims",
    ):
        if key not in required_keys:
            raise ValueError(f"future capture required key missing: {key}")

    expected_table_columns = [
        "reference_component",
        "probe_reference_available",
        "gated_gap_hypothesis",
        "captured_structural_observation",
        "integration_relevance",
        "proposed_next_gate",
        "pipeline_correctness_only",
        "no_claim_boundary",
    ]
    if metadata.get("future_capture_table_columns") != expected_table_columns:
        raise ValueError("future capture table columns mismatch")
    if metadata.get("future_capture_report_title") != "# Controlled probe reference capture for gated integration report":
        raise ValueError("future capture report title mismatch")
    sections = metadata.get("future_capture_report_sections")
    if not isinstance(sections, list) or len(sections) != 12:
        raise ValueError("future capture report sections malformed")

    operations = metadata.get("approved_future_operations")
    if not isinstance(operations, dict):
        raise ValueError("approved future operations must be a dict")
    for key in _FALSE_OPERATION_KEYS:
        if operations.get(key) is not False:
            raise ValueError(f"forbidden future operation must remain false: {key}")

    closed_claims = metadata.get("closed_claims")
    if not isinstance(closed_claims, dict):
        raise ValueError("closed claims must be a dict")
    for key in _TRUE_CLAIM_GUARDS:
        if closed_claims.get(key) is not True:
            raise ValueError(f"closed claim guard missing: {key}")
