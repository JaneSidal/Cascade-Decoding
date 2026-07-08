"""Core observable-decoder evaluation exports."""

from cascade_decoding.evaluation.intervals import (
    IntervalEstimate,
    apply_interval_to_count_summary,
    make_synthetic_interval_record,
    validate_interval_estimate,
    validate_synthetic_interval_record,
    wilson_interval_from_counts,
)

__all__ = [
    "IntervalEstimate",
    "apply_interval_to_count_summary",
    "evaluate_checkpoint",
    "make_synthetic_interval_record",
    "run_checkpoint_ler_evaluation",
    "run_paper_axis_diagnostics",
    "validate_checkpoint_ler_artifact",
    "validate_interval_estimate",
    "validate_paper_axis_artifact",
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
    if name in {"run_paper_axis_diagnostics", "validate_paper_axis_artifact"}:
        from cascade_decoding.evaluation import paper_axis_diagnostics as _paper_axis

        return getattr(_paper_axis, name)
    raise AttributeError(name)
