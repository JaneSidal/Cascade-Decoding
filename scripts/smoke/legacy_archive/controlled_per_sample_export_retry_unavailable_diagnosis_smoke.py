"""Smoke check for B113PSXDI unavailable-state diagnosis artifacts."""

import csv
import importlib
import json
from pathlib import Path
import sys


EXPECTED_ARTIFACT_COUNT = 78
ARTIFACTS = (
    Path(
        "artifacts/per_sample_diagnostics/"
        "controlled_per_sample_export_retry_unavailable_diagnosis.json"
    ),
    Path("artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md"),
)
OPTIONAL_DEBUG_CHECKPOINT = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
)
TABLE_COLUMNS = (
    "blocker_category",
    "affected_field_group",
    "affected_case_count",
    "evidence_kind",
    "recommended_followup",
    "claim_boundary",
)
REPORT_SECTIONS = (
    "# Controlled per-sample export retry unavailable-state diagnosis report",
    "## Scope",
    "## Source retry result",
    "## Diagnosis inputs",
    "## Diagnosis domains",
    "## Unavailable reason taxonomy",
    "## Model score/probability blocker diagnosis",
    "## Target and gt_obs blocker diagnosis",
    "## Prediction materialization blocker diagnosis",
    "## Same-sample baseline blocker diagnosis",
    "## Downstream readiness blocker diagnosis",
    "## Targeted repair recommendations",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
)
ALLOWED_BLOCKERS = {
    "recovery_contract_not_connected_to_export_runtime",
    "model_output_accessor_unavailable",
    "checkpoint_model_binding_unavailable",
    "target_gt_obs_accessor_unavailable",
    "prediction_materialization_accessor_unavailable",
    "same_sample_baseline_accessor_unavailable",
    "source_export_module_still_uses_unavailable_fallback",
    "downstream_readiness_blocked_by_missing_score_target_prediction",
    "insufficient_runtime_adapter_for_materialization",
    "requires_targeted_repair_before_retry",
}


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _scrub_closed_contexts(text: str) -> str:
    for phrase in (
        "no_repository_performance_claim",
        "no_model_vs_baseline_better_worse_claim",
        "no_statistical_significance_claim",
        "no_paper_comparison_claim",
        "no_paper_reproduction_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
        "no_decoder_failure_claim_from_unavailable_state",
        "unavailable state is not decoder failure",
        "not repository performance",
        "model-vs-baseline better/worse",
        "lower/higher ler",
        "repository performance",
        "paper comparison",
        "paper reproduction",
        "threshold selection",
        "timing",
        "performance measurement",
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
        "lower l" + "er",
        "higher l" + "er",
        "statistically signific" + "ant",
        "paper comparison succeed" + "ed",
        "paper reproduction succeed" + "ed",
        "reproduces pap" + "er",
        "matches pap" + "er",
        "performance improv" + "ed",
        "performance regress" + "ed",
        "threshold optimization succeed" + "ed",
        "production threshold select" + "ed",
        "decoder fail" + "ure",
    )
    for path in ARTIFACTS:
        text = _scrub_closed_contexts(path.read_text(encoding="utf-8").lower())
        for phrase in forbidden:
            if phrase in text:
                raise AssertionError("forbidden claim language")


def main() -> int:
    for name in HEAVY_MODULES:
        sys.modules.pop(name, None)

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "controlled_per_sample_export_retry_unavailable_diagnosis"):
        raise AssertionError("B113PSXDI module unexpectedly exported")

    approval = importlib.import_module(
        "cascade_decoding.evaluation.per_sample_export_retry_unavailable_diagnosis_approval"
    )
    metadata = approval.get_per_sample_export_retry_unavailable_diagnosis_approval_metadata()
    approval.validate_per_sample_export_retry_unavailable_diagnosis_approval_metadata(
        metadata
    )

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_per_sample_export_retry_unavailable_diagnosis"
    )
    if any(name in sys.modules for name in HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")
    if not all(path.is_file() for path in ARTIFACTS):
        raise AssertionError("missing B113PSXDI artifact")
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    artifact = json.loads(ARTIFACTS[0].read_text(encoding="utf-8"))
    module.validate_controlled_unavailable_diagnosis_artifact(artifact)
    observed = artifact["observed_unavailable_state"]
    if observed["export_record_mode"] != "per_case_unavailable_records_after_recovery":
        raise AssertionError("unexpected export record mode")
    if observed["unavailable_record_count"] != 8:
        raise AssertionError("unexpected unavailable record count")
    for field in (
        "model_score_available",
        "target_available",
        "prediction_available",
        "baseline_context_available",
        "downstream_threshold_ready",
        "downstream_confusion_ready",
        "downstream_calibration_ready",
        "downstream_paired_ready",
    ):
        if observed[field] is not False:
            raise AssertionError("unavailable state unexpectedly changed")
    if set(artifact["blocker_classification"]["categories"]) != ALLOWED_BLOCKERS:
        raise AssertionError("unexpected blocker category")
    if not artifact["targeted_repair_recommendations"]:
        raise AssertionError("missing targeted repair recommendations")
    if "no_raw_tensor_export_claim" not in artifact["closed_claims"]:
        raise AssertionError("raw tensor export closure missing")

    with ARTIFACTS[1].open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if tuple(rows[0].keys()) != TABLE_COLUMNS:
        raise AssertionError("unexpected reason table columns")
    if len(rows) != len(ALLOWED_BLOCKERS):
        raise AssertionError("unexpected reason table row count")
    for row in rows:
        if row["blocker_category"] not in ALLOWED_BLOCKERS:
            raise AssertionError("unexpected table blocker")
        if row["claim_boundary"] != "descriptive_only_no_claim":
            raise AssertionError("unexpected claim boundary")

    report = ARTIFACTS[2].read_text(encoding="utf-8")
    for section in REPORT_SECTIONS:
        if section not in report:
            raise AssertionError("missing report section")
    module.validate_unavailable_diagnosis_report(report)
    module.validate_controlled_unavailable_diagnosis_generated_files()
    if _artifact_inventory_count() != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")
    _check_claim_language()
    if any(name in sys.modules for name in HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    print("controlled per-sample export retry unavailable diagnosis smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
