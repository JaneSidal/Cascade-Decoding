"""Dependency-free result artifact policy schema."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final


ALLOWED_RESULT_ARTIFACT_POLICY_MODES: Final[tuple[str, ...]] = (
    "disabled",
    "bounded_summary_json_candidate",
    "future_ler_estimate_json_candidate",
    "future_curve_jsonl_candidate",
)
_RESULT_ROOT = "artifacts/results"
_RESULT_PATHS_BY_MODE: Final[dict[str, str]] = {
    "disabled": "artifacts/results/disabled_result_artifact_policy_placeholder.json",
    "bounded_summary_json_candidate": (
        "artifacts/results/bounded_same_sample_statistical_summary.json"
    ),
    "future_ler_estimate_json_candidate": "artifacts/results/future_ler_estimate.json",
    "future_curve_jsonl_candidate": "artifacts/results/future_ler_curve.jsonl",
}
_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_STATISTICAL_SCOPE = "result_artifact_policy_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_ARTIFACT_POLICY = "policy_schema_only_no_artifact_creation"
_CHECKPOINT_POLICY = "read_existing_untracked_checkpoint_only_in_future_execution"
_INTERPRETATION_POLICY = "no_claim_no_better_worse"
_SCHEMA_VERSION = "bounded_result_artifact_policy_v0"


@dataclass(frozen=True)
class ResultArtifactPolicyRequest:
    """Request metadata for future result artifact policy planning."""

    mode: str = "disabled"
    explicit_result_artifact_policy_approval: bool = False
    planned_result_root: str = _RESULT_ROOT
    planned_result_path: str = _RESULT_PATHS_BY_MODE["disabled"]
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

    def __post_init__(self) -> None:
        validate_result_artifact_policy_request(self)


@dataclass(frozen=True)
class ResultArtifactPolicyPlan:
    """Metadata-only policy plan for future result artifact creation."""

    mode: str
    planned_result_root: str
    planned_result_path: str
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
    result_artifact_policy_defined: bool
    result_artifact_write_allowed: bool
    result_directory_creation_allowed: bool
    json_write_allowed: bool
    jsonl_write_allowed: bool
    csv_write_allowed: bool
    execution_allowed: bool
    ler_estimate_allowed: bool
    ler_curve_allowed: bool
    p_grid_allowed: bool
    distance_grid_allowed: bool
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
    result_artifact_schema_version: str = _SCHEMA_VERSION

    def __post_init__(self) -> None:
        validate_result_artifact_policy_plan(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def _validate_result_path_under_root(root: str, path: str) -> None:
    root_path = PurePosixPath(root)
    result_path = PurePosixPath(path)
    if result_path.parts[: len(root_path.parts)] != root_path.parts:
        raise ValueError("planned_result_path must be under artifacts/results")


def validate_result_artifact_policy_request(request: ResultArtifactPolicyRequest) -> None:
    """Validate result artifact policy metadata without filesystem access."""

    if request.mode not in ALLOWED_RESULT_ARTIFACT_POLICY_MODES:
        raise ValueError("mode is not supported")
    if request.mode != "disabled" and request.explicit_result_artifact_policy_approval is not True:
        raise ValueError("explicit result artifact policy approval is required")
    if request.planned_result_root != _RESULT_ROOT:
        raise ValueError("planned_result_root must be artifacts/results")
    _validate_relative_path(request.planned_result_root, "planned_result_root")
    if request.planned_result_path != _RESULT_PATHS_BY_MODE[request.mode]:
        raise ValueError("planned_result_path is not supported for this mode")
    _validate_relative_path(request.planned_result_path, "planned_result_path")
    _validate_result_path_under_root(request.planned_result_root, request.planned_result_path)
    if PurePosixPath(request.planned_result_path).suffix not in (".json", ".jsonl"):
        raise ValueError("planned_result_path extension is not supported")
    if PurePosixPath(request.planned_result_path).suffix == ".csv":
        raise ValueError("csv result artifacts are not allowed in B60")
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
        raise ValueError("statistical_scope must be result_artifact_policy_only")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")


def _blocked_reasons(mode: str) -> tuple[str, ...]:
    if mode == "disabled":
        return ("result_artifact_policy_disabled", "b60_policy_schema_only")
    if mode == "bounded_summary_json_candidate":
        return (
            "b60_policy_schema_only",
            "future_result_artifact_creation_requires_b61",
            "future_execution_requires_separate_batch",
        )
    if mode == "future_ler_estimate_json_candidate":
        return (
            "future_ler_estimate_requires_separate_execution_batch",
            "future_result_artifact_creation_requires_b61",
            "b60_policy_schema_only",
        )
    return (
        "future_curve_requires_separate_execution_batch",
        "future_grid_requires_separate_approval",
        "future_result_artifact_creation_requires_b61",
        "b60_policy_schema_only",
    )


def _required_future_approvals(mode: str) -> tuple[str, ...]:
    if mode == "disabled":
        return ("select_result_artifact_policy_mode",)
    if mode == "bounded_summary_json_candidate":
        return (
            "explicit_b61_result_artifact_creation_approval",
            "bounded_same_sample_statistical_execution_approval",
            "result_artifact_write_audit",
            "no_claim_language_audit",
        )
    if mode == "future_ler_estimate_json_candidate":
        return (
            "explicit_ler_estimate_execution_approval",
            "explicit_b61_result_artifact_creation_approval",
            "sample_count_approval",
            "claim_language_audit",
        )
    return (
        "explicit_curve_execution_approval",
        "explicit_b61_result_artifact_creation_approval",
        "p_grid_approval",
        "distance_grid_approval",
        "claim_language_audit",
    )


def _allowed_future_scope(mode: str) -> tuple[str, ...]:
    if mode == "bounded_summary_json_candidate":
        return ("bounded_same_sample_statistical_summary_result_json",)
    return ()


def build_result_artifact_policy_plan(
    request: ResultArtifactPolicyRequest,
) -> ResultArtifactPolicyPlan:
    """Build a metadata-only result artifact policy plan."""

    validate_result_artifact_policy_request(request)
    return ResultArtifactPolicyPlan(
        mode=request.mode,
        planned_result_root=request.planned_result_root,
        planned_result_path=request.planned_result_path,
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
        result_artifact_policy_defined=True,
        result_artifact_write_allowed=False,
        result_directory_creation_allowed=False,
        json_write_allowed=False,
        jsonl_write_allowed=False,
        csv_write_allowed=False,
        execution_allowed=False,
        ler_estimate_allowed=False,
        ler_curve_allowed=False,
        p_grid_allowed=False,
        distance_grid_allowed=False,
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
        result_artifact_schema_version=_SCHEMA_VERSION,
    )


def validate_result_artifact_policy_plan(plan: ResultArtifactPolicyPlan) -> None:
    """Validate that all B60 result artifact creation gates stay closed."""

    validate_result_artifact_policy_request(
        ResultArtifactPolicyRequest(
            mode=plan.mode,
            explicit_result_artifact_policy_approval=(plan.mode != "disabled"),
            planned_result_root=plan.planned_result_root,
            planned_result_path=plan.planned_result_path,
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
        )
    )
    if plan.result_artifact_policy_defined is not True:
        raise ValueError("result_artifact_policy_defined must remain True")
    if plan.result_artifact_write_allowed is not False:
        raise ValueError("result_artifact_write_allowed must remain False")
    if plan.result_directory_creation_allowed is not False:
        raise ValueError("result_directory_creation_allowed must remain False")
    if plan.json_write_allowed is not False:
        raise ValueError("json_write_allowed must remain False")
    if plan.jsonl_write_allowed is not False:
        raise ValueError("jsonl_write_allowed must remain False")
    if plan.csv_write_allowed is not False:
        raise ValueError("csv_write_allowed must remain False")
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
        raise ValueError("artifact_policy must be policy_schema_only_no_artifact_creation")
    if plan.checkpoint_policy != _CHECKPOINT_POLICY:
        raise ValueError("checkpoint_policy is not supported")
    if plan.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if plan.result_artifact_schema_version != _SCHEMA_VERSION:
        raise ValueError("result_artifact_schema_version is not supported")


__all__ = [
    "ALLOWED_RESULT_ARTIFACT_POLICY_MODES",
    "ResultArtifactPolicyPlan",
    "ResultArtifactPolicyRequest",
    "build_result_artifact_policy_plan",
    "validate_result_artifact_policy_plan",
    "validate_result_artifact_policy_request",
]
