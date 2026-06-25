"""Smoke for controlled B119PSXDI unavailable diagnosis execution."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from cascade_decoding.evaluation.controlled_post_repair_per_sample_export_unavailable_diagnosis import (
    get_controlled_post_repair_per_sample_export_unavailable_diagnosis_plan,
    run_controlled_post_repair_per_sample_export_unavailable_diagnosis,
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


def _artifact_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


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

    result = run_controlled_post_repair_per_sample_export_unavailable_diagnosis()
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
