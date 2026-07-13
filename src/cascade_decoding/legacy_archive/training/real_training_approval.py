"""Dependency-free real training approval-gate schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


ALLOWED_TRAINING_SCOPES: Final[tuple[str, ...]] = (
    "disabled",
    "bounded_controlled_candidate",
    "future_real_training_requested",
)
ALLOWED_APPROVAL_MODES: Final[tuple[str, ...]] = (
    "blocked",
    "future_explicit_approval_required",
)
_NO_CLAIM = "no_claim"
_BOUNDED_CHECKPOINT_PATH = (
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)


@dataclass(frozen=True)
class RealTrainingApprovalConfig:
    """Configuration metadata for real-training approval gates."""

    training_scope: str = "disabled"
    approval_mode: str = "blocked"
    real_training_allowed: bool = False
    bounded_controlled_training_allowed: bool = False
    checkpoint_write_allowed: bool = False
    result_artifact_write_allowed: bool = False
    benchmark_execution_allowed: bool = False
    pymatching_comparison_allowed: bool = False
    timing_allowed: bool = False
    claim_language_scope: str = _NO_CLAIM
    max_train_steps: int = 2
    max_train_shots: int = 8
    max_eval_shots: int = 8
    distance: int = 3
    rounds: int = 3
    seed: int = 0
    threshold: float = 0.5
    planned_checkpoint_path: str | None = None

    def __post_init__(self) -> None:
        validate_real_training_approval_config(self)


@dataclass(frozen=True)
class RealTrainingGateStatus:
    """Closed real-training gate metadata."""

    real_training_allowed: bool = False
    bounded_controlled_training_allowed: bool = False
    checkpoint_write_allowed: bool = False
    result_artifact_write_allowed: bool = False
    benchmark_execution_allowed: bool = False
    pymatching_comparison_allowed: bool = False
    timing_allowed: bool = False
    claim_language_scope: str = _NO_CLAIM

    def __post_init__(self) -> None:
        validate_real_training_gate_status(self)


@dataclass(frozen=True)
class RealTrainingApprovalPlan:
    """No-execution approval plan for future training steps."""

    training_scope: str
    approval_mode: str
    real_training_allowed: bool
    bounded_controlled_training_allowed: bool
    checkpoint_write_allowed: bool
    result_artifact_write_allowed: bool
    benchmark_execution_allowed: bool
    pymatching_comparison_allowed: bool
    timing_allowed: bool
    claim_language_scope: str
    max_train_steps: int
    max_train_shots: int
    max_eval_shots: int
    distance: int
    rounds: int
    seed: int
    threshold: float
    planned_checkpoint_path: str | None
    required_future_gates: tuple[str, ...]
    blocked_reasons: tuple[str, ...]
    plan_kind: str = "real_training_approval_gate"

    def __post_init__(self) -> None:
        validate_real_training_approval_plan(self)


def _has_path_traversal(value: str) -> bool:
    parts = value.replace("\\", "/").split("/")
    return any(part in ("", ".", "..") for part in parts)


def _validate_relative_path(value: str | None) -> None:
    if value is None:
        return
    if value.startswith("/"):
        raise ValueError("planned_checkpoint_path must be relative")
    if _has_path_traversal(value):
        raise ValueError("planned_checkpoint_path must not contain traversal")


def _validate_closed_gates(
    *,
    real_training_allowed: bool,
    bounded_controlled_training_allowed: bool,
    checkpoint_write_allowed: bool,
    result_artifact_write_allowed: bool,
    benchmark_execution_allowed: bool,
    pymatching_comparison_allowed: bool,
    timing_allowed: bool,
    claim_language_scope: str,
) -> None:
    if real_training_allowed is not False:
        raise ValueError("real_training_allowed must remain False")
    if bounded_controlled_training_allowed is not False:
        raise ValueError("bounded_controlled_training_allowed must remain False")
    if checkpoint_write_allowed is not False:
        raise ValueError("checkpoint_write_allowed must remain False")
    if result_artifact_write_allowed is not False:
        raise ValueError("result_artifact_write_allowed must remain False")
    if benchmark_execution_allowed is not False:
        raise ValueError("benchmark_execution_allowed must remain False")
    if pymatching_comparison_allowed is not False:
        raise ValueError("pymatching_comparison_allowed must remain False")
    if timing_allowed is not False:
        raise ValueError("timing_allowed must remain False")
    if claim_language_scope != _NO_CLAIM:
        raise ValueError("claim_language_scope must be no_claim")


def _validate_bounded_candidate_caps(config: RealTrainingApprovalConfig) -> None:
    if config.max_train_steps > 2:
        raise ValueError("max_train_steps must be <= 2")
    if config.max_train_shots > 8:
        raise ValueError("max_train_shots must be <= 8")
    if config.max_eval_shots > 8:
        raise ValueError("max_eval_shots must be <= 8")
    if config.distance != 3:
        raise ValueError("distance must be 3")
    if config.rounds != 3:
        raise ValueError("rounds must be 3")
    if config.seed != 0:
        raise ValueError("seed must be 0")
    if config.threshold != 0.5:
        raise ValueError("threshold must be 0.5")


def validate_real_training_approval_config(
    config: RealTrainingApprovalConfig,
) -> None:
    """Validate B53 config metadata without approving execution."""

    if config.training_scope not in ALLOWED_TRAINING_SCOPES:
        raise ValueError("training_scope is not supported")
    if config.approval_mode not in ALLOWED_APPROVAL_MODES:
        raise ValueError("approval_mode is not supported")
    _validate_closed_gates(
        real_training_allowed=config.real_training_allowed,
        bounded_controlled_training_allowed=config.bounded_controlled_training_allowed,
        checkpoint_write_allowed=config.checkpoint_write_allowed,
        result_artifact_write_allowed=config.result_artifact_write_allowed,
        benchmark_execution_allowed=config.benchmark_execution_allowed,
        pymatching_comparison_allowed=config.pymatching_comparison_allowed,
        timing_allowed=config.timing_allowed,
        claim_language_scope=config.claim_language_scope,
    )
    _validate_relative_path(config.planned_checkpoint_path)
    if config.training_scope == "bounded_controlled_candidate":
        _validate_bounded_candidate_caps(config)


def validate_real_training_gate_status(status: RealTrainingGateStatus) -> None:
    """Validate that all real-training gates remain closed."""

    _validate_closed_gates(
        real_training_allowed=status.real_training_allowed,
        bounded_controlled_training_allowed=status.bounded_controlled_training_allowed,
        checkpoint_write_allowed=status.checkpoint_write_allowed,
        result_artifact_write_allowed=status.result_artifact_write_allowed,
        benchmark_execution_allowed=status.benchmark_execution_allowed,
        pymatching_comparison_allowed=status.pymatching_comparison_allowed,
        timing_allowed=status.timing_allowed,
        claim_language_scope=status.claim_language_scope,
    )


def _required_future_gates(training_scope: str) -> tuple[str, ...]:
    if training_scope == "disabled":
        return ("select_training_scope",)
    if training_scope == "bounded_controlled_candidate":
        return (
            "explicit_bounded_training_execution_approval",
            "persistent_checkpoint_write_approval",
            "no_result_artifact_policy",
            "no_claim_language_policy",
        )
    return (
        "explicit_real_training_approval",
        "bounded_config_approval",
        "checkpoint_policy_approval",
        "evaluation_policy_approval",
        "statistical_policy_approval",
        "claim_language_audit",
    )


def _blocked_reasons(training_scope: str) -> tuple[str, ...]:
    if training_scope == "disabled":
        return ("training_mode_disabled",)
    if training_scope == "bounded_controlled_candidate":
        return ("b53_approval_gate_only_no_execution",)
    return ("future_real_training_requires_later_explicit_approval",)


def validate_real_training_approval_plan(plan: RealTrainingApprovalPlan) -> None:
    """Validate a no-execution approval plan."""

    if plan.plan_kind != "real_training_approval_gate":
        raise ValueError("plan_kind must be real_training_approval_gate")
    status = RealTrainingGateStatus(
        real_training_allowed=plan.real_training_allowed,
        bounded_controlled_training_allowed=plan.bounded_controlled_training_allowed,
        checkpoint_write_allowed=plan.checkpoint_write_allowed,
        result_artifact_write_allowed=plan.result_artifact_write_allowed,
        benchmark_execution_allowed=plan.benchmark_execution_allowed,
        pymatching_comparison_allowed=plan.pymatching_comparison_allowed,
        timing_allowed=plan.timing_allowed,
        claim_language_scope=plan.claim_language_scope,
    )
    validate_real_training_gate_status(status)
    if not plan.blocked_reasons:
        raise ValueError("blocked_reasons must be non-empty")
    if plan.training_scope != "disabled" and not plan.required_future_gates:
        raise ValueError("required_future_gates must be non-empty")
    if plan.training_scope == "bounded_controlled_candidate":
        if plan.planned_checkpoint_path != _BOUNDED_CHECKPOINT_PATH:
            raise ValueError("bounded candidate checkpoint path metadata is required")
        if plan.max_train_steps > 2 or plan.max_train_shots > 8:
            raise ValueError("bounded candidate train caps exceeded")
        if plan.max_eval_shots > 8:
            raise ValueError("bounded candidate eval cap exceeded")
        if plan.distance != 3 or plan.rounds != 3:
            raise ValueError("bounded candidate geometry caps exceeded")
        if plan.seed != 0 or plan.threshold != 0.5:
            raise ValueError("bounded candidate seed/threshold caps exceeded")
    _validate_relative_path(plan.planned_checkpoint_path)


def make_disabled_real_training_approval_config() -> RealTrainingApprovalConfig:
    """Create a disabled real-training approval config."""

    return RealTrainingApprovalConfig(
        training_scope="disabled",
        approval_mode="blocked",
        planned_checkpoint_path=None,
    )


def make_bounded_controlled_candidate_config() -> RealTrainingApprovalConfig:
    """Create a bounded candidate config with execution still blocked."""

    return RealTrainingApprovalConfig(
        training_scope="bounded_controlled_candidate",
        approval_mode="future_explicit_approval_required",
        planned_checkpoint_path=_BOUNDED_CHECKPOINT_PATH,
    )


def make_future_real_training_requested_config() -> RealTrainingApprovalConfig:
    """Create a future real-training request config with execution blocked."""

    return RealTrainingApprovalConfig(
        training_scope="future_real_training_requested",
        approval_mode="future_explicit_approval_required",
        planned_checkpoint_path=None,
    )


def build_real_training_approval_plan(
    config: RealTrainingApprovalConfig,
) -> RealTrainingApprovalPlan:
    """Build a no-execution real-training approval plan."""

    validate_real_training_approval_config(config)
    plan = RealTrainingApprovalPlan(
        training_scope=config.training_scope,
        approval_mode=config.approval_mode,
        real_training_allowed=False,
        bounded_controlled_training_allowed=False,
        checkpoint_write_allowed=False,
        result_artifact_write_allowed=False,
        benchmark_execution_allowed=False,
        pymatching_comparison_allowed=False,
        timing_allowed=False,
        claim_language_scope=_NO_CLAIM,
        max_train_steps=config.max_train_steps,
        max_train_shots=config.max_train_shots,
        max_eval_shots=config.max_eval_shots,
        distance=config.distance,
        rounds=config.rounds,
        seed=config.seed,
        threshold=config.threshold,
        planned_checkpoint_path=config.planned_checkpoint_path,
        required_future_gates=_required_future_gates(config.training_scope),
        blocked_reasons=_blocked_reasons(config.training_scope),
    )
    validate_real_training_approval_plan(plan)
    return plan


def require_real_training_execution_blocked(plan: RealTrainingApprovalPlan) -> None:
    """Raise if any execution/write/timing/comparison/claim gate is open."""

    validate_real_training_approval_plan(plan)


def explain_real_training_approval_plan(
    plan: RealTrainingApprovalPlan,
) -> tuple[str, ...]:
    """Return simple no-claim explanation lines for audit output."""

    validate_real_training_approval_plan(plan)
    return (
        f"training_scope={plan.training_scope}",
        f"approval_mode={plan.approval_mode}",
        "real_training_allowed=False",
        "bounded_controlled_training_allowed=False",
        "checkpoint_write_allowed=False",
        "result_artifact_write_allowed=False",
        "benchmark_execution_allowed=False",
        "pymatching_comparison_allowed=False",
        "timing_allowed=False",
        "claim_language_scope=no_claim",
        "blocked_reasons=" + ",".join(plan.blocked_reasons),
    )


__all__ = [
    "ALLOWED_APPROVAL_MODES",
    "ALLOWED_TRAINING_SCOPES",
    "RealTrainingApprovalConfig",
    "RealTrainingApprovalPlan",
    "RealTrainingGateStatus",
    "build_real_training_approval_plan",
    "explain_real_training_approval_plan",
    "make_bounded_controlled_candidate_config",
    "make_disabled_real_training_approval_config",
    "make_future_real_training_requested_config",
    "require_real_training_execution_blocked",
    "validate_real_training_approval_config",
    "validate_real_training_approval_plan",
    "validate_real_training_gate_status",
]
