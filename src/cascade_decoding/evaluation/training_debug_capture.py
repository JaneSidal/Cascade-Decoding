"""Pure-Python helpers for controlled training/debug capture diagnostics."""

from __future__ import annotations

from typing import Any, Final, Iterable


STATUS_LABELS: Final[tuple[str, ...]] = (
    "available",
    "unavailable",
    "not_applicable",
    "unsupported",
    "invalid_input",
    "not_executed",
)
NO_CLAIM_STATUS: Final[str] = "repository-internal descriptive-only/no-claim"
THRESHOLD_GRID: Final[tuple[float, ...]] = tuple(round(value / 100, 2) for value in range(5, 100, 5))
CONFIDENCE_CUTOFF_GRID: Final[tuple[float, ...]] = THRESHOLD_GRID
RELIABILITY_BIN_SCHEMA: Final[tuple[dict[str, float], ...]] = tuple(
    {"bin_index": index, "lower_inclusive": round(index / 10, 1), "upper_exclusive": round((index + 1) / 10, 1)}
    for index in range(10)
)
SUMMARY_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "diagnostic_group_id",
    "diagnostic_name",
    "status",
    "record_count",
    "case_count",
    "missing_reason",
    "readiness_status",
    "no_claim_status",
    "paper_comparison_status",
    "notes",
)


def require_status(status: str) -> None:
    """Fail closed if a diagnostic status label is not approved."""

    if status not in STATUS_LABELS:
        raise ValueError(f"unsupported status label: {status}")


def missing_input_record(field: str, status: str, reason: str) -> dict[str, Any]:
    """Build a deterministic missing-input record."""

    require_status(status)
    if not field:
        raise ValueError("missing input field must be non-empty")
    if not reason:
        raise ValueError("missing input reason must be non-empty")
    return {"field": field, "status": status, "reason": reason}


def missing_input_records(fields: Iterable[str], status: str, reason: str) -> list[dict[str, Any]]:
    """Build one missing-input record per field."""

    return [missing_input_record(field, status, reason) for field in fields]


def availability_flags(fields: Iterable[str], available_fields: Iterable[str]) -> dict[str, str]:
    """Return status flags for requested fields."""

    available = set(available_fields)
    return {field: "available" if field in available else "unavailable" for field in fields}


def training_history_availability_record(
    *,
    status: str,
    reason: str,
    train_loss_per_epoch: list[float] | None = None,
    validation_loss_per_epoch: list[float] | None = None,
    train_loss_per_step_if_available: list[float] | None = None,
    final_epoch: int | None = None,
    epoch_count: int | None = None,
    step_count: int | None = None,
) -> dict[str, Any]:
    """Build a training-history availability record without fabricating losses."""

    require_status(status)
    fields = (
        "train_loss_per_epoch",
        "validation_loss_per_epoch",
        "train_loss_per_step_if_available",
        "final_epoch",
        "epoch_count",
        "step_count",
    )
    available = [
        field
        for field, value in (
            ("train_loss_per_epoch", train_loss_per_epoch),
            ("validation_loss_per_epoch", validation_loss_per_epoch),
            ("train_loss_per_step_if_available", train_loss_per_step_if_available),
            ("final_epoch", final_epoch),
            ("epoch_count", epoch_count),
            ("step_count", step_count),
        )
        if value is not None
    ]
    return {
        "status": status,
        "train_loss_per_epoch": train_loss_per_epoch,
        "validation_loss_per_epoch": validation_loss_per_epoch,
        "train_loss_per_step_if_available": train_loss_per_step_if_available,
        "final_epoch": final_epoch,
        "epoch_count": epoch_count,
        "step_count": step_count,
        "missing_training_history_inputs": missing_input_records(
            (field for field in fields if field not in available),
            "unavailable",
            reason,
        ),
        "training_history_availability_flags": availability_flags(fields, available),
    }


def checkpoint_metadata_availability_record(
    *,
    checkpoint_paths: list[str],
    checkpoint_loaded: bool,
    reason: str,
) -> dict[str, Any]:
    """Build a checkpoint metadata record without loading checkpoint files."""

    fields = (
        "checkpoint_path_if_available",
        "checkpoint_identifier_if_available",
        "checkpoint_selection_metric",
        "best_epoch",
        "optimizer_name",
        "learning_rate_schedule",
        "batch_size",
        "weight_decay_if_available",
        "gradient_norm_if_available",
    )
    first_path = checkpoint_paths[0] if checkpoint_paths else None
    available = ["checkpoint_path_if_available"] if first_path else []
    return {
        "status": "available" if first_path else "unavailable",
        "checkpoint_path_if_available": first_path,
        "checkpoint_paths_observed": list(checkpoint_paths),
        "checkpoint_identifier_if_available": None,
        "checkpoint_selection_metric": None,
        "best_epoch": None,
        "optimizer_name": None,
        "learning_rate_schedule": None,
        "batch_size": None,
        "weight_decay_if_available": None,
        "gradient_norm_if_available": None,
        "checkpoint_metadata_availability_flags": availability_flags(fields, available),
        "missing_checkpoint_metadata_inputs": missing_input_records(
            (field for field in fields if field not in available),
            "unavailable",
            reason,
        ),
        "checkpoint_loaded": checkpoint_loaded,
        "checkpoint_modified": False,
        "checkpoint_created": False,
    }


def future_training_logging_schema_record() -> dict[str, Any]:
    """Return schema-only records for future training/debug logging."""

    return {
        "status": "available",
        "loss_history_schema": ["case_key", "epoch", "step_if_available", "train_loss"],
        "validation_history_schema": ["case_key", "epoch", "validation_loss"],
        "checkpoint_selection_schema": ["case_key", "checkpoint_path", "selection_metric", "best_epoch"],
        "score_output_schema": ["case_key", "sample_key", "raw_score", "logit", "probability"],
        "target_output_schema": ["case_key", "sample_key", "target"],
        "provenance_schema": ["batch_id", "source_artifact_path", "checkpoint_loaded", "no_claim_status"],
        "threshold_readiness_schema": ["threshold_grid", "score_target_record_count", "threshold_ready"],
        "calibration_readiness_schema": ["probability_record_count", "target_record_count", "reliability_bin_schema"],
    }


def score_target_capture_readiness_record(
    *,
    case: dict[str, Any],
    status: str,
    reason: str,
) -> dict[str, Any]:
    """Build a per-case score/target capture readiness record."""

    require_status(status)
    fields = (
        "raw_score_if_available",
        "logit_if_available",
        "probability_if_available",
        "target",
        "prediction_at_threshold_0_5",
        "sample_key_if_available",
    )
    return {
        "status": status,
        "raw_score_if_available": None,
        "logit_if_available": None,
        "probability_if_available": None,
        "target": None,
        "prediction_at_threshold_0_5": None,
        "case_key": case["case_id"],
        "sample_key_if_available": None,
        "distance": case["distance"],
        "rounds": case["rounds"],
        "physical_error_rate": case["physical_error_rate"],
        "shots": case["shots"],
        "seed": case["seed"],
        "score_target_capture_availability_flags": availability_flags(fields, ()),
        "missing_score_target_inputs": missing_input_records(fields, "unavailable", reason),
    }


def threshold_readiness_record(record_count: int, reason: str) -> dict[str, Any]:
    """Build threshold sweep readiness metadata."""

    ready = record_count > 0
    return {
        "threshold_grid": list(THRESHOLD_GRID),
        "score_target_record_count": record_count,
        "threshold_ready": ready,
        "missing_threshold_inputs": [] if ready else [missing_input_record("score_target_records", "unavailable", reason)],
        "threshold_readiness_flags": {
            "threshold_grid": "available",
            "score_target_records": "available" if ready else "unavailable",
            "threshold_ready": "available" if ready else "unavailable",
        },
    }


def calibration_readiness_record(probability_count: int, target_count: int, reason: str) -> dict[str, Any]:
    """Build calibration readiness metadata without fabricating metrics."""

    ready = probability_count > 0 and target_count > 0
    missing = [] if ready else [
        missing_input_record("probability_records", "unavailable", reason),
        missing_input_record("target_records", "unavailable", reason),
    ]
    return {
        "probability_record_count": probability_count,
        "target_record_count": target_count,
        "reliability_bin_schema": list(RELIABILITY_BIN_SCHEMA),
        "ece_ready": ready,
        "mce_ready": ready,
        "brier_ready": ready,
        "nll_ready_if_stable": ready,
        "missing_calibration_inputs": missing,
        "calibration_readiness_flags": {
            "probability_records": "available" if probability_count else "unavailable",
            "target_records": "available" if target_count else "unavailable",
            "reliability_bin_schema": "available",
            "ece_ready": "available" if ready else "unavailable",
            "mce_ready": "available" if ready else "unavailable",
            "brier_ready": "available" if ready else "unavailable",
            "nll_ready_if_stable": "available" if ready else "unavailable",
        },
    }


def confidence_readiness_record(confidence_count: int, reason: str) -> dict[str, Any]:
    """Build confidence/post-selection readiness metadata."""

    ready = confidence_count > 0
    return {
        "confidence_score_if_available": None,
        "confidence_cutoff_grid": list(CONFIDENCE_CUTOFF_GRID),
        "acceptance_rate_candidate_inputs": None,
        "failure_fraction_at_acceptance_candidate_inputs": None,
        "confidence_readiness_flags": {
            "confidence_scores": "available" if ready else "unavailable",
            "confidence_cutoff_grid": "available",
            "acceptance_rate_candidate_inputs": "available" if ready else "unavailable",
            "failure_fraction_at_acceptance_candidate_inputs": "available" if ready else "unavailable",
        },
        "missing_confidence_inputs": [] if ready else [missing_input_record("confidence_scores", "unavailable", reason)],
    }


def label_distribution_diagnostics_record(reason: str) -> dict[str, Any]:
    """Build label distribution availability metadata."""

    fields = (
        "positive_label_rate",
        "label_sparsity",
        "class_imbalance_ratio",
        "train_distance_distribution",
        "validation_distance_distribution",
        "train_physical_error_rate_distribution",
        "validation_physical_error_rate_distribution",
    )
    return {
        "positive_label_rate": None,
        "label_sparsity": None,
        "class_imbalance_ratio": None,
        "train_distance_distribution": None,
        "validation_distance_distribution": None,
        "train_physical_error_rate_distribution": None,
        "validation_physical_error_rate_distribution": None,
        "label_distribution_availability_flags": availability_flags(fields, ()),
        "missing_label_distribution_inputs": missing_input_records(fields, "unavailable", reason),
    }


def same_sample_pairing_key_readiness_record(case_key_fields: list[str], reason: str) -> dict[str, Any]:
    """Build same-sample pairing key readiness metadata."""

    fields = (
        "case_key_fields",
        "sample_key_fields_if_available",
        "model_record_key",
        "baseline_record_key",
    )
    available = ("case_key_fields", "model_record_key", "baseline_record_key")
    return {
        "case_key_fields": list(case_key_fields),
        "sample_key_fields_if_available": None,
        "model_record_key": "case_id/run_index",
        "baseline_record_key": "case_id/run_index",
        "pairing_key_availability_flags": availability_flags(fields, available),
        "missing_pairing_key_inputs": [
            missing_input_record("sample_key_fields_if_available", "unavailable", reason),
        ],
        "same_sample_only": True,
    }


def b95ti_artifact_schema_records(paths: Iterable[str]) -> list[dict[str, Any]]:
    """Build schema records for the approved B95TI artifacts."""

    return [
        {
            "artifact_path": path,
            "status": "available",
            "schema_policy": "controlled_b95ti_repository_internal_descriptive_only_no_claim",
        }
        for path in paths
    ]


def normalize_summary_row(
    diagnostic_group_id: str,
    diagnostic_name: str,
    status: str,
    record_count: int,
    case_count: int,
    missing_reason: str,
    readiness_status: str,
    notes: str,
) -> dict[str, Any]:
    """Normalize a deterministic diagnostic table row."""

    require_status(status)
    return {
        "diagnostic_group_id": diagnostic_group_id,
        "diagnostic_name": diagnostic_name,
        "status": status,
        "record_count": int(record_count),
        "case_count": int(case_count),
        "missing_reason": missing_reason,
        "readiness_status": readiness_status,
        "no_claim_status": NO_CLAIM_STATUS,
        "paper_comparison_status": "closed",
        "notes": notes,
    }


__all__ = [
    "CONFIDENCE_CUTOFF_GRID",
    "NO_CLAIM_STATUS",
    "RELIABILITY_BIN_SCHEMA",
    "STATUS_LABELS",
    "SUMMARY_TABLE_COLUMNS",
    "THRESHOLD_GRID",
    "availability_flags",
    "b95ti_artifact_schema_records",
    "calibration_readiness_record",
    "checkpoint_metadata_availability_record",
    "confidence_readiness_record",
    "future_training_logging_schema_record",
    "label_distribution_diagnostics_record",
    "missing_input_record",
    "missing_input_records",
    "normalize_summary_row",
    "require_status",
    "same_sample_pairing_key_readiness_record",
    "score_target_capture_readiness_record",
    "threshold_readiness_record",
    "training_history_availability_record",
]
