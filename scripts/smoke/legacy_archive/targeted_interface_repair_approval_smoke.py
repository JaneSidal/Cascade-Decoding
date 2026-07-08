"""Smoke check for B114PSXR targeted interface repair approval."""

import importlib
from pathlib import Path
import sys


EXPECTED_ARTIFACT_COUNT = 78
B113_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_per_sample_export_retry_unavailable_diagnosis.json"),
    Path("artifacts/tables/per_sample_export_retry_unavailable_reason_table.csv"),
    Path("artifacts/reports/per_sample_export_retry_unavailable_diagnosis_report.md"),
)
FUTURE_ARTIFACTS = (
    Path("artifacts/per_sample_diagnostics/controlled_targeted_interface_repair.json"),
    Path("artifacts/reports/targeted_interface_repair_report.md"),
)
OPTIONAL_DEBUG_CHECKPOINT = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
HEAVY_MODULES = (
    "torch",
    "stim",
    "pymatching",
    "numpy",
    "matplotlib",
    "pandas",
    "scipy",
)


def _artifact_inventory_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def main() -> int:
    for name in HEAVY_MODULES:
        sys.modules.pop(name, None)

    evaluation = importlib.import_module("cascade_decoding.evaluation")
    if hasattr(evaluation, "targeted_interface_repair_approval"):
        raise AssertionError("B114PSXR module unexpectedly exported")

    module = importlib.import_module(
        "cascade_decoding.evaluation.targeted_interface_repair_approval"
    )
    if any(name in sys.modules for name in HEAVY_MODULES):
        raise AssertionError("unexpected heavy dependency import")

    metadata = module.get_targeted_interface_repair_approval_metadata()
    module.validate_targeted_interface_repair_approval_metadata(metadata)

    if not all(path.is_file() for path in B113_ARTIFACTS):
        raise AssertionError("missing B113PSXDI artifact")
    if any(path.exists() for path in FUTURE_ARTIFACTS):
        raise AssertionError("future B115PSXRI artifact already exists")
    if OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint exists")
    if _artifact_inventory_count() != EXPECTED_ARTIFACT_COUNT:
        raise AssertionError("unexpected artifact inventory count")

    if metadata["future_execution_policy"] != (
        "controlled_b115psxri_targeted_interface_repair_implementation"
    ):
        raise AssertionError("unexpected future execution policy")
    if metadata["future_per_sample_export_allowed"]:
        raise AssertionError("per-sample export unexpectedly approved")
    if metadata["future_model_inference_allowed"]:
        raise AssertionError("model inference unexpectedly approved")
    if metadata["future_checkpoint_loading_allowed"]:
        raise AssertionError("checkpoint loading unexpectedly approved")
    if metadata["future_torch_execution_allowed"]:
        raise AssertionError("torch execution unexpectedly approved")
    if metadata["future_d7_execution_allowed"]:
        raise AssertionError("d=7 unexpectedly approved")

    boundary = metadata["pipeline_correctness_boundary"]
    if boundary["boundary_policy"] != "pipeline_correctness_only":
        raise AssertionError("missing pipeline correctness boundary")
    if boundary["current_checkpoint_role"] != (
        "pipeline_debug_checkpoint_not_performance_checkpoint"
    ):
        raise AssertionError("missing weak checkpoint boundary")

    protocol = metadata["same_sample_alignment_protocol"]
    if protocol["protocol_policy"] != "fixed_seed_same_sample_alignment_required":
        raise AssertionError("missing same-sample alignment protocol")
    if not protocol["generate_once_per_case"]:
        raise AssertionError("same-sample generation must be once per case")
    if not protocol["forbid_independent_resampling"]:
        raise AssertionError("independent resampling must remain forbidden")

    expected_steps = (
        "fixed_seed_same_sample_generation_protocol",
        "target_gt_obs_accessor",
        "model_score_logit_probability_accessor",
        "prediction_materialization_adapter",
        "export_runtime_contract_connection",
        "unavailable_fallback_preservation",
        "same_sample_pymatching_baseline_adapter",
        "downstream_readiness_bridge",
        "post_repair_retry_readiness",
    )
    observed_steps = tuple(
        step["step_id"] for step in metadata["implementation_order_requirements"]
    )
    if observed_steps != expected_steps:
        raise AssertionError("implementation order differs")

    print("targeted interface repair approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
