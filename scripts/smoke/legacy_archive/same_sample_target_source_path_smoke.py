"""Smoke check for B144PSXTA same-sample target source path artifacts."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from cascade_decoding.evaluation.same_sample_target_source_path import (
    GENERATED_ARTIFACT_PATHS,
    POST_GENERATION_ARTIFACT_COUNT,
    RECOMMENDED_NEXT_GATE,
    SOURCE_PATH_JSON_PATH,
    validate_same_sample_target_source_path_generated_files,
)


def _root() -> Path:
    return Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def main() -> None:
    forbidden_modules = {"torch", "stim", "pymatching"}
    loaded_forbidden = forbidden_modules & set(sys.modules)
    if loaded_forbidden:
        raise AssertionError(f"forbidden module loaded: {sorted(loaded_forbidden)}")

    validate_same_sample_target_source_path_generated_files()
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise AssertionError("B144 artifact inventory mismatch")
    for path in GENERATED_ARTIFACT_PATHS:
        if not (_root() / path).is_file():
            raise AssertionError(f"B144 artifact missing: {path}")

    artifact = json.loads((_root() / SOURCE_PATH_JSON_PATH).read_text(encoding="utf-8"))
    if artifact["canonical_target_source_status"]["status"] != "PRESENT":
        raise AssertionError("canonical source status mismatch")
    if artifact["dets_and_obs_source_status"]["status"] != "PRESENT":
        raise AssertionError("dets_and_obs source status mismatch")
    if artifact["num_obs_source_status"]["status"] != "PRESENT":
        raise AssertionError("num_obs source status mismatch")
    if artifact["gt_obs_slice_status"]["status"] != "PRESENT":
        raise AssertionError("gt_obs slice status mismatch")
    if artifact["same_sample_identity_policy"]["status"] != "PASS":
        raise AssertionError("same-sample identity policy mismatch")
    if artifact["source_to_record_path_status"]["status"] != "INCOMPLETE":
        raise AssertionError("source-to-record path status mismatch")
    if artifact["record_builder_input_contract_status"]["status"] != "PRESENT":
        raise AssertionError("record builder contract status mismatch")
    if artifact["target_value_materialization_readiness"]["status"] != (
        "NOT_READY_CURRENT_INPUTS_MISSING_VALUES"
    ):
        raise AssertionError("target readiness mismatch")
    if artifact["modified_source_paths_if_any"] != []:
        raise AssertionError("B144 must not modify existing source paths")
    if artifact["recommended_next_gate"] != RECOMMENDED_NEXT_GATE:
        raise AssertionError("recommended next gate mismatch")

    boundary = artifact["execution_boundary_metadata"]
    for key, value in boundary.items():
        if key in {
            "boundary_id",
            "claim_boundary",
            "source_text_inspection_only",
            "source_path_identification",
        }:
            continue
        if value is not False:
            raise AssertionError(f"forbidden boundary opened: {key}")

    print("same sample target source path smoke ok")


if __name__ == "__main__":
    main()
