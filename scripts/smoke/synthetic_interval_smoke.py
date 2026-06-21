"""Smoke checks for dependency-free synthetic interval helpers."""

from cascade_decoding.evaluation import (
    IntervalEstimate,
    StatisticalEvaluationRecord,
    apply_interval_to_count_summary,
    make_synthetic_interval_record,
    make_tiny_statistical_schema_record,
    validate_interval_estimate,
    validate_synthetic_interval_record,
    wilson_interval_from_counts,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _make_record_with_language(value: str):
    record = make_synthetic_interval_record()
    tampered = object.__new__(StatisticalEvaluationRecord)
    object.__setattr__(tampered, "scope", record.scope)
    object.__setattr__(tampered, "counts", record.counts)
    object.__setattr__(tampered, "record_kind", record.record_kind)
    object.__setattr__(tampered, "result_language_scope", value)
    return tampered


def main() -> None:
    interval = wilson_interval_from_counts(
        num_failures=1,
        num_samples=4,
        level=0.95,
    )
    validate_interval_estimate(interval)
    assert interval.method == "wilson"
    assert interval.level == 0.95
    assert interval.num_failures == 1
    assert interval.num_samples == 4
    assert interval.zero_failures is False
    assert interval.synthetic_only is True
    assert 0.0 <= interval.lower <= interval.point_estimate <= interval.upper <= 1.0

    zero_interval = wilson_interval_from_counts(
        num_failures=0,
        num_samples=4,
        level=0.95,
    )
    validate_interval_estimate(zero_interval)
    assert zero_interval.zero_failures is True
    assert zero_interval.point_estimate == 0.0
    assert zero_interval.lower == 0.0
    assert zero_interval.upper > 0.0
    assert zero_interval.upper <= 1.0

    schema_record = make_tiny_statistical_schema_record()
    original_counts = schema_record.counts
    updated_counts = apply_interval_to_count_summary(original_counts)
    assert original_counts.interval_method == "not_computed"
    assert original_counts.interval_level is None
    assert original_counts.interval_lower is None
    assert original_counts.interval_upper is None
    assert updated_counts is not original_counts
    assert updated_counts.interval_method == "wilson"
    assert updated_counts.interval_level == 0.95
    assert updated_counts.interval_lower is not None
    assert updated_counts.interval_upper is not None
    assert updated_counts.smoke_only is True

    interval_record = make_synthetic_interval_record()
    validate_synthetic_interval_record(interval_record)
    assert interval_record.record_kind == "synthetic_interval"
    assert interval_record.result_language_scope == "no_claim"
    assert interval_record.counts.interval_method == "wilson"
    assert interval_record.counts.interval_level == 0.95
    assert interval_record.counts.smoke_only is True

    _expect_value_error(lambda: wilson_interval_from_counts(num_failures=0, num_samples=0))
    _expect_value_error(lambda: wilson_interval_from_counts(num_failures=-1, num_samples=4))
    _expect_value_error(lambda: wilson_interval_from_counts(num_failures=5, num_samples=4))
    _expect_value_error(
        lambda: wilson_interval_from_counts(num_failures=1, num_samples=4, level=0.90)
    )
    _expect_value_error(lambda: apply_interval_to_count_summary(original_counts, method="other"))
    _expect_value_error(
        lambda: validate_interval_estimate(
            IntervalEstimate(
                method="wilson",
                level=0.95,
                lower=0.8,
                upper=0.2,
                point_estimate=0.25,
                num_failures=1,
                num_samples=4,
                zero_failures=False,
                synthetic_only=True,
            )
        )
    )
    _expect_value_error(
        lambda: validate_synthetic_interval_record(_make_record_with_language("claim"))
    )

    print("synthetic interval smoke ok")


if __name__ == "__main__":
    main()
