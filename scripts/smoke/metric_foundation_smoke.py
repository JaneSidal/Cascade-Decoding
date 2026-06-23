"""Smoke check for pure-Python metric foundation utilities."""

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

    from cascade_decoding.evaluation.metric_foundation import (
        STATUS_LABELS,
        THRESHOLD_GRID,
        binary_confusion_metrics,
        calibration_metrics,
        threshold_sweep_metrics,
        wilson_interval,
    )

    assert THRESHOLD_GRID == tuple(round(value / 100, 2) for value in range(5, 100, 5))
    for label in (
        "available",
        "unavailable",
        "not_applicable",
        "unsupported",
        "invalid_input",
        "not_executed",
    ):
        assert label in STATUS_LABELS

    wilson = wilson_interval(2, 10)
    assert wilson["status"] == "available"
    assert 0.0 <= wilson["value"]["lower"] <= wilson["value"]["upper"] <= 1.0
    assert wilson_interval(1, 0)["status"] == "invalid_input"

    confusion = binary_confusion_metrics([0, 1, 1, 0], [0, 1, 0, 1])
    assert confusion["status"] == "available"
    assert confusion["true_positive_count"] == 1
    assert confusion["true_negative_count"] == 1
    assert confusion["false_positive_count"] == 1
    assert confusion["false_negative_count"] == 1

    sweep = threshold_sweep_metrics([0.1, 0.4, 0.6, 0.9], [0, 0, 1, 1])
    assert len(sweep) == 19
    assert sweep[0]["threshold"] == 0.05
    assert sweep[-1]["threshold"] == 0.95

    calibration = calibration_metrics([0.1, 0.4, 0.6, 0.9], [0, 0, 1, 1])
    assert calibration["status"] == "available"
    assert calibration["expected_calibration_error"]["status"] == "available"
    assert calibration["brier_score"]["status"] == "available"
    assert calibration["negative_log_likelihood_if_stable"]["status"] == "unavailable"

    assert not any(name in sys.modules for name in _OPTIONAL_HEAVY_MODULES)
    print("metric_foundation_smoke PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
