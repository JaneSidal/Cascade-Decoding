"""Smoke for B136PSXTA retry-after-target-binding-repair approval."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.retry_after_target_binding_repair_approval import (
    APPROVAL_POLICY,
    CURRENT_ARTIFACT_INVENTORY,
    FUTURE_EXECUTION_POLICY,
    FUTURE_FORBIDDEN_OPERATIONS,
    FUTURE_GENERATED_ARTIFACT_PATHS,
    FUTURE_OUTPUT_SCHEMA,
    FUTURE_READ_ONLY_ARTIFACT_INPUTS,
    SELECTED_NEXT_GATE,
    SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS,
    get_retry_after_target_binding_repair_approval_metadata,
    validate_retry_after_target_binding_repair_approval_metadata,
)


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"


def _artifact_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _assert_files_exist(paths: list[str]) -> None:
    for path in paths:
        if not (ROOT / path).is_file():
            raise AssertionError("required input missing")


def _assert_files_absent(paths: list[str]) -> None:
    for path in paths:
        if (ROOT / path).exists():
            raise AssertionError("future retry artifact must not exist yet")


def main() -> int:
    metadata = get_retry_after_target_binding_repair_approval_metadata()
    validate_retry_after_target_binding_repair_approval_metadata(metadata)
    if metadata["approval_policy"] != APPROVAL_POLICY:
        raise AssertionError("approval policy mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise AssertionError("selected next gate mismatch")
    if metadata["future_execution_policy"] != FUTURE_EXECUTION_POLICY:
        raise AssertionError("future execution policy mismatch")
    if metadata["future_read_only_artifact_inputs"] != list(
        FUTURE_READ_ONLY_ARTIFACT_INPUTS
    ):
        raise AssertionError("future read-only inputs mismatch")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise AssertionError("future generated artifact paths mismatch")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise AssertionError("future output schema mismatch")
    if metadata["current_artifact_inventory"] != CURRENT_ARTIFACT_INVENTORY:
        raise AssertionError("current artifact inventory mismatch")
    if any(value is not False for value in FUTURE_FORBIDDEN_OPERATIONS.values()):
        raise AssertionError("forbidden action approved")
    if metadata["future_allowed_operations"]["run_bounded_retry_after_target_binding_repair"] is not True:
        raise AssertionError("future bounded retry approval missing")
    if metadata["future_forbidden_operations"]["score_prediction_repair"] is not False:
        raise AssertionError("score/prediction repair must remain unapproved")
    if metadata["future_forbidden_operations"]["optional_debug_checkpoint_usage"] is not False:
        raise AssertionError("optional debug checkpoint usage must remain unapproved")
    if metadata["future_forbidden_operations"]["raw_tensor_export"] is not False:
        raise AssertionError("raw tensor export must remain unapproved")
    _assert_files_exist(list(SOURCE_TARGET_BINDING_REPAIR_ARTIFACTS))
    _assert_files_exist(list(FUTURE_READ_ONLY_ARTIFACT_INPUTS))
    _assert_files_absent(list(FUTURE_GENERATED_ARTIFACT_PATHS))
    if _artifact_count() != CURRENT_ARTIFACT_INVENTORY:
        raise AssertionError("artifact inventory changed")
    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    if "retry_after_target_binding_repair_approval" in init_text:
        raise AssertionError("B136 approval module must not be exported")
    print("retry after target binding repair approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
