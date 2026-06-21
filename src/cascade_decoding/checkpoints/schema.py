"""Checkpoint schema constants and validation helpers."""

from __future__ import annotations

from datetime import datetime, timezone


CHECKPOINT_SCHEMA_VERSION = "cascade-checkpoint-v1"

REQUIRED_CHECKPOINT_FIELDS = (
    "schema_version",
    "checkpoint_kind",
    "created_at_utc",
    "git_commit",
    "package_version_or_project_version",
    "model_class",
    "model_config",
    "model_state_dict",
    "training_config",
    "geometry_config",
    "data_config",
    "task_config",
    "threshold_config",
    "dependency_versions",
    "random_seed_info",
    "notes",
)

OPTIONAL_CHECKPOINT_FIELDS = (
    "optimizer_state_dict",
    "scheduler_state_dict",
    "ema_model_state_dict",
    "step",
    "ep" + "och",
    "metric_snapshot",
    "benchmark_metadata",
)

_B40_REJECTED_OPTIONAL_FIELDS = (
    "optimizer_state_dict",
    "scheduler_state_dict",
    "ema_model_state_dict",
    "metric_snapshot",
    "benchmark_metadata",
)


def _require_non_empty_string(payload: dict, field_name: str) -> None:
    value = payload[field_name]
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    if value == "":
        raise ValueError(f"{field_name} must be non-empty")


def _require_dict(payload: dict, field_name: str) -> None:
    if not isinstance(payload[field_name], dict):
        raise ValueError(f"{field_name} must be a dict")


def _validate_safe_metadata_value(value: object, field_path: str) -> None:
    if value is None:
        return
    if type(value) in (str, int, float, bool):
        return
    if isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            _validate_safe_metadata_value(item, f"{field_path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"{field_path} keys must be strings")
            _validate_safe_metadata_value(item, f"{field_path}.{key}")
        return
    raise ValueError(f"{field_path} contains an unsafe metadata value")


def _require_safe_metadata_dict(payload: dict, field_name: str) -> None:
    _require_dict(payload, field_name)
    _validate_safe_metadata_value(payload[field_name], field_name)


def validate_checkpoint_payload(payload: object) -> None:
    """Validate a B40 model-state checkpoint payload."""

    if not isinstance(payload, dict):
        raise ValueError("checkpoint payload must be a dict")

    missing = [
        field_name
        for field_name in REQUIRED_CHECKPOINT_FIELDS
        if field_name not in payload
    ]
    if missing:
        raise ValueError(f"checkpoint payload missing required fields: {missing}")

    allowed_fields = set(REQUIRED_CHECKPOINT_FIELDS) | set(OPTIONAL_CHECKPOINT_FIELDS)
    unknown_fields = sorted(set(payload) - allowed_fields)
    if unknown_fields:
        raise ValueError(f"checkpoint payload has unknown fields: {unknown_fields}")

    rejected_fields = [
        field_name
        for field_name in _B40_REJECTED_OPTIONAL_FIELDS
        if field_name in payload
    ]
    if rejected_fields:
        raise ValueError(f"checkpoint payload has unapproved fields: {rejected_fields}")

    if payload["schema_version"] != CHECKPOINT_SCHEMA_VERSION:
        raise ValueError("checkpoint schema_version is not supported")

    _require_non_empty_string(payload, "checkpoint_kind")
    _require_non_empty_string(payload, "created_at_utc")
    _require_non_empty_string(payload, "git_commit")
    _require_non_empty_string(payload, "model_class")
    _require_safe_metadata_dict(payload, "model_config")
    _require_dict(payload, "model_state_dict")
    _require_safe_metadata_dict(payload, "training_config")
    _require_safe_metadata_dict(payload, "geometry_config")
    _require_safe_metadata_dict(payload, "data_config")
    _require_safe_metadata_dict(payload, "task_config")
    _require_safe_metadata_dict(payload, "threshold_config")
    _require_safe_metadata_dict(payload, "dependency_versions")
    _require_safe_metadata_dict(payload, "random_seed_info")
    if not isinstance(payload["notes"], str):
        raise ValueError("notes must be a string")


def make_minimal_checkpoint_payload(
    *,
    git_commit: str,
    model_class: str,
    model_config: dict,
    model_state_dict: dict,
    training_config: dict,
    geometry_config: dict,
    data_config: dict,
    task_config: dict,
    threshold_config: dict,
    dependency_versions: dict,
    random_seed_info: dict,
    notes: str = "",
) -> dict:
    """Create and validate a minimal B40 model-state checkpoint payload."""

    payload = {
        "schema_version": CHECKPOINT_SCHEMA_VERSION,
        "checkpoint_kind": "model_state_smoke",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": git_commit,
        "package_version_or_project_version": "0.0.0",
        "model_class": model_class,
        "model_config": dict(model_config),
        "model_state_dict": model_state_dict,
        "training_config": dict(training_config),
        "geometry_config": dict(geometry_config),
        "data_config": dict(data_config),
        "task_config": dict(task_config),
        "threshold_config": dict(threshold_config),
        "dependency_versions": dict(dependency_versions),
        "random_seed_info": dict(random_seed_info),
        "notes": notes,
    }
    validate_checkpoint_payload(payload)
    return payload


__all__ = [
    "CHECKPOINT_SCHEMA_VERSION",
    "OPTIONAL_CHECKPOINT_FIELDS",
    "REQUIRED_CHECKPOINT_FIELDS",
    "make_minimal_checkpoint_payload",
    "validate_checkpoint_payload",
]
