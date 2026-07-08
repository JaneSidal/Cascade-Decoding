"""Controlled B105PSR per-sample export interpretation and recovery planning."""

from __future__ import annotations

import copy
import csv
import json
from pathlib import Path
from typing import Any, Final


SCHEMA_VERSION: Final[str] = "controlled_per_sample_export_result_interpretation_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b105psr_per_sample_export_result_interpretation"
SOURCE_EXECUTION_POLICY: Final[str] = (
    "controlled_b103psi_per_sample_score_target_export_execution"
)
SOURCE_EXECUTION_COMMIT: Final[str] = "abce2f03358ebe82d638d792a97101d21d11f206"
SOURCE_REPAIR_COMMIT: Final[str] = "45f72e2ec58e4f0e6b0f7139a83d553c6f80605e"
SOURCE_AUDIT_STATUS: Final[str] = "audit_081psi_r1_pass"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
INTERPRETATION_SCOPE: Final[str] = (
    "per_sample_export_unavailable_state_and_data_interface_recovery_planning"
)
EXPORT_RECORD_MODE: Final[str] = "per_case_unavailable_records"
UNAVAILABLE: Final[str] = "unavailable"
SOURCE_SUMMARY_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_summary.json"
)
SOURCE_RECORDS_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_score_target_records.jsonl"
)
SOURCE_CSV_PATH: Final[Path] = Path("artifacts/tables/per_sample_score_target_availability_table.csv")
SOURCE_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/per_sample_score_target_export_report_draft.md"
)
THRESHOLD_SUMMARY_PATH: Final[Path] = Path(
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json"
)
THRESHOLD_DIAGNOSTICS_PATH: Final[Path] = Path(
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json"
)
TRAINING_SUMMARY_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json"
)
TRAINING_INTERPRETATION_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_interpretation.json"
)
APPROVED_SOURCE_PATHS: Final[tuple[Path, ...]] = (
    SOURCE_SUMMARY_PATH,
    SOURCE_RECORDS_PATH,
    SOURCE_CSV_PATH,
    SOURCE_REPORT_PATH,
    THRESHOLD_SUMMARY_PATH,
    THRESHOLD_DIAGNOSTICS_PATH,
    TRAINING_SUMMARY_PATH,
    TRAINING_INTERPRETATION_PATH,
)
INTERPRETATION_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/controlled_per_sample_export_result_interpretation.json"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/per_sample_export_data_interface_recovery_plan.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (INTERPRETATION_PATH, REPORT_PATH)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_generalization_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
    "no_production_ready_checkpoint_claim",
    "no_raw_tensor_export_claim",
)
DATA_INTERFACE_BLOCKERS: Final[tuple[str, ...]] = (
    "model_score_probability_not_exported",
    "target_gt_obs_not_exported",
    "prediction_outcome_not_materialized",
    "same_sample_baseline_context_not_available",
    "downstream_threshold_confusion_calibration_blocked",
)
RECOMMENDED_NEXT_GATES: Final[tuple[str, ...]] = (
    "B106DIR_data_interface_recovery_approval_gate",
    "B107DII_controlled_data_interface_inspection",
    "B108PSR_retry_per_sample_export_after_interface_recovery",
    "threshold_sweep_retry_after_per_sample_export",
    "calibration_diagnostic_after_score_target_availability",
    "paired_outcome_breakdown_after_same_sample_baseline_alignment",
)
CSV_HEADER: Final[tuple[str, ...]] = (
    "case_id",
    "source_case_id",
    "distance",
    "rounds",
    "physical_error_rate",
    "shots",
    "seed",
    "export_record_mode",
    "jsonl_record_count_for_case",
    "score_available_count",
    "target_available_count",
    "prediction_available_count",
    "baseline_context_available_count",
    "threshold_sweep_ready_count",
    "confusion_metric_ready_count",
    "paired_outcome_ready_count",
    "missing_score_reason",
    "missing_target_reason",
    "missing_prediction_reason",
    "missing_baseline_reason",
    "result_language_scope",
)


def get_per_sample_export_result_interpretation_policy() -> dict[str, Any]:
    """Return the fixed B105PSR interpretation policy."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_execution_policy": SOURCE_EXECUTION_POLICY,
        "source_execution_commit": SOURCE_EXECUTION_COMMIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_audit_status": SOURCE_AUDIT_STATUS,
        "interpretation_scope": INTERPRETATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "approved_source_artifact_paths": [str(path) for path in APPROVED_SOURCE_PATHS],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _load_json(path: Path) -> dict[str, Any]:
    if path not in APPROVED_SOURCE_PATHS:
        raise ValueError("unapproved source artifact")
    return json.loads(path.read_text(encoding="utf-8"))


def _load_records() -> list[dict[str, Any]]:
    if SOURCE_RECORDS_PATH not in APPROVED_SOURCE_PATHS:
        raise ValueError("unapproved record artifact")
    text = SOURCE_RECORDS_PATH.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        raise ValueError("JSONL records must end with newline")
    return [json.loads(line) for line in text.splitlines()]


def _validate_source_files_exist() -> None:
    for path in APPROVED_SOURCE_PATHS:
        if not path.is_file():
            raise FileNotFoundError("approved source artifact is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")


def _validate_source_summary(summary: dict[str, Any]) -> None:
    expected = {
        "schema_version": "controlled_per_sample_score_target_summary_v0",
        "artifact_policy": "controlled_b103psi_per_sample_score_target_export_execution_summary",
        "source_approval_policy": "controlled_b102psd_per_sample_score_target_export_approval_gate",
        "source_approval_commit": "8cc8b31529dcf99879dbcd63eceb2e130bbf4369",
        "export_scope": "bounded_d3_d5_per_sample_score_probability_target_export",
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "target_environment": "conda_env_ising",
        "export_record_mode": EXPORT_RECORD_MODE,
        "records_artifact_path": str(SOURCE_RECORDS_PATH),
        "source_checkpoint_artifact_path": "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt",
    }
    for key, value in expected.items():
        if summary.get(key) != value:
            raise ValueError("unexpected B103PSI summary value")
    if summary.get("repository_internal_only") is not True:
        raise ValueError("B103PSI summary must remain repository internal")
    if summary.get("optional_debug_checkpoint_used") is not False:
        raise ValueError("optional debug checkpoint must not be used")
    if summary.get("optional_debug_checkpoint_required_absent") is not True:
        raise ValueError("optional debug checkpoint absence must be required")
    if summary.get("expected_case_sample_count_if_available") != 1000:
        raise ValueError("unexpected source case sample count")
    if summary.get("expected_total_record_count_if_available") != 8000:
        raise ValueError("unexpected source total record count")
    if summary.get("jsonl_record_count") != 8:
        raise ValueError("unexpected source JSONL record count")
    if summary.get("case_unavailable_record_count_if_unavailable") != 8:
        raise ValueError("unexpected source unavailable record count")
    if len(summary.get("export_cases", ())) != 8:
        raise ValueError("unexpected source export case count")
    for key in (
        "score_available_count",
        "target_available_count",
        "prediction_available_count",
        "baseline_context_available_count",
        "threshold_sweep_ready_count",
        "confusion_metric_ready_count",
        "paired_outcome_ready_count",
    ):
        if summary.get(key) != 0:
            raise ValueError("expected unavailable B103PSI counter")


def _validate_records(records: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    if len(records) != 8:
        raise ValueError("unexpected record count")
    case_ids = {case["case_id"] for case in summary["export_cases"]}
    if {record["case_id"] for record in records} != case_ids:
        raise ValueError("record case set does not match source summary")
    for record in records:
        if record["record_type"] != "per_sample_export_case_unavailable_record":
            raise ValueError("unexpected record type")
        if record["sample_index"] is not None:
            raise ValueError("unavailable case record sample index must remain null")
        if record["result_language_scope"] != RESULT_LANGUAGE_SCOPE:
            raise ValueError("unexpected record language scope")
        for flag in (
            "score_available",
            "target_available",
            "prediction_available",
            "baseline_context_available",
            "record_complete_for_threshold_sweep",
            "record_complete_for_confusion_metrics",
            "record_complete_for_paired_outcome",
        ):
            if record[flag] is not False:
                raise ValueError("unavailable record contains available flag")
        for value_key in (
            "model_logit_if_available",
            "model_probability_if_available",
            "model_raw_score_if_available",
            "target_value_if_available",
            "gt_obs_if_available",
            "logical_observable_target_if_available",
            "model_prediction_if_available",
            "baseline_prediction_if_available",
        ):
            if record[value_key] is not None:
                raise ValueError("unavailable record contains invented value")
        reasons = record["unavailable_field_reasons"]
        if not isinstance(reasons, list) or not reasons:
            raise ValueError("unavailable reason entries must be a non-empty list")
        for reason in reasons:
            if not isinstance(reason, dict):
                raise ValueError("unavailable reason entries must be objects")
            for key in ("field_group", "field_name", "reason"):
                if key not in reason or not isinstance(reason[key], str) or not reason[key]:
                    raise ValueError("unavailable reason entry schema changed")


def _validate_source_csv(summary: dict[str, Any]) -> None:
    text = SOURCE_CSV_PATH.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        raise ValueError("source CSV must end with newline")
    rows = list(csv.DictReader(text.splitlines()))
    if csv.DictReader(text.splitlines()).fieldnames != list(CSV_HEADER):
        raise ValueError("source CSV header changed")
    if len(rows) != 8:
        raise ValueError("source CSV row count changed")
    case_ids = {case["case_id"] for case in summary["export_cases"]}
    if {row["case_id"] for row in rows} != case_ids:
        raise ValueError("source CSV case set changed")


def _validate_threshold_state() -> None:
    summary = _load_json(THRESHOLD_SUMMARY_PATH)
    diagnostics = _load_json(THRESHOLD_DIAGNOSTICS_PATH)
    if not isinstance(summary, dict) or not isinstance(diagnostics, dict):
        raise ValueError("threshold artifacts must be JSON objects")
    text = json.dumps((summary, diagnostics), sort_keys=True)
    required_tokens = (
        "unavailable",
        "score",
        "target",
        "threshold",
    )
    for token in required_tokens:
        if token not in text:
            raise ValueError("threshold availability context missing")


def _validate_training_context() -> None:
    summary = _load_json(TRAINING_SUMMARY_PATH)
    interpretation = _load_json(TRAINING_INTERPRETATION_PATH)
    if not isinstance(summary, dict) or not isinstance(interpretation, dict):
        raise ValueError("training artifacts must be JSON objects")


def _recovery_tracks() -> list[dict[str, Any]]:
    return [
        {
            "track_id": "model_output_interface_recovery",
            "recovery_goal": "locate or add approved capture point for model score and probability fields",
            "required_evidence": [
                "module-level interface showing logits or scores before thresholding",
                "approved record schema for per-sample score fields",
            ],
            "allowed_future_actions": [
                "inspect bounded model output interface",
                "propose narrow score capture gate",
            ],
            "prohibited_actions": [
                "run training",
                "load checkpoint without approval",
                "invent score values",
            ],
            "next_gate_candidate": "B106DIR_data_interface_recovery_approval_gate",
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        },
        {
            "track_id": "gt_obs_target_extraction_recovery",
            "recovery_goal": "confirm approved path from dets_and_obs to gt_obs for each sample",
            "required_evidence": [
                "source tensor split contract",
                "sample identity alignment rule",
            ],
            "allowed_future_actions": [
                "inspect data-interface code",
                "draft target capture contract",
            ],
            "prohibited_actions": [
                "rerun sampler without approval",
                "invent target values",
            ],
            "next_gate_candidate": "B106DIR_data_interface_recovery_approval_gate",
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        },
        {
            "track_id": "prediction_materialization_recovery",
            "recovery_goal": "define approved conversion from score or probability to pred_obs record",
            "required_evidence": [
                "reference threshold policy",
                "per-sample prediction schema",
            ],
            "allowed_future_actions": [
                "inspect prediction utility boundary",
                "propose controlled prediction materialization gate",
            ],
            "prohibited_actions": [
                "select production threshold",
                "claim threshold success",
            ],
            "next_gate_candidate": "B106DIR_data_interface_recovery_approval_gate",
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        },
        {
            "track_id": "same_sample_baseline_alignment_recovery",
            "recovery_goal": "recover same-sample baseline context without changing sample identity",
            "required_evidence": [
                "case id alignment",
                "sample index alignment",
                "baseline prediction availability rule",
            ],
            "allowed_future_actions": [
                "inspect existing same-sample metadata",
                "propose paired baseline record contract",
            ],
            "prohibited_actions": [
                "run PyMatching without approval",
                "compare different sample sets",
            ],
            "next_gate_candidate": "B106DIR_data_interface_recovery_approval_gate",
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        },
        {
            "track_id": "per_sample_record_retry_gate",
            "recovery_goal": "retry per-sample export only after score, target, prediction, and baseline interfaces are approved",
            "required_evidence": [
                "approved source fields",
                "approved retry scope",
            ],
            "allowed_future_actions": [
                "create retry approval gate",
                "validate no raw tensor export",
            ],
            "prohibited_actions": [
                "rerun current export without interface evidence",
                "create unapproved artifact paths",
            ],
            "next_gate_candidate": "B108PSR_retry_per_sample_export_after_interface_recovery",
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        },
        {
            "track_id": "threshold_calibration_paired_retry_after_export",
            "recovery_goal": "retry downstream diagnostics only after per-sample records become available",
            "required_evidence": [
                "audited per-sample score and target records",
                "audited prediction and paired baseline context",
            ],
            "allowed_future_actions": [
                "rerun threshold diagnostic after approval",
                "rerun calibration diagnostic after approval",
                "rerun paired outcome diagnostic after approval",
            ],
            "prohibited_actions": [
                "claim threshold optimization",
                "claim calibrated probability",
                "claim model-vs-baseline conclusion",
            ],
            "next_gate_candidate": "threshold_sweep_retry_after_per_sample_export",
            "claim_boundary": RESULT_LANGUAGE_SCOPE,
        },
    ]


def _build_unavailable_state_interpretation() -> dict[str, Any]:
    return {
        "interpretation_label": "data_interface_availability_blocker",
        "not_a_decoder_performance_conclusion": True,
        "not_a_training_conclusion": True,
        "not_a_paper_comparison": True,
        "summary": (
            "audited B103PSI records show that per-sample score, target, prediction, "
            "and same-sample baseline context were not available in the approved sources"
        ),
    }


def build_per_sample_export_result_interpretation_artifact() -> dict[str, Any]:
    """Build the B105PSR interpretation artifact in memory."""

    _validate_source_files_exist()
    summary = _load_json(SOURCE_SUMMARY_PATH)
    records = _load_records()
    _validate_source_summary(summary)
    _validate_records(records, summary)
    _validate_source_csv(summary)
    _validate_threshold_state()
    _validate_training_context()
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_execution_policy": SOURCE_EXECUTION_POLICY,
        "source_execution_commit": SOURCE_EXECUTION_COMMIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_audit_status": SOURCE_AUDIT_STATUS,
        "source_summary_artifact_path": str(SOURCE_SUMMARY_PATH),
        "source_records_artifact_path": str(SOURCE_RECORDS_PATH),
        "interpretation_scope": INTERPRETATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "export_record_mode": EXPORT_RECORD_MODE,
        "jsonl_record_count": 8,
        "score_availability": UNAVAILABLE,
        "target_availability": UNAVAILABLE,
        "prediction_availability": UNAVAILABLE,
        "same_sample_baseline_availability": UNAVAILABLE,
        "threshold_sweep_readiness": UNAVAILABLE,
        "confusion_metric_readiness": UNAVAILABLE,
        "paired_outcome_readiness": UNAVAILABLE,
        "unavailable_field_reason_schema": "list_non_empty_per_unavailable_case_record",
        "unavailable_state_interpretation": _build_unavailable_state_interpretation(),
        "data_interface_blockers": list(DATA_INTERFACE_BLOCKERS),
        "recovery_tracks": _recovery_tracks(),
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "closed_claims": list(CLOSED_CLAIMS),
    }
    validate_per_sample_export_result_interpretation_artifact(artifact)
    return artifact


def _require_keys(data: dict[str, Any], keys: tuple[str, ...], label: str) -> None:
    missing = [key for key in keys if key not in data]
    if missing:
        raise ValueError(f"missing {label} keys")


def validate_per_sample_export_result_interpretation_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B105PSR interpretation artifact schema."""

    required = (
        "schema_version",
        "artifact_policy",
        "source_execution_policy",
        "source_execution_commit",
        "source_repair_commit",
        "source_audit_status",
        "source_summary_artifact_path",
        "source_records_artifact_path",
        "interpretation_scope",
        "result_language_scope",
        "repository_internal_only",
        "paper_artifact_usage",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "export_record_mode",
        "jsonl_record_count",
        "score_availability",
        "target_availability",
        "prediction_availability",
        "same_sample_baseline_availability",
        "threshold_sweep_readiness",
        "confusion_metric_readiness",
        "paired_outcome_readiness",
        "unavailable_field_reason_schema",
        "unavailable_state_interpretation",
        "data_interface_blockers",
        "recovery_tracks",
        "recommended_next_gates",
        "generated_artifact_paths",
        "closed_claims",
    )
    _require_keys(artifact, required, "interpretation artifact")
    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_execution_policy": SOURCE_EXECUTION_POLICY,
        "source_execution_commit": SOURCE_EXECUTION_COMMIT,
        "source_repair_commit": SOURCE_REPAIR_COMMIT,
        "source_audit_status": SOURCE_AUDIT_STATUS,
        "source_summary_artifact_path": str(SOURCE_SUMMARY_PATH),
        "source_records_artifact_path": str(SOURCE_RECORDS_PATH),
        "interpretation_scope": INTERPRETATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "export_record_mode": EXPORT_RECORD_MODE,
        "unavailable_field_reason_schema": "list_non_empty_per_unavailable_case_record",
    }
    for key, value in expected.items():
        if artifact[key] != value:
            raise ValueError("unexpected interpretation artifact value")
    if artifact["repository_internal_only"] is not True:
        raise ValueError("artifact must remain repository internal")
    if artifact["jsonl_record_count"] != 8:
        raise ValueError("unexpected JSONL record count")
    for key in (
        "score_availability",
        "target_availability",
        "prediction_availability",
        "same_sample_baseline_availability",
        "threshold_sweep_readiness",
        "confusion_metric_readiness",
        "paired_outcome_readiness",
    ):
        if artifact[key] != UNAVAILABLE:
            raise ValueError("unexpected availability state")
    if not set(DATA_INTERFACE_BLOCKERS) <= set(artifact["data_interface_blockers"]):
        raise ValueError("missing data-interface blockers")
    if not set(RECOMMENDED_NEXT_GATES) <= set(artifact["recommended_next_gates"]):
        raise ValueError("missing next gates")
    if [str(path) for path in GENERATED_ARTIFACT_PATHS] != artifact["generated_artifact_paths"]:
        raise ValueError("generated artifact paths changed")
    if set(CLOSED_CLAIMS) != set(artifact["closed_claims"]):
        raise ValueError("closed claims changed")
    tracks = artifact["recovery_tracks"]
    if not isinstance(tracks, list) or len(tracks) < 6:
        raise ValueError("recovery tracks missing")
    track_ids = {track["track_id"] for track in tracks}
    expected_track_ids = {
        "model_output_interface_recovery",
        "gt_obs_target_extraction_recovery",
        "prediction_materialization_recovery",
        "same_sample_baseline_alignment_recovery",
        "per_sample_record_retry_gate",
        "threshold_calibration_paired_retry_after_export",
    }
    if not expected_track_ids <= track_ids:
        raise ValueError("missing recovery track")
    for track in tracks:
        _require_keys(
            track,
            (
                "track_id",
                "recovery_goal",
                "required_evidence",
                "allowed_future_actions",
                "prohibited_actions",
                "next_gate_candidate",
                "claim_boundary",
            ),
            "recovery track",
        )


def _report_text(artifact: dict[str, Any]) -> str:
    tracks = "\n".join(
        f"- {track['track_id']}: {track['recovery_goal']}" for track in artifact["recovery_tracks"]
    )
    gates = "\n".join(f"- {gate}" for gate in artifact["recommended_next_gates"])
    closed = "\n".join(f"- {claim}" for claim in artifact["closed_claims"])
    return "\n".join(
        (
            "# Controlled per-sample export result interpretation and data-interface recovery plan",
            "",
            "## Scope",
            "",
            "This report is repository-internal descriptive-only/no-claim planning material.",
            "It interprets audited unavailable-state metadata and does not establish decoder performance.",
            "",
            "## Controlled inputs",
            "",
            "B103PSI and B103PSI-F1 are audited through Audit-081PSI-R1.",
            "Only approved per-sample export, threshold diagnostic, and bounded retraining diagnostic artifacts were read.",
            "",
            "## Audited per-sample export result",
            "",
            "export_record_mode is per_case_unavailable_records.",
            "JSONL record count is 8.",
            "score availability is unavailable.",
            "target availability is unavailable.",
            "prediction availability is unavailable.",
            "same-sample baseline availability is unavailable.",
            "threshold sweep, confusion metric, and paired outcome readiness are unavailable.",
            "unavailable_field_reasons schema is repaired to non-empty list form.",
            "",
            "## Interpretation of unavailable state",
            "",
            "No scores, probabilities, targets, predictions, or baseline outcomes were invented.",
            "No raw input tensor or full raw syndrome tensor export was performed.",
            "No per-sample export was re-run in B103PSI-F1 or Audit-081PSI-R1.",
            "The current unavailable state is a data-interface availability blocker, not a decoder performance conclusion.",
            "",
            "## Current diagnostic blocker",
            "",
            "The current blocker is that score/probability, target/gt_obs, prediction, and same-sample baseline context are not available at per-sample level under the approved artifact inputs.",
            "",
            "## Data-interface recovery tracks",
            "",
            tracks,
            "",
            "## Recommended next approval gates",
            "",
            gates,
            "",
            "B106DIR data-interface recovery approval gate is the recommended next implementation task.",
            "Threshold sweep, calibration, and paired diagnostics should be retried only after per-sample score/target availability is recovered.",
            "",
            "## What remains closed",
            "",
            "No repository performance claim is established.",
            "No model-vs-baseline better/worse claim is established.",
            "No statistical significance claim is established.",
            "No paper comparison is established.",
            "No paper reproduction is established.",
            "No lower/higher LER claim is established.",
            "No production threshold selection is established.",
            "",
            "## Required next audit",
            "",
            "Audit-082PSR is required next audit.",
            "",
            "## Closed claims",
            "",
            closed,
            "",
        )
    )


def validate_per_sample_export_recovery_plan_report(text: str) -> None:
    """Validate the B105PSR recovery plan report."""

    required = (
        "# Controlled per-sample export result interpretation and data-interface recovery plan",
        "## Scope",
        "## Controlled inputs",
        "## Audited per-sample export result",
        "## Interpretation of unavailable state",
        "## Current diagnostic blocker",
        "## Data-interface recovery tracks",
        "## Recommended next approval gates",
        "## What remains closed",
        "## Required next audit",
        "## Closed claims",
        "repository-internal descriptive-only/no-claim",
        "B103PSI and B103PSI-F1 are audited through Audit-081PSI-R1.",
        "export_record_mode is per_case_unavailable_records.",
        "JSONL record count is 8.",
        "score availability is unavailable.",
        "target availability is unavailable.",
        "prediction availability is unavailable.",
        "same-sample baseline availability is unavailable.",
        "threshold sweep, confusion metric, and paired outcome readiness are unavailable.",
        "unavailable_field_reasons schema is repaired to non-empty list form.",
        "No scores, probabilities, targets, predictions, or baseline outcomes were invented.",
        "No raw input tensor or full raw syndrome tensor export was performed.",
        "No per-sample export was re-run in B103PSI-F1 or Audit-081PSI-R1.",
        "data-interface availability blocker, not a decoder performance conclusion",
        "B106DIR data-interface recovery approval gate is the recommended next implementation task.",
        "should be retried only after per-sample score/target availability is recovered.",
        "No repository performance claim is established.",
        "No model-vs-baseline better/worse claim is established.",
        "No statistical significance claim is established.",
        "No paper comparison is established.",
        "No paper reproduction is established.",
        "No lower/higher LER claim is established.",
        "No production threshold selection is established.",
        "Audit-082PSR is required next audit.",
    )
    for item in required:
        if item not in text:
            raise ValueError("recovery plan report required text missing")
    if "|" in text:
        raise ValueError("report must not contain markdown tables")


def write_per_sample_export_result_interpretation_artifacts() -> dict[str, Any]:
    """Write the two B105PSR interpretation artifacts."""

    artifact = build_per_sample_export_result_interpretation_artifact()
    INTERPRETATION_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    INTERPRETATION_PATH.write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    REPORT_PATH.write_text(_report_text(artifact), encoding="utf-8")
    validate_per_sample_export_result_interpretation_generated_files()
    return {
        "artifact_policy": ARTIFACT_POLICY,
        "generated_artifact_count": 2,
        "export_record_mode": EXPORT_RECORD_MODE,
        "availability_state": UNAVAILABLE,
    }


def validate_per_sample_export_result_interpretation_generated_files() -> None:
    """Validate the generated B105PSR files."""

    if not INTERPRETATION_PATH.is_file() or not REPORT_PATH.is_file():
        raise FileNotFoundError("B105PSR artifact is missing")
    artifact = json.loads(INTERPRETATION_PATH.read_text(encoding="utf-8"))
    validate_per_sample_export_result_interpretation_artifact(artifact)
    validate_per_sample_export_recovery_plan_report(REPORT_PATH.read_text(encoding="utf-8"))
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")


def main() -> int:
    write_per_sample_export_result_interpretation_artifacts()
    print("per sample export result interpretation written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
