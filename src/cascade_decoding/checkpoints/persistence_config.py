"""Dependency-free checkpoint persistence schema helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


ALLOWED_CHECKPOINT_STORAGE_MODES: Final[tuple[str, ...]] = (
    "disabled",
    "tempfile_only",
    "future_persistent_approved",
)
ALLOWED_CHECKPOINT_PURPOSES: Final[tuple[str, ...]] = (
    "bounded_smoke_handoff",
    "future_training_run",
    "future_evaluation_run",
)
ALLOWED_GIT_POLICIES: Final[tuple[str, ...]] = (
    "never_commit",
    "future_explicit_approval_required",
)
ALLOWED_RETENTION_POLICIES: Final[tuple[str, ...]] = (
    "delete_after_smoke",
    "manual_cleanup_required",
    "future_explicit_approval_required",
)
ALLOWED_RESULT_LANGUAGE_SCOPES: Final[tuple[str, ...]] = ("no_claim",)
_ALLOWED_FILE_EXTENSIONS: Final[tuple[str, ...]] = (".pt", ".pth", ".ckpt")


@dataclass(frozen=True)
class CheckpointPersistenceConfig:
    """Schema for checkpoint persistence gates without performing writes."""

    storage_mode: str = "disabled"
    checkpoint_purpose: str = "bounded_smoke_handoff"
    artifact_root: str | None = None
    filename_prefix: str = "checkpoint"
    file_extension: str = ".pt"
    allow_persistent_write: bool = False
    allow_tempfile_write: bool = False
    allow_git_add: bool = False
    require_cleanup_check: bool = True
    git_policy: str = "never_commit"
    retention_policy: str = "delete_after_smoke"
    result_language_scope: str = "no_claim"
    notes: str = ""

    def __post_init__(self) -> None:
        validate_checkpoint_persistence_config(self)


@dataclass(frozen=True)
class CheckpointPersistencePlan:
    """Validated no-write checkpoint persistence plan."""

    config: CheckpointPersistenceConfig
    plan_kind: str = "checkpoint_persistence_schema"
    write_performed: bool = False
    git_add_allowed: bool = False
    cleanup_required: bool = True
    result_language_scope: str = "no_claim"

    def __post_init__(self) -> None:
        validate_checkpoint_persistence_plan(self)


def _require_allowed(value: str, allowed: tuple[str, ...], field_name: str) -> None:
    if value not in allowed:
        raise ValueError(f"{field_name} must be one of {allowed}")


def _require_non_empty_string(value: object, field_name: str) -> None:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    if value == "":
        raise ValueError(f"{field_name} must be non-empty")


def validate_checkpoint_persistence_config(
    config: CheckpointPersistenceConfig,
) -> None:
    """Validate checkpoint persistence metadata and closed B49 gates."""

    _require_allowed(
        config.storage_mode,
        ALLOWED_CHECKPOINT_STORAGE_MODES,
        "storage_mode",
    )
    _require_allowed(
        config.checkpoint_purpose,
        ALLOWED_CHECKPOINT_PURPOSES,
        "checkpoint_purpose",
    )
    _require_non_empty_string(config.filename_prefix, "filename_prefix")
    _require_allowed(config.file_extension, _ALLOWED_FILE_EXTENSIONS, "file_extension")
    _require_allowed(config.git_policy, ALLOWED_GIT_POLICIES, "git_policy")
    _require_allowed(
        config.retention_policy,
        ALLOWED_RETENTION_POLICIES,
        "retention_policy",
    )
    _require_allowed(
        config.result_language_scope,
        ALLOWED_RESULT_LANGUAGE_SCOPES,
        "result_language_scope",
    )
    if not isinstance(config.notes, str):
        raise ValueError("notes must be a string")
    if config.allow_git_add is not False:
        raise ValueError("allow_git_add must remain False")

    if config.storage_mode == "disabled":
        if config.artifact_root is not None:
            raise ValueError("disabled storage requires artifact_root None")
        if config.allow_persistent_write is not False:
            raise ValueError("disabled storage requires allow_persistent_write False")
        if config.allow_tempfile_write is not False:
            raise ValueError("disabled storage requires allow_tempfile_write False")
        return

    if config.storage_mode == "tempfile_only":
        if config.artifact_root is not None:
            raise ValueError("tempfile_only storage requires artifact_root None")
        if config.allow_persistent_write is not False:
            raise ValueError("tempfile_only requires allow_persistent_write False")
        if config.git_policy != "never_commit":
            raise ValueError("tempfile_only requires git_policy never_commit")
        if config.retention_policy != "delete_after_smoke":
            raise ValueError("tempfile_only requires retention_policy delete_after_smoke")
        return

    if config.storage_mode == "future_persistent_approved":
        _require_non_empty_string(config.artifact_root, "artifact_root")
        if config.allow_persistent_write is not False:
            raise ValueError("future persistent writes remain disabled in B49")
        if config.allow_tempfile_write is not False:
            raise ValueError("future persistent mode requires allow_tempfile_write False")
        if config.git_policy != "future_explicit_approval_required":
            raise ValueError("future persistent mode requires explicit git approval")
        if config.retention_policy != "future_explicit_approval_required":
            raise ValueError("future persistent mode requires explicit retention approval")


def validate_checkpoint_persistence_plan(plan: CheckpointPersistencePlan) -> None:
    """Validate a no-write checkpoint persistence plan."""

    validate_checkpoint_persistence_config(plan.config)
    if plan.plan_kind != "checkpoint_persistence_schema":
        raise ValueError("plan_kind must be checkpoint_persistence_schema")
    if plan.write_performed is not False:
        raise ValueError("write_performed must remain False")
    if plan.git_add_allowed is not False:
        raise ValueError("git_add_allowed must remain False")
    if plan.cleanup_required is not True:
        raise ValueError("cleanup_required must remain True")
    if plan.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")


def make_disabled_checkpoint_persistence_config() -> CheckpointPersistenceConfig:
    """Create a disabled checkpoint persistence config."""

    return CheckpointPersistenceConfig(
        storage_mode="disabled",
        artifact_root=None,
        allow_persistent_write=False,
        allow_tempfile_write=False,
        allow_git_add=False,
        git_policy="never_commit",
        retention_policy="delete_after_smoke",
        result_language_scope="no_claim",
    )


def make_tempfile_checkpoint_persistence_config() -> CheckpointPersistenceConfig:
    """Create a tempfile-only checkpoint persistence config."""

    return CheckpointPersistenceConfig(
        storage_mode="tempfile_only",
        artifact_root=None,
        allow_tempfile_write=True,
        allow_persistent_write=False,
        allow_git_add=False,
        git_policy="never_commit",
        retention_policy="delete_after_smoke",
        result_language_scope="no_claim",
    )


def make_future_persistent_checkpoint_persistence_config() -> (
    CheckpointPersistenceConfig
):
    """Create a future persistent checkpoint config with writes disabled."""

    return CheckpointPersistenceConfig(
        storage_mode="future_persistent_approved",
        artifact_root="artifacts/checkpoints",
        allow_tempfile_write=False,
        allow_persistent_write=False,
        allow_git_add=False,
        git_policy="future_explicit_approval_required",
        retention_policy="future_explicit_approval_required",
        result_language_scope="no_claim",
    )


def build_checkpoint_persistence_plan(
    config: CheckpointPersistenceConfig,
) -> CheckpointPersistencePlan:
    """Build and validate a no-write checkpoint persistence plan."""

    validate_checkpoint_persistence_config(config)
    plan = CheckpointPersistencePlan(
        config=config,
        write_performed=False,
        git_add_allowed=False,
        cleanup_required=True,
        result_language_scope="no_claim",
    )
    validate_checkpoint_persistence_plan(plan)
    return plan


__all__ = [
    "ALLOWED_CHECKPOINT_PURPOSES",
    "ALLOWED_CHECKPOINT_STORAGE_MODES",
    "ALLOWED_GIT_POLICIES",
    "ALLOWED_RESULT_LANGUAGE_SCOPES",
    "ALLOWED_RETENTION_POLICIES",
    "CheckpointPersistenceConfig",
    "CheckpointPersistencePlan",
    "build_checkpoint_persistence_plan",
    "make_disabled_checkpoint_persistence_config",
    "make_future_persistent_checkpoint_persistence_config",
    "make_tempfile_checkpoint_persistence_config",
    "validate_checkpoint_persistence_config",
    "validate_checkpoint_persistence_plan",
]
