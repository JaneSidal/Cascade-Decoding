"""Smoke checks for B139PSXDI post-retry target-binding diagnosis artifacts."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from cascade_decoding.evaluation import post_retry_target_binding_unavailable_diagnosis as b139


ROOT = Path(__file__).resolve().parents[2]


def _artifact_count() -> int:
    return sum(1 for path in (ROOT / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, object]:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main() -> None:
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules

    for path in b139.GENERATED_ARTIFACT_PATHS:
        full_path = ROOT / path
        assert full_path.is_file()
        assert not full_path.is_symlink()

    artifact = _read_json(b139.DIAGNOSIS_JSON_PATH)
    assert artifact["schema_version"] == b139.SCHEMA_VERSION
    assert artifact["artifact_policy"] == b139.ARTIFACT_POLICY
    assert artifact["source_approval_policy"] == b139.SOURCE_APPROVAL_POLICY
    assert artifact["task_id"] == "B139PSXDI"
    assert artifact["target_value_state"]["state"] == "UNAVAILABLE"
    assert artifact["target_value_state"]["available"] is False
    assert artifact["gt_obs_value_state"]["state"] == "UNAVAILABLE"
    assert artifact["gt_obs_value_state"]["available"] is False
    assert artifact["target_gt_obs_binding_validation_status_from_b137"]["status"] == "PASS"
    assert artifact["generated_artifact_inventory_delta"] == 3
    assert artifact["generated_artifact_paths"] == [
        str(path) for path in b139.GENERATED_ARTIFACT_PATHS
    ]
    assert artifact["recommended_next_gate"]["gate_name"] == b139.RECOMMENDED_NEXT_GATE
    assert artifact["required_next_audit"] == "Audit-115PSXDI"
    assert artifact["ruled_in_causes"]
    assert artifact["ruled_out_causes"]
    assert artifact["remaining_unknowns"]

    execution = artifact["execution_boundary_metadata"]
    assert execution["static_artifact_level_only"] is True
    for key, value in execution.items():
        if key in {"boundary_id", "claim_boundary", "static_artifact_level_only"}:
            continue
        assert value is False

    claims = artifact["claim_boundaries"]
    assert claims["no_unavailable_state_as_decoder_failure_claim"] is True
    assert claims["no_unavailable_state_as_model_failure_claim"] is True
    assert claims["no_unavailable_state_as_metric_failure_claim"] is True
    assert claims["no_model_vs_baseline_better_worse_claim"] is True
    assert claims["no_lower_higher_ler_claim"] is True

    table_text = (ROOT / b139.DIAGNOSIS_TABLE_PATH).read_text(encoding="utf-8")
    rows = list(csv.DictReader(table_text.splitlines()))
    assert rows
    assert set(rows[0]) == set(b139.CSV_COLUMNS)
    assert {"ruled_in", "ruled_out", "unknown"} <= {row["status"] for row in rows}

    report_text = (ROOT / b139.DIAGNOSIS_REPORT_PATH).read_text(encoding="utf-8")
    assert "Target value state remains UNAVAILABLE." in report_text
    assert "gt_obs value state remains UNAVAILABLE." in report_text
    assert "UNAVAILABLE is not decoder failure, model failure, or metric failure." in report_text
    assert "No LER, accuracy, or performance conclusion is available from this diagnosis." in report_text
    assert b139.RECOMMENDED_NEXT_GATE in report_text

    b139.validate_post_retry_target_binding_unavailable_diagnosis_generated_files()
    assert _artifact_count() == 119
    assert "torch" not in sys.modules
    assert "stim" not in sys.modules
    assert "pymatching" not in sys.modules
    print("post retry target binding unavailable diagnosis smoke ok")


if __name__ == "__main__":
    main()
