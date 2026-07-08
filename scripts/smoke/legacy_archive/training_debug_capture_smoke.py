"""Smoke check for pure-Python training/debug capture helpers."""

from __future__ import annotations

import sys


_OPTIONAL_HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
)


def main() -> int:
    for name in _OPTIONAL_HEAVY_MODULES:
        sys.modules.pop(name, None)

    from cascade_decoding.evaluation.training_debug_capture import (
        STATUS_LABELS,
        THRESHOLD_GRID,
        b95ti_artifact_schema_records,
        calibration_readiness_record,
        confidence_readiness_record,
        missing_input_record,
        score_target_capture_readiness_record,
        training_history_availability_record,
    )

    assert STATUS_LABELS == (
        "available",
        "unavailable",
        "not_applicable",
        "unsupported",
        "invalid_input",
        "not_executed",
    )
    assert THRESHOLD_GRID == tuple(round(value / 100, 2) for value in range(5, 100, 5))

    missing = missing_input_record("train_loss_per_epoch", "unavailable", "absent in smoke")
    assert missing == {
        "field": "train_loss_per_epoch",
        "status": "unavailable",
        "reason": "absent in smoke",
    }

    history = training_history_availability_record(status="unavailable", reason="no logs in smoke")
    assert history["training_history_availability_flags"]["train_loss_per_epoch"] == "unavailable"
    assert history["train_loss_per_epoch"] is None
    assert history["missing_training_history_inputs"]

    case = {
        "case_id": "smoke_d3",
        "distance": 3,
        "rounds": 3,
        "physical_error_rate": 0.001,
        "shots": 1000,
        "seed": 0,
    }
    score = score_target_capture_readiness_record(case=case, status="unavailable", reason="no scores")
    assert score["case_key"] == "smoke_d3"
    assert score["target"] is None
    assert score["score_target_capture_availability_flags"]["probability_if_available"] == "unavailable"

    calibration = calibration_readiness_record(0, 0, "no probability or target records")
    assert calibration["ece_ready"] is False
    assert calibration["brier_ready"] is False
    assert calibration["missing_calibration_inputs"]

    confidence = confidence_readiness_record(0, "no confidence records")
    assert confidence["confidence_score_if_available"] is None
    assert len(confidence["confidence_cutoff_grid"]) == 19

    schemas = b95ti_artifact_schema_records(("artifacts/example.json",))
    assert schemas == [
        {
            "artifact_path": "artifacts/example.json",
            "status": "available",
            "schema_policy": "controlled_b95ti_repository_internal_descriptive_only_no_claim",
        }
    ]

    assert not any(name in sys.modules for name in _OPTIONAL_HEAVY_MODULES)
    print("training_debug_capture_smoke PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
