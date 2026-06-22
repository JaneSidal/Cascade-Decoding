"""Dependency-free checkpoint persistence dry-run planning."""

from __future__ import annotations

from dataclasses import dataclass

from cascade_decoding.checkpoints.persistence_config import (
    CheckpointPersistenceConfig,
    validate_checkpoint_persistence_config,
)


_DRY_RUN_NO_WRITE_REASON = "b50_dry_run_no_write_policy"
_DISABLED_REASON = "storage_mode_disabled"
_NON_PERSISTENT_REASON = "non_persistent_storage_mode"
_FUTURE_APPROVAL_REASON = "future_explicit_approval_required"
_GIT_ADD_REASON = "git_add_forbidden"
_NO_CLAIM_REASON = "result_language_scope_must_remain_no_claim"
_RETENTION_REASON = "retention_requires_future_explicit_approval"
_UNSAFE_ARTIFACT_ROOT_REASON = "unsafe_artifact_root"


@dataclass(frozen=True)
class CheckpointPersistenceGateStatus:
    """Closed checkpoint persistence gate metadata."""

    persistent_write_allowed: bool = False
    tempfile_write_allowed: bool = False
    checkpoint_write_allowed: bool = False
    git_add_allowed: bool = False
    explicit_approval_required: bool = False
    approval_gate_open: bool = False
    result_language_scope: str = "no_claim"
    blocked_reasons: tuple[str, ...] = ()
    required_future_gates: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        validate_checkpoint_persistence_gate_status(self)


@dataclass(frozen=True)
class CheckpointPersistenceDryRun:
    """No-write dry-run plan for checkpoint persistence."""

    storage_mode: str
    checkpoint_purpose: str
    artifact_root: str | None
    filename_prefix: str
    extension: str
    candidate_relative_path: str | None
    persistent_write_allowed: bool
    tempfile_write_allowed: bool
    checkpoint_write_allowed: bool
    git_add_allowed: bool
    explicit_approval_required: bool
    approval_gate_open: bool
    retention_policy: str
    result_language_scope: str
    blocked_reasons: tuple[str, ...]
    required_future_gates: tuple[str, ...]
    dry_run_kind: str = "checkpoint_persistence_dry_run"

    def __post_init__(self) -> None:
        validate_checkpoint_persistence_dry_run(self)


def _is_unsafe_artifact_root(artifact_root: str | None) -> bool:
    if artifact_root is None:
        return False
    if artifact_root == "":
        return True
    if artifact_root.startswith("/"):
        return True
    parts = artifact_root.replace("\\", "/").split("/")
    return any(part in ("", ".", "..") for part in parts)


def _candidate_relative_path(config: CheckpointPersistenceConfig) -> str | None:
    if config.storage_mode != "future_persistent_approved":
        return None
    if config.artifact_root is None:
        return None
    if _is_unsafe_artifact_root(config.artifact_root):
        return None
    filename = (
        f"{config.filename_prefix}_{config.checkpoint_purpose}"
        f"{config.file_extension}"
    )
    return f"{config.artifact_root}/{filename}"


def _blocked_reasons(config: CheckpointPersistenceConfig) -> tuple[str, ...]:
    reasons: list[str] = [_DRY_RUN_NO_WRITE_REASON]
    if config.storage_mode == "disabled":
        reasons.append(_DISABLED_REASON)
    elif config.storage_mode == "tempfile_only":
        reasons.append(_NON_PERSISTENT_REASON)
    elif config.storage_mode == "future_persistent_approved":
        reasons.append(_FUTURE_APPROVAL_REASON)

    if config.allow_git_add:
        reasons.append(_GIT_ADD_REASON)
    if config.result_language_scope != "no_claim":
        reasons.append(_NO_CLAIM_REASON)
    if (
        config.storage_mode == "future_persistent_approved"
        and config.retention_policy != "future_explicit_approval_required"
    ):
        reasons.append(_RETENTION_REASON)
    if _is_unsafe_artifact_root(config.artifact_root):
        reasons.append(_UNSAFE_ARTIFACT_ROOT_REASON)
    return tuple(dict.fromkeys(reasons))


def _required_future_gates(config: CheckpointPersistenceConfig) -> tuple[str, ...]:
    gates = [
        "explicit_persistent_write_approval",
        "artifact_root_review",
        "retention_policy_review",
        "git_add_remains_forbidden",
        "result_language_scope_no_claim",
    ]
    if config.storage_mode != "future_persistent_approved":
        gates.insert(0, "select_future_persistent_storage_mode")
    return tuple(gates)


def validate_checkpoint_persistence_gate_status(
    status: CheckpointPersistenceGateStatus,
) -> None:
    """Validate that checkpoint persistence gates remain closed."""

    if status.persistent_write_allowed is not False:
        raise ValueError("persistent_write_allowed must remain False")
    if status.checkpoint_write_allowed is not False:
        raise ValueError("checkpoint_write_allowed must remain False")
    if status.git_add_allowed is not False:
        raise ValueError("git_add_allowed must remain False")
    if status.approval_gate_open is not False:
        raise ValueError("approval_gate_open must remain False")
    if status.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")
    if not status.blocked_reasons:
        raise ValueError("blocked_reasons must be non-empty")
    if not status.required_future_gates:
        raise ValueError("required_future_gates must be non-empty")


def validate_checkpoint_persistence_dry_run(
    dry_run: CheckpointPersistenceDryRun,
) -> None:
    """Validate a no-write checkpoint persistence dry-run."""

    if dry_run.dry_run_kind != "checkpoint_persistence_dry_run":
        raise ValueError("dry_run_kind must be checkpoint_persistence_dry_run")
    status = CheckpointPersistenceGateStatus(
        persistent_write_allowed=dry_run.persistent_write_allowed,
        tempfile_write_allowed=dry_run.tempfile_write_allowed,
        checkpoint_write_allowed=dry_run.checkpoint_write_allowed,
        git_add_allowed=dry_run.git_add_allowed,
        explicit_approval_required=dry_run.explicit_approval_required,
        approval_gate_open=dry_run.approval_gate_open,
        result_language_scope=dry_run.result_language_scope,
        blocked_reasons=dry_run.blocked_reasons,
        required_future_gates=dry_run.required_future_gates,
    )
    validate_checkpoint_persistence_gate_status(status)
    if dry_run.storage_mode in ("disabled", "tempfile_only"):
        if dry_run.candidate_relative_path is not None:
            raise ValueError("non-persistent modes must not have a candidate path")
    if dry_run.storage_mode == "future_persistent_approved":
        if dry_run.artifact_root is None:
            raise ValueError("future persistent mode requires artifact_root metadata")
        if dry_run.candidate_relative_path is None:
            raise ValueError("future persistent mode requires candidate path metadata")
    if dry_run.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")


def build_checkpoint_persistence_dry_run(
    config: CheckpointPersistenceConfig,
) -> CheckpointPersistenceDryRun:
    """Build a no-write checkpoint persistence dry-run from config metadata."""

    validate_checkpoint_persistence_config(config)
    reasons = _blocked_reasons(config)
    if _UNSAFE_ARTIFACT_ROOT_REASON in reasons:
        raise ValueError("artifact_root must be relative and traversal-free")
    dry_run = CheckpointPersistenceDryRun(
        storage_mode=config.storage_mode,
        checkpoint_purpose=config.checkpoint_purpose,
        artifact_root=config.artifact_root,
        filename_prefix=config.filename_prefix,
        extension=config.file_extension,
        candidate_relative_path=_candidate_relative_path(config),
        persistent_write_allowed=False,
        tempfile_write_allowed=config.allow_tempfile_write,
        checkpoint_write_allowed=False,
        git_add_allowed=False,
        explicit_approval_required=(
            config.storage_mode == "future_persistent_approved"
        ),
        approval_gate_open=False,
        retention_policy=config.retention_policy,
        result_language_scope=config.result_language_scope,
        blocked_reasons=reasons,
        required_future_gates=_required_future_gates(config),
    )
    validate_checkpoint_persistence_dry_run(dry_run)
    return dry_run


def require_persistent_checkpoint_approval_closed(
    dry_run: CheckpointPersistenceDryRun,
) -> None:
    """Raise if the dry-run indicates any persistent checkpoint gate is open."""

    validate_checkpoint_persistence_dry_run(dry_run)
    if dry_run.persistent_write_allowed:
        raise ValueError("persistent checkpoint writes are not approved")
    if dry_run.checkpoint_write_allowed:
        raise ValueError("checkpoint writes are not approved")
    if dry_run.git_add_allowed:
        raise ValueError("checkpoint git add is not approved")
    if dry_run.approval_gate_open:
        raise ValueError("checkpoint approval gate must remain closed")


def explain_checkpoint_persistence_dry_run(
    dry_run: CheckpointPersistenceDryRun,
) -> tuple[str, ...]:
    """Return audit-friendly no-claim dry-run explanation lines."""

    validate_checkpoint_persistence_dry_run(dry_run)
    return (
        f"storage_mode={dry_run.storage_mode}",
        f"checkpoint_purpose={dry_run.checkpoint_purpose}",
        f"candidate_relative_path={dry_run.candidate_relative_path}",
        "checkpoint_write_allowed=False",
        "git_add_allowed=False",
        "result_language_scope=no_claim",
        "blocked_reasons=" + ",".join(dry_run.blocked_reasons),
    )


__all__ = [
    "CheckpointPersistenceDryRun",
    "CheckpointPersistenceGateStatus",
    "build_checkpoint_persistence_dry_run",
    "explain_checkpoint_persistence_dry_run",
    "require_persistent_checkpoint_approval_closed",
    "validate_checkpoint_persistence_dry_run",
    "validate_checkpoint_persistence_gate_status",
]
