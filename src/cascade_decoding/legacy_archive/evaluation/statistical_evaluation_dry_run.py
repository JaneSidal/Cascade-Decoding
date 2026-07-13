"""Dependency-free statistical evaluation dry-run schema."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final


ALLOWED_STATISTICAL_EVALUATION_DRY_RUN_MODES: Final[tuple[str, ...]] = (
    "disabled",
    "bounded_same_sample_summary_dry_run",
    "future_ler_estimate_dry_run",
    "future_curve_dry_run",
)
_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_STATISTICAL_SCOPE = "bounded_statistical_eval_dry_run_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_ARTIFACT_POLICY = "no_result_artifacts"
_CHECKPOINT_POLICY = "read_existing_untracked_checkpoint_only_in_future_execution"
_INTERPRETATION_POLICY = "no_claim_no_better_worse"
_DRY_RUN_SCOPE = "metadata_plan_only_no_execution"


@dataclass(frozen=True)
class StatisticalEvaluationDryRunRequest:
    """Request metadata for bounded statistical-evaluation dry-run planning."""

    mode: str = "disabled"
    explicit_statistical_evaluation_approval: bool = False
    explicit_dry_run_approval: bool = False
    planned_checkpoint_path: str = _CHECKPOINT_PATH
    task: str = _TASK
    memory_basis: str = _MEMORY_BASIS
    distance: int = 3
    rounds: int = 3
    shots: int = 8
    seed: int = 0
    threshold: float = 0.5
    confidence_level: float = 0.95
    statistical_scope: str = _STATISTICAL_SCOPE
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE
    candidate_physical_error_rates: tuple[float, ...] = ()
    candidate_distances: tuple[int, ...] = ()
    candidate_rounds: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        validate_statistical_evaluation_dry_run_request(self)


@dataclass(frozen=True)
class StatisticalEvaluationDryRunPlan:
    """Metadata-only plan for future statistical evaluation execution."""

    mode: str
    planned_checkpoint_path: str
    task: str
    memory_basis: str
    distance: int
    rounds: int
    shots: int
    seed: int
    threshold: float
    confidence_level: float
    statistical_scope: str
    result_language_scope: str
    candidate_physical_error_rates: tuple[float, ...]
    candidate_distances: tuple[int, ...]
    candidate_rounds: tuple[int, ...]
    dry_run_allowed: bool
    execution_allowed: bool
    ler_estimate_allowed: bool
    ler_curve_allowed: bool
    p_grid_allowed: bool
    distance_grid_allowed: bool
    result_artifact_allowed: bool
    timing_allowed: bool
    comparison_claim_allowed: bool
    model_vs_pymatching_interpretation_allowed: bool
    paper_reproduction_claim_allowed: bool
    blocked_reasons: tuple[str, ...]
    required_future_approvals: tuple[str, ...]
    allowed_future_scope: tuple[str, ...] = ()
    artifact_policy: str = _ARTIFACT_POLICY
    checkpoint_policy: str = _CHECKPOINT_POLICY
    interpretation_policy: str = _INTERPRETATION_POLICY
    dry_run_scope: str = _DRY_RUN_SCOPE

    def __post_init__(self) -> None:
        validate_statistical_evaluation_dry_run_plan(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def validate_statistical_evaluation_dry_run_request(
    request: StatisticalEvaluationDryRunRequest,
) -> None:
    """Validate dry-run request metadata without filesystem access."""

    if request.mode not in ALLOWED_STATISTICAL_EVALUATION_DRY_RUN_MODES:
        raise ValueError("mode is not supported")
    if request.mode != "disabled":
        if request.explicit_statistical_evaluation_approval is not True:
            raise ValueError("explicit statistical evaluation approval is required")
        if request.explicit_dry_run_approval is not True:
            raise ValueError("explicit dry-run approval is required")
    if request.planned_checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("planned_checkpoint_path must be the B54 checkpoint path")
    _validate_relative_path(request.planned_checkpoint_path, "planned_checkpoint_path")
    if PurePosixPath(request.planned_checkpoint_path).suffix != ".pt":
        raise ValueError("planned_checkpoint_path extension must be .pt")
    if request.task != _TASK:
        raise ValueError("task must be surface_code:rotated_memory_x")
    if request.memory_basis != _MEMORY_BASIS:
        raise ValueError("memory_basis must be X_MEMORY")
    if request.distance != 3:
        raise ValueError("distance must be 3")
    if request.rounds != 3:
        raise ValueError("rounds must be 3")
    if request.shots < 1:
        raise ValueError("shots must be > 0")
    if request.shots > 8:
        raise ValueError("shots must be <= 8")
    if request.seed != 0:
        raise ValueError("seed must be 0")
    if request.threshold != 0.5:
        raise ValueError("threshold must be 0.5")
    if request.confidence_level != 0.95:
        raise ValueError("confidence_level must be 0.95")
    if request.statistical_scope != _STATISTICAL_SCOPE:
        raise ValueError("statistical_scope must be bounded_statistical_eval_dry_run_only")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if request.candidate_physical_error_rates != ():
        raise ValueError("candidate_physical_error_rates must be empty in B59")
    if request.candidate_distances != ():
        raise ValueError("candidate_distances must be empty in B59")
    if request.candidate_rounds != ():
        raise ValueError("candidate_rounds must be empty in B59")


def _blocked_reasons(mode: str) -> tuple[str, ...]:
    if mode == "disabled":
        return ("statistical_evaluation_disabled", "b59_dry_run_only")
    if mode == "bounded_same_sample_summary_dry_run":
        return (
            "b59_dry_run_only",
            "future_execution_requires_separate_batch",
            "result_artifacts_require_b60_policy",
        )
    if mode == "future_ler_estimate_dry_run":
        return (
            "future_ler_estimate_requires_separate_execution_batch",
            "result_artifacts_require_b60_policy",
            "b59_dry_run_only",
        )
    return (
        "future_curve_requires_separate_execution_batch",
        "future_grid_requires_separate_approval",
        "result_artifacts_require_b60_policy",
        "b59_dry_run_only",
    )


def _required_future_approvals(mode: str) -> tuple[str, ...]:
    if mode == "disabled":
        return ("select_statistical_evaluation_dry_run_mode",)
    if mode == "bounded_same_sample_summary_dry_run":
        return (
            "explicit_bounded_statistical_execution_approval",
            "b60_result_artifact_policy",
            "no_claim_language_audit",
        )
    if mode == "future_ler_estimate_dry_run":
        return (
            "explicit_ler_estimate_execution_approval",
            "sample_count_approval",
            "b60_result_artifact_policy",
            "claim_language_audit",
        )
    return (
        "explicit_curve_execution_approval",
        "p_grid_approval",
        "distance_grid_approval",
        "b60_result_artifact_policy",
        "claim_language_audit",
    )


def _allowed_future_scope(mode: str) -> tuple[str, ...]:
    if mode == "bounded_same_sample_summary_dry_run":
        return ("bounded_same_sample_count_derived_summary_execution",)
    return ()


def build_statistical_evaluation_dry_run_plan(
    request: StatisticalEvaluationDryRunRequest,
) -> StatisticalEvaluationDryRunPlan:
    """Build a metadata-only statistical evaluation dry-run plan."""

    validate_statistical_evaluation_dry_run_request(request)
    return StatisticalEvaluationDryRunPlan(
        mode=request.mode,
        planned_checkpoint_path=request.planned_checkpoint_path,
        task=request.task,
        memory_basis=request.memory_basis,
        distance=request.distance,
        rounds=request.rounds,
        shots=request.shots,
        seed=request.seed,
        threshold=request.threshold,
        confidence_level=request.confidence_level,
        statistical_scope=request.statistical_scope,
        result_language_scope=request.result_language_scope,
        candidate_physical_error_rates=request.candidate_physical_error_rates,
        candidate_distances=request.candidate_distances,
        candidate_rounds=request.candidate_rounds,
        dry_run_allowed=True,
        execution_allowed=False,
        ler_estimate_allowed=False,
        ler_curve_allowed=False,
        p_grid_allowed=False,
        distance_grid_allowed=False,
        result_artifact_allowed=False,
        timing_allowed=False,
        comparison_claim_allowed=False,
        model_vs_pymatching_interpretation_allowed=False,
        paper_reproduction_claim_allowed=False,
        blocked_reasons=_blocked_reasons(request.mode),
        required_future_approvals=_required_future_approvals(request.mode),
        allowed_future_scope=_allowed_future_scope(request.mode),
        artifact_policy=_ARTIFACT_POLICY,
        checkpoint_policy=_CHECKPOINT_POLICY,
        interpretation_policy=_INTERPRETATION_POLICY,
        dry_run_scope=_DRY_RUN_SCOPE,
    )


def validate_statistical_evaluation_dry_run_plan(
    plan: StatisticalEvaluationDryRunPlan,
) -> None:
    """Validate that all B59 statistical-evaluation execution gates stay closed."""

    validate_statistical_evaluation_dry_run_request(
        StatisticalEvaluationDryRunRequest(
            mode=plan.mode,
            explicit_statistical_evaluation_approval=(plan.mode != "disabled"),
            explicit_dry_run_approval=(plan.mode != "disabled"),
            planned_checkpoint_path=plan.planned_checkpoint_path,
            task=plan.task,
            memory_basis=plan.memory_basis,
            distance=plan.distance,
            rounds=plan.rounds,
            shots=plan.shots,
            seed=plan.seed,
            threshold=plan.threshold,
            confidence_level=plan.confidence_level,
            statistical_scope=plan.statistical_scope,
            result_language_scope=plan.result_language_scope,
            candidate_physical_error_rates=plan.candidate_physical_error_rates,
            candidate_distances=plan.candidate_distances,
            candidate_rounds=plan.candidate_rounds,
        )
    )
    if plan.dry_run_allowed is not True:
        raise ValueError("dry_run_allowed must remain True")
    if plan.execution_allowed is not False:
        raise ValueError("execution_allowed must remain False")
    if plan.ler_estimate_allowed is not False:
        raise ValueError("ler_estimate_allowed must remain False")
    if plan.ler_curve_allowed is not False:
        raise ValueError("ler_curve_allowed must remain False")
    if plan.p_grid_allowed is not False:
        raise ValueError("p_grid_allowed must remain False")
    if plan.distance_grid_allowed is not False:
        raise ValueError("distance_grid_allowed must remain False")
    if plan.result_artifact_allowed is not False:
        raise ValueError("result_artifact_allowed must remain False")
    if plan.timing_allowed is not False:
        raise ValueError("timing_allowed must remain False")
    if plan.comparison_claim_allowed is not False:
        raise ValueError("comparison_claim_allowed must remain False")
    if plan.model_vs_pymatching_interpretation_allowed is not False:
        raise ValueError("model_vs_pymatching_interpretation_allowed must remain False")
    if plan.paper_reproduction_claim_allowed is not False:
        raise ValueError("paper_reproduction_claim_allowed must remain False")
    if not plan.blocked_reasons:
        raise ValueError("blocked_reasons must be non-empty")
    if not plan.required_future_approvals:
        raise ValueError("required_future_approvals must be non-empty")
    if plan.artifact_policy != _ARTIFACT_POLICY:
        raise ValueError("artifact_policy must be no_result_artifacts")
    if plan.checkpoint_policy != _CHECKPOINT_POLICY:
        raise ValueError("checkpoint_policy is not supported")
    if plan.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if plan.dry_run_scope != _DRY_RUN_SCOPE:
        raise ValueError("dry_run_scope must be metadata_plan_only_no_execution")


__all__ = [
    "ALLOWED_STATISTICAL_EVALUATION_DRY_RUN_MODES",
    "StatisticalEvaluationDryRunPlan",
    "StatisticalEvaluationDryRunRequest",
    "build_statistical_evaluation_dry_run_plan",
    "validate_statistical_evaluation_dry_run_plan",
    "validate_statistical_evaluation_dry_run_request",
]
