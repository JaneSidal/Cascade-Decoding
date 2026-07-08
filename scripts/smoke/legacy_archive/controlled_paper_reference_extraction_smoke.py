"""Smoke check for B73 controlled paper-reference extraction."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation.controlled_paper_reference_extraction import (
    validate_controlled_paper_reference_extraction_payload,
    write_controlled_paper_reference_extraction_artifact,
)
from cascade_decoding.evaluation.paper_reference_extraction_policy import (
    ARTIFACT_PATH,
    ARTIFACT_POLICY,
    COMPARISON_POLICY,
    FUTURE_USE_POLICY,
    REPOSITORY_RESULT_USAGE,
    RESULT_LANGUAGE_SCOPE,
    SCHEMA_VERSION,
)


_ARTIFACT = Path(ARTIFACT_PATH)
_ARTIFACT_DIR = Path("artifacts/paper_references")
_EXPECTED_PAPERS = [
    "chamberland_ai_predecoders_2026",
    "gu_scalable_neural_decoders_2026",
]
_EXPECTED_RECORDS = {
    "chamberland_table_viii_uncorrelated_total_speedup_factor",
    "chamberland_table_x_correlated_total_speedup_factor",
    "gu_figure_3_surface_code_error_suppression_factor",
    "gu_abstract_gross_code_context",
}


def _artifact_files() -> list[Path]:
    if not _ARTIFACT_DIR.exists():
        return []
    return sorted(path for path in _ARTIFACT_DIR.iterdir() if path.is_file())


def _walk_keys(obj) -> tuple[str, ...]:
    keys = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            keys.append(str(key))
            keys.extend(_walk_keys(value))
    elif isinstance(obj, list):
        for value in obj:
            keys.extend(_walk_keys(value))
    return tuple(keys)


def _assert_payload(payload: dict) -> None:
    validate_controlled_paper_reference_extraction_payload(payload)
    assert payload["schema_version"] == SCHEMA_VERSION
    assert payload["artifact_policy"] == ARTIFACT_POLICY
    assert payload["result_language_scope"] == RESULT_LANGUAGE_SCOPE
    assert payload["repository_result_usage"] == REPOSITORY_RESULT_USAGE
    assert payload["comparison_policy"] == COMPARISON_POLICY
    assert payload["future_use_policy"] == FUTURE_USE_POLICY
    assert payload["claim_scope"] == "no_project_performance_claim"
    assert payload["paper_reference_scope"] == "paper_reported_reference_metadata_only"
    assert payload["future_required_step"] == "B74_controlled_comparability_matrix"

    papers = payload["papers"]
    assert [paper["paper_key"] for paper in papers] == _EXPECTED_PAPERS
    records = payload["reference_records"]
    assert {record["record_key"] for record in records} == _EXPECTED_RECORDS
    assert all(record["repository_result_usage"] == "none" for record in records)
    assert all(record["direct_repo_comparison_allowed"] is False for record in records)

    guards = set(payload["non_comparability_guards"])
    assert "does_not_establish_comparability" in guards
    assert "does_not_establish_reproduction" in guards
    assert "does_not_establish_speed_latency_or_throughput" in guards
    assert "does_not_establish_better_or_worse_decoder_claim" in guards

    forbidden = payload["forbidden_in_b73"]
    assert forbidden["repo_vs_paper_comparison"] == "closed"
    assert forbidden["paper_reproduction_claim"] == "closed"
    assert forbidden["performance_interpretation"] == "closed"
    assert forbidden["repository_result_reading"] == "closed"
    assert "artifact_hash" not in _walk_keys(payload)
    assert "process_id" not in _walk_keys(payload)
    assert "environment_variables" not in _walk_keys(payload)


def main() -> int:
    path = write_controlled_paper_reference_extraction_artifact()
    assert path == _ARTIFACT
    assert _ARTIFACT.is_file()
    assert _artifact_files() == [_ARTIFACT]
    data = _ARTIFACT.read_bytes()
    assert data.endswith(b"\n")
    payload = json.loads(data.decode("utf-8"))
    assert isinstance(payload, dict)
    _assert_payload(payload)
    print("controlled paper reference extraction smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
