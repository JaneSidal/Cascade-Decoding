"""Smoke check for B107DII controlled data-interface inspection artifacts."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
import sys


EXPECTED_ARTIFACT_COUNT = 69
INSPECTION_ARTIFACT = Path(
    "artifacts/data_interface/controlled_data_interface_inspection.json"
)
REPORT_ARTIFACT = Path("artifacts/reports/data_interface_recovery_inspection_report.md")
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
    for path in (INSPECTION_ARTIFACT, REPORT_ARTIFACT):
        text = _scrub_closed_contexts(path.read_text(encoding="utf-8").lower())
        for phrase in forbidden:
            if phrase in text:
                raise AssertionError("forbidden claim language")


def main() -> int:
    for name in HEAVY_MODULES:
        sys.modules.pop(name, None)

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "controlled_data_interface_inspection"):
        raise AssertionError("B107DII module unexpectedly exported")

    approval = importlib.import_module(
        "cascade_decoding.evaluation.data_interface_recovery_approval"
    )
    approval_metadata = approval.get_data_interface_recovery_approval_metadata()
    approval.validate_data_interface_recovery_approval_metadata(approval_metadata)

    module = importlib.import_module(
        "cascade_decoding.evaluation.controlled_data_interface_inspection"
    )
    if not INSPECTION_ARTIFACT.is_file() or not REPORT_ARTIFACT.is_file():
        raise AssertionError("missing B107DII artifact")
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")

    artifact = json.loads(INSPECTION_ARTIFACT.read_text(encoding="utf-8"))
    module.validate_controlled_data_interface_inspection_artifact(artifact)
    module.validate_controlled_data_interface_recovery_inspection_report(
        REPORT_ARTIFACT.read_text(encoding="utf-8")
    )
    module.validate_controlled_data_interface_inspection_generated_files()

    required_domains = {
        "model_output_interface_domain",
        "target_gt_obs_extraction_domain",
        "prediction_materialization_domain",
        "same_sample_baseline_alignment_domain",
        "artifact_schema_contract_domain",
        "retry_gate_recommendation_domain",
    }
    observed_domains = {
        domain["domain_id"] for domain in artifact["inspection_domains"]
    }
    if observed_domains != required_domains:
        raise AssertionError("unexpected inspection domains")
    if artifact["checkpoint_loaded"] is not False:
        raise AssertionError("checkpoint_loaded must be false")
    if artifact["optional_debug_checkpoint_used"] is not False:
        raise AssertionError("optional debug checkpoint must not be used")
    if "no_raw_tensor_export_claim" not in artifact["closed_claims"]:
        raise AssertionError("raw tensor export claim must remain closed")
    for blocker in (
        "score_probability_not_materialized_to_artifact",
        "target_gt_obs_not_materialized_to_artifact",
        "prediction_outcome_not_materialized_to_artifact",
        "same_sample_baseline_not_materialized_to_artifact",
        "downstream_threshold_calibration_paired_blocked",
    ):
        if blocker not in artifact["data_interface_blockers"]:
            raise AssertionError("missing data-interface blocker")
    for gate in (
        "B108DIF_data_interface_recovery_implementation_approval",
        "B109DII_controlled_data_interface_recovery_implementation",
        "B110PSX_retry_per_sample_export_after_data_interface_recovery",
        "threshold_sweep_retry_after_score_target_export",
        "calibration_after_score_probability_export",
        "paired_outcome_after_same_sample_baseline_export",
    ):
        if gate not in artifact["recommended_next_gates"]:
            raise AssertionError("missing next gate")

    _check_claim_language()
    if _artifact_inventory_count() != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")
    if any(name in sys.modules for name in HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    print("controlled data interface inspection smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
