"""Smoke for B128PSXIR probe-to-gated integration repair approval."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.probe_to_gated_integration_repair_approval import (
    get_probe_to_gated_integration_repair_approval_metadata,
    validate_probe_to_gated_integration_repair_approval_metadata,
)


_ROOT = Path(__file__).resolve().parents[2]
_ARTIFACTS = _ROOT / "artifacts"
_EVAL_INIT = _ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"

_B127_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "probe_reference_capture_for_gated_integration.json",
    _ARTIFACTS / "tables" / "probe_reference_capture_for_gated_integration_table.csv",
    _ARTIFACTS / "reports" / "probe_reference_capture_for_gated_integration_report.md",
)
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
_B129_ARTIFACTS = (
    _ARTIFACTS / "per_sample_diagnostics" / "controlled_probe_to_gated_integration_repair.json",
    _ARTIFACTS / "tables" / "probe_to_gated_integration_repair_table.csv",
    _ARTIFACTS / "reports" / "probe_to_gated_integration_repair_report.md",
)
_OPTIONAL_DEBUG_CHECKPOINT = _ARTIFACTS / "checkpoints" / "checkpoint_bounded_retraining_debug.pt"
_FUTURE_DOMAINS = (
    "target_gt_obs_extraction_bridge_domain",
    "input_feature_construction_alignment_domain",
    "score_logit_probability_materialization_bridge_domain",
    "prediction_materialization_bridge_domain",
    "record_writer_schema_bridge_domain",
    "unavailable_fallback_preservation_domain",
    "same_sample_alignment_preservation_domain",
    "branch_lineage_reference_preservation_domain",
    "next_retry_readiness_domain",
)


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
    if before_count != 99:
        raise AssertionError("unexpected artifact inventory before smoke")

    metadata = get_probe_to_gated_integration_repair_approval_metadata()
    validate_probe_to_gated_integration_repair_approval_metadata(metadata)

    if _artifact_count() != before_count:
        raise AssertionError("artifact inventory changed during metadata validation")
    for path in _B127_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("B127PSXPC artifact missing")
    for path in _B125_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("B125PSXDI artifact missing")
    for path in _B123_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("B123PSXRI artifact missing")
    for path in _B129_ARTIFACTS:
        if path.exists():
            raise AssertionError("B129PSXIR artifact must not exist yet")
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint must remain absent")

    init_text = _EVAL_INIT.read_text(encoding="utf-8")
    if "probe_to_gated_integration_repair_approval" in init_text:
        raise AssertionError("B128PSXIR module must not be exported by evaluation/__init__.py")

    if metadata.get("selected_next_gate") != "probe_to_gated_inference_only_integration_repair_approval":
        raise AssertionError("selected next gate mismatch")
    if metadata.get("deferred_next_gate") != "bounded_mlp_head_training_integration_approval":
        raise AssertionError("deferred next gate mismatch")
    if metadata.get("future_execution_policy") != "controlled_b129psxir_probe_to_gated_inference_only_integration_repair":
        raise AssertionError("future execution policy mismatch")
    if metadata.get("future_execution_module") != "cascade_decoding.evaluation.controlled_probe_to_gated_integration_repair":
        raise AssertionError("future execution module mismatch")
    if metadata.get("future_read_only_artifact_inputs") != [
        *(str(path.relative_to(_ROOT)) for path in _B127_ARTIFACTS),
        *(str(path.relative_to(_ROOT)) for path in _B125_ARTIFACTS),
        *(str(path.relative_to(_ROOT)) for path in _B123_ARTIFACTS),
    ]:
        raise AssertionError("future read-only artifact input scope mismatch")
    if metadata.get("future_generated_artifact_paths") != [str(path.relative_to(_ROOT)) for path in _B129_ARTIFACTS]:
        raise AssertionError("future generated artifact paths mismatch")
    if [domain["domain_id"] for domain in metadata.get("future_repair_domains", [])] != list(_FUTURE_DOMAINS):
        raise AssertionError("future repair domains mismatch")
    if metadata.get("future_artifact_inventory_increment") != 3:
        raise AssertionError("future artifact inventory increment mismatch")
    if metadata.get("expected_future_artifact_inventory") != 102:
        raise AssertionError("expected future artifact inventory mismatch")
    schema = metadata.get("future_repair_json_schema")
    if not isinstance(schema, dict) or schema.get("schema_version") != "controlled_probe_to_gated_integration_repair_v0":
        raise AssertionError("future output schema mismatch")
    for key in (
        "approved_capture_inputs",
        "approved_diagnosis_inputs",
        "approved_retry_inputs",
        "approved_source_inputs",
        "approved_source_modification_scope",
        "repair_domains",
        "implemented_integration_changes",
        "unavailable_fallback_preservation",
        "same_sample_alignment_preservation",
        "next_retry_readiness",
        "closed_claims",
    ):
        if key not in schema.get("required_keys", []):
            raise AssertionError("future output schema required key missing")
    operations = metadata.get("approved_future_operations")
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
        "bounded_mlp_head_training_execution",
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
        if metadata.get("closed_claims", {}).get(key) is not True:
            raise AssertionError("future no-claim boundary missing required guard")

    if _artifact_count() != 99:
        raise AssertionError("artifact inventory changed during smoke")
    _assert_no_repo_bytecode()

    print("probe-to-gated integration repair approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
