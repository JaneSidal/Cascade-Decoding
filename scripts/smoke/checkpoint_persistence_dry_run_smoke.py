"""Smoke check for checkpoint persistence dry-run planning."""

from cascade_decoding.checkpoints.persistence_config import (
    CheckpointPersistenceConfig,
    make_disabled_checkpoint_persistence_config,
    make_future_persistent_checkpoint_persistence_config,
    make_tempfile_checkpoint_persistence_config,
)
from cascade_decoding.checkpoints.persistence_dry_run import (
    build_checkpoint_persistence_dry_run,
    explain_checkpoint_persistence_dry_run,
    require_persistent_checkpoint_approval_closed,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _assert_closed(dry_run) -> None:
    assert dry_run.persistent_write_allowed is False
    assert dry_run.checkpoint_write_allowed is False
    assert dry_run.git_add_allowed is False
    assert dry_run.approval_gate_open is False
    assert dry_run.result_language_scope == "no_claim"
    assert dry_run.blocked_reasons
    assert dry_run.required_future_gates
    require_persistent_checkpoint_approval_closed(dry_run)
    explanation = explain_checkpoint_persistence_dry_run(dry_run)
    assert explanation
    assert all(isinstance(line, str) for line in explanation)


def main() -> int:
    disabled = make_disabled_checkpoint_persistence_config()
    tempfile_config = make_tempfile_checkpoint_persistence_config()
    future_config = make_future_persistent_checkpoint_persistence_config()

    disabled_dry_run = build_checkpoint_persistence_dry_run(disabled)
    tempfile_dry_run = build_checkpoint_persistence_dry_run(tempfile_config)
    future_dry_run = build_checkpoint_persistence_dry_run(future_config)

    for dry_run in (disabled_dry_run, tempfile_dry_run, future_dry_run):
        _assert_closed(dry_run)

    assert disabled_dry_run.storage_mode == "disabled"
    assert disabled_dry_run.tempfile_write_allowed is False
    assert disabled_dry_run.candidate_relative_path is None
    assert "storage_mode_disabled" in disabled_dry_run.blocked_reasons

    assert tempfile_dry_run.storage_mode == "tempfile_only"
    assert tempfile_dry_run.tempfile_write_allowed is True
    assert tempfile_dry_run.candidate_relative_path is None
    assert "non_persistent_storage_mode" in tempfile_dry_run.blocked_reasons

    assert future_dry_run.storage_mode == "future_persistent_approved"
    assert future_dry_run.artifact_root == "artifacts/checkpoints"
    assert future_dry_run.tempfile_write_allowed is False
    assert future_dry_run.explicit_approval_required is True
    assert future_dry_run.candidate_relative_path == (
        "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt"
    )
    assert "future_explicit_approval_required" in future_dry_run.blocked_reasons
    assert "b50_dry_run_no_write_policy" in future_dry_run.blocked_reasons

    _expect_value_error(
        lambda: build_checkpoint_persistence_dry_run(
            CheckpointPersistenceConfig(
                storage_mode="future_persistent_approved",
                artifact_root="/tmp/checkpoints",
                git_policy="future_explicit_approval_required",
                retention_policy="future_explicit_approval_required",
            )
        )
    )
    _expect_value_error(
        lambda: build_checkpoint_persistence_dry_run(
            CheckpointPersistenceConfig(
                storage_mode="future_persistent_approved",
                artifact_root="../checkpoints",
                git_policy="future_explicit_approval_required",
                retention_policy="future_explicit_approval_required",
            )
        )
    )

    print("checkpoint persistence dry-run smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
