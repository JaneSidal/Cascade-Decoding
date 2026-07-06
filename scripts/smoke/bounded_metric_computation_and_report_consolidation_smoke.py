"""Smoke for B172 bounded metric computation and report consolidation."""

from __future__ import annotations

from cascade_decoding.evaluation import (
    bounded_metric_computation_and_report_consolidation as b172,
)


def _identity(index: int) -> dict[str, object]:
    return {
        "case_id": f"dummy_case_{index}",
        "distance": 3,
        "physical_error_rate": 0.001,
        "seed": index,
        "shot_count_for_case": 1,
        "sample_index": index,
        "same_sample": True,
        "independent_resampling": "forbidden",
    }


def _metric_record(index: int, prediction: bool) -> dict[str, object]:
    case_id = f"dummy_case_{index}"
    return {
        "case_id": case_id,
        "same_sample_identity": _identity(index),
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
        "prediction_value": prediction,
        "score_value": 0.75 if prediction else 0.25,
        "prediction_source": "in_memory",
        "score_source": "in_memory",
        "target_input_status": "AVAILABLE",
        "prediction_input_status": "AVAILABLE",
        "score_input_status": "AVAILABLE",
        "same_sample_identity_status": "PASS",
        "metric_input_bundle_refresh_status": "REFRESHED",
        "metric_inputs_ready": True,
        "metric_ready_status": "READY",
        "metric_blocker": None,
        "metric_computation_check": "PASS",
        "training_check": "PASS",
        "benchmark_check": "PASS",
        "raw_tensor_export_check": "PASS",
        "prediction_target_derivation_check": "PASS",
        "score_target_derivation_check": "PASS",
    }


def _target_record(index: int, target: int) -> dict[str, object]:
    case_id = f"dummy_case_{index}"
    return {
        "case_id": case_id,
        "same_sample_identity": _identity(index),
        "target_payload_present": True,
        "target_payload_source": "existing_supervised_captured_payload_only",
        "target_payload_value": [target],
        "target_source_provenance": {
            "source_path": "in_memory",
            "source_field_path": "StimSupervisedBatch.gt_obs",
            "source_is_prediction_derived": False,
            "source_is_score_derived": False,
        },
        "materialization_status": "MATERIALIZED",
        "same_sample_identity_status": "PASS",
    }


def main() -> None:
    targets = [0, 1, 0, 1, 0, 1, 0, 1]
    predictions = [False, False, False, True, False, False, False, True]
    metric_bundle = {
        "metric_ready_count": 8,
        "records": [
            _metric_record(index, prediction)
            for index, prediction in enumerate(predictions)
        ],
    }
    target_payload = {
        "records": [
            _target_record(index, target) for index, target in enumerate(targets)
        ],
    }
    artifact = b172.build_bounded_metric_artifact(metric_bundle, target_payload)
    assert artifact["total_record_count"] == 8
    assert artifact["metric_computed_count"] == 8
    assert artifact["metric_blocked_count"] == 0
    assert artifact["correct_count"] == 6
    assert artifact["incorrect_count"] == 2
    assert artifact["error_count"] == 2
    assert artifact["accuracy"] == 0.75
    assert artifact["error_rate"] == 0.25
    assert artifact["binary_metric_status"] == "COMPUTED"
    assert artifact["confusion_counts"] == {"tp": 2, "tn": 4, "fp": 0, "fn": 2}
    assert artifact["precision"] == 1.0
    assert artifact["recall"] == 0.5
    assert artifact["f1"] == 2 / 3
    assert artifact["balanced_accuracy"] == 0.75

    print("bounded metric computation and report consolidation smoke ok")


if __name__ == "__main__":
    main()
