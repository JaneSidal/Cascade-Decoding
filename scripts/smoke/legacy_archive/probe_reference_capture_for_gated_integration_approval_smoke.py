"""Smoke for B126PSXGA probe-reference capture approval gate."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.probe_reference_capture_for_gated_integration_approval import (
    get_probe_reference_capture_for_gated_integration_approval_metadata,
    validate_probe_reference_capture_for_gated_integration_approval_metadata,
)


_ROOT = Path(__file__).resolve().parents[2]
_ARTIFACTS = _ROOT / "artifacts"
_EVAL_INIT = _ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"

_B125_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
    _ARTIFACTS / "tables" / "followup_retry_unavailable_probe_path_comparison_table.csv",
    _ARTIFACTS / "reports" / "followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
)
_B123_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_followup_retry_after_source_repair_records.jsonl",
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_followup_retry_after_source_repair_summary.json",
    _ARTIFACTS / "tables" / "followup_retry_after_source_repair_availability_table.csv",
    _ARTIFACTS / "reports" / "followup_retry_after_source_repair_report.md",
)
_B127_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "probe_reference_capture_for_gated_integration.json",
    _ARTIFACTS / "tables" / "probe_reference_capture_for_gated_integration_table.csv",
    _ARTIFACTS / "reports" / "probe_reference_capture_for_gated_integration_report.md",
)
_OPTIONAL_DEBUG_CHECKPOINT = _ARTIFACTS / "checkpoints" / "checkpoint_bounded_retraining_debug.pt"


def _artifact_count() -> int:
    return sum(1 for p in _ARTIFACTS.rglob("*") if p.is_file())


def _assert_no_repo_bytecode() -> None:
    for path in _ROOT.rglob("*"):
        if path.is_dir() and path.name == "__pycache__":
            raise AssertionError("repo-local pycache must not exist")
        if path.is_file() and path.suffix == ".pyc":
            raise AssertionError("repo-local pyc must not exist")


def main() -> int:
    before_count = _artifact_count()
    if before_count != 96:
        raise AssertionError("unexpected artifact inventory before smoke")

    metadata = get_probe_reference_capture_for_gated_integration_approval_metadata()
    validate_probe_reference_capture_for_gated_integration_approval_metadata(metadata)

    if _artifact_count() != before_count:
        raise AssertionError("artifact inventory changed during metadata validation")

    for path in _B125_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("B125PSXDI artifact missing")
    for path in _B123_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("B123PSXRI artifact missing")
    for path in _B127_ARTIFACTS:
        if path.exists():
            raise AssertionError("B127PSXPC artifact must not exist yet")
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint must remain absent")

    init_text = _EVAL_INIT.read_text(encoding="utf-8")
    if "probe_reference_capture_for_gated_integration_approval" in init_text:
        raise AssertionError("B126PSXGA module must not be exported by evaluation/__init__.py")

    if metadata.get("selected_next_gate") != "branch_reconciliation_or_probe_reference_capture_approval":
        raise AssertionError("selected next gate mismatch")
    if metadata.get("future_execution_policy") != "controlled_b127psxpc_probe_reference_capture_for_gated_integration":
        raise AssertionError("future execution policy mismatch")
    if metadata.get("future_execution_module") != "cascade_decoding.evaluation.controlled_probe_reference_capture_for_gated_integration":
        raise AssertionError("future execution module mismatch")
    if metadata.get("future_execution_smoke") != "scripts/smoke/controlled_probe_reference_capture_for_gated_integration_smoke.py":
        raise AssertionError("future execution smoke mismatch")
    if metadata.get("probe_context_policy") != "weighted_bce_mlp_head_8case_probe_reference_only":
        raise AssertionError("probe context policy mismatch")
    if metadata.get("probe_context_interpretation") != "separate_probe_track_reference_only_not_gated_pipeline_success":
        raise AssertionError("probe context interpretation mismatch")

    expected_inputs = [
        "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
        "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
        "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
        "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl",
        "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json",
        "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
        "artifacts/reports/followup_retry_after_source_repair_report.md",
    ]
    if metadata.get("future_read_only_artifact_inputs") != expected_inputs:
        raise AssertionError("future read-only artifact inputs mismatch")

    expected_outputs = [
        "artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json",
        "artifacts/tables/probe_reference_capture_for_gated_integration_table.csv",
        "artifacts/reports/probe_reference_capture_for_gated_integration_report.md",
    ]
    if metadata.get("future_generated_artifact_paths") != expected_outputs:
        raise AssertionError("future generated artifact paths mismatch")

    schema = metadata.get("future_capture_json_schema")
    if not isinstance(schema, dict) or schema.get("schema_version") != "controlled_probe_reference_capture_for_gated_integration_v0":
        raise AssertionError("future output schema mismatch")
    for key in (
        "approved_diagnosis_inputs",
        "approved_retry_inputs",
        "approved_probe_reference_inputs",
        "approved_probe_source_inputs",
        "probe_reference_availability",
        "captured_probe_path_summary",
        "gated_integration_gap_context",
        "probe_to_gated_integration_requirements",
        "closed_claims",
    ):
        if key not in schema.get("required_keys", []):
            raise AssertionError("future output schema required key missing")

    closed_claims = metadata.get("closed_claims")
    if not isinstance(closed_claims, dict) or not closed_claims:
        raise AssertionError("future no-claim boundary malformed")
    for key in (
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
    ):
        if closed_claims.get(key) is not True:
            raise AssertionError("future no-claim boundary missing required guard")

    operations = metadata.get("approved_future_operations")
    if not isinstance(operations, dict):
        raise AssertionError("approved future operations malformed")
    for key in (
        "probe_execution",
        "b123_rerun",
        "retry_export_materialization",
        "model_inference",
        "checkpoint_loading",
        "checkpoint_deserialization",
        "stim_execution",
        "pymatching_execution",
        "torch_execution",
        "training",
        "retraining",
        "threshold_sweep",
        "calibration",
        "benchmark_evaluation",
        "timing_performance_measurement",
        "d7_cases",
        "raw_tensor_export",
        "paper_comparison",
        "production_threshold_selection",
    ):
        if operations.get(key) is not False:
            raise AssertionError("forbidden future operation must remain false")

    if _artifact_count() != 96:
        raise AssertionError("artifact inventory changed during smoke")
    _assert_no_repo_bytecode()

    print("probe reference capture approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
