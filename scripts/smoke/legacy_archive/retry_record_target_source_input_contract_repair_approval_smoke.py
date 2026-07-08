"""Smoke checks for B145PSXTA retry-record target-source approval."""

from __future__ import annotations

import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    retry_record_target_source_input_contract_repair_approval as approval,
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
        approval.get_retry_record_target_source_input_contract_repair_approval_metadata()
    )
    approval.validate_retry_record_target_source_input_contract_repair_approval_metadata(
        metadata
    )
    after_count = _artifact_count()
    assert before_count == after_count == 125

    assert metadata["approval_policy"] == approval.APPROVAL_POLICY
    assert metadata["selected_next_gate"] == (
        "retry_record_target_source_input_contract_repair_approval"
    )
    assert metadata["future_execution_gate_name"] == (
        "retry-record target-source input contract repair execution"
    )
    assert metadata["retry_record_target_source_input_contract_repair_approved_for_future_gate"]
    assert metadata["model_inference_still_forbidden"] is True
    assert metadata["metric_computation_still_forbidden"] is True
    assert metadata["score_prediction_repair_still_forbidden"] is True
    assert metadata["current_artifact_inventory"] == 125
    assert metadata["future_expected_artifact_inventory_increment"] == 3
    assert metadata["future_expected_artifact_inventory"] == 128

    read_only_inputs = metadata["future_read_only_artifact_inputs"]
    for required in (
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
        "src/cascade_decoding/evaluation/same_sample_target_source_path_approval.py",
        "src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py",
        "src/cascade_decoding/evaluation/target_materialization_contract_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py",
        "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
    ):
        assert required in static_inputs
        assert (ROOT / required).is_file()

    source_scope = metadata["future_source_modification_scope"]
    assert (
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"
        in source_scope
    )
    assert (
        "src/cascade_decoding/evaluation/target_materialization_contract_repair.py"
        in source_scope
    )

    generated = metadata["future_generated_artifact_paths"]
    assert generated == [
        "artifacts/per_sample_diagnostics/retry_record_target_source_input_contract_repair.json",
        "artifacts/tables/retry_record_target_source_input_contract_repair_table.csv",
        "artifacts/reports/retry_record_target_source_input_contract_repair_report.md",
    ]
    for path in generated:
        assert not (ROOT / path).exists()

    allowed = metadata["future_allowed_scope"]
    assert allowed["modify_controlled_retry_record_input_contracts"] is True
    assert allowed["add_structured_target_source_input_payload"] is True
    assert allowed["accept_gt_obs_if_available"] is True
    assert allowed["accept_same_sample_identity_metadata"] is True
    assert allowed["connect_b144_static_target_source_path_to_retry_record_builder"]
    assert allowed["preserve_structured_unavailable_reasons_when_values_absent"]
    assert all(value is True for value in allowed.values())

    forbidden = metadata["future_forbidden_operations"]
    for key in (
        "execution_during_b145",
        "repair_execution",
        "invent_target_values",
        "derive_target_from_prediction",
        "derive_target_from_model_scores",
        "retry_execution",
        "export_materialization",
        "per_sample_export",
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

    validation = metadata["required_future_validation_policy"]
    assert validation["validate_target_source_payload_same_sample_not_independently_resampled"]
    assert validation["validate_target_source_payload_not_prediction_derived"]
    assert validation["validate_target_source_payload_not_score_derived"]
    assert validation["validate_target_values_json_safe_when_present"]
    assert validation["validate_target_available_matches_target_value"]
    assert validation["validate_gt_obs_available_matches_gt_obs_value"]
    assert validation["validate_selected_target_field_non_null_when_target_available"]
    assert validation["validate_selected_target_field_null_when_target_available_false"]
    assert validation["validate_unavailable_state_has_structured_reasons"]
    assert validation["validate_source_provenance_recorded_when_target_value_provided"]

    schema = metadata["future_output_schema"]
    for key in (
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "repair_execution_status",
        "modified_source_paths",
        "input_contract_status_before",
        "input_contract_status_after",
        "record_builder_target_input_fields",
        "same_sample_target_source_policy",
        "target_source_provenance_policy",
        "target_value_materialization_policy",
        "gt_obs_value_materialization_policy",
        "selected_target_field_policy",
        "unavailable_reason_policy",
        "validation_policy_before",
        "validation_policy_after",
        "forbidden_actions_preserved",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "recommended_next_gate",
    ):
        assert key in schema
    assert schema["generated_artifact_inventory_delta"] == 3
    assert schema["recommended_next_gate"] == "retry_after_input_contract_repair_approval"

    post_repair = metadata["future_post_repair_expected_state"]
    assert post_repair["structural_repair_allowed_when_values_absent"] is True
    assert post_repair["target_values_must_not_be_fabricated"] is True
    assert post_repair[
        "recommend_bounded_retry_after_input_contract_repair_when_values_still_absent"
    ] is True

    claims = metadata["closed_claims"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_unavailable_state_as_model_failure_claim"] is True
    assert claims["no_target_source_availability_as_model_correctness_claim"] is True
    assert claims["no_target_materialization_as_model_correctness_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_checkpoint_performance_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_statistical_significance_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True
    assert all(value is True for value in claims.values())

    assert (
        "write_retry_record_target_source_input_contract_repair_artifacts"
        not in dir(approval)
    )
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("retry record target source input contract repair approval smoke ok")


if __name__ == "__main__":
    main()
