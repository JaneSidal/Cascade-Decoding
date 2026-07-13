"""Smoke for B138PSXDI post-retry target-binding diagnosis approval."""

from __future__ import annotations

from pathlib import Path

from cascade_decoding.evaluation.post_retry_target_binding_unavailable_diagnosis_approval import (
    APPROVAL_POLICY,
    CLOSED_CLAIMS,
    CURRENT_ARTIFACT_INVENTORY,
    FUTURE_DIAGNOSIS_ALLOWED_SCOPE,
    FUTURE_FORBIDDEN_OPERATIONS,
    FUTURE_GENERATED_ARTIFACT_PATHS,
    FUTURE_OUTPUT_SCHEMA,
    FUTURE_READ_ONLY_ARTIFACT_INPUTS,
    FUTURE_STATIC_SOURCE_INPUTS,
    SELECTED_NEXT_GATE,
    get_post_retry_target_binding_unavailable_diagnosis_approval_metadata,
    validate_post_retry_target_binding_unavailable_diagnosis_approval_metadata,
)


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
EVALUATION_INIT = ROOT / "src/cascade_decoding/evaluation/__init__.py"


def _artifact_count() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def _assert_files_exist(paths: list[str]) -> None:
    for path in paths:
        full_path = ROOT / path
        if not full_path.is_file() or full_path.is_symlink():
            raise AssertionError("required approval input missing")


def _assert_files_absent(paths: list[str]) -> None:
    for path in paths:
        if (ROOT / path).exists():
            raise AssertionError("future diagnosis artifact must not exist yet")


def _assert_future_schema() -> None:
    required_keys = {
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "diagnosis_execution_status",
        "target_value_state",
        "gt_obs_value_state",
        "target_gt_obs_binding_validation_status_from_b137",
        "unavailable_reason_candidates",
        "evidence_references",
        "ruled_in_causes",
        "ruled_out_causes",
        "remaining_unknowns",
        "recommended_next_gate",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
    }
    if not required_keys <= set(FUTURE_OUTPUT_SCHEMA):
        raise AssertionError("future output schema missing diagnosis fields")


def main() -> int:
    metadata = get_post_retry_target_binding_unavailable_diagnosis_approval_metadata()
    validate_post_retry_target_binding_unavailable_diagnosis_approval_metadata(metadata)
    if metadata["approval_policy"] != APPROVAL_POLICY:
        raise AssertionError("approval policy mismatch")
    if metadata["selected_next_gate"] != SELECTED_NEXT_GATE:
        raise AssertionError("selected next gate mismatch")
    if metadata["future_diagnosis_allowed_scope"] != FUTURE_DIAGNOSIS_ALLOWED_SCOPE:
        raise AssertionError("future diagnosis scope mismatch")
    if any(value is not True for value in FUTURE_DIAGNOSIS_ALLOWED_SCOPE.values()):
        raise AssertionError("bounded diagnosis scope must be explicitly open")
    if metadata["future_forbidden_operations"] != FUTURE_FORBIDDEN_OPERATIONS:
        raise AssertionError("forbidden operations mismatch")
    if any(value is not False for value in FUTURE_FORBIDDEN_OPERATIONS.values()):
        raise AssertionError("forbidden action approved")
    if metadata["future_generated_artifact_paths"] != list(
        FUTURE_GENERATED_ARTIFACT_PATHS
    ):
        raise AssertionError("future generated paths mismatch")
    if len(metadata["future_generated_artifact_paths"]) != 3:
        raise AssertionError("future diagnosis must generate exactly three artifacts")
    if metadata["future_output_schema"] != FUTURE_OUTPUT_SCHEMA:
        raise AssertionError("future output schema mismatch")
    _assert_future_schema()
    for claim in CLOSED_CLAIMS:
        if metadata["closed_claims"][claim] is not True:
            raise AssertionError("claim boundary missing")
    _assert_files_exist(list(FUTURE_READ_ONLY_ARTIFACT_INPUTS))
    _assert_files_exist(list(FUTURE_STATIC_SOURCE_INPUTS))
    _assert_files_absent(list(FUTURE_GENERATED_ARTIFACT_PATHS))
    if _artifact_count() != CURRENT_ARTIFACT_INVENTORY:
        raise AssertionError("artifact inventory changed")
    init_text = EVALUATION_INIT.read_text(encoding="utf-8")
    if "post_retry_target_binding_unavailable_diagnosis_approval" in init_text:
        raise AssertionError("B138 approval module must not be exported")
    print("post retry target binding unavailable diagnosis approval smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
