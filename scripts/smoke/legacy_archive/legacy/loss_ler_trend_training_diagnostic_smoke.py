"""Smoke for B177 loss and LER trend training diagnostic."""

from __future__ import annotations

import json
import math
from pathlib import Path

from cascade_decoding.evaluation.legacy import loss_ler_trend_training_diagnostic as b177


def _assert_probability(value: object, key: str) -> None:
    assert isinstance(value, (int, float)), f"{key} must be numeric"
    assert 0.0 <= float(value) <= 1.0, f"{key} must be in [0, 1]"


def _validate_training(training: dict[str, object]) -> None:
    b177.validate_training_artifact(training)
    assert training["gate"] == "B177PSXTR"
    assert training["claim_scope"] == "diagnostic only"
    assert training["paper_level_claim"] is False
    assert training["benchmark_claim"] is False
    assert training["baseline_comparison_claim"] is False
    assert training["general_ler_claim"] is False
    assert training["runtime_budget_status"] == "completed_bounded_config_g"
    assert training["distances"] == [3, 5]
    assert training["checkpoint_schedule"] == [10, 20, 40, 60, 80, 100]

    per_distance = training["per_distance"]
    assert isinstance(per_distance, dict)
    for distance_key in ("d3", "d5"):
        distance_result = per_distance[distance_key]
        per_config = distance_result["per_config"]
        assert set(per_config) == {"G"}
        result = per_config["G"]
        assert len(result["epochs"]) == 100
        assert [row["epoch"] for row in result["checkpoints"]] == [10, 20, 40, 60, 80, 100]
        for checkpoint in result["checkpoints"]:
            assert Path(checkpoint["checkpoint_path"]).is_file()
        for row in result["epochs"]:
            for loss_key in ("train_loss", "validation_loss"):
                assert isinstance(row[loss_key], (int, float))
                assert math.isfinite(float(row[loss_key]))
            for metric_key in (
                "train_accuracy",
                "validation_accuracy",
                "positive_precision",
                "positive_recall",
                "positive_f1",
                "balanced_accuracy",
            ):
                _assert_probability(row[metric_key], metric_key)
            for count_key in ("tp", "tn", "fp", "fn"):
                assert isinstance(row[count_key], int)
                assert row[count_key] >= 0


def _validate_ler(ler: dict[str, object]) -> None:
    b177.validate_ler_artifact(ler)
    assert ler["gate"] == "B177PSXTR"
    assert ler["claim_scope"] == "diagnostic only"
    assert ler["paper_level_claim"] is False
    assert ler["benchmark_claim"] is False
    assert ler["baseline_comparison_claim"] is False
    assert ler["general_ler_claim"] is False
    assert ler["ler_sample_count_per_checkpoint"] == 200

    per_distance = ler["per_distance"]
    assert isinstance(per_distance, dict)
    assert set(per_distance) == {"d3", "d5"}
    for distance_row in per_distance.values():
        rows = distance_row["checkpoint_ler"]
        assert [row["checkpoint_epoch"] for row in rows] == [10, 20, 40, 60, 80, 100]
        for row in rows:
            assert row["ler_sample_count"] == 200
            assert row["success_count"] + row["failure_count"] == row["ler_sample_count"]
            _assert_probability(row["observed_failure_rate"], "observed_failure_rate")
            lower = row["wilson_95_ci"]["lower"]
            upper = row["wilson_95_ci"]["upper"]
            assert 0.0 <= lower <= row["observed_failure_rate"] <= upper <= 1.0
            assert Path(row["checkpoint_source"]).is_file()
    comparison = ler["previous_gate_comparison"]
    assert set(comparison) == {"d3", "d5"}
    for row in comparison.values():
        _assert_probability(row["b176_observed_failure_rate"], "b176_observed_failure_rate")
        _assert_probability(row["b177_best_observed_failure_rate"], "b177_best_observed_failure_rate")
        assert row["observed_failure_rate_direction"] in {"improved", "regressed", "unchanged"}


def main() -> None:
    root = Path.cwd()
    generated = b177.run_loss_ler_trend_training_diagnostic()

    for path in b177.GENERATED_ARTIFACT_PATHS:
        assert (root / path).is_file(), str(path)

    training = json.loads((root / b177.TRAINING_JSON_PATH).read_text(encoding="utf-8"))
    ler = json.loads((root / b177.LER_JSON_PATH).read_text(encoding="utf-8"))
    _validate_training(training)
    _validate_ler(ler)
    assert generated["training"]["schema_version"] == training["schema_version"]
    assert generated["ler"]["schema_version"] == ler["schema_version"]

    print("loss ler trend training diagnostic smoke ok")


if __name__ == "__main__":
    main()
