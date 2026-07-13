"""Evaluation metrics for decoder outputs."""

from __future__ import annotations


def logical_failure_count(predicted_observables, actual_observables) -> int:
    """Count per-shot observable prediction mismatches."""

    if getattr(predicted_observables, "shape", None) is not None:
        if predicted_observables.shape != actual_observables.shape:
            raise ValueError("predicted and actual observables must have matching shape")
        mismatches = predicted_observables != actual_observables
        if len(mismatches.shape) == 1:
            return int(mismatches.sum())
        return int(mismatches.any(axis=1).sum())

    failures = 0
    predicted_rows = list(predicted_observables)
    actual_rows = list(actual_observables)
    if len(predicted_rows) != len(actual_rows):
        raise ValueError("predicted and actual observables must have matching rows")
    for predicted_row, actual_row in zip(predicted_rows, actual_rows, strict=True):
        if list(predicted_row) != list(actual_row):
            failures += 1
    return failures


def logical_error_rate(*, failures: int, shots: int) -> float:
    """Return LER as failures divided by shots."""

    if shots <= 0:
        raise ValueError("shots must be positive")
    if failures < 0:
        raise ValueError("failures must be non-negative")
    if failures > shots:
        raise ValueError("failures must be <= shots")
    return failures / shots


__all__ = [
    "logical_error_rate",
    "logical_failure_count",
]
