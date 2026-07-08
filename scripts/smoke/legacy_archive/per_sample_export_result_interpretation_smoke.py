"""Smoke check for B105PSR per-sample export interpretation artifacts."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
import sys


_B105_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_result_interpretation.json"),
    Path("artifacts/reports/per_sample_export_data_interface_recovery_plan.md"),
)
_B103_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json"),
    Path("artifacts/tables/per_sample_score_target_availability_table.csv"),
    Path("artifacts/reports/per_sample_score_target_export_report_draft.md"),
)
_OPTIONAL_DEBUG_CHECKPOINT = Path("artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt")
_HEAVY_MODULES = ("torch", "stim", "pymatching", "numpy", "matplotlib", "pandas", "scipy")


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _scrub_closed_contexts(text: str) -> str:
    for phrase in (
        "no_model_vs_baseline_better_worse_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
        "no model-vs-baseline better/worse claim is established.",
        "no speedup/latency/throughput claim is established.",
        "no lower/higher ler claim is established.",
        "no threshold optimization success claim is established.",
        "no production threshold selection is established.",
    ):
        text = text.replace(phrase, "")
    return text


def _check_claim_language() -> None:
    forbidden = (
        "model out" + "performs baseline",
        "baseline out" + "performs model",
        "model bet" + "ter",
        "model wor" + "se",
        "baseline bet" + "ter",
        "baseline wor" + "se",
        "fast" + "er",
        "slow" + "er",
        "speed" + "up",
        "latency advant" + "age",
        "throughput advant" + "age",
        "benchmark superior" + "ity",
        "lower l" + "er",
        "higher l" + "er",
        "statistically signific" + "ant",
        "paper comparison succeed" + "ed",
        "paper reproduction succeed" + "ed",
        "reproduces pap" + "er",
        "matches pap" + "er",
        "disagrees with pap" + "er",
        "performance improv" + "ed",
        "performance regress" + "ed",
        "threshold optimization succeed" + "ed",
        "optimal threshold select" + "ed",
        "production threshold select" + "ed",
    )
    for path in _B105_ARTIFACTS:
        text = _scrub_closed_contexts(path.read_text(encoding="utf-8").lower())
        for phrase in forbidden:
            if phrase in text:
                raise AssertionError("forbidden claim language")


def _load_b103_records() -> list[dict[str, object]]:
    text = _B103_ARTIFACTS[0].read_text(encoding="utf-8")
    if not text.endswith("\n"):
        raise AssertionError("B103PSI JSONL must end with newline")
    return [json.loads(line) for line in text.splitlines()]


def main() -> int:
    for name in _HEAVY_MODULES:
        sys.modules.pop(name, None)

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "per_sample_export_result_interpretation"):
        raise AssertionError("B105PSR module unexpectedly exported")

    module = importlib.import_module(
        "cascade_decoding.evaluation.per_sample_export_result_interpretation"
    )
    if not all(path.is_file() for path in _B105_ARTIFACTS):
        raise AssertionError("missing B105PSR artifact")
    if not all(path.is_file() for path in _B103_ARTIFACTS):
        raise AssertionError("missing B103PSI artifact")
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    summary = json.loads(_B103_ARTIFACTS[1].read_text(encoding="utf-8"))
    if summary["export_record_mode"] != "per_case_unavailable_records":
        raise AssertionError("unexpected B103PSI export mode")
    if summary["jsonl_record_count"] != 8:
        raise AssertionError("unexpected B103PSI JSONL count")
    records = _load_b103_records()
    if len(records) != 8:
        raise AssertionError("unexpected B103PSI record count")
    for record in records:
        reasons = record["unavailable_field_reasons"]
        if not isinstance(reasons, list) or not reasons:
            raise AssertionError("B103PSI unavailable reasons must be non-empty list")

    artifact = json.loads(_B105_ARTIFACTS[0].read_text(encoding="utf-8"))
    module.validate_per_sample_export_result_interpretation_artifact(artifact)
    module.validate_per_sample_export_recovery_plan_report(
        _B105_ARTIFACTS[1].read_text(encoding="utf-8")
    )
    module.validate_per_sample_export_result_interpretation_generated_files()

    if len(artifact["recovery_tracks"]) < 6:
        raise AssertionError("missing recovery tracks")
    for gate in (
        "B106DIR_data_interface_recovery_approval_gate",
        "B107DII_controlled_data_interface_inspection",
        "B108PSR_retry_per_sample_export_after_interface_recovery",
        "threshold_sweep_retry_after_per_sample_export",
        "calibration_diagnostic_after_score_target_availability",
        "paired_outcome_breakdown_after_same_sample_baseline_alignment",
    ):
        if gate not in artifact["recommended_next_gates"]:
            raise AssertionError("missing next gate")

    _check_claim_language()
    if _artifact_inventory_count() != 67:
        raise AssertionError("unexpected artifact inventory count")
    if any(name in sys.modules for name in _HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    print("per sample export result interpretation smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
