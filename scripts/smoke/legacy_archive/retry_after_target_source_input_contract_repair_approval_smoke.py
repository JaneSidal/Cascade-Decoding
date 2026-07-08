"""Smoke checks for B147PSXTA retry-after-input-contract approval."""

from __future__ import annotations

import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    retry_after_target_source_input_contract_repair_approval as approval,
)


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    before_count = _artifact_count()
    metadata = approval.get_retry_after_target_source_input_contract_repair_approval_metadata()
    approval.validate_retry_after_target_source_input_contract_repair_approval_metadata(
        metadata
    )
    after_count = _artifact_count()
    assert before_count == after_count == 128

    assert metadata["approval_policy"] == approval.APPROVAL_POLICY
    assert metadata["selected_next_gate"] == (
        "retry_after_target_source_input_contract_repair_approval"
    )
    assert metadata["future_execution_gate_name"] == (
        "retry-after-target-source-input-contract-repair execution"
    )
    assert metadata["retry_after_target_source_input_contract_repair_approved_for_future_gate"]
    assert metadata["model_inference_still_forbidden"] is True
    assert metadata["metric_computation_still_forbidden"] is True
    assert metadata["score_prediction_repair_still_forbidden"] is True
    assert metadata["current_artifact_inventory"] == 128
    assert metadata["future_expected_artifact_inventory_increment"] == 4
    assert metadata["future_expected_artifact_inventory"] == 132

    read_only_inputs = metadata["future_read_only_artifact_inputs"]
    for required in (
        "artifacts/per_sample_diagnostics/retry_record_target_source_input_contract_repair.json",
        "artifacts/per_sample_diagnostics/same_sample_target_source_path.json",
        "artifacts/per_sample_diagnostics/target_materialization_contract_repair.json",
        "artifacts/per_sample_diagnostics/post_retry_target_binding_unavailable_diagnosis.json",
        "artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json",
    ):
        assert required in read_only_inputs
        assert (ROOT / required).is_file()

    static_inputs = metadata["future_static_metadata_inputs"]
    for required in (
        "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair_approval.py",
        "src/cascade_decoding/evaluation/same_sample_target_source_path_approval.py",
        "src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py",
        "src/cascade_decoding/evaluation/target_materialization_contract_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py",
        "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
    ):
        assert required in static_inputs
        assert (ROOT / required).is_file()

    generated = metadata["future_generated_artifact_paths"]
    assert generated == [
        "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_summary.json",
        "artifacts/tables/retry_after_target_source_input_contract_repair_availability_table.csv",
        "artifacts/reports/retry_after_target_source_input_contract_repair_report.md",
    ]
    for path in generated:
        assert not (ROOT / path).exists()

    allowed = metadata["future_allowed_scope"]
    assert allowed["use_b146_repaired_input_contract"] is True
    assert allowed["use_b144_static_same_sample_target_source_path"] is True
    assert allowed["attempt_to_propagate_approved_same_sample_target_payloads"] is True
    assert allowed["populate_target_value_if_available_when_actual_value_available"]
    assert allowed["set_target_available_consistently_with_actual_values"]
    assert allowed["preserve_structured_unavailable_reasons_when_payload_absent"]
    assert allowed["validate_provenance_and_same_sample_identity"]
    assert all(value is True for value in allowed.values())

    forbidden = metadata["future_forbidden_operations"]
    for key in (
        "execution_during_b147",
        "invent_target_values",
        "derive_target_from_prediction",
        "derive_target_from_model_scores",
        "model_inference",
        "checkpoint_loading",
        "checkpoint_deserialization",
        "torch_execution",
        "stim_execution",
        "pymatching_execution",
        "training",
        "retraining",
        "benchmark_timing_d7",
        "metric_computation",
        "ler_computation",
        "accuracy_computation",
        "confusion_metric_computation",
        "statistical_significance",
        "paper_comparison",
        "paper_reproduction",
        "performance_claim",
        "score_prediction_repair",
        "raw_tensor_export",
        "optional_debug_checkpoint_usage",
        "broad_experiment_rerun",
    ):
        assert forbidden[key] is False
    assert all(value is False for value in forbidden.values())

    schema = metadata["future_output_schema"]
    for key in (
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "retry_execution_status",
        "input_contract_status",
        "same_sample_target_source_policy",
        "target_source_payload_status",
        "target_source_provenance_status",
        "same_sample_identity_status",
        "record_count",
        "target_available_count",
        "gt_obs_available_count",
        "target_unavailable_count",
        "gt_obs_unavailable_count",
        "selected_target_field_counts",
        "unavailable_reason_counts",
        "actual_target_values_materialized",
        "target_value_fabrication_check",
        "forbidden_actions_preserved",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "recommended_next_gate",
    ):
        assert key in schema
    assert schema["generated_artifact_inventory_delta"] == 4

    record_schema = metadata["future_retry_record_schema"]
    for key in (
        "case_id",
        "distance",
        "physical_error_rate",
        "seed",
        "shot_count_for_case",
        "export_record_mode",
        "target_binding_validation_status",
        "target_available",
        "gt_obs_available",
        "target_value_if_available",
        "gt_obs_if_available",
        "logical_observable_target_if_available",
        "selected_target_field_if_available",
        "target_source_provenance",
        "same_sample_identity",
        "unavailable_field_reasons",
        "observed_structural_consistency",
        "repository_internal_only",
        "result_language_scope",
        "pipeline_correctness_only",
        "unavailable_state_is_not_decoder_failure",
        "claim_boundary",
    ):
        assert key in record_schema

    validation = metadata["required_future_validation_policy"]
    assert validation["validate_target_source_payload_same_sample_not_independently_resampled"]
    assert validation["validate_target_source_payload_not_prediction_derived"]
    assert validation["validate_target_source_payload_not_score_derived"]
    assert validation["validate_target_values_json_safe_when_present"]
    assert validation["validate_target_available_matches_target_value"]
    assert validation["validate_gt_obs_available_matches_gt_obs_value"]
    assert validation["validate_selected_target_field_non_null_when_target_available"]
    assert validation["validate_selected_target_field_null_when_target_available_false"]
    assert validation["validate_source_provenance_recorded_when_target_value_provided"]
    assert validation["validate_unavailable_state_has_structured_reasons"]
    assert validation["validate_no_metric_fields_computed"]
    assert validation["validate_no_prediction_score_fields_repaired"]

    claims = metadata["closed_claims"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_unavailable_state_as_model_failure_claim"] is True
    assert claims["no_target_source_availability_as_model_correctness_claim"] is True
    assert claims["no_target_materialization_as_model_correctness_claim"] is True
    assert claims["no_retry_success_as_model_correctness_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_checkpoint_performance_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_statistical_significance_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True
    assert all(value is True for value in claims.values())

    assert "write_retry_after_target_source_input_contract_repair_artifacts" not in dir(
        approval
    )
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("retry after target source input contract repair approval smoke ok")


if __name__ == "__main__":
    main()
