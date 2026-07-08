"""Smoke checks for B149 supervised-batch target payload capture approval."""

from __future__ import annotations

import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    supervised_batch_target_payload_capture_approval as approval,
)


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    before_count = _artifact_count()
    metadata = approval.get_supervised_batch_target_payload_capture_approval_metadata()
    approval.validate_supervised_batch_target_payload_capture_approval_metadata(
        metadata
    )
    after_count = _artifact_count()
    assert before_count == after_count == 132

    assert metadata["approval_policy"] == approval.APPROVAL_POLICY
    assert metadata["selected_next_gate"] == (
        "supervised_batch_target_payload_capture_approval"
    )
    assert metadata["future_execution_gate_name"] == (
        "supervised-batch target payload capture execution"
    )
    assert metadata["supervised_batch_target_payload_capture_approved_for_future_gate"]
    assert metadata["model_inference_still_forbidden"] is True
    assert metadata["metric_computation_still_forbidden"] is True
    assert metadata["score_prediction_repair_still_forbidden"] is True
    assert metadata["current_artifact_inventory"] == 132
    assert metadata["future_expected_artifact_inventory_increment"] == 3
    assert metadata["future_expected_artifact_inventory"] == 135

    read_only_inputs = metadata["future_read_only_artifact_inputs"]
    for required in (
        "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_summary.json",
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
        "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair_approval.py",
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

    inspection_scope = metadata["future_source_inspection_scope"]
    for required in (
        "src/cascade_decoding/data/stim_generator.py",
        "src/cascade_decoding/adapters/stim_batch.py",
        "src/cascade_decoding/adapters/stim_supervised.py",
        "src/cascade_decoding/data/decode_batch.py",
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py",
        "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py",
        "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py",
        "src/cascade_decoding/evaluation/same_sample_target_source_path.py",
    ):
        assert required in inspection_scope
        assert (ROOT / required).is_file()

    generated = metadata["future_generated_artifact_paths"]
    assert generated == [
        "artifacts/per_sample_diagnostics/supervised_batch_target_payload_capture.json",
        "artifacts/tables/supervised_batch_target_payload_capture_table.csv",
        "artifacts/reports/supervised_batch_target_payload_capture_report.md",
    ]
    for path in generated:
        assert not (ROOT / path).exists()

    allowed = metadata["future_allowed_scope"]
    assert allowed["statically_inspect_supervised_batch_data_generation_code"]
    assert allowed["locate_dets_and_obs_production"]
    assert allowed["locate_num_obs_source"]
    assert allowed["locate_gt_obs_slice_from_existing_batch_data"]
    assert allowed["define_json_safe_same_sample_target_payload_schema"]
    assert allowed["capture_values_only_from_existing_same_sample_supervised_batch_data"]
    assert allowed["attach_same_sample_identity_metadata"]
    assert allowed["route_payload_to_b146_repaired_retry_record_input_contract"]
    assert all(value is True for value in allowed.values())

    forbidden = metadata["future_forbidden_operations"]
    for key in (
        "execution_during_b149",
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
        "performance_claim",
        "score_prediction_repair",
        "raw_tensor_export",
        "optional_debug_checkpoint_usage",
        "broad_experiment_rerun",
        "independent_target_resampling",
        "break_same_sample_identity",
    ):
        assert forbidden[key] is False
    assert all(value is False for value in forbidden.values())

    schema = metadata["future_output_schema"]
    for key in (
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "capture_execution_status",
        "inspected_source_paths",
        "modified_source_paths",
        "supervised_batch_target_source_status",
        "dets_and_obs_payload_status",
        "num_obs_payload_status",
        "gt_obs_slice_payload_status",
        "logical_observable_target_payload_status",
        "target_payload_schema_status",
        "same_sample_identity_policy",
        "source_to_retry_record_payload_route_status",
        "retry_record_input_contract_compatibility",
        "payload_capture_readiness",
        "payload_capture_result",
        "target_value_fabrication_check",
        "unavailable_reason_policy",
        "forbidden_actions_preserved",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "recommended_next_gate",
    ):
        assert key in schema
    assert schema["generated_artifact_inventory_delta"] == 3

    validation = metadata["required_future_validation_policy"]
    assert validation["validate_captured_payload_same_sample_not_independently_resampled"]
    assert validation["validate_payload_sourced_from_gt_obs_or_logical_observable_or_dets_and_obs_slice"]
    assert validation["validate_payload_not_prediction_derived"]
    assert validation["validate_payload_not_score_derived"]
    assert validation["validate_target_values_json_safe_when_present"]
    assert validation["validate_same_sample_identity_metadata_when_payload_present"]
    assert validation["validate_source_provenance_metadata_when_payload_present"]
    assert validation["validate_unavailable_state_has_structured_reasons"]
    assert validation["validate_no_metric_fields_computed"]
    assert validation["validate_no_prediction_score_fields_repaired"]

    claims = metadata["closed_claims"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_unavailable_state_as_model_failure_claim"] is True
    assert claims["no_target_source_availability_as_model_correctness_claim"] is True
    assert claims["no_target_payload_capture_as_model_correctness_claim"] is True
    assert claims["no_target_materialization_as_model_correctness_claim"] is True
    assert claims["no_retry_success_as_model_correctness_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_checkpoint_performance_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_statistical_significance_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True
    assert all(value is True for value in claims.values())

    assert "write_supervised_batch_target_payload_capture_artifacts" not in dir(
        approval
    )
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("supervised batch target payload capture approval smoke ok")


if __name__ == "__main__":
    main()
