"""Dependency-free bounded same-sample statistical summary helpers."""

from __future__ import annotations

from dataclasses import dataclass
import math


_STATISTICAL_SCOPE = "bounded_same_sample_summary_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_INTERPRETATION_POLICY = "counts_and_intervals_only_no_comparison_claim"
_ARTIFACT_POLICY = "no_result_artifacts"


@dataclass(frozen=True)
class SameSampleCountSummary:
    """Count-derived summary for one prediction path."""

    num_samples: int
    num_failures: int
    num_matches: int
    failure_probability_estimate: float
    wilson_lower: float
    wilson_upper: float
    confidence_level: float

    def __post_init__(self) -> None:
        validate_same_sample_count_summary(self)


@dataclass(frozen=True)
class SameSampleStatisticalSummaryRequest:
    """Request for bounded same-sample statistical metadata."""

    explicit_statistical_summary_approval: bool
    num_samples: int
    model_num_failures: int
    model_num_matches: int
    pymatching_num_failures: int
    pymatching_num_matches: int
    paired_sample_count: int
    prediction_disagreement_count: int
    confidence_level: float = 0.95
    statistical_scope: str = _STATISTICAL_SCOPE
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE

    def __post_init__(self) -> None:
        validate_same_sample_statistical_summary_request(self)


@dataclass(frozen=True)
class SameSampleStatisticalSummary:
    """Bounded same-sample statistical metadata."""

    model_summary: SameSampleCountSummary
    pymatching_summary: SameSampleCountSummary
    num_samples: int
    paired_sample_count: int
    prediction_disagreement_count: int
    confidence_level: float
    statistical_scope: str = _STATISTICAL_SCOPE
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE
    interpretation_policy: str = _INTERPRETATION_POLICY
    artifact_policy: str = _ARTIFACT_POLICY

    def __post_init__(self) -> None:
        validate_same_sample_statistical_summary(self)


def _validate_count_fields(
    *,
    num_samples: int,
    num_failures: int,
    num_matches: int,
    label: str,
) -> None:
    if num_samples < 1:
        raise ValueError(f"{label} num_samples must be >= 1")
    if num_samples > 8:
        raise ValueError(f"{label} num_samples must be <= 8")
    if num_failures < 0:
        raise ValueError(f"{label} num_failures must be >= 0")
    if num_matches < 0:
        raise ValueError(f"{label} num_matches must be >= 0")
    if num_failures + num_matches != num_samples:
        raise ValueError(f"{label} counts must sum to num_samples")


def _validate_probability(value: float, field_name: str) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be finite")
    if value < 0.0 or value > 1.0:
        raise ValueError(f"{field_name} must be in [0.0, 1.0]")


def validate_same_sample_count_summary(summary: SameSampleCountSummary) -> None:
    """Validate one count-derived summary."""

    _validate_count_fields(
        num_samples=summary.num_samples,
        num_failures=summary.num_failures,
        num_matches=summary.num_matches,
        label="summary",
    )
    if summary.confidence_level != 0.95:
        raise ValueError("confidence_level must be 0.95")
    _validate_probability(
        summary.failure_probability_estimate,
        "failure_probability_estimate",
    )
    _validate_probability(summary.wilson_lower, "wilson_lower")
    _validate_probability(summary.wilson_upper, "wilson_upper")
    if summary.wilson_lower > summary.failure_probability_estimate:
        raise ValueError("wilson_lower must be <= failure_probability_estimate")
    if summary.failure_probability_estimate > summary.wilson_upper:
        raise ValueError("failure_probability_estimate must be <= wilson_upper")


def validate_same_sample_statistical_summary_request(
    request: SameSampleStatisticalSummaryRequest,
) -> None:
    """Validate bounded same-sample statistical summary request."""

    if request.explicit_statistical_summary_approval is not True:
        raise ValueError("explicit statistical summary approval is required")
    if request.num_samples < 1:
        raise ValueError("num_samples must be > 0")
    if request.num_samples > 8:
        raise ValueError("num_samples must be <= 8")
    if request.paired_sample_count != request.num_samples:
        raise ValueError("paired_sample_count must equal num_samples")
    _validate_count_fields(
        num_samples=request.num_samples,
        num_failures=request.model_num_failures,
        num_matches=request.model_num_matches,
        label="model",
    )
    _validate_count_fields(
        num_samples=request.num_samples,
        num_failures=request.pymatching_num_failures,
        num_matches=request.pymatching_num_matches,
        label="pymatching",
    )
    if request.prediction_disagreement_count < 0:
        raise ValueError("prediction_disagreement_count must be >= 0")
    if request.prediction_disagreement_count > request.num_samples:
        raise ValueError("prediction_disagreement_count must be <= num_samples")
    if request.confidence_level != 0.95:
        raise ValueError("confidence_level must be 0.95")
    if request.statistical_scope != _STATISTICAL_SCOPE:
        raise ValueError("statistical_scope must be bounded_same_sample_summary_only")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")


def validate_same_sample_statistical_summary(
    summary: SameSampleStatisticalSummary,
) -> None:
    """Validate bounded same-sample statistical summary metadata."""

    validate_same_sample_count_summary(summary.model_summary)
    validate_same_sample_count_summary(summary.pymatching_summary)
    if summary.num_samples < 1 or summary.num_samples > 8:
        raise ValueError("num_samples must be in [1, 8]")
    if summary.paired_sample_count != summary.num_samples:
        raise ValueError("paired_sample_count must equal num_samples")
    if summary.prediction_disagreement_count < 0:
        raise ValueError("prediction_disagreement_count must be >= 0")
    if summary.prediction_disagreement_count > summary.num_samples:
        raise ValueError("prediction_disagreement_count must be <= num_samples")
    if summary.confidence_level != 0.95:
        raise ValueError("confidence_level must be 0.95")
    if summary.statistical_scope != _STATISTICAL_SCOPE:
        raise ValueError("statistical_scope must be bounded_same_sample_summary_only")
    if summary.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if summary.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if summary.artifact_policy != _ARTIFACT_POLICY:
        raise ValueError("artifact_policy must be no_result_artifacts")
    if summary.model_summary.num_samples != summary.num_samples:
        raise ValueError("model summary sample count must match")
    if summary.pymatching_summary.num_samples != summary.num_samples:
        raise ValueError("pymatching summary sample count must match")


def _z_for_confidence(confidence_level: float) -> float:
    if confidence_level != 0.95:
        raise ValueError("confidence_level must be 0.95")
    return 1.959963984540054


def _build_count_summary(
    *,
    num_samples: int,
    num_failures: int,
    num_matches: int,
    confidence_level: float,
) -> SameSampleCountSummary:
    _validate_count_fields(
        num_samples=num_samples,
        num_failures=num_failures,
        num_matches=num_matches,
        label="count",
    )
    estimate = num_failures / num_samples
    z = _z_for_confidence(confidence_level)
    z2 = z * z
    denominator = 1.0 + z2 / num_samples
    center = (estimate + z2 / (2.0 * num_samples)) / denominator
    margin = (
        z
        * math.sqrt(
            estimate * (1.0 - estimate) / num_samples
            + z2 / (4.0 * num_samples * num_samples)
        )
        / denominator
    )
    return SameSampleCountSummary(
        num_samples=num_samples,
        num_failures=num_failures,
        num_matches=num_matches,
        failure_probability_estimate=estimate,
        wilson_lower=max(0.0, center - margin),
        wilson_upper=min(1.0, center + margin),
        confidence_level=confidence_level,
    )


def build_same_sample_statistical_summary(
    request: SameSampleStatisticalSummaryRequest,
) -> SameSampleStatisticalSummary:
    """Build bounded same-sample statistical metadata from count metadata."""

    validate_same_sample_statistical_summary_request(request)
    model_summary = _build_count_summary(
        num_samples=request.num_samples,
        num_failures=request.model_num_failures,
        num_matches=request.model_num_matches,
        confidence_level=request.confidence_level,
    )
    pymatching_summary = _build_count_summary(
        num_samples=request.num_samples,
        num_failures=request.pymatching_num_failures,
        num_matches=request.pymatching_num_matches,
        confidence_level=request.confidence_level,
    )
    return SameSampleStatisticalSummary(
        model_summary=model_summary,
        pymatching_summary=pymatching_summary,
        num_samples=request.num_samples,
        paired_sample_count=request.paired_sample_count,
        prediction_disagreement_count=request.prediction_disagreement_count,
        confidence_level=request.confidence_level,
        statistical_scope=request.statistical_scope,
        result_language_scope=request.result_language_scope,
        interpretation_policy=_INTERPRETATION_POLICY,
        artifact_policy=_ARTIFACT_POLICY,
    )


__all__ = [
    "SameSampleCountSummary",
    "SameSampleStatisticalSummary",
    "SameSampleStatisticalSummaryRequest",
    "build_same_sample_statistical_summary",
    "validate_same_sample_count_summary",
    "validate_same_sample_statistical_summary",
    "validate_same_sample_statistical_summary_request",
]
