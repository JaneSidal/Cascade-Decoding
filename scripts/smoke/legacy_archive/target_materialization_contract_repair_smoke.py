"""Smoke checks for B142PSXTR target materialization contract repair."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import target_materialization_contract_repair as b142


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    for path in b142.GENERATED_ARTIFACT_PATHS:
        full_path = ROOT / path
        assert full_path.is_file()
        assert not full_path.is_symlink()

    artifact = json.loads((ROOT / b142.REPAIR_JSON_PATH).read_text(encoding="utf-8"))
    b142.validate_repair_artifact(artifact)
    assert artifact["schema_version"] == b142.SCHEMA_VERSION
    assert artifact["artifact_policy"] == b142.ARTIFACT_POLICY
    assert artifact["source_approval_policy"] == b142.SOURCE_APPROVAL_POLICY
    assert artifact["task_id"] == "B142PSXTR"
    assert artifact["modified_source_paths"] == [
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"
    ]
    assert artifact["allowed_target_source_fields"] == [
        "target_value_if_available",
        "gt_obs_if_available",
        "logical_observable_target_if_available",
        "dets_and_obs_observable_slice_if_available",
    ]
    assert artifact["generated_artifact_inventory_delta"] == 3
    assert artifact["generated_artifact_paths"] == [
        str(path) for path in b142.GENERATED_ARTIFACT_PATHS
    ]

    before = artifact["target_materialization_contract_status_before"]
    after = artifact["target_materialization_contract_status_after"]
    assert before["non_null_target_value_rejected_unconditionally"] is True
    assert after["non_null_target_value_rejected_unconditionally"] is False
    assert after["consistent_same_sample_target_value_accepted"] is True

    validation = artifact["validation_policy_after"]
    assert validation["reject_target_available_true_with_null_target_value"] is True
    assert validation["reject_target_available_false_with_non_null_target_value"] is True
    assert validation["reject_gt_obs_available_true_with_null_gt_obs"] is True
    assert validation["reject_gt_obs_available_false_with_non_null_gt_obs"] is True
    assert validation["reject_selected_target_field_whose_value_is_null"] is True
    assert validation["reject_target_value_derived_from_prediction"] is True
    assert validation["reject_target_value_derived_from_score"] is True
    assert validation["reject_invented_target_without_same_sample_evidence"] is True
    assert validation["accept_consistent_approved_same_sample_target_value"] is True

    source_text = (
        ROOT
        / "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"
    ).read_text(encoding="utf-8")
    assert "select_same_sample_target_materialization" in source_text
    assert "B137 target value must remain unavailable" not in source_text
    assert 'record["target_available"] is not False' not in source_text
    assert 'record["target_value_if_available"] is not None' not in source_text

    execution = artifact["execution_boundary_metadata"]
    for key in (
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
        "score_prediction_repair",
        "raw_tensor_export",
        "optional_debug_checkpoint_usage",
        "paper_comparison",
        "performance_claim",
    ):
        assert execution[key] is False

    claims = artifact["claim_boundaries"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_target_materialization_as_model_correctness_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True

    assert artifact["repair_execution_status"][
        "actual_target_values_materialized_in_current_inputs"
    ] is False
    assert artifact["target_value_materialization_policy"][
        "current_inputs_unavailable_reason"
    ] == "approved_same_sample_target_source_absent_in_current_inputs"

    b142.validate_target_materialization_contract_repair_generated_files()
    assert _artifact_count() == 122
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("target materialization contract repair smoke ok")


if __name__ == "__main__":
    main()
