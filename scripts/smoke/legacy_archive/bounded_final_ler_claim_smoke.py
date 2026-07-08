"""Smoke for B173 bounded final LER-style claim construction."""

from __future__ import annotations

from cascade_decoding.evaluation import bounded_final_ler_claim as b173


def _dummy_b172_artifact() -> dict[str, object]:
    return {
        "gate_id": "B172PSXTR",
        "metric_scope": "bounded_8_record_diagnostic_only",
        "total_record_count": 8,
        "metric_ready_count": 8,
        "metric_computed_count": 8,
        "metric_blocked_count": 0,
        "correct_count": 4,
        "incorrect_count": 4,
        "accuracy": 0.5,
        "error_count": 4,
        "error_rate": 0.5,
        "binary_metric_status": "COMPUTED",
        "confusion_counts": {"fn": 4, "fp": 0, "tn": 4, "tp": 0},
        "precision": None,
        "recall": 0.0,
        "f1": None,
        "balanced_accuracy": 0.5,
        "consolidation_summary": {
            "actual_metrics_computed": True,
        },
    }


def main() -> None:
    artifact = b173.build_bounded_final_ler_claim_artifact(_dummy_b172_artifact())
    summary = artifact["bounded_metric_summary"]
    claim = artifact["bounded_ler_style_claim"]
    boundary = artifact["claim_boundary"]
    safety = artifact["safety_checks"]

    assert artifact["claim_sample_count"] == 8
    assert summary["error_rate"] == 0.5
    assert summary["accuracy"] == 0.5
    assert claim["bounded_diagnostic_error_rate"] == 0.5
    assert claim["bounded_8_record_diagnostic_ler_like_error_rate"] == 0.5
    assert claim["bounded_exact_match_accuracy"] == 0.5
    assert boundary["paper_level_ler_claim_allowed"] is False
    assert boundary["performance_claim_allowed"] is False
    assert boundary["benchmark_claim_allowed"] is False
    assert boundary["bounded_diagnostic_claim_allowed"] is True
    assert safety["metrics_recomputed_in_b173"] is False
    assert safety["metrics_not_recomputed_reason"] == "bounded_final_claim_summary_only"

    print("bounded final ler claim smoke ok")


if __name__ == "__main__":
    main()
