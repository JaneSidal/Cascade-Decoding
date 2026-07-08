"""Pure-Python metric utilities for controlled internal diagnostics."""

from __future__ import annotations

import math
from typing import Any, Final, Iterable, Sequence


STATUS_LABELS: Final[tuple[str, ...]] = (
    "available",
    "unavailable",
    "not_applicable",
    "unsupported",
    "invalid_input",
    "not_executed",
)
THRESHOLD_GRID: Final[tuple[float, ...]] = tuple(round(value / 100, 2) for value in range(5, 100, 5))
CALIBRATION_BINS: Final[tuple[tuple[float, float], ...]] = tuple(
    (round(value / 10, 1), round((value + 1) / 10, 1)) for value in range(10)
)
WILSON_Z_95: Final[float] = 1.959963984540054
NO_CLAIM_STATUS: Final[str] = "repository-internal descriptive-only/no-claim"


def require_status(status: str) -> None:
    if status not in STATUS_LABELS:
        raise ValueError(f"unsupported status label: {status}")


def value_record(status: str, value: Any = None, reason: str | None = None) -> dict[str, Any]:
    require_status(status)
    return {"status": status, "value": value, "reason": reason}


def unavailable(reason: str) -> dict[str, Any]:
    return value_record("unavailable", None, reason)


def safe_divide(numerator: float, denominator: float, reason: str) -> dict[str, Any]:
    if denominator == 0:
        return unavailable(reason)
    return value_record("available", numerator / denominator, None)


def wilson_interval(success_count: int, sample_count: int, z: float = WILSON_Z_95) -> dict[str, Any]:
    if sample_count <= 0:
        return value_record("invalid_input", None, "sample_count must be positive")
    if success_count < 0 or success_count > sample_count:
        return value_record("invalid_input", None, "success_count must be within sample_count")
    phat = success_count / sample_count
    denominator = 1.0 + (z * z / sample_count)
    center = (phat + (z * z) / (2.0 * sample_count)) / denominator
    margin = (
        z
        * math.sqrt((phat * (1.0 - phat) / sample_count) + ((z * z) / (4.0 * sample_count * sample_count)))
        / denominator
    )
    return value_record(
        "available",
        {
            "confidence_level": 0.95,
            "z": z,
            "lower": max(0.0, center - margin),
            "upper": min(1.0, center + margin),
            "interpretation_scope": "interval_record_only_no_statistical_significance_claim",
        },
        None,
    )


def binary_confusion_metrics(predictions: Sequence[int], targets: Sequence[int]) -> dict[str, Any]:
    if len(predictions) != len(targets):
        return {"status": "invalid_input", "reason": "predictions and targets must have equal length"}
    true_positive = true_negative = false_positive = false_negative = 0
    for prediction, target in zip(predictions, targets):
        if prediction not in (0, 1) or target not in (0, 1):
            return {"status": "invalid_input", "reason": "binary predictions and targets must be 0 or 1"}
        if prediction == 1 and target == 1:
            true_positive += 1
        elif prediction == 0 and target == 0:
            true_negative += 1
        elif prediction == 1 and target == 0:
            false_positive += 1
        else:
            false_negative += 1
    sample_count = len(targets)
    failure_count = false_positive + false_negative
    match_count = true_positive + true_negative
    precision = safe_divide(true_positive, true_positive + false_positive, "precision denominator is zero")
    recall = safe_divide(true_positive, true_positive + false_negative, "recall denominator is zero")
    specificity = safe_divide(true_negative, true_negative + false_positive, "specificity denominator is zero")
    f1 = (
        unavailable("f1 denominator is zero")
        if precision["status"] != "available"
        or recall["status"] != "available"
        or (precision["value"] + recall["value"]) == 0
        else value_record("available", 2.0 * precision["value"] * recall["value"] / (precision["value"] + recall["value"]))
    )
    balanced_accuracy = (
        unavailable("balanced accuracy inputs are unavailable")
        if recall["status"] != "available" or specificity["status"] != "available"
        else value_record("available", (recall["value"] + specificity["value"]) / 2.0)
    )
    return {
        "status": "available",
        "failure_count": failure_count,
        "failure_fraction": safe_divide(failure_count, sample_count, "sample_count is zero"),
        "match_count": match_count,
        "match_fraction": safe_divide(match_count, sample_count, "sample_count is zero"),
        "prediction_disagreement_count": failure_count,
        "prediction_disagreement_fraction": safe_divide(failure_count, sample_count, "sample_count is zero"),
        "true_positive_count": true_positive,
        "true_negative_count": true_negative,
        "false_positive_count": false_positive,
        "false_negative_count": false_negative,
        "precision": precision,
        "recall": recall,
        "specificity": specificity,
        "balanced_accuracy": balanced_accuracy,
        "f1_score": f1,
    }


def threshold_sweep_metrics(scores: Sequence[float] | None, targets: Sequence[int] | None) -> list[dict[str, Any]]:
    if scores is None or targets is None:
        return [
            {
                "threshold": threshold,
                "status": "unavailable",
                "reason": "probability scores or per-sample targets are unavailable in existing artifacts",
            }
            for threshold in THRESHOLD_GRID
        ]
    if len(scores) != len(targets):
        return [
            {"threshold": threshold, "status": "invalid_input", "reason": "scores and targets length mismatch"}
            for threshold in THRESHOLD_GRID
        ]
    records: list[dict[str, Any]] = []
    for threshold in THRESHOLD_GRID:
        predictions = [1 if score >= threshold else 0 for score in scores]
        record = {"threshold": threshold}
        record.update(binary_confusion_metrics(predictions, targets))
        records.append(record)
    return records


def score_summary(scores: Sequence[float] | None, reason: str) -> dict[str, Any]:
    if scores is None:
        return unavailable(reason)
    if not scores:
        return value_record("invalid_input", None, "score sequence is empty")
    mean_value = sum(scores) / len(scores)
    variance = sum((score - mean_value) ** 2 for score in scores) / len(scores)
    return value_record(
        "available",
        {
            "count": len(scores),
            "minimum": min(scores),
            "maximum": max(scores),
            "mean": mean_value,
            "std": math.sqrt(variance),
        },
        None,
    )


def calibration_metrics(scores: Sequence[float] | None, targets: Sequence[int] | None) -> dict[str, Any]:
    if scores is None or targets is None:
        reason = "probability scores or per-sample targets are unavailable in existing artifacts"
        return {
            "status": "unavailable",
            "reason": reason,
            "output_score_count": unavailable(reason),
            "output_score_min": unavailable(reason),
            "output_score_max": unavailable(reason),
            "output_score_mean": unavailable(reason),
            "output_score_std": unavailable(reason),
            "output_histogram": unavailable(reason),
            "target0_score_distribution": unavailable(reason),
            "target1_score_distribution": unavailable(reason),
            "reliability_bin_records": unavailable(reason),
            "expected_calibration_error": unavailable(reason),
            "maximum_calibration_error": unavailable(reason),
            "brier_score": unavailable(reason),
            "negative_log_likelihood_if_stable": unavailable("stable clipping was not executed"),
            "confidence_cutoff_records": unavailable(reason),
            "acceptance_rate": unavailable(reason),
            "failure_fraction_at_acceptance_rate": unavailable(reason),
        }
    if len(scores) != len(targets) or not scores:
        return {"status": "invalid_input", "reason": "scores and targets must be non-empty and equal length"}
    histogram = []
    reliability = []
    ece = 0.0
    mce = 0.0
    brier = 0.0
    for low, high in CALIBRATION_BINS:
        selected = [
            (score, target)
            for score, target in zip(scores, targets)
            if (low <= score < high) or (high == 1.0 and low <= score <= high)
        ]
        count = len(selected)
        if count == 0:
            histogram.append({"bin": [low, high], "count": 0})
            reliability.append({"bin": [low, high], "status": "unavailable", "reason": "bin is empty"})
            continue
        confidence = sum(score for score, _target in selected) / count
        accuracy = sum(target for _score, target in selected) / count
        gap = abs(accuracy - confidence)
        ece += (count / len(scores)) * gap
        mce = max(mce, gap)
        histogram.append({"bin": [low, high], "count": count})
        reliability.append({"bin": [low, high], "count": count, "confidence": confidence, "accuracy": accuracy, "gap": gap})
    for score, target in zip(scores, targets):
        brier += (score - target) ** 2
    brier /= len(scores)
    summary = score_summary(scores, "scores unavailable")["value"]
    return {
        "status": "available",
        "output_score_count": value_record("available", len(scores)),
        "output_score_min": value_record("available", summary["minimum"]),
        "output_score_max": value_record("available", summary["maximum"]),
        "output_score_mean": value_record("available", summary["mean"]),
        "output_score_std": value_record("available", summary["std"]),
        "output_histogram": value_record("available", histogram),
        "target0_score_distribution": score_summary([s for s, t in zip(scores, targets) if t == 0], "no target-0 scores"),
        "target1_score_distribution": score_summary([s for s, t in zip(scores, targets) if t == 1], "no target-1 scores"),
        "reliability_bin_records": value_record("available", reliability),
        "expected_calibration_error": value_record("available", ece),
        "maximum_calibration_error": value_record("available", mce),
        "brier_score": value_record("available", brier),
        "negative_log_likelihood_if_stable": unavailable("stable clipping was not executed"),
        "confidence_cutoff_records": value_record("available", []),
        "acceptance_rate": unavailable("confidence cutoff protocol was not executed"),
        "failure_fraction_at_acceptance_rate": unavailable("confidence cutoff protocol was not executed"),
    }


def paired_outcome_from_aggregates(
    model_failure_count: int,
    baseline_failure_count: int,
    prediction_disagreement_count: int,
    paired_sample_count: int,
) -> dict[str, Any]:
    both_wrong = (model_failure_count + baseline_failure_count - prediction_disagreement_count) // 2
    if both_wrong < 0:
        both_wrong = 0
    model_only_wrong = max(model_failure_count - both_wrong, 0)
    baseline_only_wrong = max(baseline_failure_count - both_wrong, 0)
    both_correct = max(paired_sample_count - both_wrong - model_only_wrong - baseline_only_wrong, 0)
    categories = {
        "both_correct_count": both_correct,
        "both_wrong_count": both_wrong,
        "model_only_wrong_count": model_only_wrong,
        "baseline_only_wrong_count": baseline_only_wrong,
        "model_baseline_agree_correct_count": both_correct,
        "model_baseline_agree_wrong_count": both_wrong,
        "model_baseline_disagree_model_correct_count": baseline_only_wrong,
        "model_baseline_disagree_baseline_correct_count": model_only_wrong,
        "paired_sample_count": paired_sample_count,
        "both_success": both_correct,
        "both_failure": both_wrong,
        "model_failure_baseline_success": model_only_wrong,
        "model_success_baseline_failure": baseline_only_wrong,
    }
    fraction_records = [
        {
            "category": key,
            "count": value,
            "fraction": safe_divide(value, paired_sample_count, "paired_sample_count is zero"),
        }
        for key, value in categories.items()
        if key.endswith("_count") or key in ("both_success", "both_failure", "model_failure_baseline_success", "model_success_baseline_failure")
    ]
    return {
        "status": "available",
        **categories,
        "paired_outcome_fraction_records": fraction_records,
        "source_limit": "derived_from_same_sample_aggregate_failure_and_disagreement_counts_only",
        "claim_scope": NO_CLAIM_STATUS,
    }


def qec_logical_candidate_metrics(record: dict[str, Any]) -> dict[str, Any]:
    failure_count = int(record["failure_count"])
    sample_count = int(record.get("sample_count", record.get("shots", 0)))
    match_count = int(record.get("match_count", sample_count - failure_count))
    rounds = int(record.get("rounds", 0))
    result = {
        "status": "available",
        "case_id": record["case_id"],
        "run_index": record.get("run_index"),
        "logical_failure_count": failure_count,
        "logical_match_count": match_count,
        "logical_failure_fraction": safe_divide(failure_count, sample_count, "sample_count is zero"),
        "logical_match_fraction": safe_divide(match_count, sample_count, "sample_count is zero"),
        "wilson_interval_95": wilson_interval(failure_count, sample_count),
        "bootstrap_interval_if_available": unavailable("deterministic bootstrap inputs were not provided"),
        "block_error_rate_candidate": safe_divide(failure_count, sample_count, "sample_count is zero"),
        "logical_error_rate_candidate": safe_divide(failure_count, sample_count, "sample_count is zero"),
        "formula_identifiers": {
            "block_error_rate_candidate": "failure_count / sample_count",
            "logical_error_rate_candidate": "failure_count / sample_count",
            "rounds_normalized_failure_fraction": "failure_fraction / rounds",
        },
        "paper_comparable_metric_status": "candidate-only",
        "claim_scope": NO_CLAIM_STATUS,
    }
    result["ler_per_round_candidate"] = (
        safe_divide(failure_count / sample_count, rounds, "rounds missing or invalid")
        if sample_count > 0 and rounds > 0
        else unavailable("rounds missing or invalid")
    )
    result["ler_per_cycle_candidate"] = unavailable("cycle_count and cycle semantics are unavailable")
    result["rounds_normalized_failure_fraction"] = result["ler_per_round_candidate"]
    return result


def runtime_normalization_metrics(record: dict[str, Any], target_environment_label: str | None) -> dict[str, Any]:
    elapsed = int(record["elapsed_time_ns"])
    shots = int(record.get("shots", 0))
    rounds = int(record.get("rounds", 0))
    return {
        "status": "available",
        "case_id": record["case_id"],
        "run_index": record.get("run_index"),
        "elapsed_time_ns": value_record("available", elapsed),
        "elapsed_time_per_shot_ns": safe_divide(elapsed, shots, "shots missing or invalid"),
        "elapsed_time_per_round_ns": safe_divide(elapsed, rounds, "rounds missing or invalid"),
        "elapsed_time_per_cycle_candidate_ns": unavailable("cycle_count and cycle semantics are unavailable"),
        "batch_size_if_available": unavailable("batch size is unavailable in existing timing records"),
        "device_label_if_available": unavailable("device label is unavailable in existing timing records"),
        "target_environment_label": value_record("available", target_environment_label),
        "runtime_metric_availability_flags": {
            "elapsed_time_ns": "available",
            "per_shot": "available" if shots > 0 else "unavailable",
            "per_round": "available" if rounds > 0 else "unavailable",
            "per_cycle": "unavailable",
        },
        "claim_scope": NO_CLAIM_STATUS,
    }


def availability_flags(required_fields: Iterable[str], available_fields: Iterable[str]) -> dict[str, str]:
    available = set(available_fields)
    return {field: ("available" if field in available else "unavailable") for field in required_fields}


def missing_input_records(required_fields: Iterable[str], available_fields: Iterable[str], reason: str) -> list[dict[str, str]]:
    available = set(available_fields)
    return [
        {"field": field, "status": "unavailable", "reason": reason}
        for field in required_fields
        if field not in available
    ]


def normalize_summary_row(
    metric_group_id: str,
    metric_name: str,
    status: str,
    record_count: int,
    case_count: int,
    missing_reason: str,
    notes: str,
) -> dict[str, Any]:
    require_status(status)
    return {
        "metric_group_id": metric_group_id,
        "metric_name": metric_name,
        "status": status,
        "record_count": record_count,
        "case_count": case_count,
        "missing_reason": missing_reason,
        "no_claim_status": NO_CLAIM_STATUS,
        "paper_comparison_status": "closed",
        "notes": notes,
    }


__all__ = [
    "CALIBRATION_BINS",
    "NO_CLAIM_STATUS",
    "STATUS_LABELS",
    "THRESHOLD_GRID",
    "availability_flags",
    "binary_confusion_metrics",
    "calibration_metrics",
    "missing_input_records",
    "normalize_summary_row",
    "paired_outcome_from_aggregates",
    "qec_logical_candidate_metrics",
    "runtime_normalization_metrics",
    "safe_divide",
    "score_summary",
    "threshold_sweep_metrics",
    "unavailable",
    "value_record",
    "wilson_interval",
]
