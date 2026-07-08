"""Smoke for B125PSXDI controlled follow-up retry unavailable diagnosis."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from cascade_decoding.evaluation.controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison import (
    validate_followup_retry_unavailable_diagnosis_approval,
    validate_controlled_followup_retry_unavailable_diagnosis_artifact,
    validate_followup_retry_unavailable_probe_path_comparison_table,
    validate_followup_retry_unavailable_diagnosis_report,
    validate_controlled_followup_retry_unavailable_diagnosis_generated_files,
    _TABLE_COLUMNS,
    _EXPECTED_RECORD_COUNT,
)

_ROOT = Path(__file__).resolve().parents[2]
_ARTIFACTS = _ROOT / "artifacts"
_EVAL_INIT = _ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"

_B125_DIAG = _ARTIFACTS / "per_sample_diagnostics" / "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json"
_B125_TABLE = _ARTIFACTS / "tables" / "followup_retry_unavailable_probe_path_comparison_table.csv"
_B125_REPORT = _ARTIFACTS / "reports" / "followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md"

_B123_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_followup_retry_after_source_repair_records.jsonl",
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_followup_retry_after_source_repair_summary.json",
    _ARTIFACTS / "tables" / "followup_retry_after_source_repair_availability_table.csv",
    _ARTIFACTS / "reports" / "followup_retry_after_source_repair_report.md",
)
_B121_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_followup_source_repair_after_unavailable_diagnosis.json",
    _ARTIFACTS / "reports" / "followup_source_repair_after_unavailable_diagnosis_report.md",
)
_B119_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_post_repair_per_sample_export_unavailable_diagnosis.json",
    _ARTIFACTS / "tables" / "post_repair_per_sample_export_unavailable_reason_table.csv",
    _ARTIFACTS / "reports" / "post_repair_per_sample_export_unavailable_diagnosis_report.md",
)

_OPTIONAL_DEBUG_CHECKPOINT = _ARTIFACTS / "checkpoints" / "checkpoint_bounded_retraining_debug.pt"
_EXPECTED_ARTIFACT_COUNT = 96

_FORBIDDEN_TABLE_COLS = {
    "accuracy", "precision", "recall", "f1", "failure_fraction",
    "logical_error_rate", "ler", "speed", "latency", "throughput",
    "best_threshold_as_production", "model_better_than_baseline", "model_worse_than_baseline",
}

_FORBIDDEN_REPORT_PATTERNS = [
    "model outperforms", "baseline outperforms", "statistically significant",
    "paper comparison succeeded", "reproduces paper", "matches paper",
    "performance improved", "performance regressed",
    "threshold optimization succeeded", "optimal threshold selected",
    "production threshold selected", "unavailable state proves decoder failure",
    "probe proves performance",
]


def _artifact_count() -> int:
    return sum(1 for p in _ARTIFACTS.rglob("*") if p.is_file())


def _assert_no_repo_bytecode() -> None:
    for path in _ROOT.rglob("*"):
        if path.is_dir() and path.name == "__pycache__":
            raise AssertionError("repo-local pycache must not exist")
        if path.is_file() and path.suffix == ".pyc":
            raise AssertionError("repo-local pyc must not exist")


def main() -> int:
    # B124 approval validation
    validate_followup_retry_unavailable_diagnosis_approval()

    # B123 artifacts
    for p in _B123_ARTIFACTS:
        if not p.is_file():
            raise AssertionError(f"B123PSXRI artifact missing: {p.name}")

    # B121 artifacts
    for p in _B121_ARTIFACTS:
        if not p.is_file():
            raise AssertionError(f"B121PSXRI artifact missing: {p.name}")

    # B119 artifacts
    for p in _B119_ARTIFACTS:
        if not p.is_file():
            raise AssertionError(f"B119PSXDI artifact missing: {p.name}")

    # B125 artifacts exist
    for p in (_B125_DIAG, _B125_TABLE, _B125_REPORT):
        if not p.is_file():
            raise AssertionError(f"B125PSXDI artifact missing: {p.name}")

    # optional debug checkpoint absent
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint must remain absent")

    # artifact inventory
    count = _artifact_count()
    if count != _EXPECTED_ARTIFACT_COUNT:
        raise AssertionError(f"expected artifact inventory {_EXPECTED_ARTIFACT_COUNT}, found {count}")

    # module not exported by __init__.py
    init_text = _EVAL_INIT.read_text(encoding="utf-8")
    if "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison" in init_text:
        raise AssertionError("B125PSXDI module must not be exported by evaluation/__init__.py")

    # validate generated files via module validators
    validate_controlled_followup_retry_unavailable_diagnosis_generated_files()

    # independent JSON schema audit
    artifact = json.loads(_B125_DIAG.read_text(encoding="utf-8"))
    validate_controlled_followup_retry_unavailable_diagnosis_artifact(artifact)
    if artifact.get("approval_policy") != "controlled_b124psxrd_followup_retry_unavailable_diagnosis_approval_gate":
        raise AssertionError("approval_policy mismatch")
    if artifact.get("future_execution_policy") != "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison":
        raise AssertionError("future_execution_policy mismatch")

    # 8 analysis records
    analysis = artifact.get("b123_unavailable_record_analysis", [])
    if len(analysis) != _EXPECTED_RECORD_COUNT:
        raise AssertionError(f"b123_unavailable_record_analysis must have {_EXPECTED_RECORD_COUNT} records")

    # probe context reference-only
    if artifact.get("probe_context_policy") != "weighted_bce_mlp_head_8case_probe_reference_only":
        raise AssertionError("probe_context_policy mismatch")
    if artifact.get("probe_context_interpretation") != "separate_probe_track_reference_only_not_gated_pipeline_success":
        raise AssertionError("probe_context_interpretation mismatch")

    # if probe references absent, explicit absence reason recorded
    if not artifact.get("approved_probe_reference_inputs"):
        if not artifact.get("approved_probe_reference_inputs_absence_reason"):
            raise AssertionError("approved_probe_reference_inputs absent but no absence reason recorded")
    if not artifact.get("approved_probe_source_inputs"):
        if not artifact.get("approved_probe_source_inputs_absence_reason"):
            raise AssertionError("approved_probe_source_inputs absent but no absence reason recorded")

    # no execution flags
    if artifact.get("paper_outcome_value_usage") != "forbidden":
        raise AssertionError("paper_outcome_value_usage must be forbidden")
    if artifact.get("unavailable_state_is_not_decoder_failure") is not True:
        raise AssertionError("unavailable_state_is_not_decoder_failure must be True")
    if artifact.get("pipeline_correctness_only") is not True:
        raise AssertionError("pipeline_correctness_only must be True")
    if artifact.get("weak_checkpoint_context") is not True:
        raise AssertionError("weak_checkpoint_context must be True")

    # closed claims present
    closed = artifact.get("closed_claims", [])
    for claim in (
        "no_decoder_failure_claim_from_unavailable_state",
        "no_repository_performance_claim",
        "no_model_accuracy_claim",
        "no_raw_tensor_export_claim",
    ):
        if claim not in closed:
            raise AssertionError(f"closed_claims missing: {claim}")

    # independent CSV audit
    table_text = _B125_TABLE.read_text(encoding="utf-8")
    validate_followup_retry_unavailable_probe_path_comparison_table(table_text)

    reader = csv.reader(io.StringIO(table_text))
    rows = list(reader)
    header = rows[0]
    if list(header) != list(_TABLE_COLUMNS):
        raise AssertionError("table column mismatch")
    data_rows = [r for r in rows[1:] if any(c.strip() for c in r)]
    if len(data_rows) != _EXPECTED_RECORD_COUNT:
        raise AssertionError(f"table must have {_EXPECTED_RECORD_COUNT} data rows, found {len(data_rows)}")
    if _FORBIDDEN_TABLE_COLS & set(header):
        raise AssertionError(f"table contains forbidden columns: {_FORBIDDEN_TABLE_COLS & set(header)}")

    # independent report audit
    report_text = _B125_REPORT.read_text(encoding="utf-8")
    validate_followup_retry_unavailable_diagnosis_report(report_text)
    _REQUIRED_SECTIONS = [
        "## Scope", "## Approval boundary", "## B123 retry input",
        "## B121 repair input", "## B119 diagnosis input", "## Probe reference context",
        "## Pipeline-correctness boundary", "## Weak-checkpoint context",
        "## B123 unavailable record mode", "## Per-case unavailable analysis",
        "## Probe success path summary", "## Probe-to-gated path comparison",
        "## Integration gap hypotheses", "## Recommended next gates",
        "## What remains closed", "## Required next audit", "## Closed claims",
    ]
    for section in _REQUIRED_SECTIONS:
        if section not in report_text:
            raise AssertionError(f"report missing section: {section}")
    tl = report_text.lower()
    for pattern in _FORBIDDEN_REPORT_PATTERNS:
        if pattern.lower() in tl:
            raise AssertionError(f"report contains forbidden claim language: {pattern}")

    # final artifact count unchanged
    if _artifact_count() != _EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("artifact count changed during smoke")

    _assert_no_repo_bytecode()

    print("controlled follow-up retry unavailable diagnosis with probe path comparison smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
