"""Dependency-free interval helpers for synthetic count records.

This module operates on already-provided synthetic counts only. It does not
sample data, run models, execute baselines, time execution, or write files.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Final

from cascade_decoding.evaluation.statistical_result import (
    StatisticalCountSummary,
    StatisticalEvaluationRecord,
    make_tiny_statistical_schema_record,
    validate_statistical_scope,
)


DEFAULT_INTERVAL_METHOD: Final = "wilson"
DEFAULT_INTERVAL_LEVEL: Final = 0.95
DEFAULT_Z_VALUE_95: Final = 1.959963984540054


@dataclass(frozen=True)
class IntervalEstimate:
    """Wilson interval estimate for synthetic counts."""

    method: str
    level: float
    lower: float
    upper: float
    point_estimate: float
    num_failures: int
    num_samples: int
    zero_failures: bool
    synthetic_only: bool = True


def _validate_supported_level(level: float) -> None:
    if not math.isclose(level, DEFAULT_INTERVAL_LEVEL, rel_tol=0.0, abs_tol=0.0):
        raise ValueError("only 0.95 interval level is supported")


def wilson_interval_from_counts(
    *,
    num_failures: int,
    num_samples: int,
    level: float = DEFAULT_INTERVAL_LEVEL,
) -> IntervalEstimate:
    """Compute a Wilson interval from synthetic count values."""

    _validate_supported_level(level)
    if num_samples < 1:
        raise ValueError("num_samples must be >= 1")
    if num_failures < 0:
        raise ValueError("num_failures must be >= 0")
    if num_failures > num_samples:
        raise ValueError("num_failures must be <= num_samples")

    point_estimate = num_failures / num_samples
    z = DEFAULT_Z_VALUE_95
    z_squared = z * z
    denominator = 1.0 + z_squared / num_samples
    center = (point_estimate + z_squared / (2.0 * num_samples)) / denominator
    margin = (
        z
        * math.sqrt(
            (point_estimate * (1.0 - point_estimate) + z_squared / (4.0 * num_samples))
            / num_samples
        )
        / denominator
    )
    lower = max(0.0, min(1.0, center - margin))
    upper = max(0.0, min(1.0, center + margin))

    interval = IntervalEstimate(
        method=DEFAULT_INTERVAL_METHOD,
        level=level,
        lower=lower,
        upper=upper,
        point_estimate=point_estimate,
        num_failures=num_failures,
        num_samples=num_samples,
        zero_failures=(num_failures == 0),
        synthetic_only=True,
    )
    validate_interval_estimate(interval)
    return interval


def _make_interval_count_summary(
    *,
    counts,
    interval: IntervalEstimate,
) -> StatisticalCountSummary:
    summary = object.__new__(StatisticalCountSummary)
    object.__setattr__(summary, "num_samples", counts.num_samples)
    object.__setattr__(summary, "num_failures", counts.num_failures)
    object.__setattr__(summary, "num_observables", counts.num_observables)
    object.__setattr__(summary, "denominator", counts.denominator)
    object.__setattr__(summary, "failure_fraction", counts.failure_fraction)
    object.__setattr__(summary, "zero_failures", counts.zero_failures)
    object.__setattr__(summary, "interval_method", DEFAULT_INTERVAL_METHOD)
    object.__setattr__(summary, "interval_level", DEFAULT_INTERVAL_LEVEL)
    object.__setattr__(summary, "interval_lower", interval.lower)
    object.__setattr__(summary, "interval_upper", interval.upper)
    object.__setattr__(summary, "smoke_only", True)
    return summary


def apply_interval_to_count_summary(
    counts,
    *,
    method: str = DEFAULT_INTERVAL_METHOD,
    level: float = DEFAULT_INTERVAL_LEVEL,
) -> StatisticalCountSummary:
    """Return a new count summary with synthetic Wilson interval fields."""

    if method != DEFAULT_INTERVAL_METHOD:
        raise ValueError("only wilson method is supported")
    interval = wilson_interval_from_counts(
        num_failures=counts.num_failures,
        num_samples=counts.num_samples,
        level=level,
    )
    updated = _make_interval_count_summary(counts=counts, interval=interval)
    _validate_interval_count_summary(updated)
    return updated


def _make_interval_record(
    *,
    original: StatisticalEvaluationRecord,
    counts: StatisticalCountSummary,
) -> StatisticalEvaluationRecord:
    record = object.__new__(StatisticalEvaluationRecord)
    object.__setattr__(record, "scope", original.scope)
    object.__setattr__(record, "counts", counts)
    object.__setattr__(record, "record_kind", "synthetic_interval")
    object.__setattr__(record, "result_language_scope", "no_claim")
    return record


def make_synthetic_interval_record() -> StatisticalEvaluationRecord:
    """Create a synthetic interval record from the tiny schema-only record."""

    record = make_tiny_statistical_schema_record()
    validate_statistical_scope(record.scope)
    counts = apply_interval_to_count_summary(record.counts)
    interval_record = _make_interval_record(original=record, counts=counts)
    validate_synthetic_interval_record(interval_record)
    return interval_record


def validate_interval_estimate(interval: IntervalEstimate) -> None:
    """Validate a synthetic Wilson interval estimate."""

    if interval.method != DEFAULT_INTERVAL_METHOD:
        raise ValueError("interval method must be wilson")
    _validate_supported_level(interval.level)
    if not math.isfinite(interval.lower):
        raise ValueError("interval lower must be finite")
    if not math.isfinite(interval.upper):
        raise ValueError("interval upper must be finite")
    if interval.lower < 0.0 or interval.upper > 1.0:
        raise ValueError("interval bounds must stay within [0.0, 1.0]")
    if interval.lower > interval.upper:
        raise ValueError("interval lower must be <= upper")
    if not math.isfinite(interval.point_estimate):
        raise ValueError("point_estimate must be finite")
    if interval.point_estimate < 0.0 or interval.point_estimate > 1.0:
        raise ValueError("point_estimate must stay within [0.0, 1.0]")
    if interval.num_samples < 1:
        raise ValueError("num_samples must be >= 1")
    if interval.num_failures < 0:
        raise ValueError("num_failures must be >= 0")
    if interval.num_failures > interval.num_samples:
        raise ValueError("num_failures must be <= num_samples")
    if interval.zero_failures != (interval.num_failures == 0):
        raise ValueError("zero_failures must match num_failures == 0")
    if interval.synthetic_only is not True:
        raise ValueError("synthetic_only must be True")


def _validate_interval_count_summary(counts: StatisticalCountSummary) -> None:
    if counts.num_samples < 1:
        raise ValueError("num_samples must be >= 1")
    if counts.num_failures < 0:
        raise ValueError("num_failures must be >= 0")
    if counts.num_failures > counts.num_samples:
        raise ValueError("num_failures must be <= num_samples")
    if counts.num_observables < 1:
        raise ValueError("num_observables must be >= 1")
    if counts.denominator != counts.num_samples:
        raise ValueError("denominator must equal num_samples")
    expected_fraction = counts.num_failures / counts.denominator
    if not math.isclose(counts.failure_fraction, expected_fraction, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("failure_fraction must equal num_failures / denominator")
    if counts.zero_failures != (counts.num_failures == 0):
        raise ValueError("zero_failures must match num_failures == 0")
    if counts.smoke_only is not True:
        raise ValueError("smoke_only must be True")
    if counts.interval_method != DEFAULT_INTERVAL_METHOD:
        raise ValueError("interval_method must be wilson")
    _validate_supported_level(counts.interval_level)
    if counts.interval_lower is None or counts.interval_upper is None:
        raise ValueError("interval bounds must be present")
    if not math.isfinite(counts.interval_lower):
        raise ValueError("interval_lower must be finite")
    if not math.isfinite(counts.interval_upper):
        raise ValueError("interval_upper must be finite")
    if counts.interval_lower < 0.0 or counts.interval_upper > 1.0:
        raise ValueError("interval bounds must stay within [0.0, 1.0]")
    if counts.interval_lower > counts.interval_upper:
        raise ValueError("interval_lower must be <= interval_upper")


def validate_synthetic_interval_record(record) -> None:
    """Validate a synthetic interval record."""

    validate_statistical_scope(record.scope)
    _validate_interval_count_summary(record.counts)
    if record.record_kind != "synthetic_interval":
        raise ValueError("record_kind must be synthetic_interval")
    if record.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")


__all__ = [
    "DEFAULT_INTERVAL_LEVEL",
    "DEFAULT_INTERVAL_METHOD",
    "DEFAULT_Z_VALUE_95",
    "IntervalEstimate",
    "apply_interval_to_count_summary",
    "make_synthetic_interval_record",
    "validate_interval_estimate",
    "validate_synthetic_interval_record",
    "wilson_interval_from_counts",
]
