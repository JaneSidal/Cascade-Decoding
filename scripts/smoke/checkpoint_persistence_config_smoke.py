"""Smoke check for checkpoint persistence config schema."""

from cascade_decoding.checkpoints.persistence_config import (
    CheckpointPersistenceConfig,
    CheckpointPersistencePlan,
    build_checkpoint_persistence_plan,
    make_disabled_checkpoint_persistence_config,
    make_future_persistent_checkpoint_persistence_config,
    make_tempfile_checkpoint_persistence_config,
    validate_checkpoint_persistence_config,
    validate_checkpoint_persistence_plan,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _config_with(config, **overrides):
    values = {
        "storage_mode": config.storage_mode,
        "checkpoint_purpose": config.checkpoint_purpose,
        "artifact_root": config.artifact_root,
        "filename_prefix": config.filename_prefix,
        "file_extension": config.file_extension,
        "allow_persistent_write": config.allow_persistent_write,
        "allow_tempfile_write": config.allow_tempfile_write,
        "allow_git_add": config.allow_git_add,
        "require_cleanup_check": config.require_cleanup_check,
        "git_policy": config.git_policy,
        "retention_policy": config.retention_policy,
        "result_language_scope": config.result_language_scope,
        "notes": config.notes,
    }
    values.update(overrides)
    return CheckpointPersistenceConfig(**values)


def _plan_with(plan, **overrides):
    values = {
        "config": plan.config,
        "plan_kind": plan.plan_kind,
        "write_performed": plan.write_performed,
        "git_add_allowed": plan.git_add_allowed,
        "cleanup_required": plan.cleanup_required,
        "result_language_scope": plan.result_language_scope,
    }
    values.update(overrides)
    return CheckpointPersistencePlan(**values)


def main() -> int:
    disabled = make_disabled_checkpoint_persistence_config()
    tempfile_config = make_tempfile_checkpoint_persistence_config()
    future_config = make_future_persistent_checkpoint_persistence_config()

    validate_checkpoint_persistence_config(disabled)
    validate_checkpoint_persistence_config(tempfile_config)
    validate_checkpoint_persistence_config(future_config)

    plans = tuple(
        build_checkpoint_persistence_plan(config)
        for config in (disabled, tempfile_config, future_config)
    )
    for plan in plans:
        validate_checkpoint_persistence_plan(plan)

    assert disabled.storage_mode == "disabled"
    assert disabled.artifact_root is None
    assert disabled.allow_persistent_write is False
    assert disabled.allow_tempfile_write is False

    assert tempfile_config.storage_mode == "tempfile_only"
    assert tempfile_config.allow_tempfile_write is True
    assert tempfile_config.allow_persistent_write is False
    assert tempfile_config.allow_git_add is False

    assert future_config.storage_mode == "future_persistent_approved"
    assert future_config.artifact_root == "artifacts/checkpoints"
    assert future_config.allow_persistent_write is False
    assert future_config.allow_tempfile_write is False
    assert future_config.allow_git_add is False

    for plan in plans:
        assert plan.write_performed is False
        assert plan.git_add_allowed is False
        assert plan.result_language_scope == "no_claim"

    _expect_value_error(lambda: _config_with(disabled, storage_mode="invalid"))
    _expect_value_error(lambda: _config_with(disabled, checkpoint_purpose="invalid"))
    _expect_value_error(lambda: _config_with(disabled, filename_prefix=""))
    _expect_value_error(lambda: _config_with(disabled, file_extension=".bin"))
    _expect_value_error(lambda: _config_with(disabled, git_policy="invalid"))
    _expect_value_error(lambda: _config_with(disabled, retention_policy="invalid"))
    _expect_value_error(lambda: _config_with(disabled, result_language_scope="claim"))
    _expect_value_error(lambda: _config_with(disabled, artifact_root="artifacts"))
    _expect_value_error(lambda: _config_with(disabled, allow_tempfile_write=True))

    _expect_value_error(
        lambda: _config_with(tempfile_config, artifact_root="artifacts")
    )
    _expect_value_error(
        lambda: _config_with(tempfile_config, allow_persistent_write=True)
    )
    _expect_value_error(lambda: _config_with(tempfile_config, allow_git_add=True))

    _expect_value_error(lambda: _config_with(future_config, artifact_root=None))
    _expect_value_error(
        lambda: _config_with(future_config, allow_persistent_write=True)
    )
    _expect_value_error(
        lambda: _config_with(future_config, allow_tempfile_write=True)
    )
    _expect_value_error(lambda: _config_with(future_config, allow_git_add=True))

    _expect_value_error(
        lambda: validate_checkpoint_persistence_plan(
            _plan_with(plans[0], write_performed=True)
        )
    )
    _expect_value_error(
        lambda: validate_checkpoint_persistence_plan(
            _plan_with(plans[0], git_add_allowed=True)
        )
    )

    print("checkpoint persistence config smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
