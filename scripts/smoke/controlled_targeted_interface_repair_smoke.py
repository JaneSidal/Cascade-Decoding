"""Smoke validation for controlled B115PSXRI targeted interface repair."""

from __future__ import annotations

import json
from pathlib import Path
import sys


FORBIDDEN_MODULES = {
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
}
JSON_ARTIFACT_PATH = Path(
    "artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json"
)
REPORT_ARTIFACT_PATH = Path("artifacts/reports/targeted_interface_repair_report.md")
OPTIONAL_DEBUG_CHECKPOINT_PATH = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
EXPECTED_ARTIFACT_COUNT = 80
REQUIRED_HOOKS = {
    "target_gt_obs_accessor_hook",
    "model_score_probability_accessor_hook",
    "prediction_materialization_adapter_hook",
    "same_sample_baseline_context_adapter_hook",
    "export_runtime_contract_connection_hook",
    "unavailable_fallback_preservation_hook",
    "downstream_readiness_bridge_hook",
}


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _assert_no_forbidden_imports() -> None:
    forbidden = FORBIDDEN_MODULES & set(sys.modules)
    if forbidden:
        raise AssertionError(f"forbidden optional imports loaded: {sorted(forbidden)}")


def _assert_not_exported_by_init() -> None:
    import cascade_decoding.evaluation as evaluation

    exported = set(getattr(evaluation, "__all__", ()))
    if "controlled_targeted_interface_repair" in exported:
        raise AssertionError("B115 module must not be exported by evaluation.__init__")


def main() -> int:
    _assert_no_forbidden_imports()
    _assert_not_exported_by_init()

    from cascade_decoding.evaluation.controlled_targeted_interface_repair import (
        validate_controlled_targeted_interface_repair_artifact,
        validate_controlled_targeted_interface_repair_generated_files,
        validate_targeted_interface_repair_approval,
        validate_targeted_interface_repair_report,
    )
    from cascade_decoding.evaluation.targeted_interface_repair_approval import (
        validate_targeted_interface_repair_approval_metadata,
    )

    _assert_no_forbidden_imports()
    metadata = validate_targeted_interface_repair_approval()
    validate_targeted_interface_repair_approval_metadata(metadata)
    if not JSON_ARTIFACT_PATH.is_file() or not REPORT_ARTIFACT_PATH.is_file():
        raise AssertionError("B115 artifacts must exist before smoke")
    if _artifact_count() != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise AssertionError("optional debug checkpoint must remain absent")

    artifact = json.loads(JSON_ARTIFACT_PATH.read_text(encoding="utf-8"))
    validate_controlled_targeted_interface_repair_artifact(artifact)
    validate_controlled_targeted_interface_repair_generated_files()
    report = REPORT_ARTIFACT_PATH.read_text(encoding="utf-8")
    validate_targeted_interface_repair_report(report)

    hooks = artifact["implemented_repair_hooks"]
    if not REQUIRED_HOOKS.issubset(hooks):
        raise AssertionError("required B115 hooks are missing")
    boundary = artifact["pipeline_correctness_boundary"]
    if boundary["current_checkpoint_context"] != "weakly_trained_debug_level":
        raise AssertionError("pipeline boundary missing weak checkpoint context")
    protocol = artifact["same_sample_alignment_protocol"]
    if protocol["independent_resampling"] != "forbidden":
        raise AssertionError("same-sample protocol must forbid resampling")
    fallback = artifact["fallback_preservation"]
    if fallback["raw_tensor_export"] is not False:
        raise AssertionError("raw tensor export must remain false")
    readiness = artifact["post_repair_retry_readiness"]
    next_gates = tuple(readiness["recommended_next_gates"])
    if next_gates != (
        "B116PSXRR_post_repair_per_sample_export_retry_approval",
        "B117PSXRI_post_repair_per_sample_export_retry_execution",
    ):
        raise AssertionError("post-repair retry gates differ")
    if artifact["closed_claims"] != metadata["closed_claims"]:
        raise AssertionError("closed claim list differs from B114 approval")
    _assert_no_forbidden_imports()
    print("controlled targeted interface repair smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
