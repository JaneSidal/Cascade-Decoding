"""Smoke for B174 bounded retraining diagnostic curve artifacts."""

from __future__ import annotations

import json
import math
from pathlib import Path

from cascade_decoding.evaluation.legacy import bounded_retraining_diagnostic_curves as b174


def _assert_metric_range(value: object, key: str) -> None:
    if value is None:
        return
    if not isinstance(value, (int, float)):
        raise AssertionError(f"{key} must be numeric")
    if not 0.0 <= float(value) <= 1.0:
        raise AssertionError(f"{key} must be in [0, 1]")


def _validate_epoch_records(artifact: dict[str, object]) -> None:
    per_distance = artifact["per_distance"]
    assert isinstance(per_distance, dict)
    for key in ("d3", "d5"):
        epochs = per_distance[key]["epochs"]
        if artifact["status"] != "completed_bounded_retraining_diagnostic_curves":
            assert epochs == []
            continue
        assert epochs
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
                _assert_metric_range(row[metric_key], metric_key)
            for count_key in ("tp", "tn", "fp", "fn"):
                assert isinstance(row[count_key], int)
                assert row[count_key] >= 0


def main() -> None:
    root = Path.cwd()
    generated = b174.run_bounded_retraining_diagnostic_curves()
    assert generated["status"] == "completed_bounded_retraining_diagnostic_curves"
    assert generated["actual_retraining_executed"] is True

    artifact_path = root / b174.JSON_PATH
    csv_path = root / b174.CSV_PATH
    report_path = root / b174.REPORT_PATH
    plot_paths = [
        root / b174.LOSS_PLOT_PATH,
        root / b174.ACCURACY_PLOT_PATH,
        root / b174.POSITIVE_PLOT_PATH,
        root / b174.BALANCED_PLOT_PATH,
    ]

    assert artifact_path.is_file()
    assert csv_path.is_file()
    assert report_path.is_file()
    assert all(path.is_file() for path in plot_paths)

    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    b174.validate_artifact(artifact)
    assert artifact["gate"] == "B174PSXTR"
    assert artifact["status"] == "completed_bounded_retraining_diagnostic_curves"
    assert artifact["actual_retraining_executed"] is True
    assert artifact["distances"] == [3, 5]
    assert artifact["paper_level_claim"] is False
    assert artifact["benchmark_claim"] is False
    assert artifact["ler_claim"] is False
    _validate_epoch_records(artifact)

    print("bounded retraining diagnostic curves smoke ok")


if __name__ == "__main__":
    main()
