"""Smoke check for B146PSXTR retry-record input contract repair."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation.retry_record_target_source_input_contract_repair import (
    GENERATED_ARTIFACT_PATHS,
    POST_GENERATION_ARTIFACT_COUNT,
    RECOMMENDED_NEXT_GATE,
    REPAIR_JSON_PATH,
    validate_retry_record_target_source_input_contract_repair_generated_files,
)


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    forbidden_modules = {"torch", "stim", "pymatching"}
    loaded_forbidden = forbidden_modules & set(sys.modules)
    if loaded_forbidden:
        raise AssertionError(f"forbidden module loaded: {sorted(loaded_forbidden)}")

    validate_retry_record_target_source_input_contract_repair_generated_files()
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise AssertionError("B146 artifact inventory mismatch")
    for path in GENERATED_ARTIFACT_PATHS:
        if not (ROOT / path).is_file():
            raise AssertionError(f"B146 artifact missing: {path}")

    artifact = json.loads((ROOT / REPAIR_JSON_PATH).read_text(encoding="utf-8"))
    if artifact["input_contract_status_after"]["status"] == "MISSING":
        raise AssertionError("input contract after repair is missing")
    if artifact["input_contract_status_after"]["status"] != "PRESENT":
        raise AssertionError("input contract after repair mismatch")
    required_fields = {
        "target_value_if_available",
        "gt_obs_if_available",
        "logical_observable_target_if_available",
        "selected_target_field_if_available",
        "target_available",
        "gt_obs_available",
        "target_source_provenance",
        "same_sample_identity",
    }
    if not required_fields <= set(artifact["record_builder_target_input_fields"]):
        raise AssertionError("record builder target input fields mismatch")
    if artifact["same_sample_target_source_policy"]["status"] != "PASS":
        raise AssertionError("same-sample target source policy mismatch")
    if artifact["target_source_provenance_policy"]["status"] != "PASS":
        raise AssertionError("target source provenance policy mismatch")
    if artifact["target_value_materialization_policy"]["status"] != (
        "enabled_when_approved_payload_value_present"
    ):
        raise AssertionError("target value materialization policy mismatch")
    if artifact["gt_obs_value_materialization_policy"]["status"] != (
        "enabled_when_approved_payload_gt_obs_present"
    ):
        raise AssertionError("gt_obs value materialization policy mismatch")
    if artifact["selected_target_field_policy"]["status"] != "PASS":
        raise AssertionError("selected target field policy mismatch")
    if artifact["unavailable_reason_policy"]["status"] != "PASS":
        raise AssertionError("unavailable reason policy mismatch")
    if artifact["validation_policy_after"]["status"] != "PASS":
        raise AssertionError("validation policy after repair mismatch")
    if artifact["repair_execution_status"][
        "actual_target_values_materialized_in_this_repair"
    ] is not False:
        raise AssertionError("B146 must not materialize absent target values")
    if artifact["recommended_next_gate"] != RECOMMENDED_NEXT_GATE:
        raise AssertionError("recommended next gate mismatch")

    forbidden = artifact["forbidden_actions_preserved"]
    for key in (
        "model_inference",
        "checkpoint_loading",
        "checkpoint_deserialization",
        "torch_execution",
        "stim_execution",
        "pymatching_execution",
        "metric_computation",
        "score_prediction_repair",
        "performance_claim",
    ):
        if forbidden[key] is not False:
            raise AssertionError(f"forbidden action opened: {key}")
    for key, value in artifact["claim_boundaries"].items():
        if value is not True:
            raise AssertionError(f"claim boundary missing: {key}")

    print("retry record target source input contract repair smoke ok")


if __name__ == "__main__":
    main()
