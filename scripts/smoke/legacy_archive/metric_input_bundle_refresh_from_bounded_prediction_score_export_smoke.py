"""Smoke for B169 metric input bundle refresh from bounded prediction scores."""

from __future__ import annotations

from cascade_decoding.evaluation import (
    metric_input_bundle_refresh_from_bounded_prediction_score_export as b169,
)


def _dummy_target_record(index: int) -> dict[str, object]:
    case_id = f"dummy_case_{index}"
    identity = {
        "case_id": case_id,
        "distance": 3,
        "physical_error_rate": 0.001,
        "seed": index,
        "shot_count_for_case": 1,
        "sample_index": index,
        "same_sample": True,
        "independent_resampling": "forbidden",
    }
    return {
        "case_id": case_id,
        "same_sample_identity": identity,
        "target_payload_present": True,
        "target_payload_source": "existing_supervised_captured_payload_only",
        "target_source_provenance": {
            "source_path": "in_memory",
            "source_field_path": "StimSupervisedBatch.gt_obs",
            "source_is_prediction_derived": False,
            "source_is_score_derived": False,
        },
        "downstream_ready": True,
        "same_sample_identity_status": "PASS",
        "raw_tensor_export_check": "PASS",
    }


def _dummy_prediction_record(target_record: dict[str, object]) -> dict[str, object]:
    return {
        "case_id": target_record["case_id"],
        "same_sample_identity": target_record["same_sample_identity"],
        "prediction_present": True,
        "score_present": True,
        "prediction_value": True,
        "score_value": 0.75,
        "prediction_source": "persisted_bounded_prediction_score_export",
        "score_source": "persisted_bounded_prediction_score_export",
        "prediction_target_derivation_check": "PASS",
        "score_target_derivation_check": "PASS",
    }


def main() -> None:
    target_records = [_dummy_target_record(index) for index in range(8)]
    prediction_records = [
        _dummy_prediction_record(record) for record in target_records
    ]
    records = b169.build_metric_input_refresh_records(
        target_records,
        prediction_records,
    )
    assert len(records) == 8
    assert all(record["metric_inputs_ready"] is True for record in records)
    assert all(record["metric_ready_status"] == "READY" for record in records)
    assert all(record["metric_blocker"] is None for record in records)
    assert all(record["metric_computation_check"] == "PASS" for record in records)
    assert all(
        record["prediction_target_derivation_check"] == "PASS"
        for record in records
    )
    assert all(record["score_target_derivation_check"] == "PASS" for record in records)

    print("metric input bundle refresh from bounded prediction score export smoke ok")


if __name__ == "__main__":
    main()
