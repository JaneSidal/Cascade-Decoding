"""Smoke for B124PSXRD follow-up retry unavailable diagnosis approval gate."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.followup_retry_unavailable_diagnosis_approval import (
    get_followup_retry_unavailable_diagnosis_approval_metadata,
    validate_followup_retry_unavailable_diagnosis_approval_metadata,
)

_ROOT = Path(__file__).resolve().parents[2]
_ARTIFACTS = _ROOT / "artifacts"
_EVAL_INIT = _ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"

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
_B125_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
    _ARTIFACTS / "tables" / "followup_retry_unavailable_probe_path_comparison_table.csv",
    _ARTIFACTS / "reports" / "followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
)
_OPTIONAL_DEBUG_CHECKPOINT = _ARTIFACTS / "checkpoints" / "checkpoint_bounded_retraining_debug.pt"

_PRE_B125_ARTIFACT_COUNT = 93
_POST_B125_ARTIFACT_COUNT = 96


def _artifact_count() -> int:
    return sum(1 for p in _ARTIFACTS.rglob("*") if p.is_file())


def _assert_no_repo_bytecode() -> None:
    for path in _ROOT.rglob("*"):
        if path.is_dir() and path.name == "__pycache__":
            raise AssertionError("repo-local pycache must not exist")
        if path.is_file() and path.suffix == ".pyc":
            raise AssertionError("repo-local pyc must not exist")


def main() -> int:
    metadata = get_followup_retry_unavailable_diagnosis_approval_metadata()
    validate_followup_retry_unavailable_diagnosis_approval_metadata(metadata)

    for path in _B123_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("B123PSXRI artifact missing")
    for path in _B121_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("B121PSXRI artifact missing")
    for path in _B119_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("B119PSXDI artifact missing")

    artifact_count = _artifact_count()
    if artifact_count == _PRE_B125_ARTIFACT_COUNT:
        for path in _B125_ARTIFACTS:
            if path.exists():
                raise AssertionError("B125PSXDI artifact must not exist in pre-B125 inventory")
    elif artifact_count == _POST_B125_ARTIFACT_COUNT:
        for path in _B125_ARTIFACTS:
            if not path.is_file():
                raise AssertionError("B125PSXDI artifact missing in post-B125 inventory")
    else:
        raise AssertionError("unexpected artifact inventory count")

    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint must remain absent")

    init_text = _EVAL_INIT.read_text(encoding="utf-8")
    if "followup_retry_unavailable_diagnosis_approval" in init_text:
        raise AssertionError("B124PSXRD module must not be exported by evaluation/__init__.py")

    if metadata.get("source_retry_commit") != "67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3":
        raise AssertionError("source retry commit mismatch")
    if metadata.get("source_retry_export_record_mode") != "per_case_unavailable_records_after_followup_source_repair":
        raise AssertionError("source retry export record mode mismatch")
    if metadata.get("source_retry_jsonl_record_count") != 8:
        raise AssertionError("source retry jsonl record count mismatch")
    if metadata.get("source_retry_maximum_approved_total_per_sample_records") != 8000:
        raise AssertionError("source retry maximum approved total per-sample records mismatch")

    if metadata.get("probe_context_policy") != "weighted_bce_mlp_head_8case_probe_reference_only":
        raise AssertionError("probe context policy mismatch")
    if metadata.get("probe_context_interpretation") != "separate_probe_track_reference_only_not_gated_pipeline_success":
        raise AssertionError("probe context interpretation mismatch")
    if metadata.get("probe_context_tracked_script") != "scripts/probe/weighted_bce_mlp_head_8case_probe.py":
        raise AssertionError("probe context tracked script mismatch")

    scope = metadata.get("future_probe_success_path_comparison_scope")
    if not isinstance(scope, list) or not scope:
        raise AssertionError("probe-success-path comparison scope must be a non-empty list")

    inputs = metadata.get("future_read_only_artifact_inputs")
    if not isinstance(inputs, list) or not inputs:
        raise AssertionError("future read-only artifact inputs must be a non-empty list")

    static_scope = metadata.get("future_static_source_inspection_scope")
    if not isinstance(static_scope, list) or not static_scope:
        raise AssertionError("future static source inspection scope must be a non-empty list")
    required_static_sources = (
        "src/cascade_decoding/evaluation/controlled_followup_retry_after_source_repair.py",
        "src/cascade_decoding/evaluation/controlled_followup_source_repair_after_unavailable_diagnosis.py",
        "src/cascade_decoding/evaluation/followup_retry_after_source_repair_approval.py",
        "src/cascade_decoding/evaluation/followup_retry_unavailable_diagnosis_approval.py",
        "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_unavailable_diagnosis.py",
        "src/cascade_decoding/evaluation/controlled_post_repair_per_sample_export_retry.py",
        "src/cascade_decoding/evaluation/controlled_per_sample_export_retry_after_data_interface_recovery.py",
        "src/cascade_decoding/evaluation/controlled_data_interface_recovery_implementation.py",
        "src/cascade_decoding/evaluation/controlled_targeted_interface_repair.py",
    )
    for src in required_static_sources:
        if src not in static_scope:
            raise AssertionError(f"future static source inspection scope missing: {src}")

    gen_paths = metadata.get("future_generated_artifact_paths")
    if gen_paths != [
        "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
        "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
        "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
    ]:
        raise AssertionError("future generated artifact paths mismatch")

    schema = metadata.get("future_diagnosis_json_schema")
    if not isinstance(schema, dict) or "required_keys" not in schema:
        raise AssertionError("future diagnosis JSON schema malformed")
    required_diag_keys = (
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "source_retry_policy",
        "source_retry_commit",
        "source_retry_audit",
        "source_retry_export_record_mode",
        "source_retry_jsonl_record_count",
        "source_repair_policy",
        "source_repair_audit",
        "source_diagnosis_policy",
        "source_diagnosis_audit",
        "probe_context_policy",
        "probe_context_interpretation",
        "repository_internal_only",
        "result_language_scope",
        "pipeline_correctness_only",
        "weak_checkpoint_context",
        "unavailable_state_is_not_decoder_failure",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "paper_outcome_value_usage",
        "approval_policy",
        "future_execution_policy",
        "approved_retry_inputs",
        "approved_repair_inputs",
        "approved_diagnosis_inputs",
        "approved_probe_reference_inputs",
        "approved_probe_reference_inputs_absence_reason",
        "approved_source_inputs",
        "approved_probe_source_inputs",
        "approved_probe_source_inputs_absence_reason",
        "b123_unavailable_reasons_by_case",
        "b123_unavailable_record_analysis",
        "probe_success_path_summary",
        "probe_to_gated_path_comparison",
        "probe_success_path_comparison",
        "integration_gap_hypotheses",
        "recommended_next_gates",
        "recommended_next_approval",
        "generated_artifact_paths",
        "artifact_inventory_before",
        "artifact_inventory_after_expected",
        "closed_claims",
        "no_model_vs_baseline_better_worse_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
    )
    if list(schema["required_keys"]) != list(required_diag_keys):
        raise AssertionError("future diagnosis JSON schema required_keys mismatch")
    required_field_values = schema.get("required_field_values", {})
    if required_field_values.get("schema_version") != "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison_v0":
        raise AssertionError("future diagnosis JSON schema required_field_values schema_version mismatch")
    if required_field_values.get("pipeline_correctness_only") is not True:
        raise AssertionError("future diagnosis JSON schema required_field_values pipeline_correctness_only mismatch")
    if required_field_values.get("weak_checkpoint_context") is not True:
        raise AssertionError("future diagnosis JSON schema required_field_values weak_checkpoint_context mismatch")
    if required_field_values.get("unavailable_state_is_not_decoder_failure") is not True:
        raise AssertionError("future diagnosis JSON schema required_field_values unavailable_state_is_not_decoder_failure mismatch")

    table_schema = metadata.get("future_comparison_table_schema")
    if not isinstance(table_schema, dict) or "required_columns" not in table_schema:
        raise AssertionError("future comparison table schema malformed")
    required_cols = (
        "case_id",
        "b123_export_record_mode",
        "b123_target_available",
        "b123_model_score_available",
        "b123_prediction_available",
        "b123_baseline_context_available",
        "b123_unavailable_reason_count",
        "probe_reference_available",
        "probe_target_path_observed",
        "probe_score_path_observed",
        "probe_prediction_path_observed",
        "probe_training_included",
        "gated_training_allowed",
        "likely_blocking_stage",
        "proposed_next_gate",
        "pipeline_correctness_only",
        "weak_checkpoint_context",
    )
    if list(table_schema["required_columns"]) != list(required_cols):
        raise AssertionError("future comparison table schema required_columns mismatch")

    report_schema = metadata.get("future_report_schema")
    if not isinstance(report_schema, dict) or "required_sections" not in report_schema:
        raise AssertionError("future report schema malformed")
    required_sections = (
        "approval_policy",
        "source_retry_state",
        "b123_unavailable_reason_summary",
        "probe_success_path_comparison",
        "recommended_next_approval",
        "claim_boundary",
    )
    if list(report_schema["required_sections"]) != list(required_sections):
        raise AssertionError("future report schema required_sections mismatch")
    required_closed = (
        "no_model_vs_baseline_better_worse_claim",
        "no_speedup_latency_throughput_claim",
        "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
    )
    if list(report_schema.get("required_closed_claims", [])) != list(required_closed):
        raise AssertionError("future report schema required_closed_claims mismatch")

    no_claim = metadata.get("future_no_claim_boundary")
    if not isinstance(no_claim, dict):
        raise AssertionError("future no-claim boundary malformed")
    for claim in required_closed:
        if no_claim.get(claim) is not True:
            raise AssertionError("no-claim boundary missing required claim")
    if no_claim.get("no_model_accuracy_claim") is not True:
        raise AssertionError("no-claim boundary missing no_model_accuracy_claim")
    if no_claim.get("no_checkpoint_performance_claim") is not True:
        raise AssertionError("no-claim boundary missing no_checkpoint_performance_claim")
    if no_claim.get("no_decoder_failure_from_unavailable_state") is not True:
        raise AssertionError("no-claim boundary missing no_decoder_failure_from_unavailable_state")

    ops = metadata.get("approved_operations", {})
    for op, approved in ops.items():
        if approved is not False:
            raise AssertionError("forbidden operation must not be approved")

    if metadata.get("paper_outcome_value_usage") != "forbidden":
        raise AssertionError("paper outcome value usage must be forbidden")
    if metadata.get("paper_comparison_scope") != "closed":
        raise AssertionError("paper comparison scope must be closed")
    if metadata.get("repository_internal_only") is not True:
        raise AssertionError("repository_internal_only must be True")
    if metadata.get("result_language_scope") != "descriptive_only_no_claim":
        raise AssertionError("result language scope must be descriptive_only_no_claim")
    if metadata.get("future_docs_or_zip_changes") != "forbidden":
        raise AssertionError("future docs or zip changes must be forbidden")

    if metadata.get("future_artifact_inventory_increment") != 3:
        raise AssertionError("future artifact inventory increment differs")
    if metadata.get("expected_future_artifact_inventory") != 96:
        raise AssertionError("expected future artifact inventory differs")

    if _artifact_count() not in {_PRE_B125_ARTIFACT_COUNT, _POST_B125_ARTIFACT_COUNT}:
        raise AssertionError("artifact count changed during smoke")

    _assert_no_repo_bytecode()

    print("follow-up retry unavailable diagnosis approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
