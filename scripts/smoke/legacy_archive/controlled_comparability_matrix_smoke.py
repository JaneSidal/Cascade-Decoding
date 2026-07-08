"""Smoke check for B74 controlled comparability matrix."""

from __future__ import annotations

import json
from pathlib import Path

from cascade_decoding.evaluation.comparability_matrix_policy import (
    ARTIFACT_PATH,
    ARTIFACT_POLICY,
    COMPARISON_POLICY,
    FUTURE_USE_POLICY,
    REPOSITORY_RESULT_USAGE,
    REPRODUCTION_POLICY,
    RESULT_LANGUAGE_SCOPE,
    SCHEMA_VERSION,
    SOURCE_ARTIFACT_PATH,
)
from cascade_decoding.evaluation.controlled_comparability_matrix import (
    validate_controlled_comparability_matrix_payload,
    write_controlled_comparability_matrix_artifact,
)


_ARTIFACT = Path(ARTIFACT_PATH)
_ARTIFACT_DIR = Path("artifacts/comparability")
_SOURCE = Path(SOURCE_ARTIFACT_PATH)
_STATUS = "not_directly_comparable_under_current_bounded_smoke_artifacts"
_FORBIDDEN_KEYS = {
    "elapsed_time_ns",
    "logical_error_rate",
    "ler_estimate",
    "wilson",
    "paired_count",
    "total_speedup_factor",
    "lambda",
    "benchmark_result",
    "performance_result",
}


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


def _artifact_files() -> list[Path]:
    if not _ARTIFACT_DIR.exists():
        return []
    return sorted(path for path in _ARTIFACT_DIR.iterdir() if path.is_file())


def _assert_payload(payload: dict) -> None:
    validate_controlled_comparability_matrix_payload(payload)
    assert payload["schema_version"] == SCHEMA_VERSION
    assert payload["artifact_policy"] == ARTIFACT_POLICY
    assert payload["result_language_scope"] == RESULT_LANGUAGE_SCOPE
    assert payload["comparison_policy"] == COMPARISON_POLICY
    assert payload["reproduction_policy"] == REPRODUCTION_POLICY
    assert payload["future_use_policy"] == FUTURE_USE_POLICY
    assert payload["repository_result_usage"] == REPOSITORY_RESULT_USAGE
    assert payload["source_artifact_paths"] == [SOURCE_ARTIFACT_PATH]
    assert payload["output_artifact_path"] == ARTIFACT_PATH

    profile = payload["repository_condition_profile"]
    assert profile["repository_result_usage"] == REPOSITORY_RESULT_USAGE
    assert profile["performance_measurement_value_usage"] == "not_used"
    assert profile["timing_value_usage"] == "not_used"
    assert profile["ler_value_usage"] == "not_used"

    entries = payload["matrix_entries"]
    assert len(entries) == 4
    for entry in entries:
        assert entry["direct_metric_comparison_allowed"] is False
        assert entry["paper_reproduction_assessment_allowed"] is False
        assert entry["comparability_status"] == _STATUS
        assert (
            entry["measured_report_allowed_scope"]
            == "condition_alignment_summary_only_no_metric_claim"
        )
        assert entry["dimension_assessments"]

    forbidden = payload["forbidden_in_b74"]
    assert forbidden["metric_comparison"] == "closed"
    assert forbidden["repository_vs_paper_conclusion"] == "closed"
    assert forbidden["paper_reproduction"] == "closed"
    assert forbidden["performance_interpretation"] == "closed"
    assert forbidden["report_prose_generation"] == "closed"

    keys = set(_walk_keys(payload))
    assert not (_FORBIDDEN_KEYS & keys)
    assert _artifact_files() == [_ARTIFACT]


def main() -> int:
    assert _SOURCE.is_file()
    path = write_controlled_comparability_matrix_artifact()
    assert path == _ARTIFACT
    assert _ARTIFACT.is_file()
    data = _ARTIFACT.read_bytes()
    assert data.endswith(b"\n")
    payload = json.loads(data.decode("utf-8"))
    assert isinstance(payload, dict)
    _assert_payload(payload)
    print("controlled comparability matrix smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
