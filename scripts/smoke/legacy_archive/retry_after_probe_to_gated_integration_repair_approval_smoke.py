"""Smoke for B130PSXRA retry-after-repair approval metadata."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.retry_after_probe_to_gated_integration_repair_approval import (
    APPROVAL_POLICY,
    BOUNDED_CASE_SCOPE,
    CURRENT_ARTIFACT_INVENTORY,
    FALLBACK_EXPORT_MODE,
    FUTURE_EXECUTION_POLICY,
    FUTURE_GENERATED_ARTIFACT_PATHS,
    FUTURE_OUTPUT_SCHEMA,
    FUTURE_READ_ONLY_ARTIFACT_INPUTS,
    SELECTED_NEXT_GATE,
    SOURCE_REPAIR_ARTIFACTS,
    SUCCESS_EXPORT_MODE,
    get_retry_after_probe_to_gated_integration_repair_approval_metadata,
    validate_retry_after_probe_to_gated_integration_repair_approval_metadata,
)


_ROOT = Path(__file__).resolve().parents[2]
_ARTIFACTS = _ROOT / "artifacts"
_EVAL_INIT = _ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"
_OPTIONAL_DEBUG_CHECKPOINT = (
    _ARTIFACTS / "checkpoints" / "checkpoint_bounded_retraining_debug.pt"
)


def _artifact_count() -> int:
    return sum(1 for path in _ARTIFACTS.rglob("*") if path.is_file())


def _assert_files_exist(paths: list[str]) -> None:
    for path in paths:
        if not (_ROOT / path).is_file():
            raise AssertionError("required source artifact missing")


def _assert_files_absent(paths: list[str]) -> None:
    for path in paths:
        if (_ROOT / path).exists():
            raise AssertionError("future B131PSXRE artifact must not exist yet")


def main() -> int:
    metadata = get_retry_after_probe_to_gated_integration_repair_approval_metadata()
    validate_retry_after_probe_to_gated_integration_repair_approval_metadata(metadata)
    if metadata["approval_policy"] != APPROVAL_POLICY:
        raise AssertionError("approval policy mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise AssertionError("selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise AssertionError("future execution boundary mismatch")
    if metadata["bounded_case_scope"] != BOUNDED_CASE_SCOPE:
        raise AssertionError("bounded case scope mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(FUTURE_READ_ONLY_ARTIFACT_INPUTS):
        raise AssertionError("future read-only inputs mismatch")
    if metadata["future_generated_artifact_paths"] != list(FUTURE_GENERATED_ARTIFACT_PATHS):
        raise AssertionError("future generated artifact paths mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise AssertionError("future output schema mismatch")
    if metadata["future_output_schema"]["allowed_export_record_modes"] != [
        SUCCESS_EXPORT_MODE,
        FALLBACK_EXPORT_MODE,
    ]:
        raise AssertionError("future export modes mismatch")
    if metadata["closed_claims"]["no_repository_performance_claim"] is not True:
        raise AssertionError("future no-claim boundary mismatch")
    if metadata["future_forbidden_operations"]["bounded_mlp_head_training"] is not False:
        raise AssertionError("bounded MLP-head training must remain unapproved")
    _assert_files_exist(list(FUTURE_READ_ONLY_ARTIFACT_INPUTS))
    _assert_files_exist(list(SOURCE_REPAIR_ARTIFACTS))
    _assert_files_absent(list(FUTURE_GENERATED_ARTIFACT_PATHS))
    if _OPTIONAL_DEBUG_CHECKPOINT.exists():
        raise AssertionError("optional debug checkpoint must remain absent")
    if _artifact_count() != CURRENT_ARTIFACT_INVENTORY:
        raise AssertionError("artifact inventory changed")
    init_text = _EVAL_INIT.read_text(encoding="utf-8")
    if "retry_after_probe_to_gated_integration_repair_approval" in init_text:
        raise AssertionError("B130PSXRA module must not be exported")
    print("retry-after-integration-repair approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
