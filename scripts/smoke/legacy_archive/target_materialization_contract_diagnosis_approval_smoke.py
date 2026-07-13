"""Smoke checks for B140PSXDI target-materialization approval metadata."""

from __future__ import annotations

import sys
from pathlib import Path

from cascade_decoding.evaluation import (
    target_materialization_contract_diagnosis_approval as approval,
)


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    before_count = _artifact_count()
    metadata = approval.get_target_materialization_contract_diagnosis_approval_metadata()
    approval.validate_target_materialization_contract_diagnosis_approval_metadata(
        metadata
    )
    after_count = _artifact_count()
    assert before_count == after_count == 119

    assert metadata["approval_policy"] == approval.APPROVAL_POLICY
    assert metadata["selected_next_gate"] == (
        "target_materialization_contract_diagnosis_approval"
    )
    assert metadata["future_execution_gate_name"] == (
        "target-materialization-contract diagnosis execution"
    )
    assert metadata["future_execution_policy"].startswith("controlled_b141psxdi_")
    assert metadata["current_artifact_inventory"] == 119
    assert metadata["future_expected_artifact_inventory_increment"] == 3
    assert metadata["future_expected_artifact_inventory"] == 122

    generated = metadata["future_generated_artifact_paths"]
    assert generated == [
        "artifacts/per_sample_diagnostics/"
        "target_materialization_contract_diagnosis.json",
        "artifacts/tables/target_materialization_contract_diagnosis_table.csv",
        "artifacts/reports/target_materialization_contract_diagnosis_report.md",
    ]
    for path in generated:
        assert "target_materialization_contract_diagnosis" in path
        assert not (ROOT / path).exists()

    read_only_inputs = metadata["future_read_only_artifact_inputs"]
    for required in (
        "artifacts/per_sample_diagnostics/"
        "post_retry_target_binding_unavailable_diagnosis.json",
        "artifacts/per_sample_diagnostics/"
        "controlled_retry_after_target_binding_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/"
        "controlled_target_gt_obs_source_binding_repair.json",
        "artifacts/per_sample_diagnostics/controlled_post_retry_unavailable_diagnosis.json",
        "artifacts/per_sample_diagnostics/"
        "controlled_followup_retry_after_source_repair_records.jsonl",
    ):
        assert required in read_only_inputs

    static_sources = metadata["future_static_source_inputs"]
    assert static_sources == [
        "src/cascade_decoding/evaluation/"
        "post_retry_target_binding_unavailable_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py",
        "src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py",
    ]

    allowed = metadata["future_diagnosis_allowed_scope"]
    assert allowed["static_artifact_level_diagnosis"] is True
    assert allowed["inspect_target_materialization_contract"] is True
    assert allowed["inspect_same_sample_target_materialization_path"] is True
    assert allowed["inspect_target_candidate_value_production"] is True
    assert allowed["inspect_retry_output_schema"] is True
    assert allowed["inspect_unavailable_reason_propagation"] is True
    assert all(value is True for value in allowed.values())

    forbidden = metadata["future_forbidden_operations"]
    for key in (
        "diagnosis_execution_during_b140",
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
        "source_repair",
        "score_prediction_repair",
        "raw_tensor_export",
        "optional_debug_checkpoint_usage",
    ):
        assert forbidden[key] is False
    assert all(value is False for value in forbidden.values())

    schema = metadata["future_output_schema"]
    for key in (
        "target_value_state_from_b139",
        "gt_obs_value_state_from_b139",
        "b139_ruled_in_causes",
        "b139_ruled_out_causes",
        "b139_remaining_unknowns",
        "target_materialization_contract_status",
        "same_sample_target_materialization_path_status",
        "target_candidate_value_production_status",
        "retry_record_target_value_field_status",
        "retry_output_schema_binding_status",
        "unavailable_reason_propagation_status",
        "evidence_references",
        "ruled_in_causes",
        "ruled_out_causes",
        "remaining_unknowns",
        "recommended_next_gate",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
    ):
        assert key in schema
    assert schema["generated_artifact_inventory_delta"] == 3

    claims = metadata["closed_claims"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_unavailable_state_as_model_failure_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_checkpoint_performance_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_statistical_significance_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True
    assert all(value is True for value in claims.values())

    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("target materialization contract diagnosis approval smoke ok")


if __name__ == "__main__":
    main()
