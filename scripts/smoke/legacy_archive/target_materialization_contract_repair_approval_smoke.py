"""Smoke checks for B141PSXTR target materialization repair approval."""

from __future__ import annotations

import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    target_materialization_contract_repair_approval as approval,
)


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    before_count = _artifact_count()
    metadata = approval.get_target_materialization_contract_repair_approval_metadata()
    approval.validate_target_materialization_contract_repair_approval_metadata(metadata)
    after_count = _artifact_count()
    assert before_count == after_count == 119

    assert metadata["approval_policy"] == approval.APPROVAL_POLICY
    assert metadata["selected_next_gate"] == (
        "target_materialization_contract_repair_approval"
    )
    assert metadata["future_execution_gate_name"] == (
        "target-materialization-contract repair execution"
    )
    assert metadata["target_value_materialization_restriction_lifted_for_future_repair"]
    assert metadata["model_inference_still_forbidden"] is True
    assert metadata["metric_computation_still_forbidden"] is True
    assert metadata["score_prediction_repair_still_forbidden"] is True
    assert metadata["current_artifact_inventory"] == 119
    assert metadata["future_expected_artifact_inventory_increment"] == 3
    assert metadata["future_expected_artifact_inventory"] == 122

    generated = metadata["future_generated_artifact_paths"]
    assert generated == [
        "artifacts/per_sample_diagnostics/target_materialization_contract_repair.json",
        "artifacts/tables/target_materialization_contract_repair_table.csv",
        "artifacts/reports/target_materialization_contract_repair_report.md",
    ]
    for path in generated:
        assert "target_materialization_contract_repair" in path
        assert not (ROOT / path).exists()

    read_only_inputs = metadata["future_read_only_artifact_inputs"]
    for required in (
        "artifacts/per_sample_diagnostics/"
        "post_retry_target_binding_unavailable_diagnosis.json",
        "artifacts/per_sample_diagnostics/"
        "controlled_retry_after_target_binding_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/"
        "controlled_target_gt_obs_source_binding_repair.json",
    ):
        assert required in read_only_inputs

    static_sources = metadata["future_static_source_inputs"]
    assert static_sources == [
        "src/cascade_decoding/evaluation/"
        "target_materialization_contract_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/"
        "post_retry_target_binding_unavailable_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py",
        "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
    ]

    allowed = metadata["future_allowed_repair_scope"]
    assert allowed["locate_approved_same_sample_target_gt_obs_source"] is True
    assert allowed["store_json_safe_target_value_if_available"] is True
    assert allowed["store_json_safe_gt_obs_if_available"] is True
    assert allowed["set_target_available_true_only_when_same_sample_value_present"]
    assert allowed["preserve_structured_unavailable_reasons_when_value_absent"]
    assert all(value is True for value in allowed.values())

    forbidden = metadata["future_forbidden_operations"]
    for key in (
        "repair_execution_during_b141",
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
    assert validation["reject_target_available_true_with_null_target_value"] is True
    assert validation["reject_target_available_false_with_non_null_target_value"] is True
    assert validation["reject_gt_obs_available_true_with_null_gt_obs"] is True
    assert validation["reject_selected_target_field_whose_value_is_null"] is True
    assert validation["reject_target_value_derived_from_prediction"] is True
    assert validation["reject_target_value_derived_from_score"] is True
    assert validation["reject_invented_target_without_same_sample_evidence"] is True

    schema = metadata["future_output_schema"]
    for key in (
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "repair_execution_status",
        "modified_source_paths",
        "target_materialization_contract_status_before",
        "target_materialization_contract_status_after",
        "same_sample_target_source_policy",
        "allowed_target_source_fields",
        "target_value_materialization_policy",
        "gt_obs_value_materialization_policy",
        "validation_policy_before",
        "validation_policy_after",
        "unavailable_reason_policy",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
    ):
        assert key in schema
    assert schema["generated_artifact_inventory_delta"] == 3

    claims = metadata["closed_claims"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_unavailable_state_as_model_failure_claim"] is True
    assert claims["no_target_materialization_as_model_correctness_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_checkpoint_performance_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True
    assert all(value is True for value in claims.values())

    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("target materialization contract repair approval smoke ok")


if __name__ == "__main__":
    main()
