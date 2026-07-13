"""Controlled B93MI metric foundation diagnostics."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.comprehensive_metric_foundation_approval import (
    build_comprehensive_metric_foundation_approval,
    validate_comprehensive_metric_foundation_approval,
)
from cascade_decoding.evaluation.metric_foundation import (
    NO_CLAIM_STATUS,
    availability_flags,
    calibration_metrics,
    missing_input_records,
    normalize_summary_row,
    paired_outcome_from_aggregates,
    qec_logical_candidate_metrics,
    runtime_normalization_metrics,
    threshold_sweep_metrics,
    unavailable,
)


SCHEMA_VERSION: Final[str] = "controlled_metric_foundation_diagnostics_v0"
BATCH_ID: Final[str] = "B93MI"
SOURCE_APPROVAL_BATCH: Final[str] = "B92M"
SOURCE_EVALUATION_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json"
)
SOURCE_SUMMARY_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json"
)
SOURCE_COMPARABILITY_PATH: Final[str] = "artifacts/comparability/paper_aligned_comparison_gap_analysis.json"
SUMMARY_PATH: Final[str] = "artifacts/diagnostics/controlled_metric_foundation_summary.json"
TRAINING_PATH: Final[str] = "artifacts/diagnostics/controlled_training_loss_diagnostics.json"
THRESHOLD_PATH: Final[str] = "artifacts/diagnostics/controlled_threshold_sweep_diagnostics.json"
CALIBRATION_PATH: Final[str] = "artifacts/diagnostics/controlled_calibration_diagnostics.json"
PAIRED_PATH: Final[str] = "artifacts/diagnostics/controlled_paired_outcome_diagnostics.json"
QEC_PATH: Final[str] = "artifacts/diagnostics/controlled_qec_metric_diagnostics.json"
PREDECODER_PATH: Final[str] = "artifacts/diagnostics/controlled_predecoder_metric_diagnostics.json"
REPORT_PATH: Final[str] = "artifacts/reports/metric_foundation_diagnostic_report_draft.md"
TABLE_PATH: Final[str] = "artifacts/tables/metric_foundation_diagnostic_summary_table.csv"
GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    SUMMARY_PATH,
    TRAINING_PATH,
    THRESHOLD_PATH,
    CALIBRATION_PATH,
    PAIRED_PATH,
    QEC_PATH,
    PREDECODER_PATH,
    REPORT_PATH,
    TABLE_PATH,
)
METRIC_GROUP_IDS: Final[tuple[str, ...]] = (
    "nn_training_diagnostics",
    "threshold_sweep_metrics",
    "calibration_metrics",
    "paired_baseline_outcome_metrics",
    "qec_logical_metric_candidates",
    "predecoder_syndrome_metrics",
    "predecoder_plus_global_decoder_metrics",
    "runtime_normalization_metrics",
    "paper_aligned_metric_definitions",
    "b93mi_report_table_schema",
)
TRAINING_FIELDS: Final[tuple[str, ...]] = (
    "train_loss_per_epoch",
    "validation_loss_per_epoch",
    "train_loss_per_step_if_available",
    "best_epoch",
    "final_epoch",
    "checkpoint_selection_metric",
    "optimizer_name",
    "learning_rate_schedule",
    "batch_size",
    "epoch_count",
    "step_count",
    "weight_decay_if_available",
    "gradient_norm_if_available",
    "train_distance_distribution",
    "validation_distance_distribution",
    "train_physical_error_rate_distribution",
    "validation_physical_error_rate_distribution",
    "positive_label_rate",
    "label_sparsity",
    "class_imbalance_ratio",
)
PREDECODER_FIELDS: Final[tuple[str, ...]] = (
    "input_syndrome_weight",
    "input_syndrome_density",
    "residual_syndrome_weight_if_available",
    "residual_syndrome_density_if_available",
    "syndrome_density_reduction_if_available",
    "correction_weight_by_channel_if_available",
    "residual_detector_count_if_available",
)
COMBINED_FIELDS: Final[tuple[str, ...]] = (
    "raw_pymatching_failure_count_if_available",
    "predecoder_plus_pymatching_failure_count_if_available",
    "raw_pymatching_failure_fraction_if_available",
    "predecoder_plus_pymatching_failure_fraction_if_available",
    "raw_pymatching_runtime_ns_if_available",
    "predecoder_runtime_ns_if_available",
    "pymatching_after_predecoder_runtime_ns_if_available",
    "total_pipeline_runtime_ns_if_available",
)
CSV_HEADER: Final[tuple[str, ...]] = (
    "metric_group_id",
    "metric_name",
    "status",
    "record_count",
    "case_count",
    "missing_reason",
    "no_claim_status",
    "paper_comparison_status",
    "notes",
)


def _read_json(path: str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain one JSON object")
    return data


def _base_artifact(metric_group_id: str, metric_records: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "batch_id": BATCH_ID,
        "source_approval_batch": SOURCE_APPROVAL_BATCH,
        "metric_group_id": metric_group_id,
        "repository_internal_descriptive_only_no_claim": True,
        "paper_comparison_opened": False,
        "paper_outcome_values_used": False,
        "paper_reproduction_claim_opened": False,
        "repository_performance_claim_opened": False,
        "model_vs_baseline_better_worse_claim_opened": False,
        "statistical_significance_claim_opened": False,
        "speed_latency_throughput_claim_opened": False,
        "lower_higher_ler_claim_opened": False,
        "d7_execution_opened": False,
        "training_opened": False,
        "checkpoint_loaded": False,
        "checkpoint_modification_opened": False,
        "checkpoint_created": False,
        "metric_availability_flags": {},
        "missing_input_records": [],
        "provenance": _provenance(),
        "metric_records": metric_records,
        "result_language_scope": NO_CLAIM_STATUS,
    }


def _provenance() -> dict[str, Any]:
    return {
        "source_evaluation_artifact_path": SOURCE_EVALUATION_PATH,
        "source_summary_artifact_path": SOURCE_SUMMARY_PATH,
        "source_comparability_artifact_path": SOURCE_COMPARABILITY_PATH,
        "source_approval_batch": SOURCE_APPROVAL_BATCH,
        "diagnostic_batch": BATCH_ID,
        "checkpoint_policy": "checkpoint_paths_recorded_only_no_deserialization",
        "paper_comparison_scope": "closed",
    }


def _validate_sources(evaluation: dict[str, Any], summary: dict[str, Any]) -> None:
    if evaluation.get("schema_version") != "controlled_larger_scale_benchmark_evaluation_v0":
        raise ValueError("unsupported larger-scale evaluation schema")
    if summary.get("schema_version") != "integrated_larger_scale_benchmark_summary_v0":
        raise ValueError("unsupported larger-scale summary schema")
    cases = evaluation.get("benchmark_cases")
    if not isinstance(cases, list) or len(cases) != 8:
        raise ValueError("B93MI requires the approved 8 larger-scale cases")
    for case in cases:
        if case.get("distance") not in (3, 5):
            raise ValueError("B93MI must not run or use d=7 cases")
        if case.get("rounds") != case.get("distance"):
            raise ValueError("B93MI requires distance-matched rounds")
        if case.get("shots") != 1000 or case.get("threshold") != 0.5:
            raise ValueError("B93MI requires approved larger-scale case settings")


def _records_for_case(records: list[dict[str, Any]], case_id: str, run_index: int | None = None) -> list[dict[str, Any]]:
    selected = [record for record in records if record.get("case_id") == case_id]
    if run_index is not None:
        selected = [record for record in selected if record.get("run_index") == run_index]
    return selected


def _first_record(records: list[dict[str, Any]], case_id: str, run_index: int) -> dict[str, Any]:
    selected = _records_for_case(records, case_id, run_index)
    if len(selected) != 1:
        raise ValueError(f"expected exactly one record for {case_id} run {run_index}")
    return selected[0]


def _training_diagnostics() -> dict[str, Any]:
    reason = "training logs and checkpoint training metadata were not deserialized in B93MI"
    artifact = _base_artifact("nn_training_diagnostics", [])
    artifact["metric_availability_flags"] = availability_flags(TRAINING_FIELDS, ())
    artifact["missing_input_records"] = missing_input_records(TRAINING_FIELDS, (), reason)
    artifact["metric_records"] = [
        {"metric_name": field, "status": "unavailable", "reason": reason} for field in TRAINING_FIELDS
    ]
    return artifact


def _threshold_diagnostics(cases: list[dict[str, Any]]) -> dict[str, Any]:
    records = [
        {
            "case_id": case["case_id"],
            "distance": case["distance"],
            "rounds": case["rounds"],
            "physical_error_rate": case["physical_error_rate"],
            "seed": case["seed"],
            "threshold_records": threshold_sweep_metrics(None, None),
            "result_language_scope": NO_CLAIM_STATUS,
        }
        for case in cases
    ]
    artifact = _base_artifact("threshold_sweep_metrics", records)
    artifact["metric_availability_flags"] = {"threshold_sweep_records": "unavailable"}
    artifact["missing_input_records"] = [
        {
            "field": "probability_scores_and_per_sample_targets",
            "status": "unavailable",
            "reason": "existing larger-scale artifacts contain aggregate counts but not per-sample scores",
        }
    ]
    return artifact


def _calibration_diagnostics(cases: list[dict[str, Any]]) -> dict[str, Any]:
    records = [
        {
            "case_id": case["case_id"],
            "distance": case["distance"],
            "rounds": case["rounds"],
            "physical_error_rate": case["physical_error_rate"],
            "seed": case["seed"],
            "calibration_metrics": calibration_metrics(None, None),
            "result_language_scope": NO_CLAIM_STATUS,
        }
        for case in cases
    ]
    artifact = _base_artifact("calibration_metrics", records)
    artifact["metric_availability_flags"] = {"calibration_records": "unavailable"}
    artifact["missing_input_records"] = [
        {
            "field": "probability_scores",
            "status": "unavailable",
            "reason": "existing larger-scale artifacts do not store probability scores",
        },
        {
            "field": "per_sample_targets",
            "status": "unavailable",
            "reason": "existing larger-scale artifacts do not store per-sample targets",
        },
    ]
    return artifact


def _paired_diagnostics(evaluation: dict[str, Any]) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    for case in evaluation["benchmark_cases"]:
        case_id = case["case_id"]
        for run_index in (1, 2, 3):
            model = _first_record(evaluation["bounded_model_metric_records"], case_id, run_index)
            baseline = _first_record(evaluation["bounded_same_sample_baseline_metric_records"], case_id, run_index)
            paired = _first_record(evaluation["paired_count_metadata"], case_id, run_index)
            record = {
                "case_id": case_id,
                "distance": case["distance"],
                "rounds": case["rounds"],
                "physical_error_rate": case["physical_error_rate"],
                "seed": case["seed"],
                "run_index": run_index,
                "result_language_scope": NO_CLAIM_STATUS,
            }
            record.update(
                paired_outcome_from_aggregates(
                    int(model["failure_count"]),
                    int(baseline["failure_count"]),
                    int(paired["prediction_disagreement_count"]),
                    int(paired["paired_sample_count"]),
                )
            )
            records.append(record)
    artifact = _base_artifact("paired_baseline_outcome_metrics", records)
    artifact["metric_availability_flags"] = {
        "same_sample_aggregate_pairing": "available",
        "per_sample_pairing": "unavailable",
    }
    artifact["missing_input_records"] = [
        {
            "field": "per_sample_prediction_pairs",
            "status": "unavailable",
            "reason": "existing artifact stores aggregate same-sample paired counts only",
        }
    ]
    return artifact


def _qec_diagnostics(evaluation: dict[str, Any]) -> dict[str, Any]:
    records = [
        qec_logical_candidate_metrics(record)
        for record in evaluation["bounded_model_metric_records"]
        if record.get("run_role") == "measured"
    ]
    artifact = _base_artifact("qec_logical_metric_candidates", records)
    artifact["metric_availability_flags"] = {
        "logical_failure_fraction": "available",
        "wilson_interval_95": "available",
        "per_round_candidate": "available",
        "per_cycle_candidate": "unavailable",
        "paper_comparable_metric_status": "candidate-only",
    }
    artifact["missing_input_records"] = [
        {
            "field": "cycle_count_or_cycle_semantics",
            "status": "unavailable",
            "reason": "cycle semantics are unavailable in existing artifacts",
        },
        {
            "field": "bootstrap_resampling_configuration",
            "status": "unavailable",
            "reason": "deterministic bootstrap configuration was not provided",
        },
    ]
    return artifact


def _predecoder_diagnostics() -> dict[str, Any]:
    reason = "raw syndrome, residual syndrome, and correction tensors are unavailable in existing artifacts"
    records = [
        {
            "metric_name": field,
            "status": "unavailable",
            "reason": reason,
            "result_language_scope": NO_CLAIM_STATUS,
        }
        for field in PREDECODER_FIELDS
    ]
    combined_records = [
        {
            "metric_name": field,
            "status": "unavailable",
            "reason": "combined raw PyMatching/predecoder pipeline tensors and timings are unavailable",
            "result_language_scope": NO_CLAIM_STATUS,
        }
        for field in COMBINED_FIELDS
    ]
    artifact = _base_artifact("predecoder_syndrome_metrics", records)
    artifact["predecoder_plus_global_decoder_metric_records"] = combined_records
    artifact["predecoder_metric_availability_flags"] = availability_flags(PREDECODER_FIELDS, ())
    artifact["combined_decoder_metric_availability_flags"] = availability_flags(COMBINED_FIELDS, ())
    artifact["metric_availability_flags"] = {
        "predecoder_syndrome_metrics": "unavailable",
        "predecoder_plus_global_decoder_metrics": "unavailable",
    }
    artifact["missing_predecoder_metric_inputs"] = missing_input_records(PREDECODER_FIELDS, (), reason)
    artifact["missing_combined_decoder_metric_inputs"] = missing_input_records(
        COMBINED_FIELDS,
        (),
        "combined raw PyMatching/predecoder pipeline tensors and timings are unavailable",
    )
    artifact["missing_input_records"] = (
        artifact["missing_predecoder_metric_inputs"] + artifact["missing_combined_decoder_metric_inputs"]
    )
    return artifact


def _runtime_records(evaluation: dict[str, Any]) -> list[dict[str, Any]]:
    env = evaluation.get("target_environment")
    return [
        runtime_normalization_metrics(record, env)
        for record in evaluation["raw_case_execution_records"]
        if record.get("run_role") == "measured"
    ]


def _paper_aligned_records(comparability: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "candidate_family": "chamberland_alignment_metric_candidates",
            "status": "candidate-only",
            "paper_comparison_scope": "closed",
            "paper_outcome_values_used": False,
            "candidate_fields": [
                "syndrome_density_reduction",
                "predecoder_plus_pymatching_failure_fraction",
                "predecoder_runtime_per_round_candidate",
                "global_decoder_residual_runtime_candidate",
                "residual_syndrome_density",
            ],
        },
        {
            "candidate_family": "gu_alignment_metric_candidates",
            "status": "candidate-only",
            "paper_comparison_scope": "closed",
            "paper_outcome_values_used": False,
            "candidate_fields": [
                "logical_error_rate_candidate",
                "per_cycle_logical_error_rate_candidate",
                "distance_scaling_input_records",
                "suppression_factor_lambda_candidate",
                "calibration_reliability_records",
                "confidence_acceptance_records",
            ],
        },
        {
            "candidate_family": "source_gap_records",
            "status": "candidate-only",
            "paper_comparison_scope": comparability.get("paper_comparison_scope", "closed"),
            "paper_outcome_values_used": False,
            "record_count": len(comparability.get("gap_records", [])),
        },
    ]


def _summary_rows(artifacts: dict[str, dict[str, Any]], cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    case_count = len(cases)
    rows = [
        normalize_summary_row(
            "nn_training_diagnostics",
            "training_metadata_availability",
            "unavailable",
            len(artifacts[TRAINING_PATH]["metric_records"]),
            0,
            "training logs and checkpoint metadata were not deserialized",
            "absence recorded without fabricating loss values",
        ),
        normalize_summary_row(
            "threshold_sweep_metrics",
            "threshold_sweep_records",
            "unavailable",
            len(artifacts[THRESHOLD_PATH]["metric_records"]),
            case_count,
            "probability scores and per-sample targets are unavailable",
            "grid definition recorded for future B93MI-compatible diagnostics",
        ),
        normalize_summary_row(
            "calibration_metrics",
            "calibration_records",
            "unavailable",
            len(artifacts[CALIBRATION_PATH]["metric_records"]),
            case_count,
            "probability scores are unavailable",
            "calibration field availability recorded",
        ),
        normalize_summary_row(
            "paired_baseline_outcome_metrics",
            "same_sample_aggregate_pairs",
            "available",
            len(artifacts[PAIRED_PATH]["metric_records"]),
            case_count,
            "",
            "aggregate same-sample paired counts are descriptive-only/no-claim",
        ),
        normalize_summary_row(
            "qec_logical_metric_candidates",
            "logical_failure_fraction_candidates",
            "available",
            len(artifacts[QEC_PATH]["metric_records"]),
            case_count,
            "",
            "candidate metrics are not paper-comparable",
        ),
        normalize_summary_row(
            "predecoder_syndrome_metrics",
            "predecoder_syndrome_availability",
            "unavailable",
            len(artifacts[PREDECODER_PATH]["metric_records"]),
            0,
            "raw syndrome and residual tensors are unavailable",
            "missing inputs recorded explicitly",
        ),
        normalize_summary_row(
            "predecoder_plus_global_decoder_metrics",
            "combined_decoder_availability",
            "unavailable",
            len(artifacts[PREDECODER_PATH]["predecoder_plus_global_decoder_metric_records"]),
            0,
            "combined decoder raw pipeline metrics are unavailable",
            "no speed or better/worse conclusion opened",
        ),
        normalize_summary_row(
            "runtime_normalization_metrics",
            "existing_elapsed_time_normalization",
            "available",
            len(artifacts[SUMMARY_PATH]["runtime_normalization_records"]),
            case_count,
            "",
            "existing elapsed_time_ns normalized descriptively only",
        ),
        normalize_summary_row(
            "paper_aligned_metric_definitions",
            "candidate_only_definitions",
            "available",
            len(artifacts[SUMMARY_PATH]["paper_aligned_candidate_records"]),
            0,
            "",
            "paper comparison remains closed",
        ),
        normalize_summary_row(
            "b93mi_report_table_schema",
            "summary_report_table_schema",
            "available",
            3,
            0,
            "",
            "schema artifacts are repository-internal descriptive-only/no-claim",
        ),
    ]
    return rows


def _summary_artifact(
    artifacts: dict[str, dict[str, Any]],
    cases: list[dict[str, Any]],
    runtime_records: list[dict[str, Any]],
    paper_records: list[dict[str, Any]],
) -> dict[str, Any]:
    summary = _base_artifact("controlled_metric_foundation_summary", [])
    summary["metric_group_ids"] = list(METRIC_GROUP_IDS)
    summary["generated_artifact_paths"] = list(GENERATED_ARTIFACT_PATHS)
    summary["approved_case_ids"] = [case["case_id"] for case in cases]
    summary["runtime_normalization_records"] = runtime_records
    summary["paper_aligned_candidate_records"] = paper_records
    summary["metric_records"] = _summary_rows({**artifacts, SUMMARY_PATH: summary}, cases)
    summary["metric_availability_flags"] = {
        row["metric_group_id"]: row["status"] for row in summary["metric_records"]
    }
    summary["missing_input_records"] = [
        row for row in summary["metric_records"] if row["status"] == "unavailable"
    ]
    return summary


def _write_json(path: str, value: dict[str, Any]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_table(path: str, rows: list[dict[str, Any]]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_HEADER)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row[key] for key in CSV_HEADER})


def _write_report(path: str, rows: list[dict[str, Any]]) -> None:
    lines = [
        "# Metric foundation diagnostic report draft",
        "",
        "This report is repository-internal descriptive-only/no-claim.",
        "",
        "Paper comparison remains closed.",
        "",
        "Model-vs-baseline better/worse conclusion remains closed.",
        "",
        "Paper-aligned metric definitions are candidate-only and not approved for comparison.",
        "",
        "Metric unavailable with reason is recorded wherever required inputs are absent.",
        "",
        "## Metric Group Inventory",
        "",
        "| metric_group_id | status | record_count | missing_reason |",
        "| --- | --- | ---: | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['metric_group_id']} | {row['status']} | {row['record_count']} | {row['missing_reason']} |"
        )
    lines.extend(
        [
            "",
            "## Safety Gates",
            "",
            "- paper comparison remains closed",
            "- model-vs-baseline better/worse conclusion remains closed",
            "- no statistical significance claim is opened",
            "- no speedup, latency, or throughput claim is opened",
            "- no lower LER or higher LER claim is opened",
        ]
    )
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _ensure_output_paths_safe() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        output = Path(path)
        if output.exists():
            raise FileExistsError(f"B93MI artifact already exists: {path}")


def _existing_outputs_if_complete() -> dict[str, Any] | None:
    existing = [Path(path).exists() for path in GENERATED_ARTIFACT_PATHS]
    if not any(existing):
        return None
    if not all(existing):
        raise FileExistsError("partial B93MI artifact set already exists")
    summary = _read_json(SUMMARY_PATH)
    if summary.get("schema_version") != SCHEMA_VERSION or summary.get("batch_id") != BATCH_ID:
        raise ValueError("existing B93MI summary artifact is not supported")
    for path in (
        TRAINING_PATH,
        THRESHOLD_PATH,
        CALIBRATION_PATH,
        PAIRED_PATH,
        QEC_PATH,
        PREDECODER_PATH,
    ):
        value = _read_json(path)
        if value.get("schema_version") != SCHEMA_VERSION or value.get("batch_id") != BATCH_ID:
            raise ValueError(f"existing B93MI artifact is not supported: {path}")
    return summary


def run_controlled_metric_foundation_diagnostics() -> dict[str, Any]:
    approval = build_comprehensive_metric_foundation_approval()
    validate_comprehensive_metric_foundation_approval(approval)
    if approval["next_batch"] != BATCH_ID:
        raise ValueError("B93MI is not the approved next batch")
    if "run_d7_cases" not in approval["future_forbidden_actions"]:
        raise ValueError("d=7 execution must remain forbidden")
    existing = _existing_outputs_if_complete()
    if existing is not None:
        return existing
    _ensure_output_paths_safe()

    evaluation = _read_json(SOURCE_EVALUATION_PATH)
    summary_source = _read_json(SOURCE_SUMMARY_PATH)
    comparability = _read_json(SOURCE_COMPARABILITY_PATH)
    _validate_sources(evaluation, summary_source)
    cases = evaluation["benchmark_cases"]

    artifacts: dict[str, dict[str, Any]] = {
        TRAINING_PATH: _training_diagnostics(),
        THRESHOLD_PATH: _threshold_diagnostics(cases),
        CALIBRATION_PATH: _calibration_diagnostics(cases),
        PAIRED_PATH: _paired_diagnostics(evaluation),
        QEC_PATH: _qec_diagnostics(evaluation),
        PREDECODER_PATH: _predecoder_diagnostics(),
    }
    runtime_records = _runtime_records(evaluation)
    paper_records = _paper_aligned_records(comparability)
    summary = _summary_artifact(artifacts, cases, runtime_records, paper_records)
    artifacts[SUMMARY_PATH] = summary

    for path in (
        SUMMARY_PATH,
        TRAINING_PATH,
        THRESHOLD_PATH,
        CALIBRATION_PATH,
        PAIRED_PATH,
        QEC_PATH,
        PREDECODER_PATH,
    ):
        _write_json(path, artifacts[path])
    _write_table(TABLE_PATH, summary["metric_records"])
    _write_report(REPORT_PATH, summary["metric_records"])
    return summary


__all__ = ["run_controlled_metric_foundation_diagnostics"]
