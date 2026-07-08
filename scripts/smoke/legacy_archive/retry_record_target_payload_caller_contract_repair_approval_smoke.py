"""Smoke checks for B151 retry-record target payload caller repair approval."""

from __future__ import annotations

import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    retry_record_target_payload_caller_contract_repair_approval as approval,
)


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    before_count = _artifact_count()
    metadata = (
        approval.get_retry_record_target_payload_caller_contract_repair_approval_metadata()
    )
    approval.validate_retry_record_target_payload_caller_contract_repair_approval_metadata(
        metadata
    )
    after_count = _artifact_count()
    assert before_count == after_count == 135

    assert metadata["approval_policy"] == approval.APPROVAL_POLICY
    assert metadata["selected_next_gate"] == (
        "retry_record_target_payload_caller_contract_repair_approval"
    )
    assert metadata["future_execution_gate_name"] == (
        "retry-record target payload caller contract repair execution"
    )
    assert metadata[
        "retry_record_target_payload_caller_contract_repair_approved_for_future_gate"
    ] is True
    assert metadata["model_inference_still_forbidden"] is True
    assert metadata["metric_computation_still_forbidden"] is True
    assert metadata["score_prediction_repair_still_forbidden"] is True
    assert metadata["current_artifact_inventory"] == 135
    assert metadata["future_expected_artifact_inventory_increment"] == 3
    assert metadata["future_expected_artifact_inventory"] == 138

    read_only_inputs = metadata["future_read_only_artifact_inputs"]
    for required in (
        "artifacts/per_sample_diagnostics/supervised_batch_target_payload_capture.json",
        "artifacts/per_sample_diagnostics/retry_after_target_source_input_contract_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/retry_record_target_source_input_contract_repair.json",
        "artifacts/per_sample_diagnostics/same_sample_target_source_path.json",
        "artifacts/per_sample_diagnostics/target_materialization_contract_repair.json",
    ):
        assert required in read_only_inputs
        assert (ROOT / required).is_file()

    static_inputs = metadata["future_static_metadata_inputs"]
    for required in (
        "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture_approval.py",
        "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair_approval.py",
        "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair_approval.py",
        "src/cascade_decoding/evaluation/same_sample_target_source_path_approval.py",
        "src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py",
    ):
        assert required in static_inputs
        assert (ROOT / required).is_file()

    inspection_scope = metadata["future_source_inspection_scope"]
    for required in (
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py",
        "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py",
        "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py",
        "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py",
    ):
        assert required in inspection_scope
        assert (ROOT / required).is_file()

    modification_scope = metadata["future_source_modification_scope"]
    for required in (
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py",
        "src/cascade_decoding/evaluation/retry_after_target_source_input_contract_repair.py",
        "src/cascade_decoding/evaluation/retry_record_target_source_input_contract_repair.py",
        "src/cascade_decoding/evaluation/supervised_batch_target_payload_capture.py",
    ):
        assert required in modification_scope

    generated = metadata["future_generated_artifact_paths"]
    assert generated == [
        "artifacts/per_sample_diagnostics/retry_record_target_payload_caller_contract_repair.json",
        "artifacts/tables/retry_record_target_payload_caller_contract_repair_table.csv",
        "artifacts/reports/retry_record_target_payload_caller_contract_repair_report.md",
    ]
    for path in generated:
        assert not (ROOT / path).exists()

    allowed = metadata["future_allowed_repair_scope"]
    assert allowed["inspect_controlled_retry_caller_path"]
    assert allowed["identify_retry_record_builder_call_sites"]
    assert allowed["identify_supervised_batch_target_payload_capture_entrypoint"]
    assert allowed["add_bounded_caller_argument_payload_path"]
    assert allowed["pass_json_safe_target_payloads_to_b146_repaired_input_contract"]
    assert allowed["preserve_same_sample_identity_metadata"]
    assert allowed["preserve_target_source_provenance_metadata"]
    assert allowed["preserve_structured_unavailable_reasons"]
    assert all(value is True for value in allowed.values())

    forbidden = metadata["future_forbidden_operations"]
    for key in (
        "execution_during_b151",
        "caller_contract_repair_during_b151",
        "capture_during_b151",
        "retry_execution",
        "export_materialization",
        "invent_target_values",
        "derive_target_from_prediction",
        "derive_target_from_model_scores",
        "independent_target_resampling",
        "break_same_sample_identity",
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
    ):
        assert forbidden[key] is False
    assert all(value is False for value in forbidden.values())

    schema = metadata["future_output_schema"]
    for key in (
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "repair_execution_status",
        "inspected_source_paths",
        "modified_source_paths",
        "caller_contract_status_before",
        "caller_contract_status_after",
        "retry_record_builder_call_site_status",
        "supervised_batch_payload_capture_compatibility",
        "target_payload_route_status",
        "same_sample_identity_route_status",
        "target_source_provenance_route_status",
        "retry_record_input_contract_compatibility",
        "validation_policy_before",
        "validation_policy_after",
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
    assert validation["validate_caller_payload_same_sample_not_independently_resampled"]
    assert validation[
        "validate_payload_sourced_from_supervised_batch_gt_obs_or_logical_observable_or_dets_and_obs_slice"
    ]
    assert validation["validate_payload_not_prediction_derived"]
    assert validation["validate_payload_not_score_derived"]
    assert validation["validate_payload_values_json_safe_when_present"]
    assert validation[
        "validate_same_sample_identity_metadata_propagated_when_payload_present"
    ]
    assert validation[
        "validate_source_provenance_metadata_propagated_when_payload_present"
    ]
    assert validation[
        "validate_retry_record_builder_receives_payload_through_repaired_input_contract"
    ]
    assert validation["validate_unavailable_state_has_structured_reasons"]
    assert validation["validate_no_metric_fields_computed"]
    assert validation["validate_no_prediction_score_fields_repaired"]

    claims = metadata["closed_claims"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_unavailable_state_as_model_failure_claim"] is True
    assert claims["no_target_payload_capture_as_model_correctness_claim"] is True
    assert claims["no_target_materialization_as_model_correctness_claim"] is True
    assert claims["no_retry_success_as_model_correctness_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_checkpoint_performance_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_paper_reproduction_claim"] is True
    assert claims["no_repository_performance_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_statistical_significance_claim"] is True
    assert claims["no_speedup_latency_throughput_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True
    assert all(value is True for value in claims.values())

    assert "execute" not in dir(approval)
    assert "write" not in dir(approval)
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("retry record target payload caller contract repair approval smoke ok")


if __name__ == "__main__":
    main()
