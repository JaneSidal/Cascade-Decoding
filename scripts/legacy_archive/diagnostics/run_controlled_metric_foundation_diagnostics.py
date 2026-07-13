"""Run controlled B93MI metric foundation diagnostics."""

from __future__ import annotations

from cascade_decoding.evaluation.controlled_metric_foundation_diagnostics import (
    run_controlled_metric_foundation_diagnostics,
)


def main() -> int:
    run_controlled_metric_foundation_diagnostics()
    print("controlled_metric_foundation_diagnostics PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
