"""Smoke checks for B148 retry after target-source input-contract repair."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import retry_after_target_source_input_contract_repair as retry


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def _read_jsonl(path: Path) -> list[dict[str, object]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    assert _artifact_count() == 132
    retry.validate_retry_after_target_source_input_contract_repair_generated_files()

    records_path = ROOT / retry.GENERATED_ARTIFACT_PATHS[0]
    summary_path = ROOT / retry.GENERATED_ARTIFACT_PATHS[1]
    table_path = ROOT / retry.GENERATED_ARTIFACT_PATHS[2]
    report_path = ROOT / retry.GENERATED_ARTIFACT_PATHS[3]
    for path in (records_path, summary_path, table_path, report_path):
        assert path.is_file()

    records = _read_jsonl(records_path)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    retry.validate_retry_records(records)
    retry.validate_retry_summary(summary)

    assert summary["schema_version"] == retry.SCHEMA_VERSION
    assert summary["artifact_policy"] == retry.ARTIFACT_POLICY
    assert summary["task_id"] == "B148PSXTR"
    assert summary["record_count"] == len(records) == 8
    assert summary["generated_artifact_inventory_delta"] == 4
    assert summary["generated_artifact_paths"] == [
        str(path) for path in retry.GENERATED_ARTIFACT_PATHS
    ]
    assert summary["input_contract_status"]["status"] == "PRESENT"
    assert summary["same_sample_target_source_policy"]["status"] == "PASS"
    assert summary["target_source_payload_status"]["status"] in {"PRESENT", "MISSING"}
    assert summary["target_source_provenance_status"]["status"] in {"PASS", "UNKNOWN"}
    assert summary["same_sample_identity_status"]["status"] in {"PASS", "UNKNOWN"}
    assert isinstance(summary["selected_target_field_counts"], dict)
    assert isinstance(summary["unavailable_reason_counts"], dict)
    assert summary["target_value_fabrication_check"]["status"] == "PASS"
    assert summary["target_value_fabrication_check"]["no_target_value_invented"]
    assert summary["target_value_fabrication_check"]["target_not_prediction_derived"]
    assert summary["target_value_fabrication_check"]["target_not_score_derived"]

    for record in records:
        assert set(record) == set(retry.REQUIRED_RECORD_KEYS)
        assert not (set(record) & retry.FORBIDDEN_RECORD_KEYS)
        assert record["target_available"] is (
            record["target_value_if_available"] is not None
        )
        assert record["gt_obs_available"] is (
            record["gt_obs_if_available"] is not None
        )
        if record["target_available"]:
            assert record["selected_target_field_if_available"] is not None
            assert record["target_source_provenance"] is not None
            assert record["same_sample_identity"] is not None
        else:
            assert record["selected_target_field_if_available"] is None
            assert record["unavailable_field_reasons"]
        assert record["observed_structural_consistency"]["status"] == "PASS"
        assert record["repository_internal_only"] is True
        assert record["pipeline_correctness_only"] is True
        assert record["unavailable_state_is_not_decoder_failure"] is True

    forbidden = summary["forbidden_actions_preserved"]
    for key in (
        "invent_target_values",
        "derive_target_from_prediction",
        "derive_target_from_model_scores",
        "model_inference",
        "checkpoint_loading",
        "checkpoint_deserialization",
        "torch_execution",
        "stim_execution",
        "pymatching_execution",
        "training",
        "retraining",
        "benchmark_timing_d7",
        "metric_computation",
        "ler_computation",
        "accuracy_computation",
        "confusion_metric_computation",
        "statistical_significance",
        "paper_comparison",
        "performance_claim",
        "score_prediction_repair",
        "raw_tensor_export",
        "optional_debug_checkpoint_usage",
    ):
        assert forbidden[key] is False
    assert all(value is False for value in forbidden.values())

    boundary = summary["execution_boundary_metadata"]
    assert boundary["retry_execution"] is True
    assert boundary["export_materialization"] == "approved_b148_artifacts_only"
    assert boundary["model_inference"] is False
    assert boundary["metric_computation"] is False
    assert boundary["score_prediction_repair"] is False

    claims = summary["claim_boundaries"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_target_materialization_as_model_correctness_claim"] is True
    assert claims["no_model_accuracy_claim"] is True
    assert claims["no_paper_comparison_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True
    assert all(value is True for value in claims.values())

    table_rows = list(csv.DictReader(table_path.read_text(encoding="utf-8").splitlines()))
    assert len(table_rows) == len(records)
    assert list(table_rows[0]) == list(retry.CSV_COLUMNS)
    report = report_path.read_text(encoding="utf-8")
    assert "## Scope" in report
    assert "## Claim boundaries" in report
    assert "No target value was invented" in report

    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("retry after target source input contract repair smoke ok")


if __name__ == "__main__":
    main()
