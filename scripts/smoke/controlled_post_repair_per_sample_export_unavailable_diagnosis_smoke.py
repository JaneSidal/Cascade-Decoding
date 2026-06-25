"""Smoke for controlled B119PSXDI unavailable diagnosis execution."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from cascade_decoding.evaluation.controlled_post_repair_per_sample_export_unavailable_diagnosis import (
    get_controlled_post_repair_per_sample_export_unavailable_diagnosis_plan,
    run_controlled_post_repair_per_sample_export_unavailable_diagnosis,
    validate_existing_controlled_post_repair_per_sample_export_unavailable_diagnosis_artifacts,
    validate_controlled_post_repair_per_sample_export_unavailable_diagnosis_result,
)


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
JSON_PATH = (
    ARTIFACTS
    / "per_sample_diagnostics"
    / "controlled_post_repair_per_sample_export_unavailable_diagnosis.json"
)
TABLE_PATH = (
    ARTIFACTS / "tables" / "post_repair_per_sample_export_unavailable_reason_table.csv"
)
REPORT_PATH = (
    ARTIFACTS / "reports" / "post_repair_per_sample_export_unavailable_diagnosis_report.md"
)
EXPECTED_HEADER = [
    "domain",
    "blocker",
    "observed",
    "evidence_source",
    "interpretation",
    "permitted_next_action",
]
FORBIDDEN_TAXONOMY = {
    "decoder_failure",
    "model_accuracy_failure",
    "checkpoint_performance_failure",
    "logical_error_rate_failure",
    "model_worse_than_baseline",
    "model_better_than_baseline",
    "paper_reproduction_failure",
    "production_readiness_failure",
}
EXPECTED_DOMAINS = [
    "post_repair_record_mode_diagnosis_domain",
    "unavailable_reason_taxonomy_domain",
    "runtime_adapter_connection_diagnosis_domain",
    "target_gt_obs_materialization_diagnosis_domain",
    "model_score_materialization_diagnosis_domain",
    "prediction_materialization_diagnosis_domain",
    "checkpoint_model_binding_diagnosis_domain",
    "same_sample_baseline_context_diagnosis_domain",
    "downstream_readiness_blocker_diagnosis_domain",
    "fallback_preservation_diagnosis_domain",
    "next_repair_recommendation_domain",
]
EXPECTED_BLOCKERS = [
    "post_repair_unavailable_mode_persisted",
    "target_gt_obs_materialization_unavailable_after_targeted_repair",
    "model_score_materialization_unavailable_after_targeted_repair",
    "prediction_materialization_unavailable_after_targeted_repair",
    "same_sample_baseline_context_unavailable_after_targeted_repair",
    "checkpoint_model_binding_or_loading_boundary_unavailable",
    "runtime_adapter_connection_incomplete_or_not_reached",
    "same_sample_generation_or_alignment_not_confirmed",
    "downstream_readiness_blocked_by_missing_materialized_fields",
    "conservative_unavailable_fallback_preserved",
    "requires_followup_source_level_repair_before_next_retry",
]
EXPECTED_OBSERVED_BLOCKERS = {
    "post_repair_unavailable_mode_persisted",
    "checkpoint_model_binding_or_loading_boundary_unavailable",
    "runtime_adapter_connection_incomplete_or_not_reached",
    "same_sample_generation_or_alignment_not_confirmed",
    "downstream_readiness_blocked_by_missing_materialized_fields",
    "conservative_unavailable_fallback_preserved",
    "requires_followup_source_level_repair_before_next_retry",
}


def _artifact_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _b119_artifacts_exist() -> bool:
    return JSON_PATH.is_file() and TABLE_PATH.is_file() and REPORT_PATH.is_file()


def _assert_no_repo_bytecode() -> None:
    for path in ROOT.rglob("*"):
        if path.is_dir() and path.name == "__pycache__":
            raise AssertionError("repo-local pycache must not exist")
        if path.is_file() and path.suffix == ".pyc":
            raise AssertionError("repo-local pyc must not exist")


def _assert_no_forbidden_claims(text: str) -> None:
    scrubbed = text.lower()
    for allowed in (
        "unavailable state is not decoder failure",
        "no decoder failure claim",
        "no model accuracy claim",
        "no checkpoint performance claim",
        "no ler claim",
        "no model-vs-baseline claim",
        "no paper comparison claim",
        "no timing/speedup/throughput claim",
        "no threshold success claim",
        "not_a_performance_interpretation",
    ):
        scrubbed = scrubbed.replace(allowed, "")
    for forbidden in (
        "unavailable state proves decoder failure",
        "model outperforms baseline",
        "baseline outperforms model",
        "model better",
        "model worse",
        "baseline better",
        "baseline worse",
        "paper comparison succeeded",
        "paper reproduction succeeded",
        "reproduces paper",
        "matches paper",
        "performance improved",
        "performance regressed",
        "threshold optimization succeeded",
        "production threshold selected",
    ):
        if forbidden in scrubbed:
            raise AssertionError("forbidden claim language")


def main() -> None:
    plan = get_controlled_post_repair_per_sample_export_unavailable_diagnosis_plan()
    if plan["task_id"] != "B119PSXDI":
        raise AssertionError("unexpected task id")

    artifact_paths = (JSON_PATH, TABLE_PATH, REPORT_PATH)
    starting_count = _artifact_count()
    starting_mtimes = {
        path: path.stat().st_mtime_ns for path in artifact_paths if path.exists()
    }
    if starting_count == 84 and not _b119_artifacts_exist():
        result = run_controlled_post_repair_per_sample_export_unavailable_diagnosis()
    elif starting_count == 87 and _b119_artifacts_exist():
        result = (
            validate_existing_controlled_post_repair_per_sample_export_unavailable_diagnosis_artifacts()
        )
        if {
            path: path.stat().st_mtime_ns for path in artifact_paths if path.exists()
        } != starting_mtimes:
            raise AssertionError("existing B119 artifacts must not be overwritten")
    else:
        raise AssertionError("unexpected B119 smoke artifact state")
    validate_controlled_post_repair_per_sample_export_unavailable_diagnosis_result(
        result
    )

    for path in (JSON_PATH, TABLE_PATH, REPORT_PATH):
        if not path.is_file():
            raise AssertionError("B119 artifact missing")
    if _artifact_count() != 87:
        raise AssertionError("unexpected artifact inventory")

    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    for key in (
        "metadata",
        "source_artifact_checks",
        "source_static_inspection_checks",
        "diagnosis_domains",
        "blocker_taxonomy",
        "observed_blockers",
        "forbidden_taxonomy_absence",
        "downstream_readiness_blockers",
        "next_repair_recommendations",
        "claim_boundary",
        "execution_boundary",
        "generated_artifacts",
    ):
        if key not in data:
            raise AssertionError("diagnosis JSON schema key missing")
    if FORBIDDEN_TAXONOMY & set(data["blocker_taxonomy"]):
        raise AssertionError("forbidden taxonomy approved")
    if data["metadata"]["unavailable_state_is_not_decoder_failure"] is not True:
        raise AssertionError("unavailable-state boundary missing")
    if data["diagnosis_domains"] != EXPECTED_DOMAINS:
        raise AssertionError("diagnosis domains differ")
    if data["blocker_taxonomy"] != EXPECTED_BLOCKERS:
        raise AssertionError("blocker taxonomy differs")
    if not EXPECTED_OBSERVED_BLOCKERS <= set(data["observed_blockers"]):
        raise AssertionError("observed blocker missing")
    if FORBIDDEN_TAXONOMY & set(data["observed_blockers"]):
        raise AssertionError("forbidden taxonomy observed")

    with TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        header = next(csv.reader(handle))
    if header != EXPECTED_HEADER:
        raise AssertionError("unexpected diagnosis table header")

    report = REPORT_PATH.read_text(encoding="utf-8")
    for phrase in (
        "unavailable state is not decoder failure",
        "descriptive-only/no-claim",
        "no decoder failure claim",
        "no model accuracy claim",
        "no checkpoint performance claim",
        "no LER claim",
        "no model-vs-baseline claim",
        "no paper comparison claim",
        "no timing/speedup/throughput claim",
        "no threshold success claim",
    ):
        if phrase not in report:
            raise AssertionError("report required statement missing")
    _assert_no_forbidden_claims(report)
    _assert_no_forbidden_claims(json.dumps(data, sort_keys=True))
    _assert_no_repo_bytecode()

    print("controlled post-repair unavailable diagnosis smoke ok")


if __name__ == "__main__":
    main()
