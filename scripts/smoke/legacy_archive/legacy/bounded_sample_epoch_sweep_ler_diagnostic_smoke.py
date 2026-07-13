"""Smoke for B175 bounded sample/epoch sweep plus selected LER diagnostic."""

from __future__ import annotations

import json
import math
from pathlib import Path

from cascade_decoding.evaluation.legacy import bounded_sample_epoch_sweep_ler_diagnostic as b175


def _assert_probability(value: object, key: str) -> None:
    assert isinstance(value, (int, float)), f"{key} must be numeric"
    assert 0.0 <= float(value) <= 1.0, f"{key} must be in [0, 1]"


def _validate_training(training: dict[str, object]) -> None:
    b175.validate_training_artifact(training)
    assert training["gate"] == "B175PSXTR"
    assert training["claim_scope"] == "diagnostic only"
    assert training["paper_level_claim"] is False
    assert training["benchmark_claim"] is False
    assert training["baseline_comparison_claim"] is False
    assert training["general_ler_claim"] is False
    assert training["distances"] == [3, 5]

    per_distance = training["per_distance"]
    assert isinstance(per_distance, dict)
    for distance_key in ("d3", "d5"):
        distance_result = per_distance[distance_key]
        per_config = distance_result["per_config"]
        assert set(per_config) == {"A", "B", "C"}
        for config_id, expected_epochs in (("A", 5), ("B", 10), ("C", 20)):
            result = per_config[config_id]
            assert Path(result["checkpoint_path"]).is_file()
            epochs = result["epochs"]
            assert len(epochs) == expected_epochs
            for row in epochs:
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

    selected = training["selected_checkpoint_per_distance"]
    assert set(selected) == {"d3", "d5"}
    for row in selected.values():
        assert row["config_id"] in {"A", "B", "C"}
        assert Path(row["checkpoint_path"]).is_file()
        metrics = row["selection_metrics"]
        _assert_probability(metrics["validation_balanced_accuracy"], "validation_balanced_accuracy")
        _assert_probability(metrics["positive_f1"], "positive_f1")
        assert math.isfinite(float(metrics["validation_loss"]))


def _validate_ler(ler: dict[str, object]) -> None:
    b175.validate_ler_artifact(ler)
    assert ler["gate"] == "B175PSXTR"
    assert ler["claim_scope"] == "diagnostic only"
    assert ler["paper_level_claim"] is False
    assert ler["benchmark_claim"] is False
    assert ler["baseline_comparison_claim"] is False
    assert ler["general_ler_claim"] is False
    assert ler["sample_count"] == 100

    per_distance = ler["per_distance"]
    assert isinstance(per_distance, dict)
    assert set(per_distance) == {"d3", "d5"}
    for row in per_distance.values():
        assert row["sample_count"] == 100
        assert row["success_count"] + row["failure_count"] == row["sample_count"]
        _assert_probability(row["observed_failure_rate"], "observed_failure_rate")
        lower = row["wilson_95_ci"]["lower"]
        upper = row["wilson_95_ci"]["upper"]
        assert 0.0 <= lower <= row["observed_failure_rate"] <= upper <= 1.0
        assert Path(row["selected_checkpoint_source"]).is_file()


def main() -> None:
    root = Path.cwd()
    generated = b175.run_bounded_sample_epoch_sweep_ler_diagnostic()

    for path in b175.GENERATED_ARTIFACT_PATHS:
        assert (root / path).is_file(), str(path)

    training = json.loads((root / b175.TRAINING_JSON_PATH).read_text(encoding="utf-8"))
    ler = json.loads((root / b175.LER_JSON_PATH).read_text(encoding="utf-8"))
    _validate_training(training)
    _validate_ler(ler)
    assert generated["training"]["schema_version"] == training["schema_version"]
    assert generated["ler"]["schema_version"] == ler["schema_version"]

    print("bounded sample epoch sweep ler diagnostic smoke ok")


if __name__ == "__main__":
    main()
