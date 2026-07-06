"""Smoke for B170 persisted bounded prediction/score export."""

from __future__ import annotations

from cascade_decoding.evaluation import (
    bounded_prediction_score_export_persistence_after_validation_repair as b170,
)


def _dummy_record(index: int) -> dict[str, object]:
    case_id = f"dummy_case_{index}"
    score = 0.75
    return {
        "case_id": case_id,
        "same_sample_identity": {
            "case_id": case_id,
            "distance": 3,
            "physical_error_rate": 0.001,
            "seed": index,
            "shot_count_for_case": 1,
            "sample_index": index,
            "same_sample": True,
            "independent_resampling": "forbidden",
        },
        "target_payload_present": True,
        "target_payload_source": "existing_supervised_captured_payload_only",
        "target_source_provenance": {
            "source_path": "in_memory",
            "source_field_path": "StimSupervisedBatch.gt_obs",
            "source_is_prediction_derived": False,
            "source_is_score_derived": False,
        },
        "downstream_ready": True,
        "prediction_present": True,
        "score_present": True,
        "prediction_value": True,
        "score_value": score,
        "prediction_source": "dummy_persisted_bounded_prediction",
        "score_source": "dummy_persisted_bounded_score",
        "prediction_export_status": "EXPORTED",
        "score_export_status": "EXPORTED",
        "same_sample_identity_status": "PASS",
        "bounded_sample_count": 1,
        "inference_scope_status": "BOUNDED_MODEL_INFERENCE_ONLY",
        "checkpoint_scope_status": "READ_EXISTING_BOUNDED_CHECKPOINT_ONLY",
        "metric_computation_check": "PASS",
        "training_check": "PASS",
        "benchmark_check": "PASS",
        "raw_tensor_export_check": "PASS",
        "target_fabrication_check": "PASS",
        "prediction_target_derivation_check": "PASS",
        "score_target_derivation_check": "PASS",
        "remaining_blocker": None,
    }


def main() -> None:
    source_export_artifact = {
        "gate_id": "B164PSXTR",
        "status": "completed_bounded_prediction_score_export_execution",
        "current_head": "a800c7a80b0fdbabc7b16a7716b67de7636911ca",
        "source_head": "a800c7a80b0fdbabc7b16a7716b67de7636911ca",
        "input_target_consolidation_artifact": str(
            b170.INPUT_TARGET_CONSOLIDATION_ARTIFACT
        ),
        "execution_scope": "bounded_prediction_score_export_from_downstream_ready_target_records",
        "bounded_sample_count": 8,
        "prediction_score_export_count": 8,
        "blocked_count": 0,
        "remaining_blocker": None,
        "generated_artifact_paths": [],
        "artifact_inventory_before": 0,
        "artifact_inventory_after": 0,
        "artifact_inventory_delta": 0,
        "actual_metrics_computed": False,
        "metrics_not_computed_reason": "bounded_prediction_score_export_only",
        "actual_prediction_score_values_exported": True,
        "safety_checks": {
            "no_metric_computation": True,
            "no_training_retraining": True,
            "no_benchmark_timing_d7": True,
            "no_paper_comparison": True,
            "no_performance_claim": True,
            "no_prediction_derived_from_target": True,
            "no_score_derived_from_target": True,
            "no_target_value_invention": True,
            "no_target_modification": True,
            "no_independent_target_resampling": True,
            "no_raw_tensor_export": True,
            "no_docs_regeneration": True,
            "no_zip_regeneration": True,
            "no_evidence_zip": True,
        },
        "records": [_dummy_record(index) for index in range(8)],
    }
    artifact = b170.build_persisted_prediction_score_artifact(
        source_export_artifact
    )
    assert artifact["bounded_sample_count"] == 8
    assert artifact["persisted_prediction_score_count"] == 8
    assert artifact["blocked_count"] == 0
    assert artifact["remaining_blocker"] is None
    assert artifact["actual_metrics_computed"] is False
    assert all(record["prediction_present"] is True for record in artifact["records"])
    assert all(record["score_present"] is True for record in artifact["records"])
    assert all(record["prediction_value"] is not None for record in artifact["records"])
    assert all(record["score_value"] is not None for record in artifact["records"])

    print("bounded prediction score export persistence after validation repair smoke ok")


if __name__ == "__main__":
    main()
