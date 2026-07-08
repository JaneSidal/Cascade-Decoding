"""Controlled B144PSXTA same-sample target source path execution."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "same_sample_target_source_path_v0"
ARTIFACT_POLICY: Final[str] = (
    "controlled_b144psxta_same_sample_target_source_path_repair_execution"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b143psxta_same_sample_target_source_path_approval_gate"
)
TASK_ID: Final[str] = "B144PSXTA"
SOURCE_HEAD_USED: Final[str] = "19c5967c5f48fdd288a6b0066cb6d5f1112fcd16"
APPROVAL_HEAD_USED: Final[str] = SOURCE_HEAD_USED
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
CLAIM_BOUNDARY: Final[str] = RESULT_LANGUAGE_SCOPE
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 122
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 125
GENERATED_ARTIFACT_INVENTORY_DELTA: Final[int] = 3
RECOMMENDED_NEXT_GATE: Final[str] = (
    "retry_record_target_source_input_contract_repair_approval"
)

SOURCE_PATH_JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/same_sample_target_source_path.json"
)
SOURCE_PATH_TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/same_sample_target_source_path_table.csv"
)
SOURCE_PATH_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/same_sample_target_source_path_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    SOURCE_PATH_JSON_PATH,
    SOURCE_PATH_TABLE_PATH,
    SOURCE_PATH_REPORT_PATH,
)

B142_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/target_materialization_contract_repair.json"),
    Path("artifacts/tables/target_materialization_contract_repair_table.csv"),
    Path("artifacts/reports/target_materialization_contract_repair_report.md"),
)
B139_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/post_retry_target_binding_unavailable_diagnosis.json"),
    Path("artifacts/tables/post_retry_target_binding_unavailable_diagnosis_table.csv"),
    Path("artifacts/reports/post_retry_target_binding_unavailable_diagnosis_report.md"),
)
B137_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_records.jsonl"),
    Path("artifacts/per_sample_diagnostics/controlled_retry_after_target_binding_repair_summary.json"),
    Path("artifacts/tables/retry_after_target_binding_repair_availability_table.csv"),
    Path("artifacts/reports/retry_after_target_binding_repair_report.md"),
)
B135_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/per_sample_diagnostics/controlled_target_gt_obs_source_binding_repair.json"),
    Path("artifacts/tables/target_gt_obs_source_binding_repair_table.csv"),
    Path("artifacts/reports/target_gt_obs_source_binding_repair_report.md"),
)
READ_ONLY_INPUT_ARTIFACTS: Final[tuple[Path, ...]] = (
    B142_ARTIFACTS + B139_ARTIFACTS + B137_ARTIFACTS + B135_ARTIFACTS
)
STATIC_METADATA_INPUTS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/evaluation/target_materialization_contract_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/target_materialization_contract_diagnosis_approval.py"),
    Path("src/cascade_decoding/evaluation/post_retry_target_binding_unavailable_diagnosis_approval.py"),
    Path("src/cascade_decoding/evaluation/retry_after_target_binding_repair_approval.py"),
    Path("src/cascade_decoding/evaluation/target_gt_obs_source_binding_repair_approval.py"),
)
INSPECTED_SOURCE_PATHS: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/data/stim_generator.py"),
    Path("src/cascade_decoding/adapters/stim_batch.py"),
    Path("src/cascade_decoding/adapters/stim_supervised.py"),
    Path("src/cascade_decoding/data/decode_batch.py"),
    Path("src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"),
    Path("src/cascade_decoding/evaluation/target_materialization_contract_repair.py"),
)

CSV_COLUMNS: Final[tuple[str, ...]] = (
    "component",
    "status",
    "evidence source/path",
    "source field/path",
    "rationale",
    "next action implication",
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Read-only inputs",
    "## Inspected source paths",
    "## Canonical target source findings",
    "## dets_and_obs, num_obs, gt_obs, and logical observable findings",
    "## Same-sample identity policy",
    "## Source-to-record path status",
    "## Record builder input contract status",
    "## Target materialization readiness",
    "## Unavailable reason policy",
    "## Forbidden actions preserved",
    "## Claim boundaries",
    "## Recommended next gate",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_unavailable_state_as_decoder_failure_claim",
    "no_unavailable_state_as_model_failure_claim",
    "no_target_source_availability_as_model_correctness_claim",
    "no_target_materialization_as_model_correctness_claim",
    "no_repair_success_guarantee_beyond_bounded_validation_claim",
    "no_model_accuracy_claim",
    "no_checkpoint_performance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
)
FORBIDDEN_CLAIM_PHRASES: Final[tuple[str, ...]] = (
    "model outperforms baseline",
    "baseline outperforms model",
    "paper comparison succeeded",
    "paper reproduction succeeded",
    "reproduces paper",
    "matches paper",
    "performance improved",
    "performance regressed",
    "latency advantage",
    "throughput advantage",
    "target source proves model correctness",
    "target materialization proves model correctness",
    "repair guarantees success",
    "unavailable state proves decoder failure",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    artifacts = _root() / "artifacts"
    if not artifacts.exists():
        return 0
    return sum(1 for path in artifacts.rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with (_root() / path).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    return records


def _read_text(path: Path) -> str:
    return (_root() / path).read_text(encoding="utf-8")


def _require_files(paths: tuple[Path, ...]) -> None:
    for path in paths:
        full_path = _root() / path
        if not full_path.is_file() or full_path.is_symlink():
            raise FileNotFoundError(f"required B144 input missing: {path}")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B144 artifact already exists: {path}")


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in FORBIDDEN_CLAIM_PHRASES:
        if phrase in lowered:
            raise ValueError(f"forbidden claim language present: {phrase}")


def validate_b143_approval() -> dict[str, Any]:
    """Validate B143 approval metadata and return it."""

    from cascade_decoding.evaluation.same_sample_target_source_path_approval import (
        get_same_sample_target_source_path_approval_metadata,
        validate_same_sample_target_source_path_approval_metadata,
    )

    metadata = get_same_sample_target_source_path_approval_metadata()
    validate_same_sample_target_source_path_approval_metadata(metadata)
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B143 generated artifact paths mismatch")
    if metadata["future_read_only_artifact_inputs"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B143 read-only input mismatch")
    if metadata["future_static_metadata_inputs"] != [
        str(path) for path in STATIC_METADATA_INPUTS
    ]:
        raise ValueError("B143 static metadata input mismatch")
    if metadata["future_output_schema"]["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B143 output schema mismatch")
    if metadata["future_expected_artifact_inventory"] != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B143 artifact inventory mismatch")
    if any(value is not False for value in metadata["future_forbidden_operations"].values()):
        raise ValueError("B143 approved a forbidden operation")
    return metadata


def load_read_only_inputs() -> dict[str, Any]:
    """Load approved read-only inputs without mutating prior artifacts."""

    _require_files(READ_ONLY_INPUT_ARTIFACTS + STATIC_METADATA_INPUTS)
    b142 = _read_json(B142_ARTIFACTS[0])
    b139 = _read_json(B139_ARTIFACTS[0])
    b137_records = _read_jsonl(B137_ARTIFACTS[0])
    b137_summary = _read_json(B137_ARTIFACTS[1])
    b135 = _read_json(B135_ARTIFACTS[0])
    if b142.get("artifact_policy") != (
        "controlled_b142psxtr_target_materialization_contract_repair"
    ):
        raise ValueError("B142 policy mismatch")
    if b139.get("artifact_policy") != (
        "controlled_b139psxdi_post_retry_target_binding_unavailable_diagnosis"
    ):
        raise ValueError("B139 policy mismatch")
    if b137_summary.get("artifact_policy") != (
        "controlled_b137psxte_retry_after_target_binding_repair_execution"
    ):
        raise ValueError("B137 policy mismatch")
    if b135.get("artifact_policy") != (
        "controlled_b135psxtr_target_gt_obs_source_binding_repair"
    ):
        raise ValueError("B135 policy mismatch")
    return {
        "b142_repair": b142,
        "b139_diagnosis": b139,
        "b137_records": b137_records,
        "b137_summary": b137_summary,
        "b135_repair": b135,
    }


def inspect_source_paths() -> dict[str, Any]:
    """Inspect source text only; do not import Stim/torch/PyMatching modules."""

    _require_files(INSPECTED_SOURCE_PATHS)
    source_text = {str(path): _read_text(path) for path in INSPECTED_SOURCE_PATHS}

    stim_generator = source_text["src/cascade_decoding/data/stim_generator.py"]
    stim_batch = source_text["src/cascade_decoding/adapters/stim_batch.py"]
    stim_supervised = source_text["src/cascade_decoding/adapters/stim_supervised.py"]
    decode_batch = source_text["src/cascade_decoding/data/decode_batch.py"]
    retry = source_text[
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py"
    ]
    contract = source_text[
        "src/cascade_decoding/evaluation/target_materialization_contract_repair.py"
    ]

    required_markers = {
        "src/cascade_decoding/data/stim_generator.py": (
            "append_observables=True",
            "num_observables=circuit.num_observables",
            "dets_and_obs=dets_and_obs",
        ),
        "src/cascade_decoding/adapters/stim_batch.py": (
            "def split_dets_and_obs",
            "observable_bits = dets_and_obs[:, num_detectors:]",
            "observable_bits.append(list(row[num_detectors:]))",
            "def observable_bits_to_float_labels",
        ),
        "src/cascade_decoding/adapters/stim_supervised.py": (
            "gt_obs = observable_bits_to_float_labels(observable_bits)",
            "StimSupervisedBatch",
            "gt_obs: object",
        ),
        "src/cascade_decoding/data/decode_batch.py": (
            "gt_obs: Any",
            "num_obs: int",
        ),
        "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py": (
            "select_same_sample_target_materialization",
            "gt_obs_available",
            "target_value_if_available",
            "logical_observable_target_if_available",
        ),
        "src/cascade_decoding/evaluation/target_materialization_contract_repair.py": (
            "ALLOWED_TARGET_SOURCE_FIELDS",
            "consistent_same_sample_target_value_accepted",
            "current_inputs_contain_approved_target_value",
        ),
    }
    for path, markers in required_markers.items():
        for marker in markers:
            if marker not in source_text[path]:
                raise ValueError(f"B144 source marker missing: {path}: {marker}")

    forbidden_dynamic_import_markers = (
        ("import", "torch"),
        ("from", "torch"),
        ("import", "pymatching"),
        ("from", "pymatching"),
    )
    for path, text in source_text.items():
        if path.startswith("src/cascade_decoding/evaluation/"):
            for prefix, module_name in forbidden_dynamic_import_markers:
                marker = f"{prefix} {module_name}"
                if marker in text:
                    raise ValueError(f"B144 inspected evaluation source imports {marker}")

    return {
        "source_marker_validation": "PASS",
        "canonical_target_source_markers": {
            "dets_and_obs_generation": "append_observables=True",
            "num_obs_source": "circuit.num_observables",
            "observable_slice": "dets_and_obs[:, num_detectors:]",
            "gt_obs_label_source": "observable_bits_to_float_labels(observable_bits)",
            "decode_batch_contract": "DecodeBatch.gt_obs with DecodeBatch.num_obs",
        },
        "inspected_source_text_only": True,
        "stim_generator_imported": False,
        "torch_imported": False,
        "pymatching_imported": False,
        "source_lengths": {path: len(text) for path, text in source_text.items()},
        "retry_selector_present": "select_same_sample_target_materialization" in retry,
        "target_contract_accepts_approved_values": (
            "consistent_same_sample_target_value_accepted" in contract
        ),
    }


def _current_retry_value_status(records: list[dict[str, Any]]) -> dict[str, Any]:
    target_count = sum(
        1 for record in records if record.get("target_value_if_available") is not None
    )
    gt_obs_count = sum(
        1 for record in records if record.get("gt_obs_if_available") is not None
    )
    logical_count = sum(
        1
        for record in records
        if record.get("logical_observable_target_if_available") is not None
    )
    return {
        "record_count": len(records),
        "materialized_target_record_count": target_count,
        "materialized_gt_obs_record_count": gt_obs_count,
        "materialized_logical_observable_target_record_count": logical_count,
        "current_records_contain_materialized_target_values": (
            bool(target_count or gt_obs_count or logical_count)
        ),
    }


def build_same_sample_target_source_path_artifact() -> dict[str, Any]:
    """Build the B144 source-path artifact."""

    approval = validate_b143_approval()
    inputs = load_read_only_inputs()
    source_inspection = inspect_source_paths()
    retry_status = _current_retry_value_status(inputs["b137_records"])

    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "task_id": TASK_ID,
        "source_head_used": SOURCE_HEAD_USED,
        "approval_head_used": APPROVAL_HEAD_USED,
        "read_only_input_references": [str(path) for path in READ_ONLY_INPUT_ARTIFACTS],
        "static_metadata_input_references": [str(path) for path in STATIC_METADATA_INPUTS],
        "execution_status": {
            "status": "completed_source_path_identified_current_retry_records_unmaterialized",
            "same_sample_target_source_path_execution_performed": True,
            "source_code_modified": False,
            "actual_target_values_materialized_in_this_execution": False,
            "reason_actual_values_not_materialized": (
                "Approved current retry records contain no same-sample target "
                "candidate value; B144 only identifies and validates the static "
                "source path without running generation, inference, export, or metrics."
            ),
            "current_retry_value_status": retry_status,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "inspected_source_paths": [str(path) for path in INSPECTED_SOURCE_PATHS],
        "canonical_target_source_status": {
            "status": "PRESENT",
            "canonical_source": "dets_and_obs appended observable bits",
            "evidence": [
                "src/cascade_decoding/data/stim_generator.py: sampler.sample(..., append_observables=True)",
                "src/cascade_decoding/adapters/stim_batch.py: split_dets_and_obs slices observable tail columns",
                "src/cascade_decoding/adapters/stim_supervised.py: gt_obs derives from observable_bits",
            ],
            "source_path_execution_imports_stim": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "dets_and_obs_source_status": {
            "status": "PRESENT",
            "source_path": "src/cascade_decoding/data/stim_generator.py",
            "source_field_path": "StimSampleBatch.dets_and_obs",
            "evidence": "sample_dets_and_obs returns dets_and_obs sampled with appended observables",
            "same_sample_identity": "same row contains detector bits and observable bits",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "num_obs_source_status": {
            "status": "PRESENT",
            "source_path": "src/cascade_decoding/data/stim_generator.py",
            "source_field_path": "StimSampleBatch.num_observables / DecodeBatch.num_obs",
            "evidence": "num_observables is read from circuit.num_observables and carried with samples",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "gt_obs_slice_status": {
            "status": "PRESENT",
            "source_path": "src/cascade_decoding/adapters/stim_batch.py",
            "source_field_path": "observable_bits = dets_and_obs[:, num_detectors:]",
            "gt_obs_conversion": "observable_bits_to_float_labels(observable_bits)",
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "logical_observable_target_source_status": {
            "status": "PRESENT_AS_GT_OBS_ALIAS",
            "source_field_path": "StimSupervisedBatch.gt_obs / DecodeBatch.gt_obs",
            "observable_count_policy": "num_obs supplies logical observable width",
            "prediction_or_score_derived": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "same_sample_identity_policy": {
            "status": "PASS",
            "same_row_slice_required": True,
            "independent_resampling": "forbidden",
            "case_identity_for_retry_records": "case_id/seed/shot_count_for_case must be preserved",
            "target_source_not_prediction_derived": True,
            "target_source_not_score_derived": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "source_to_record_path_status": {
            "status": "INCOMPLETE",
            "static_source_path_present": True,
            "retry_record_contract_present": True,
            "current_retry_records_carry_actual_values": (
                retry_status["current_records_contain_materialized_target_values"]
            ),
            "remaining_gap": (
                "Approved current source records do not include the canonical "
                "gt_obs/logical target fields consumed by the retry selector."
            ),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "record_builder_input_contract_status": {
            "status": "PRESENT",
            "selector": "select_same_sample_target_materialization",
            "accepted_fields": [
                "target_value_if_available",
                "gt_obs_if_available",
                "logical_observable_target_if_available",
                "dets_and_obs_observable_slice_if_available",
            ],
            "json_safe_values_only": True,
            "availability_flag_consistency_required": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "target_value_materialization_readiness": {
            "status": "NOT_READY_CURRENT_INPUTS_MISSING_VALUES",
            "canonical_source_identified": True,
            "record_contract_can_accept_values": True,
            "actual_values_materialized_in_this_execution": False,
            "next_gate_required": RECOMMENDED_NEXT_GATE,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "unavailable_reason_policy": {
            "status": "PRESERVE_STRUCTURED_REASON",
            "reason_code": "same_sample_target_source_path_not_yet_connected_to_retry_records",
            "fallback_reason_from_b137": (
                "approved_same_sample_target_source_absent_in_current_inputs"
            ),
            "unavailable_state_is_not_decoder_failure": True,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "evidence_references": [
            {
                "path": "src/cascade_decoding/data/stim_generator.py",
                "evidence_kind": "source_text_marker",
                "marker": "append_observables=True",
            },
            {
                "path": "src/cascade_decoding/adapters/stim_batch.py",
                "evidence_kind": "source_text_marker",
                "marker": "observable_bits = dets_and_obs[:, num_detectors:]",
            },
            {
                "path": "src/cascade_decoding/adapters/stim_supervised.py",
                "evidence_kind": "source_text_marker",
                "marker": "gt_obs = observable_bits_to_float_labels(observable_bits)",
            },
            {
                "path": "src/cascade_decoding/evaluation/controlled_retry_after_target_binding_repair.py",
                "evidence_kind": "source_text_marker",
                "marker": "select_same_sample_target_materialization",
            },
        ],
        "modified_source_paths_if_any": [],
        "claim_boundaries": {claim: True for claim in CLOSED_CLAIMS},
        "execution_boundary_metadata": {
            "boundary_id": "b144_same_sample_target_source_path_execution_only",
            "source_text_inspection_only": True,
            "source_path_identification": True,
            "source_code_modified": False,
            "invent_target_values": False,
            "derive_target_from_prediction": False,
            "derive_target_from_model_scores": False,
            "retry_execution": False,
            "export_materialization": False,
            "per_sample_export": False,
            "model_inference": False,
            "checkpoint_loading": False,
            "checkpoint_deserialization": False,
            "torch_execution": False,
            "stim_execution": False,
            "pymatching_execution": False,
            "training": False,
            "retraining": False,
            "benchmark_timing_d7": False,
            "metric_computation": False,
            "paper_comparison": False,
            "performance_claim": False,
            "score_prediction_repair": False,
            "raw_tensor_export": False,
            "optional_debug_checkpoint_usage": False,
            "broad_experiment_rerun": False,
            "docs_changes": False,
            "zip_regeneration": False,
            "claim_boundary": CLAIM_BOUNDARY,
        },
        "generated_artifact_inventory_delta": GENERATED_ARTIFACT_INVENTORY_DELTA,
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "recommended_next_gate": RECOMMENDED_NEXT_GATE,
        "approval_future_schema": approval["future_output_schema"],
        "source_inspection_summary": source_inspection,
    }
    validate_same_sample_target_source_path_artifact(artifact)
    return artifact


def validate_same_sample_target_source_path_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B144 source-path artifact."""

    required = {
        "task_id",
        "source_head_used",
        "approval_head_used",
        "read_only_input_references",
        "execution_status",
        "inspected_source_paths",
        "canonical_target_source_status",
        "dets_and_obs_source_status",
        "num_obs_source_status",
        "gt_obs_slice_status",
        "logical_observable_target_source_status",
        "same_sample_identity_policy",
        "source_to_record_path_status",
        "record_builder_input_contract_status",
        "target_value_materialization_readiness",
        "unavailable_reason_policy",
        "evidence_references",
        "modified_source_paths_if_any",
        "claim_boundaries",
        "execution_boundary_metadata",
        "generated_artifact_inventory_delta",
        "recommended_next_gate",
    }
    if not required <= set(artifact):
        raise ValueError("B144 artifact schema mismatch")
    if artifact["schema_version"] != SCHEMA_VERSION:
        raise ValueError("B144 schema version mismatch")
    if artifact["artifact_policy"] != ARTIFACT_POLICY:
        raise ValueError("B144 artifact policy mismatch")
    if artifact["source_approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("B144 source approval policy mismatch")
    if artifact["task_id"] != TASK_ID:
        raise ValueError("B144 task id mismatch")
    if artifact["source_head_used"] != SOURCE_HEAD_USED:
        raise ValueError("B144 source head mismatch")
    if artifact["read_only_input_references"] != [
        str(path) for path in READ_ONLY_INPUT_ARTIFACTS
    ]:
        raise ValueError("B144 read-only input mismatch")
    if artifact["inspected_source_paths"] != [str(path) for path in INSPECTED_SOURCE_PATHS]:
        raise ValueError("B144 inspected source path mismatch")
    if artifact["canonical_target_source_status"]["status"] != "PRESENT":
        raise ValueError("B144 canonical target source missing")
    if artifact["dets_and_obs_source_status"]["status"] != "PRESENT":
        raise ValueError("B144 dets_and_obs source missing")
    if artifact["num_obs_source_status"]["status"] != "PRESENT":
        raise ValueError("B144 num_obs source missing")
    if artifact["gt_obs_slice_status"]["status"] != "PRESENT":
        raise ValueError("B144 gt_obs slice source missing")
    if artifact["logical_observable_target_source_status"]["status"] != (
        "PRESENT_AS_GT_OBS_ALIAS"
    ):
        raise ValueError("B144 logical observable target source mismatch")
    if artifact["same_sample_identity_policy"]["status"] != "PASS":
        raise ValueError("B144 same-sample identity policy mismatch")
    if artifact["source_to_record_path_status"]["status"] != "INCOMPLETE":
        raise ValueError("B144 source-to-record path status mismatch")
    if artifact["record_builder_input_contract_status"]["status"] != "PRESENT":
        raise ValueError("B144 record builder contract missing")
    if artifact["target_value_materialization_readiness"]["status"] != (
        "NOT_READY_CURRENT_INPUTS_MISSING_VALUES"
    ):
        raise ValueError("B144 target readiness mismatch")
    if artifact["modified_source_paths_if_any"] != []:
        raise ValueError("B144 source modification list must be empty")
    if artifact["generated_artifact_inventory_delta"] != GENERATED_ARTIFACT_INVENTORY_DELTA:
        raise ValueError("B144 artifact delta mismatch")
    if artifact["generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("B144 generated artifact path mismatch")
    if artifact["recommended_next_gate"] != RECOMMENDED_NEXT_GATE:
        raise ValueError("B144 recommended next gate mismatch")
    for claim in CLOSED_CLAIMS:
        if artifact["claim_boundaries"].get(claim) is not True:
            raise ValueError(f"B144 closed claim missing: {claim}")
    for key, value in artifact["execution_boundary_metadata"].items():
        if key in {
            "boundary_id",
            "claim_boundary",
            "source_text_inspection_only",
            "source_path_identification",
        }:
            continue
        if value is not False:
            raise ValueError(f"B144 forbidden operation opened: {key}")
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))


def build_same_sample_target_source_path_table(artifact: dict[str, Any]) -> str:
    """Build the B144 descriptive CSV table."""

    validate_same_sample_target_source_path_artifact(artifact)
    rows = [
        {
            "component": "canonical target source",
            "status": artifact["canonical_target_source_status"]["status"],
            "evidence source/path": "src/cascade_decoding/data/stim_generator.py",
            "source field/path": "StimSampleBatch.dets_and_obs",
            "rationale": "observable bits are appended to detector samples",
            "next action implication": "connect source values to retry record inputs",
        },
        {
            "component": "gt_obs slice",
            "status": artifact["gt_obs_slice_status"]["status"],
            "evidence source/path": "src/cascade_decoding/adapters/stim_batch.py",
            "source field/path": "dets_and_obs[:, num_detectors:]",
            "rationale": "observable tail columns define ground-truth labels",
            "next action implication": "preserve same row when carrying values",
        },
        {
            "component": "record builder input contract",
            "status": artifact["record_builder_input_contract_status"]["status"],
            "evidence source/path": (
                "src/cascade_decoding/evaluation/"
                "controlled_retry_after_target_binding_repair.py"
            ),
            "source field/path": "select_same_sample_target_materialization",
            "rationale": "retry selector accepts approved target fields",
            "next action implication": "supply canonical gt_obs field in a future gate",
        },
        {
            "component": "source-to-record path",
            "status": artifact["source_to_record_path_status"]["status"],
            "evidence source/path": str(B137_ARTIFACTS[0]),
            "source field/path": "gt_obs_if_available",
            "rationale": "current retry records have no actual target values",
            "next action implication": RECOMMENDED_NEXT_GATE,
        },
        {
            "component": "target materialization readiness",
            "status": artifact["target_value_materialization_readiness"]["status"],
            "evidence source/path": str(B142_ARTIFACTS[0]),
            "source field/path": "target_value_if_available",
            "rationale": "contract accepts values but current inputs do not carry them",
            "next action implication": RECOMMENDED_NEXT_GATE,
        },
    ]
    sink: list[str] = []
    writer = _CsvListWriter(sink, CSV_COLUMNS)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    table = "".join(sink)
    validate_same_sample_target_source_path_table(table)
    return table


class _CsvListWriter:
    """Small csv writer adapter used to keep artifact generation dependency-free."""

    def __init__(self, target: list[str], fieldnames: tuple[str, ...]) -> None:
        self._target = target
        self._writer = csv.DictWriter(self, fieldnames=fieldnames, lineterminator="\n")

    def write(self, text: str) -> None:
        self._target.append(text)

    def writeheader(self) -> None:
        self._writer.writeheader()

    def writerow(self, row: dict[str, str]) -> None:
        self._writer.writerow(row)


def validate_same_sample_target_source_path_table(text: str) -> None:
    """Validate the B144 CSV table."""

    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0]) != list(CSV_COLUMNS):
        raise ValueError("B144 table columns mismatch")
    if len(rows) != 5:
        raise ValueError("B144 table row count mismatch")
    statuses = {row["component"]: row["status"] for row in rows}
    if statuses.get("canonical target source") != "PRESENT":
        raise ValueError("B144 table canonical source mismatch")
    if statuses.get("source-to-record path") != "INCOMPLETE":
        raise ValueError("B144 table source-to-record mismatch")
    _assert_no_forbidden_claim_language(text)


def build_same_sample_target_source_path_report(artifact: dict[str, Any]) -> str:
    """Build the B144 descriptive report."""

    validate_same_sample_target_source_path_artifact(artifact)
    lines = [
        "# Same-sample target source path report",
        "",
        "## Scope",
        "B144 identifies the repository-internal same-sample target source path.",
        "The scope is descriptive-only/no-claim and does not materialize actual target values.",
        "",
        "## Read-only inputs",
        "B142, B139, B137, and B135 artifacts were read as approved inputs.",
        "No prior artifact was mutated.",
        "",
        "## Inspected source paths",
    ]
    for path in INSPECTED_SOURCE_PATHS:
        lines.append(f"- {path}")
    lines.extend(
        [
            "",
            "## Canonical target source findings",
            "Canonical target source status: PRESENT.",
            "The static source path starts at dets_and_obs sampled with appended observable bits.",
            "",
            "## dets_and_obs, num_obs, gt_obs, and logical observable findings",
            "dets_and_obs source status: PRESENT.",
            "num_obs source status: PRESENT.",
            "gt_obs slice status: PRESENT.",
            "logical observable target source status: PRESENT_AS_GT_OBS_ALIAS.",
            "",
            "## Same-sample identity policy",
            "Detector bits and observable bits must come from the same row.",
            "Independent resampling is forbidden.",
            "Targets must not be derived from predictions or model scores.",
            "",
            "## Source-to-record path status",
            "Source-to-record path status: INCOMPLETE.",
            "Current retry records do not carry actual target values.",
            "",
            "## Record builder input contract status",
            "Record builder input contract status: PRESENT.",
            "The retry selector accepts approved same-sample target fields when values are present.",
            "",
            "## Target materialization readiness",
            "Target materialization readiness: NOT_READY_CURRENT_INPUTS_MISSING_VALUES.",
            "Actual target values materialized in this execution: false.",
            "",
            "## Unavailable reason policy",
            "Structured unavailable reasons are preserved.",
            "The B144 reason code is same_sample_target_source_path_not_yet_connected_to_retry_records.",
            "",
            "## Forbidden actions preserved",
            "No target values were invented.",
            "No target values were derived from predictions or model scores.",
            "No retry, export, inference, checkpoint loading, torch, Stim, PyMatching, training, retraining, benchmark, timing, metric computation, paper comparison, score/prediction repair, raw tensor export, optional debug checkpoint usage, docs change, or zip regeneration was performed.",
            "",
            "## Claim boundaries",
            "Unavailable state is not decoder failure or model failure.",
            "Target source availability is not model correctness.",
            "Target materialization is not model correctness.",
            "",
            "## Recommended next gate",
            f"{RECOMMENDED_NEXT_GATE}.",
        ]
    )
    report = "\n".join(lines) + "\n"
    validate_same_sample_target_source_path_report(report)
    return report


def validate_same_sample_target_source_path_report(text: str) -> None:
    """Validate the B144 report text."""

    if not text.startswith("# Same-sample target source path report\n"):
        raise ValueError("B144 report title mismatch")
    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"B144 report section missing: {section}")
    required = (
        "Canonical target source status: PRESENT.",
        "gt_obs slice status: PRESENT.",
        "logical observable target source status: PRESENT_AS_GT_OBS_ALIAS.",
        "Source-to-record path status: INCOMPLETE.",
        "Record builder input contract status: PRESENT.",
        "Target materialization readiness: NOT_READY_CURRENT_INPUTS_MISSING_VALUES.",
        "Actual target values materialized in this execution: false.",
        "No target values were invented.",
        RECOMMENDED_NEXT_GATE,
    )
    for phrase in required:
        if phrase not in text:
            raise ValueError(f"B144 report phrase missing: {phrase}")
    _assert_no_forbidden_claim_language(text)


def write_same_sample_target_source_path_artifacts() -> dict[str, Any]:
    """Write exactly the three approved B144 artifacts."""

    if _artifact_count() != PRE_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B144PSXTA requires pre-generation artifact inventory 122")
    _validate_future_artifacts_absent()
    artifact = build_same_sample_target_source_path_artifact()
    table = build_same_sample_target_source_path_table(artifact)
    report = build_same_sample_target_source_path_report(artifact)
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / SOURCE_PATH_JSON_PATH).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / SOURCE_PATH_TABLE_PATH).write_text(table, encoding="utf-8")
    (root / SOURCE_PATH_REPORT_PATH).write_text(report, encoding="utf-8")
    validate_same_sample_target_source_path_generated_files()
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B144PSXTA artifact inventory must be 125 after generation")
    return artifact


def validate_same_sample_target_source_path_generated_files() -> None:
    """Validate generated B144 files."""

    root = _root()
    _require_files(GENERATED_ARTIFACT_PATHS)
    artifact = _read_json(SOURCE_PATH_JSON_PATH)
    validate_same_sample_target_source_path_artifact(artifact)
    validate_same_sample_target_source_path_table(
        (root / SOURCE_PATH_TABLE_PATH).read_text(encoding="utf-8")
    )
    validate_same_sample_target_source_path_report(
        (root / SOURCE_PATH_REPORT_PATH).read_text(encoding="utf-8")
    )


__all__ = [
    "build_same_sample_target_source_path_artifact",
    "build_same_sample_target_source_path_report",
    "build_same_sample_target_source_path_table",
    "validate_b143_approval",
    "validate_same_sample_target_source_path_artifact",
    "validate_same_sample_target_source_path_generated_files",
    "validate_same_sample_target_source_path_report",
    "validate_same_sample_target_source_path_table",
    "write_same_sample_target_source_path_artifacts",
]
