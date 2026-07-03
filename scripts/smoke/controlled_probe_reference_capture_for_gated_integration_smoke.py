"""Validation-only smoke for B127PSXPC probe-reference capture artifacts."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.controlled_probe_reference_capture_for_gated_integration import (
    _GENERATED_ARTIFACTS,
    get_controlled_probe_reference_capture_policy,
    load_and_validate_b123_retry_artifacts,
    load_and_validate_b125_diagnosis_artifacts,
    validate_probe_reference_capture_approval,
    validate_probe_reference_capture_generated_files,
)


_ROOT = Path(__file__).resolve().parents[2]
_ARTIFACTS = _ROOT / "artifacts"
_EVAL_INIT = _ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"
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
    validate_probe_reference_capture_approval()
    load_and_validate_b125_diagnosis_artifacts()
    load_and_validate_b123_retry_artifacts()
    validate_probe_reference_capture_generated_files()

    if _artifact_count() != 99:
        raise AssertionError("unexpected artifact inventory count")
    for path in _GENERATED_ARTIFACTS:
        if not (_ROOT / path).is_file():
            raise AssertionError("B127PSXPC artifact missing")
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint must remain absent")

    init_text = _EVAL_INIT.read_text(encoding="utf-8")
    if "controlled_probe_reference_capture_for_gated_integration" in init_text:
        raise AssertionError("B127PSXPC module must not be exported by evaluation/__init__.py")

    policy = get_controlled_probe_reference_capture_policy()
    if policy["probe_context_policy"] != "weighted_bce_mlp_head_8case_probe_reference_only":
        raise AssertionError("probe context policy mismatch")
    if policy["probe_context_interpretation"] != "separate_probe_track_reference_only_not_gated_pipeline_success":
        raise AssertionError("probe context interpretation mismatch")
    if policy["pipeline_correctness_only"] is not True:
        raise AssertionError("pipeline correctness boundary mismatch")

    _assert_no_repo_bytecode()
    print("controlled probe reference capture for gated integration smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
