"""Smoke check for B123PSXRI follow-up retry after source repair artifacts."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import cascade_decoding.evaluation.controlled_followup_retry_after_source_repair as b123


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"
OPTIONAL_DEBUG_CHECKPOINT = (
    ROOT / "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
EXPECTED_ARTIFACT_COUNT = 93
ALLOWED_MODES = {
    "per_sample_records_available_after_followup_source_repair",
    "per_case_unavailable_records_after_followup_source_repair",
}
FORBIDDEN_REPORT_PHRASES = (
    "unavailable state proves decoder failure",
    "model outperforms baseline",
    "baseline outperforms model",
    "benchmark superiority",
    "statistically significant",
    "paper comparison succeeded",
    "paper reproduction succeeded",
    "reproduces paper",
    "matches paper",
    "performance improved",
    "performance regressed",
    "threshold optimization succeeded",
    "optimal threshold selected",
    "production threshold selected",
)


def _artifact_inventory_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _read_records() -> list[dict[str, object]]:
    lines = (ROOT / b123.RECORDS_PATH).read_text(encoding="utf-8").splitlines()
    assert lines
    return [json.loads(line) for line in lines]


def _assert_reason_shape(records: list[dict[str, object]]) -> None:
    for record in records:
        reasons = record["unavailable_field_reasons"]
        assert isinstance(reasons, list)
        assert reasons
        for reason in reasons:
            assert isinstance(reason, dict)
            assert set(reason) == {"reason_code", "field", "detail"}


def _assert_summary(summary: dict[str, object], records: list[dict[str, object]]) -> None:
    mode = summary["export_record_mode"]
    assert mode in ALLOWED_MODES
    assert {record["export_record_mode"] for record in records} == {mode}
    if mode == "per_sample_records_available_after_followup_source_repair":
        assert len(records) == 8000
    else:
        assert len(records) == 8
    assert summary["schema_version"] == b123.SCHEMA_VERSION
    assert summary["artifact_policy"] == b123.ARTIFACT_POLICY
    assert summary["source_approval_policy"] == b123.SOURCE_APPROVAL_POLICY
    assert summary["source_repair_policy"] == b123.SOURCE_REPAIR_POLICY
    assert summary["source_diagnosis_policy"] == b123.SOURCE_DIAGNOSIS_POLICY
    assert summary["repository_internal_only"] is True
    assert summary["result_language_scope"] == b123.RESULT_LANGUAGE_SCOPE
    assert summary["pipeline_correctness_only"] is True
    assert summary["weak_checkpoint_context"] is True
    assert summary["paper_comparison_scope"] == "closed"
    assert summary["paper_reproduction_scope"] == "closed"
    assert summary["paper_outcome_value_usage"] == "forbidden"
    assert summary["approved_case_count"] == 8
    assert summary["approved_distances"] == [3, 5]
    assert summary["approved_physical_error_probabilities"] == [0.001, 0.003]
    assert summary["approved_shots_per_case"] == 1000
    assert summary["approved_seeds"] == [0, 1]
    assert summary["maximum_approved_total_per_sample_records_if_fully_materialized"] == 8000
    assert summary["generated_artifact_paths"] == [
        str(path) for path in b123.GENERATED_ARTIFACT_PATHS
    ]
    assert isinstance(summary["checkpoint_policy"], dict)
    assert isinstance(summary["inference_policy"], dict)
    assert isinstance(summary["target_generation_policy"], dict)
    assert isinstance(summary["same_sample_alignment_protocol"], dict)
    assert isinstance(summary["source_repair_context"], dict)
    assert isinstance(summary["baseline_policy"], dict)
    assert isinstance(summary["availability_summary"], dict)
    readiness = summary["downstream_readiness"]
    assert set(b123.DOWNSTREAM_LONG_KEYS) <= set(readiness)
    assert not {"threshold_ready", "confusion_ready", "calibration_ready", "paired_ready"} & set(readiness)
    for key in b123.DOWNSTREAM_LONG_KEYS:
        assert readiness[key] is False
    assert isinstance(summary["remaining_unavailable_state"], dict)
    assert summary["closed_claims"] == list(b123.CLOSED_CLAIMS)
    for key in (
        "raw_tensor_export",
        "checkpoint_artifact_created",
        "threshold_sweep_run",
        "calibration_run",
        "training_or_retraining_run",
        "benchmark_or_evaluation_run",
        "timing_or_performance_measurement_run",
        "d7_cases_run",
        "paper_comparison_opened",
        "paper_outcome_values_used",
    ):
        assert summary[key] is False


def _assert_table() -> None:
    with (ROOT / b123.TABLE_PATH).open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows
    assert tuple(rows[0].keys()) == b123.CSV_HEADER
    assert len(rows) == 8
    forbidden = {
        "threshold_ready",
        "confusion_ready",
        "calibration_ready",
        "paired_ready",
        "accuracy",
        "precision",
        "recall",
        "f1",
        "failure_fraction",
        "logical_error_rate",
        "speed",
        "latency",
        "throughput",
    }
    assert not forbidden & set(rows[0].keys())


def _assert_report() -> None:
    text = (ROOT / b123.REPORT_PATH).read_text(encoding="utf-8")
    for section in b123.REPORT_SECTIONS:
        assert section in text
    required = (
        "repository-internal descriptive-only/no-claim scope",
        "B122PSXRR approval is the controlling input",
        "B121PSXRI follow-up source repair artifacts are the repair input",
        "B119PSXDI diagnosis artifacts are the diagnosis input",
        "Only approved d=3,d=5 bounded cases were attempted",
        "Fixed-seed same-sample alignment was required",
        "weakly trained/debug-level and not a performance checkpoint",
        "sample-level record materialization only",
        "B123PSXRI does not establish repository performance",
        "B123PSXRI does not establish model accuracy",
        "B123PSXRI does not establish checkpoint performance",
        "B123PSXRI does not establish model-vs-baseline better/worse",
        "B123PSXRI does not establish statistical significance",
        "B123PSXRI does not establish lower/higher LER",
        "B123PSXRI does not establish paper comparison",
        "B123PSXRI does not establish paper reproduction",
        "B123PSXRI does not select a production threshold",
        "Audit-100PSXRI is required next audit after B123PSXRI",
    )
    for phrase in required:
        assert phrase in text
    lowered = text.lower()
    for phrase in FORBIDDEN_REPORT_PHRASES:
        assert phrase not in lowered


def main() -> None:
    b123.validate_followup_retry_after_source_repair_approval()
    b123.validate_source_repair_artifacts()
    b123.validate_source_diagnosis_artifacts()
    for path in b123.GENERATED_ARTIFACT_PATHS:
        assert (ROOT / path).is_file()
    assert _artifact_inventory_count() == EXPECTED_ARTIFACT_COUNT
    assert not OPTIONAL_DEBUG_CHECKPOINT.exists()
    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    assert "controlled_followup_retry_after_source_repair" not in init_text

    b123.validate_controlled_followup_retry_generated_files()
    records = _read_records()
    _assert_reason_shape(records)
    summary = json.loads((ROOT / b123.SUMMARY_PATH).read_text(encoding="utf-8"))
    _assert_summary(summary, records)
    _assert_table()
    _assert_report()

    print("controlled follow-up retry after source repair smoke ok")


if __name__ == "__main__":
    main()
