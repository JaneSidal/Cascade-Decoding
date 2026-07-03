"""Validation smoke for B129PSXIR probe-to-gated integration repair."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.controlled_probe_to_gated_integration_repair import (
    build_implemented_integration_changes,
    build_repair_domains,
    validate_probe_to_gated_integration_repair_approval,
    validate_probe_to_gated_integration_repair_generated_files,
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


def _artifact_count() -> int:
    return sum(1 for path in _ARTIFACTS.rglob("*") if path.is_file())


def _assert_no_repo_bytecode() -> None:
    for path in _ROOT.rglob("*"):
        if path.is_dir() and path.name == "__pycache__":
            raise AssertionError("repo-local pycache must not exist")
        if path.is_file() and path.suffix == ".pyc":
            raise AssertionError("repo-local pyc must not exist")


def main() -> int:
    validate_probe_to_gated_integration_repair_approval()
    for path in _B127_ARTIFACTS + _B125_ARTIFACTS + _B123_ARTIFACTS + _B129_ARTIFACTS:
        if not path.is_file():
            raise AssertionError("required approved artifact missing")
    if _artifact_count() != 102:
        raise AssertionError("unexpected artifact inventory")
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint must remain absent")
    init_text = _EVAL_INIT.read_text(encoding="utf-8")
    if "controlled_probe_to_gated_integration_repair" in init_text:
        raise AssertionError("B129PSXIR module must not be exported by evaluation/__init__.py")
    validate_probe_to_gated_integration_repair_generated_files()
    domains = build_repair_domains()
    if len(domains) != 9:
        raise AssertionError("repair domain count mismatch")
    changes = build_implemented_integration_changes()
    for bridge_id in (
        "target_gt_obs_extraction_bridge",
        "input_feature_construction_alignment_bridge",
        "score_logit_probability_materialization_bridge",
        "prediction_materialization_bridge",
        "record_writer_schema_bridge",
        "unavailable_fallback_preservation",
        "same_sample_alignment_preservation",
        "branch_lineage_reference_preservation",
        "next_retry_readiness",
    ):
        if bridge_id not in changes:
            raise AssertionError("implemented integration change missing")
    _assert_no_repo_bytecode()
    print("controlled probe-to-gated integration repair smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
