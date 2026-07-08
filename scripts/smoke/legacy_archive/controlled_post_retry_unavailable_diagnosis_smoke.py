"""Smoke for B133PSXDI controlled post-retry unavailable diagnosis artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation.controlled_post_retry_unavailable_diagnosis import (
    B123_ARTIFACTS,
    B125_ARTIFACTS,
    B127_ARTIFACTS,
    B129_ARTIFACTS,
    B131_ARTIFACTS,
    BOUNDED_MLP_HEAD_TRAINING_POLICY,
    DIAGNOSIS_JSON_PATH,
    GENERATED_ARTIFACT_PATHS,
    OPTIONAL_DEBUG_CHECKPOINT_PATH,
    POST_GENERATION_ARTIFACT_COUNT,
    REQUIRED_NEXT_AUDIT,
    build_diagnosis_domains,
    build_recommended_next_gates,
    load_and_validate_b123_retry_artifacts,
    load_and_validate_b125_diagnosis_artifacts,
    load_and_validate_b127_capture_artifacts,
    load_and_validate_b129_repair_artifacts,
    load_and_validate_b131_retry_after_repair_artifacts,
    validate_post_retry_unavailable_diagnosis_approval,
    validate_post_retry_unavailable_diagnosis_generated_files,
)


_ROOT = Path(__file__).resolve().parents[2]
_ARTIFACTS = _ROOT / "artifacts"
_EVAL_INIT = _ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"


def _artifact_count() -> int:
    return sum(1 for path in _ARTIFACTS.rglob("*") if path.is_file())


def _assert_files_exist(paths: tuple[Path, ...]) -> None:
    for path in paths:
        if not (_ROOT / path).is_file():
            raise AssertionError("required artifact missing")


def main() -> int:
    approval = validate_post_retry_unavailable_diagnosis_approval()
    if approval["selected_next_gate"] != "controlled_post_retry_unavailable_diagnosis_approval":
        raise AssertionError("selected next gate mismatch")
    load_and_validate_b131_retry_after_repair_artifacts()
    load_and_validate_b129_repair_artifacts()
    load_and_validate_b127_capture_artifacts()
    load_and_validate_b125_diagnosis_artifacts()
    load_and_validate_b123_retry_artifacts()
    _assert_files_exist(B131_ARTIFACTS)
    _assert_files_exist(B129_ARTIFACTS)
    _assert_files_exist(B127_ARTIFACTS)
    _assert_files_exist(B125_ARTIFACTS)
    _assert_files_exist(B123_ARTIFACTS)
    _assert_files_exist(GENERATED_ARTIFACT_PATHS)
    validate_post_retry_unavailable_diagnosis_generated_files()
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise AssertionError("artifact inventory mismatch")
    if (_ROOT / OPTIONAL_DEBUG_CHECKPOINT_PATH).exists():
        raise AssertionError("optional debug checkpoint must remain absent")
    artifact = json.loads((_ROOT / DIAGNOSIS_JSON_PATH).read_text(encoding="utf-8"))
    if len(artifact["post_retry_unavailable_record_analysis"]) != 8:
        raise AssertionError("record analysis count mismatch")
    if artifact["diagnosis_domains"] != build_diagnosis_domains():
        raise AssertionError("diagnosis domain mismatch")
    if not artifact["bridge_blocking_stage_summary"]:
        raise AssertionError("bridge summary missing")
    if not artifact["materialization_gap_summary"]:
        raise AssertionError("materialization summary missing")
    if artifact["recommended_next_gates"] != build_recommended_next_gates(
        artifact["post_retry_unavailable_record_analysis"]
    ):
        raise AssertionError("recommended next gates mismatch")
    if artifact["required_next_audit"] != REQUIRED_NEXT_AUDIT:
        raise AssertionError("required next audit mismatch")
    if artifact["bounded_mlp_head_training_policy"] != BOUNDED_MLP_HEAD_TRAINING_POLICY:
        raise AssertionError("bounded MLP-head policy mismatch")
    init_text = _EVAL_INIT.read_text(encoding="utf-8")
    if "controlled_post_retry_unavailable_diagnosis" in init_text:
        raise AssertionError("B133PSXDI module must not be exported")
    print("controlled post-retry unavailable diagnosis smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
