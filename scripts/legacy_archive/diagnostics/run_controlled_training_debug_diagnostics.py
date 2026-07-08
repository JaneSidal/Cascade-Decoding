"""Run controlled B95TI training/debug diagnostics."""

from __future__ import annotations

from cascade_decoding.evaluation.controlled_training_debug_diagnostics import (
    run_controlled_training_debug_diagnostics,
)


def main() -> int:
    run_controlled_training_debug_diagnostics()
    print("controlled_training_debug_diagnostics PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
