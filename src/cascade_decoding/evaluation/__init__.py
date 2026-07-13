"""Core observable-decoder evaluation exports."""

from cascade_decoding.evaluation.intervals import (
    IntervalEstimate,
    apply_interval_to_count_summary,
    make_synthetic_interval_record,
    validate_interval_estimate,
    validate_synthetic_interval_record,
    wilson_interval_from_counts,
)
from cascade_decoding.evaluation.metrics import (
    logical_error_rate,
    logical_failure_count,
)

__all__ = [
    "IntervalEstimate",
    "apply_interval_to_count_summary",
    "evaluate_checkpoint",
    "logical_error_rate",
    "logical_failure_count",
    "make_synthetic_interval_record",
    "run_checkpoint_ler_evaluation",
    "run_ler_plot",
    "validate_checkpoint_ler_artifact",
    "validate_interval_estimate",
    "validate_ler_plot_artifact",
    "validate_synthetic_interval_record",
    "wilson_interval_from_counts",
]


def __getattr__(name: str):
    if name in {
        "evaluate_checkpoint",
        "run_checkpoint_ler_evaluation",
        "validate_checkpoint_ler_artifact",
    }:
        from cascade_decoding.evaluation import evaluate_observable_decoder as _evaluate

        return getattr(_evaluate, name)
    if name in {"run_ler_plot", "validate_ler_plot_artifact"}:
        from cascade_decoding.evaluation import ler_plot as _ler_plot

        return getattr(_ler_plot, name)
    raise AttributeError(name)
