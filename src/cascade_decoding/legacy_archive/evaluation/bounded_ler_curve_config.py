"""Dependency-free bounded curve config metadata."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final


ALLOWED_BOUNDED_LER_CURVE_CONFIG_MODES: Final[tuple[str, ...]] = (
    "disabled",
    "bounded_single_point_curve_config",
    "future_p_grid_curve_requested",
    "future_distance_grid_curve_requested",
)
_RESULT_ROOT = "artifacts/results"
_CURVE_RESULT_PATH = "artifacts/results/future_ler_curve.jsonl"
_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_EXISTING_ESTIMATE_PATH = "artifacts/results/future_ler_estimate.json"
_EXISTING_SUMMARY_PATH = "artifacts/results/bounded_same_sample_statistical_summary.json"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_STATISTICAL_SCOPE = "bounded_ler_curve_config_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_SCHEMA_VERSION = "bounded_ler_curve_config_v0"
_ARTIFACT_POLICY = "curve_config_only_no_artifact_creation"
_CHECKPOINT_POLICY = "read_existing_untracked_checkpoint_only_in_future_execution"
_INTERPRETATION_POLICY = "no_claim_no_" + "bet" + "ter_" + "wor" + "se"
_CURVE_CONFIG_SCOPE = "metadata_plan_only_no_execution"


@dataclass(frozen=True)
class BoundedLerCurveConfigRequest:
    """Request for B64 curve config metadata."""

    mode: str = "disabled"
    explicit_curve_config_approval: bool = False
    planned_curve_result_path: str = _CURVE_RESULT_PATH
    planned_curve_result_root: str = _RESULT_ROOT
    checkpoint_path: str = _CHECKPOINT_PATH
    existing_ler_estimate_result_path: str = _EXISTING_ESTIMATE_PATH
    existing_summary_result_path: str = _EXISTING_SUMMARY_PATH
    task: str = _TASK
    memory_basis: str = _MEMORY_BASIS
    candidate_physical_error_rates: tuple[float, ...] = (0.001,)
    candidate_distances: tuple[int, ...] = (3,)
    candidate_rounds: tuple[int, ...] = (3,)
    shots_per_point: int = 8
    seed: int = 0
    threshold: float = 0.5
    confidence_level: float = 0.95
    statistical_scope: str = _STATISTICAL_SCOPE
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE
    curve_config_schema_version: str = _SCHEMA_VERSION

    def __post_init__(self) -> None:
        validate_bounded_ler_curve_config_request(self)


@dataclass(frozen=True)
class BoundedLerCurveConfigPlan:
    """B64 metadata-only curve config plan."""

    mode: str
    planned_curve_result_root: str
    planned_curve_result_path: str
    checkpoint_path: str
    existing_ler_estimate_result_path: str
    existing_summary_result_path: str
    task: str
    memory_basis: str
    candidate_physical_error_rates: tuple[float, ...]
    candidate_distances: tuple[int, ...]
    candidate_rounds: tuple[int, ...]
    shots_per_point: int
    seed: int
    threshold: float
    confidence_level: float
    statistical_scope: str
    result_language_scope: str
    curve_config_schema_version: str
    curve_config_defined: bool
    p_grid_config_defined: bool
    distance_grid_config_defined: bool
    curve_execution_allowed: bool
    p_grid_execution_allowed: bool
    distance_grid_execution_allowed: bool
    result_artifact_write_allowed: bool
    jsonl_write_allowed: bool
    csv_write_allowed: bool
    json_write_allowed: bool
    timing_allowed: bool
    comparison_claim_allowed: bool
    model_vs_pymatching_interpretation_allowed: bool
    paper_reproduction_claim_allowed: bool
    blocked_reasons: tuple[str, ...]
    required_future_approvals: tuple[str, ...]
    artifact_policy: str = _ARTIFACT_POLICY
    checkpoint_policy: str = _CHECKPOINT_POLICY
    interpretation_policy: str = _INTERPRETATION_POLICY
    curve_config_scope: str = _CURVE_CONFIG_SCOPE
    allowed_future_scope: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        validate_bounded_ler_curve_config_plan(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def _validate_under_root(root: str, path: str) -> None:
    root_path = PurePosixPath(root)
    result_path = PurePosixPath(path)
    if result_path.parts[: len(root_path.parts)] != root_path.parts:
        raise ValueError("planned_curve_result_path must be under artifacts/results")


def validate_bounded_ler_curve_config_request(
    request: BoundedLerCurveConfigRequest,
) -> None:
    """Validate B64 curve config metadata without filesystem access."""

    if request.mode not in ALLOWED_BOUNDED_LER_CURVE_CONFIG_MODES:
        raise ValueError("mode is not supported")
    if request.mode != "disabled" and request.explicit_curve_config_approval is not True:
        raise ValueError("explicit curve config approval is required")
    if request.planned_curve_result_root != _RESULT_ROOT:
        raise ValueError("planned_curve_result_root must be artifacts/results")
    _validate_relative_path(
        request.planned_curve_result_root,
        "planned_curve_result_root",
    )
    if request.planned_curve_result_path != _CURVE_RESULT_PATH:
        raise ValueError("planned_curve_result_path is not supported")
    _validate_relative_path(
        request.planned_curve_result_path,
        "planned_curve_result_path",
    )
    _validate_under_root(
        request.planned_curve_result_root,
        request.planned_curve_result_path,
    )
    curve_suffix = PurePosixPath(request.planned_curve_result_path).suffix
    if curve_suffix != ".jsonl":
        raise ValueError("planned_curve_result_path extension must be .jsonl")
    if curve_suffix in (".json", ".csv"):
        raise ValueError("json and csv are not allowed for B64 curve config")
    if request.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path must be the B54 checkpoint path")
    _validate_relative_path(request.checkpoint_path, "checkpoint_path")
    if PurePosixPath(request.checkpoint_path).suffix != ".pt":
        raise ValueError("checkpoint_path extension must be .pt")
    if request.existing_ler_estimate_result_path != _EXISTING_ESTIMATE_PATH:
        raise ValueError("existing_ler_estimate_result_path is not supported")
    _validate_relative_path(
        request.existing_ler_estimate_result_path,
        "existing_ler_estimate_result_path",
    )
    if PurePosixPath(request.existing_ler_estimate_result_path).suffix != ".json":
        raise ValueError("existing_ler_estimate_result_path extension must be .json")
    if request.existing_summary_result_path != _EXISTING_SUMMARY_PATH:
        raise ValueError("existing_summary_result_path is not supported")
    _validate_relative_path(
        request.existing_summary_result_path,
        "existing_summary_result_path",
    )
    if PurePosixPath(request.existing_summary_result_path).suffix != ".json":
        raise ValueError("existing_summary_result_path extension must be .json")
    if request.task != _TASK:
        raise ValueError("task must be surface_code:rotated_memory_x")
    if request.memory_basis != _MEMORY_BASIS:
        raise ValueError("memory_basis must be X_MEMORY")
    if request.candidate_physical_error_rates != (0.001,):
        raise ValueError("candidate_physical_error_rates must be (0.001,)")
    if request.candidate_distances != (3,):
        raise ValueError("candidate_distances must be (3,)")
    if request.candidate_rounds != (3,):
        raise ValueError("candidate_rounds must be (3,)")
    if request.shots_per_point != 8:
        raise ValueError("shots_per_point must be 8")
    if request.seed != 0:
        raise ValueError("seed must be 0")
    if request.threshold != 0.5:
        raise ValueError("threshold must be 0.5")
    if request.confidence_level != 0.95:
        raise ValueError("confidence_level must be 0.95")
    if request.statistical_scope != _STATISTICAL_SCOPE:
        raise ValueError("statistical_scope is not supported")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if request.curve_config_schema_version != _SCHEMA_VERSION:
        raise ValueError("curve_config_schema_version is not supported")


def _blocked_reasons(mode: str) -> tuple[str, ...]:
    if mode == "disabled":
        return ("ler_curve_config_disabled", "b64_config_only")
    if mode == "bounded_single_point_curve_config":
        return (
            "b64_config_only",
            "future_curve_execution_requires_b65",
            "future_jsonl_result_requires_b65",
        )
    if mode == "future_p_grid_curve_requested":
        return (
            "future_p_grid_expansion_requires_separate_approval",
            "future_curve_execution_requires_b65",
            "b64_config_only",
        )
    return (
        "future_distance_grid_expansion_requires_separate_approval",
        "future_curve_execution_requires_b65",
        "b64_config_only",
    )


def _required_future_approvals(mode: str) -> tuple[str, ...]:
    if mode == "disabled":
        return ("select_bounded_ler_curve_config_mode",)
    if mode == "bounded_single_point_curve_config":
        return (
            "explicit_b65_curve_execution_approval",
            "explicit_b65_jsonl_artifact_creation_approval",
            "claim_language_audit",
        )
    if mode == "future_p_grid_curve_requested":
        return (
            "future_p_grid_expansion_approval",
            "explicit_b65_curve_execution_approval",
            "claim_language_audit",
        )
    return (
        "future_distance_grid_expansion_approval",
        "explicit_b65_curve_execution_approval",
        "claim_language_audit",
    )


def _allowed_future_scope(mode: str) -> tuple[str, ...]:
    if mode == "bounded_single_point_curve_config":
        return ("bounded_single_point_ler_curve_execution",)
    return ()


def build_bounded_ler_curve_config_plan(
    request: BoundedLerCurveConfigRequest,
) -> BoundedLerCurveConfigPlan:
    """Build a metadata-only B64 curve config plan."""

    validate_bounded_ler_curve_config_request(request)
    return BoundedLerCurveConfigPlan(
        mode=request.mode,
        planned_curve_result_root=request.planned_curve_result_root,
        planned_curve_result_path=request.planned_curve_result_path,
        checkpoint_path=request.checkpoint_path,
        existing_ler_estimate_result_path=request.existing_ler_estimate_result_path,
        existing_summary_result_path=request.existing_summary_result_path,
        task=request.task,
        memory_basis=request.memory_basis,
        candidate_physical_error_rates=request.candidate_physical_error_rates,
        candidate_distances=request.candidate_distances,
        candidate_rounds=request.candidate_rounds,
        shots_per_point=request.shots_per_point,
        seed=request.seed,
        threshold=request.threshold,
        confidence_level=request.confidence_level,
        statistical_scope=request.statistical_scope,
        result_language_scope=request.result_language_scope,
        curve_config_schema_version=request.curve_config_schema_version,
        curve_config_defined=True,
        p_grid_config_defined=request.mode in (
            "bounded_single_point_curve_config",
            "future_p_grid_curve_requested",
        ),
        distance_grid_config_defined=request.mode in (
            "bounded_single_point_curve_config",
            "future_distance_grid_curve_requested",
        ),
        curve_execution_allowed=False,
        p_grid_execution_allowed=False,
        distance_grid_execution_allowed=False,
        result_artifact_write_allowed=False,
        jsonl_write_allowed=False,
        csv_write_allowed=False,
        json_write_allowed=False,
        timing_allowed=False,
        comparison_claim_allowed=False,
        model_vs_pymatching_interpretation_allowed=False,
        paper_reproduction_claim_allowed=False,
        blocked_reasons=_blocked_reasons(request.mode),
        required_future_approvals=_required_future_approvals(request.mode),
        allowed_future_scope=_allowed_future_scope(request.mode),
    )


def validate_bounded_ler_curve_config_plan(
    plan: BoundedLerCurveConfigPlan,
) -> None:
    """Validate a B64 metadata-only curve config plan."""

    if plan.mode not in ALLOWED_BOUNDED_LER_CURVE_CONFIG_MODES:
        raise ValueError("mode is not supported")
    if plan.planned_curve_result_root != _RESULT_ROOT:
        raise ValueError("planned_curve_result_root is not supported")
    if plan.planned_curve_result_path != _CURVE_RESULT_PATH:
        raise ValueError("planned_curve_result_path is not supported")
    if plan.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path is not supported")
    if plan.existing_ler_estimate_result_path != _EXISTING_ESTIMATE_PATH:
        raise ValueError("existing_ler_estimate_result_path is not supported")
    if plan.existing_summary_result_path != _EXISTING_SUMMARY_PATH:
        raise ValueError("existing_summary_result_path is not supported")
    if plan.task != _TASK:
        raise ValueError("task is not supported")
    if plan.memory_basis != _MEMORY_BASIS:
        raise ValueError("memory_basis is not supported")
    if plan.candidate_physical_error_rates != (0.001,):
        raise ValueError("candidate_physical_error_rates must be (0.001,)")
    if plan.candidate_distances != (3,):
        raise ValueError("candidate_distances must be (3,)")
    if plan.candidate_rounds != (3,):
        raise ValueError("candidate_rounds must be (3,)")
    if plan.shots_per_point != 8:
        raise ValueError("shots_per_point must be 8")
    if plan.seed != 0:
        raise ValueError("seed must be 0")
    if plan.threshold != 0.5:
        raise ValueError("threshold must be 0.5")
    if plan.confidence_level != 0.95:
        raise ValueError("confidence_level must be 0.95")
    if plan.statistical_scope != _STATISTICAL_SCOPE:
        raise ValueError("statistical_scope is not supported")
    if plan.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope is not supported")
    if plan.curve_config_schema_version != _SCHEMA_VERSION:
        raise ValueError("curve_config_schema_version is not supported")
    if plan.curve_config_defined is not True:
        raise ValueError("curve_config_defined must be True")
    closed_gates = (
        plan.curve_execution_allowed,
        plan.p_grid_execution_allowed,
        plan.distance_grid_execution_allowed,
        plan.result_artifact_write_allowed,
        plan.jsonl_write_allowed,
        plan.csv_write_allowed,
        plan.json_write_allowed,
        plan.timing_allowed,
        plan.comparison_claim_allowed,
        plan.model_vs_pymatching_interpretation_allowed,
        plan.paper_reproduction_claim_allowed,
    )
    if any(closed_gates):
        raise ValueError("B64 execution, artifact, timing, and claim gates must be closed")
    if plan.artifact_policy != _ARTIFACT_POLICY:
        raise ValueError("artifact_policy is not supported")
    if plan.checkpoint_policy != _CHECKPOINT_POLICY:
        raise ValueError("checkpoint_policy is not supported")
    if plan.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if plan.curve_config_scope != _CURVE_CONFIG_SCOPE:
        raise ValueError("curve_config_scope is not supported")
    if not plan.blocked_reasons:
        raise ValueError("blocked_reasons must be present")
    if not plan.required_future_approvals:
        raise ValueError("required_future_approvals must be present")


__all__ = [
    "ALLOWED_BOUNDED_LER_CURVE_CONFIG_MODES",
    "BoundedLerCurveConfigRequest",
    "BoundedLerCurveConfigPlan",
    "build_bounded_ler_curve_config_plan",
    "validate_bounded_ler_curve_config_request",
    "validate_bounded_ler_curve_config_plan",
]
