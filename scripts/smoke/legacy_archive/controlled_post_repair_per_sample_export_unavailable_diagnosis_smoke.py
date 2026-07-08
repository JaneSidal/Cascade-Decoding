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
    "case_id",
    "distance",
    "physical_error_probability",
    "shots",
    "seed",
    "export_record_mode",
    "unavailable_reason_count",
    "primary_blocker_category",
    "target_gt_obs_materialization_available",
    "model_score_materialization_available",
    "prediction_materialization_available",
    "baseline_context_available",
    "downstream_threshold_ready",
    "downstream_confusion_ready",
    "downstream_calibration_ready",
    "downstream_paired_ready",
    "unavailable_state_is_not_decoder_failure",
    "recommended_followup",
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
REQUIRED_TOP_LEVEL = {
    "schema_version",
    "artifact_policy",
    "source_approval_policy",
    "source_retry_policy",
    "source_retry_commit",
    "source_retry_audit",
    "source_retry_export_record_mode",
    "source_retry_jsonl_record_count",
    "source_retry_maximum_approved_total_per_sample_records",
    "source_repair_policy",
    "source_repair_commit",
    "source_repair_audit",
    "repository_internal_only",
    "result_language_scope",
    "pipeline_correctness_only",
    "unavailable_state_is_not_decoder_failure",
    "paper_comparison_scope",
    "paper_reproduction_scope",
    "paper_outcome_value_usage",
    "approved_artifact_inputs",
    "approved_source_inputs",
    "diagnosis_domains",
    "blocker_taxonomy",
    "per_case_unavailable_reason_analysis",
    "aggregate_unavailable_reason_summary",
    "downstream_readiness_diagnosis",
    "next_repair_recommendation",
    "generated_artifact_paths",
    "closed_claims",
}
REQUIRED_DOMAIN_FIELDS = {
    "domain_id",
    "diagnosis_goal",
    "approved_artifact_inputs",
    "approved_source_inputs",
    "observed_b117_evidence",
    "possible_blocker_categories",
    "diagnosis_method",
    "non_goals",
    "claim_boundary",
    "recommended_followup",
}
REQUIRED_CLOSED_CLAIMS = {
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_model_accuracy_claim",
    "no_checkpoint_performance_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
    "no_raw_tensor_export_claim",
    "no_decoder_failure_claim_from_unavailable_state",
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
        *REQUIRED_CLOSED_CLAIMS,
        "no decoder failure claim from unavailable state",
        "no repository performance claim",
        "no model-vs-baseline better/worse claim",
        "diagnosis does not establish model-vs-baseline better/worse",
        "no model accuracy claim",
        "no checkpoint performance claim",
        "no statistical significance claim",
        "no paper comparison claim",
        "no paper reproduction claim",
        "no speedup/latency/throughput claim",
        "no lower/higher ler claim",
        "diagnosis does not establish lower/higher ler",
        "no threshold optimization success claim",
        "no production threshold selection claim",
        "no raw tensor export claim",
        "not_a_performance_interpretation",
    ):
        scrubbed = scrubbed.replace(allowed, "")
    for forbidden in (
        "unavailable state proves " + "decoder failure",
        "model outperforms " + "baseline",
        "baseline outperforms " + "model",
        "model " + "better",
        "model " + "worse",
        "baseline " + "better",
        "baseline " + "worse",
        "paper comparison " + "succeeded",
        "paper reproduction " + "succeeded",
        "reproduces " + "paper",
        "matches " + "paper",
        "performance " + "improved",
        "performance " + "regressed",
        "threshold optimization " + "succeeded",
        "production threshold " + "selected",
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
    missing = REQUIRED_TOP_LEVEL - set(data)
    if missing:
        raise AssertionError("diagnosis JSON schema key missing")
    if FORBIDDEN_TAXONOMY & set(data["blocker_taxonomy"]):
        raise AssertionError("forbidden taxonomy approved")
    if data["unavailable_state_is_not_decoder_failure"] is not True:
        raise AssertionError("unavailable-state boundary missing")
    if [domain["domain_id"] for domain in data["diagnosis_domains"]] != EXPECTED_DOMAINS:
        raise AssertionError("diagnosis domains differ")
    for domain in data["diagnosis_domains"]:
        if set(domain) != REQUIRED_DOMAIN_FIELDS:
            raise AssertionError("diagnosis domain fields differ")
    if data["blocker_taxonomy"] != EXPECTED_BLOCKERS:
        raise AssertionError("blocker taxonomy differs")
    if not EXPECTED_OBSERVED_BLOCKERS <= set(data["observed_blockers"]):
        raise AssertionError("observed blocker missing")
    if FORBIDDEN_TAXONOMY & set(data["observed_blockers"]):
        raise AssertionError("forbidden taxonomy observed")
    if not REQUIRED_CLOSED_CLAIMS <= set(data["closed_claims"]):
        raise AssertionError("closed claim missing")
    analysis = data["per_case_unavailable_reason_analysis"]
    if len(analysis) != 8:
        raise AssertionError("per-case analysis row count differs")
    for record in analysis:
        if record["export_record_mode"] != "per_case_unavailable_records_after_targeted_repair":
            raise AssertionError("per-case export mode differs")
        if record["unavailable_state_is_not_decoder_failure"] is not True:
            raise AssertionError("per-case unavailable boundary missing")
    readiness = data["downstream_readiness_diagnosis"]
    for key in (
        "downstream_threshold_ready",
        "downstream_confusion_ready",
        "downstream_calibration_ready",
        "downstream_paired_ready",
    ):
        if key not in readiness:
            raise AssertionError("downstream readiness key missing")
    for key in ("threshold_ready", "confusion_ready", "calibration_ready", "paired_ready"):
        if key in readiness:
            raise AssertionError("reduced downstream readiness key present")

    with TABLE_PATH.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        rows = list(reader)
    if header != EXPECTED_HEADER:
        raise AssertionError("unexpected diagnosis table header")
    if len(rows) != 8:
        raise AssertionError("unexpected diagnosis table row count")
    for row in rows:
        if row["export_record_mode"] != "per_case_unavailable_records_after_targeted_repair":
            raise AssertionError("table export mode differs")
        if row["unavailable_state_is_not_decoder_failure"].lower() != "true":
            raise AssertionError("table unavailable boundary missing")

    report = REPORT_PATH.read_text(encoding="utf-8")
    for phrase in (
        "# Controlled post-repair unavailable diagnosis report",
        "unavailable state is not decoder failure",
        "descriptive-only/no-claim",
        "## Approval boundary",
        "## Source retry result",
        "## Source repair input",
        "## Pipeline-correctness boundary",
        "## Unavailable state interpretation",
        "## Per-case unavailable reason analysis",
        "## Aggregate unavailable reason summary",
        "## Downstream readiness diagnosis",
        "## Recommended follow-up repair",
        "## What remains closed",
        "## Required next audit",
        "## Closed claims",
        "no decoder failure claim from unavailable state",
        "no repository performance claim",
        "no model-vs-baseline better/worse claim",
        "no model accuracy claim",
        "no checkpoint performance claim",
        "no statistical significance claim",
        "no paper comparison claim",
        "no paper reproduction claim",
        "no lower/higher LER claim",
        "no threshold optimization success claim",
    ):
        if phrase not in report:
            raise AssertionError("report required statement missing")
    _assert_no_forbidden_claims(report)
    _assert_no_forbidden_claims(json.dumps(data, sort_keys=True))
    _assert_no_repo_bytecode()

    print("controlled post-repair unavailable diagnosis smoke ok")


if __name__ == "__main__":
    main()
