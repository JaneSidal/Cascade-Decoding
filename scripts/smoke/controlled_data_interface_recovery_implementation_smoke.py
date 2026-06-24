"""Smoke check for B109DII controlled data-interface recovery implementation."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
import sys


EXPECTED_ARTIFACT_COUNT = 71
IMPLEMENTATION_ARTIFACT = Path(
    "artifacts/data_interface/controlled_data_interface_recovery_implementation.json"
)
REPORT_ARTIFACT = Path(
    "artifacts/reports/data_interface_recovery_implementation_report.md"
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
REQUIRED_HELPERS = (
    "get_controlled_data_interface_recovery_implementation_policy",
    "normalize_model_score_record",
    "validate_model_score_record_contract",
    "build_unavailable_model_score_reason_records",
    "declare_model_score_artifact_fields",
    "normalize_target_record",
    "validate_target_record_contract",
    "build_unavailable_target_reason_records",
    "declare_target_artifact_fields",
    "normalize_prediction_record",
    "validate_prediction_record_contract",
    "declare_reference_threshold_policy",
    "build_unavailable_prediction_reason_records",
    "normalize_same_sample_baseline_record",
    "validate_same_sample_baseline_contract",
    "build_unavailable_baseline_reason_records",
    "declare_same_sample_alignment_fields",
    "build_downstream_readiness_record",
    "validate_downstream_readiness_contract",
    "declare_per_sample_retry_requirements",
    "declare_threshold_calibration_paired_retry_requirements",
    "build_controlled_data_interface_recovery_implementation_artifact",
    "write_controlled_data_interface_recovery_implementation_artifacts",
    "validate_controlled_data_interface_recovery_implementation_artifact",
    "validate_controlled_data_interface_recovery_implementation_report",
    "validate_controlled_data_interface_recovery_implementation_generated_files",
)


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _assert_missing_rejected(validator) -> None:
    try:
        validator({})
    except ValueError:
        return
    raise AssertionError("validator accepted missing required fields")


def _check_reason_records(records: list[dict[str, str]]) -> None:
    if not isinstance(records, list) or not records:
        raise AssertionError("reason records must be a non-empty list")
    if not all(isinstance(record, dict) for record in records):
        raise AssertionError("reason records must contain dictionaries")


def _scrub_closed_contexts(text: str) -> str:
    for phrase in (
        "no_repository_performance_claim",
        "no_model_vs_baseline_better_worse_claim",
        "no_statistical_significance_claim",
        "no_paper_comparison_claim",
        "no_paper_reproduction_claim",
        "no_generalization_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
        "no repository performance claim is established.",
        "no model-vs-baseline better/worse claim is established.",
        "no statistical significance claim is established.",
        "no paper comparison is established.",
        "no paper reproduction is established.",
        "no lower/higher ler claim is established.",
        "no threshold optimization success is established.",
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
    for path in (IMPLEMENTATION_ARTIFACT, REPORT_ARTIFACT):
        text = _scrub_closed_contexts(path.read_text(encoding="utf-8").lower())
        for phrase in forbidden:
            if phrase in text:
                raise AssertionError("forbidden claim language")


def main() -> int:
    for name in HEAVY_MODULES:
        sys.modules.pop(name, None)

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "controlled_data_interface_recovery_implementation"):
        raise AssertionError("B109DII module unexpectedly exported")

    approval = importlib.import_module(
        "cascade_decoding.evaluation.data_interface_recovery_implementation_approval"
    )
    metadata = approval.get_data_interface_recovery_implementation_approval_metadata()
    approval.validate_data_interface_recovery_implementation_approval_metadata(metadata)

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_data_interface_recovery_implementation"
    )
    for helper_name in REQUIRED_HELPERS:
        if not hasattr(module, helper_name):
            raise AssertionError("missing B109DII helper")

    _check_reason_records(module.build_unavailable_model_score_reason_records())
    _check_reason_records(module.build_unavailable_target_reason_records())
    _check_reason_records(module.build_unavailable_prediction_reason_records())
    _check_reason_records(module.build_unavailable_baseline_reason_records())

    _assert_missing_rejected(module.validate_model_score_record_contract)
    _assert_missing_rejected(module.validate_target_record_contract)
    _assert_missing_rejected(module.validate_prediction_record_contract)
    _assert_missing_rejected(module.validate_same_sample_baseline_contract)
    _assert_missing_rejected(module.validate_downstream_readiness_contract)

    threshold_policy = module.declare_reference_threshold_policy()
    if threshold_policy["reference_threshold"] != 0.5:
        raise AssertionError("unexpected reference threshold")
    if (
        threshold_policy["threshold_policy_scope"]
        != "diagnostic_reference_only_not_production_selection"
    ):
        raise AssertionError("reference threshold policy must be diagnostic-only")

    readiness = module.build_downstream_readiness_record()
    module.validate_downstream_readiness_contract(readiness)
    if readiness["record_complete_for_threshold_sweep"]:
        raise AssertionError("threshold sweep readiness must remain false")
    if readiness["record_complete_for_confusion_metrics"]:
        raise AssertionError("confusion metric readiness must remain false")
    if readiness["record_complete_for_paired_outcome"]:
        raise AssertionError("paired outcome readiness must remain false")

    if not IMPLEMENTATION_ARTIFACT.is_file() or not REPORT_ARTIFACT.is_file():
        raise AssertionError("missing B109DII artifact")
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    artifact = json.loads(IMPLEMENTATION_ARTIFACT.read_text(encoding="utf-8"))
    module.validate_controlled_data_interface_recovery_implementation_artifact(artifact)
    report_text = REPORT_ARTIFACT.read_text(encoding="utf-8")
    module.validate_controlled_data_interface_recovery_implementation_report(report_text)
    for heading in ("## Controlled approval input", "## Source inspection basis"):
        if heading not in report_text:
            raise AssertionError("missing repaired report heading")
    if "Audit-086DII-R1" not in report_text and "Audit-086DII-R2" not in report_text:
        raise AssertionError("missing retry audit wording")
    module.validate_controlled_data_interface_recovery_implementation_generated_files()
    if artifact["checkpoint_loaded"] is not False:
        raise AssertionError("checkpoint_loaded must be false")
    if artifact["checkpoint_deserialized"] is not False:
        raise AssertionError("checkpoint_deserialized must be false")
    if artifact["raw_tensor_export"] is not False:
        raise AssertionError("raw tensor export must remain false")
    if _artifact_inventory_count() != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")

    _check_claim_language()
    if any(name in sys.modules for name in HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    print("controlled data interface recovery implementation smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
