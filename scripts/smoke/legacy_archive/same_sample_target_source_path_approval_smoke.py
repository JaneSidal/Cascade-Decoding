"""Smoke checks for B143PSXTA same-sample target source path approval."""

from __future__ import annotations

import sys
from pathlib import Path

from cascade_decoding.evaluation import same_sample_target_source_path_approval as approval


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    before_count = _artifact_count()
    metadata = approval.get_same_sample_target_source_path_approval_metadata()
    approval.validate_same_sample_target_source_path_approval_metadata(metadata)
    after_count = _artifact_count()
    assert before_count == after_count == 122

    assert metadata["approval_policy"] == approval.APPROVAL_POLICY
    assert metadata["selected_next_gate"] == "same_sample_target_source_path_approval"
    assert metadata["future_execution_gate_name"] == (
        "same-sample target source path repair/execution"
    )
    assert metadata["same_sample_target_source_path_opening_approved_for_future_gate"]
    assert metadata["model_inference_still_forbidden"] is True
    assert metadata["metric_computation_still_forbidden"] is True
    assert metadata["score_prediction_repair_still_forbidden"] is True
    assert metadata["current_artifact_inventory"] == 122
    assert metadata["future_expected_artifact_inventory_increment"] == 3
    assert metadata["future_expected_artifact_inventory"] == 125

    read_only_inputs = metadata["future_read_only_artifact_inputs"]
    for required in (
        "artifacts/per_sample_diagnostics/target_materialization_contract_repair.json",
        "artifacts/per_sample_diagnostics/post_retry_target_binding_unavailable_diagnosis.json",
        "artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json",
    ):
        assert required in read_only_inputs
        assert (ROOT / required).is_file()

    static_inputs = metadata["future_static_metadata_inputs"]
    for required in (
        "src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py",
        "src/cascade_decoding/evaluation/target_materialization_contract_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py",
        "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
    ):
        assert required in static_inputs
        assert (ROOT / required).is_file()

    scope = metadata["future_source_inspection_scope"]
    assert "code that creates dets_and_obs" in scope
    assert "code that slices gt_obs or logical observables" in scope
    assert "controlled retry/evaluation record builders" in scope
    assert "target materialization contract repair code" in scope

    generated = metadata["future_generated_artifact_paths"]
    assert generated == [
        "artifacts/per_sample_diagnostics/same_sample_target_source_path.json",
        "artifacts/tables/same_sample_target_source_path_table.csv",
        "artifacts/reports/same_sample_target_source_path_report.md",
    ]
    for path in generated:
        assert not (ROOT / path).exists()

    allowed = metadata["future_allowed_scope"]
    assert allowed["statically_identify_canonical_same_sample_target_source"] is True
    assert allowed["add_bounded_source_path_into_controlled_retry_records"] is True
    assert allowed["pass_json_safe_same_sample_target_values_into_record_builders"]
    assert allowed["preserve_target_available_gt_obs_available_consistency"]
    assert all(value is True for value in allowed.values())

    forbidden = metadata["future_forbidden_operations"]
    for key in (
        "execution_during_b143",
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
    assert validation["validate_target_source_same_sample_not_independently_resampled"]
    assert validation["validate_target_source_not_prediction_derived"]
    assert validation["validate_target_source_not_score_derived"]
    assert validation["validate_target_values_json_safe_when_present"]
    assert validation["validate_target_available_matches_target_value"]
    assert validation["validate_gt_obs_available_matches_gt_obs_value"]
    assert validation["validate_selected_target_field_non_null_when_target_available"]
    assert validation["validate_unavailable_state_has_structured_reasons"]

    schema = metadata["future_output_schema"]
    for key in (
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "execution_status",
        "inspected_source_paths",
        "canonical_target_source_status",
        "dets_and_obs_source_status",
        "num_obs_source_status",
        "gt_obs_slice_status",
        "logical_observable_target_source_status",
        "same_sample_identity_policy",
        "source_to_record_path_status",
        "record_builder_input_contract_status",
        "target_value_materialization_readiness",
        "unavailable_reason_policy",
        "evidence_references",
        "modified_source_paths_if_any",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "recommended_next_gate",
    ):
        assert key in schema
    assert schema["generated_artifact_inventory_delta"] == 3

    claims = metadata["closed_claims"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_unavailable_state_as_model_failure_claim"] is True
    assert claims["no_target_source_availability_as_model_correctness_claim"] is True
    assert claims["no_target_materialization_as_model_correctness_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_checkpoint_performance_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True
    assert all(value is True for value in claims.values())

    assert "write_same_sample_target_source_path_artifacts" not in dir(approval)
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("same sample target source path approval smoke ok")


if __name__ == "__main__":
    main()
