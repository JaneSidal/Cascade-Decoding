"""Smoke for B153 retry-after target payload direct source repair."""

from __future__ import annotations

import sys
from typing import Any

import cascade_decoding.evaluation.controlled_retry_after_target_binding_repair as b137


def _source_records() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for index in range(b137.SOURCE_RETRY_AFTER_REPAIR_JSONL_RECORD_COUNT):
        records.append(
            {
                "case_id": f"dummy_case_{index}",
                "distance": 3,
                "physical_error_rate": 0.001,
                "seed": index,
                "shot_count_for_case": 1,
                "missing_target_reason_if_unavailable": {
                    "reason_code": "dummy_source_record_has_no_inline_target",
                    "field": "target_value_if_available",
                    "detail": "The in-memory source record relies on caller payload.",
                },
            }
        )
    return records


def _payload_for(record: dict[str, Any]) -> dict[str, Any]:
    value = [int(record["seed"]) % 2]
    return {
        "target_value_if_available": value,
        "gt_obs_if_available": value,
        "logical_observable_target_if_available": value,
        "dets_and_obs_observable_slice_if_available": value,
        "selected_target_field_if_available": "gt_obs_if_available",
        "target_available": True,
        "gt_obs_available": True,
        "target_source_provenance": {
            "source_path": "in_memory_smoke_supervised_batch",
            "source_field_path": "StimSupervisedBatch.gt_obs",
            "source_expression": "dets_and_obs[..., -num_obs:]",
            "source_is_prediction_derived": False,
            "source_is_score_derived": False,
        },
        "same_sample_identity": {
            "case_id": record["case_id"],
            "distance": record["distance"],
            "physical_error_rate": record["physical_error_rate"],
            "seed": record["seed"],
            "shot_count_for_case": record["shot_count_for_case"],
            "sample_index": 0,
            "same_sample": True,
            "independent_resampling": "forbidden",
        },
        "unavailable_reason_if_no_value": None,
    }


def main() -> None:
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules

    source_records = _source_records()
    payloads_by_case_id = {
        str(record["case_id"]): _payload_for(record) for record in source_records
    }

    original_loader = b137.load_and_validate_read_only_inputs
    try:
        b137.load_and_validate_read_only_inputs = lambda: {
            "target_binding_repair": {
                "target_source_candidate_priority": {
                    "ordered_candidate_fields": [
                        "target_value_if_available",
                        "gt_obs_if_available",
                        "logical_observable_target_if_available",
                    ],
                },
            },
            "retry_after_repair_records": source_records,
            "retry_after_repair_summary": {},
            "post_retry_diagnosis": {},
        }
        outputs = b137.build_retry_after_target_binding_repair_outputs(
            target_payloads_by_case_id=payloads_by_case_id,
        )
    finally:
        b137.load_and_validate_read_only_inputs = original_loader

    records = outputs["records"]
    assert len(records) == len(source_records)
    for record in records:
        payload = payloads_by_case_id[str(record["case_id"])]
        assert record["target_available"] is True
        assert record["gt_obs_available"] is True
        assert record["target_value_if_available"] == payload["target_value_if_available"]
        assert record["gt_obs_if_available"] == payload["gt_obs_if_available"]
        assert record["target_source_payload_if_available"] is payload
        assert record["same_sample_identity"] is payload["same_sample_identity"]
        assert record["target_source_provenance"] is payload["target_source_provenance"]
        assert record["same_sample_identity"]["same_sample"] is True
        assert record["same_sample_identity"]["independent_resampling"] == "forbidden"
        assert (
            record["target_source_provenance"]["source_is_prediction_derived"]
            is False
        )
        assert record["target_source_provenance"]["source_is_score_derived"] is False
        assert record["model_score_available"] is False
        assert record["prediction_available"] is False

    table_rows = [line.split(",") for line in outputs["table"].splitlines()[1:]]
    assert all(row[8] == "false" for row in table_rows)
    assert all(row[9] == "false" for row in table_rows)
    assert "prediction" in outputs["report"]
    for module_name in ("torch", "stim", "pymatching"):
        assert module_name not in sys.modules
    print("retry after target payload direct source repair smoke ok")


if __name__ == "__main__":
    main()
