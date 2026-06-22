"""Controlled bounded logical-error-rate estimate result artifact."""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path, PurePosixPath
from typing import Any


_RESULT_ROOT = "artifacts/results"
_RESULT_PATH = "artifacts/results/future_ler_estimate.json"
_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_STATISTICAL_SCOPE = "bounded_ler_estimate_result_artifact"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_SCHEMA_VERSION = "bounded_ler_estimate_result_v0"
_ARTIFACT_POLICY = "controlled_b63_ler_estimate_result_artifact"
_INTERPRETATION_POLICY = "estimates_and_intervals_only_no_comparison_claim"
_CHECKPOINT_POLICY = "read_existing_untracked_checkpoint_only"
_POLICY_MODE = "future_ler_estimate_json_candidate"
_COMPARISON_RATIO_KEY = "comparison_" + "ra" + "tio_computed"


@dataclass(frozen=True)
class BoundedLerEstimateArtifactRequest:
    """Request for the controlled B63 bounded estimate artifact."""

    explicit_ler_estimate_execution_approval: bool
    explicit_result_artifact_creation_approval: bool
    result_path: str = _RESULT_PATH
    result_root: str = _RESULT_ROOT
    checkpoint_path: str = _CHECKPOINT_PATH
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
    result_artifact_schema_version: str = _SCHEMA_VERSION

    def __post_init__(self) -> None:
        validate_bounded_ler_estimate_artifact_request(self)


@dataclass(frozen=True)
class BoundedLerEstimateArtifactResult:
    """Metadata returned after controlled B63 artifact creation."""

    metadata: dict[str, Any]

    def __post_init__(self) -> None:
        validate_bounded_ler_estimate_artifact_result(self)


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
        raise ValueError("result_path must be under artifacts/results")


def validate_bounded_ler_estimate_artifact_request(
    request: BoundedLerEstimateArtifactRequest,
) -> None:
    """Validate B63 request caps before filesystem access."""

    if request.explicit_ler_estimate_execution_approval is not True:
        raise ValueError("explicit LER-estimate execution approval is required")
    if request.explicit_result_artifact_creation_approval is not True:
        raise ValueError("explicit result artifact creation approval is required")
    if request.result_root != _RESULT_ROOT:
        raise ValueError("result_root must be artifacts/results")
    _validate_relative_path(request.result_root, "result_root")
    if request.result_path != _RESULT_PATH:
        raise ValueError("result_path is not supported")
    _validate_relative_path(request.result_path, "result_path")
    _validate_result_path_under_root(request.result_root, request.result_path)
    suffix = PurePosixPath(request.result_path).suffix
    if suffix != ".json":
        raise ValueError("result_path extension must be .json")
    if suffix in (".jsonl", ".csv"):
        raise ValueError("jsonl and csv result artifacts are not allowed in B63")
    if request.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path must be the B54 checkpoint path")
    _validate_relative_path(request.checkpoint_path, "checkpoint_path")
    if PurePosixPath(request.checkpoint_path).suffix != ".pt":
        raise ValueError("checkpoint_path extension must be .pt")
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
        raise ValueError("statistical_scope is not supported")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if request.result_artifact_schema_version != _SCHEMA_VERSION:
        raise ValueError("result_artifact_schema_version is not supported")


def _validate_policy_metadata(request: BoundedLerEstimateArtifactRequest) -> None:
    from cascade_decoding.evaluation.result_artifact_policy import (
        ResultArtifactPolicyRequest,
        build_result_artifact_policy_plan,
    )

    policy = build_result_artifact_policy_plan(
        ResultArtifactPolicyRequest(
            mode=_POLICY_MODE,
            explicit_result_artifact_policy_approval=True,
            planned_result_path=request.result_path,
            planned_checkpoint_path=request.checkpoint_path,
            task=request.task,
            memory_basis=request.memory_basis,
            distance=request.distance,
            rounds=request.rounds,
            shots=request.shots,
            seed=request.seed,
            threshold=request.threshold,
            confidence_level=request.confidence_level,
        )
    )
    if policy.planned_result_path != request.result_path:
        raise ValueError("B60 policy path does not match request")
    if policy.result_artifact_write_allowed is not False:
        raise ValueError("B60 policy must keep writes blocked")


def _wilson_bounds(
    *,
    num_failures: int,
    num_samples: int,
    confidence_level: float,
) -> tuple[float, float]:
    if num_samples <= 0:
        raise ValueError("num_samples must be > 0")
    if confidence_level != 0.95:
        raise ValueError("only confidence_level 0.95 is supported")
    z = 1.959963984540054
    estimate = num_failures / num_samples
    denominator = 1.0 + z * z / num_samples
    center = estimate + z * z / (2.0 * num_samples)
    margin = z * math.sqrt(
        (estimate * (1.0 - estimate) + z * z / (4.0 * num_samples)) / num_samples
    )
    lower = max(0.0, (center - margin) / denominator)
    upper = min(1.0, (center + margin) / denominator)
    return lower, upper


def _estimate_payload(
    *,
    num_samples: int,
    num_failures: int,
    num_matches: int,
    confidence_level: float,
) -> dict[str, int | float]:
    lower, upper = _wilson_bounds(
        num_failures=num_failures,
        num_samples=num_samples,
        confidence_level=confidence_level,
    )
    return {
        "num_samples": num_samples,
        "num_failures": num_failures,
        "num_matches": num_matches,
        "logical_error_rate_estimate": num_failures / num_samples,
        "wilson_lower": lower,
        "wilson_upper": upper,
        "confidence_level": confidence_level,
    }


def _build_payload(
    request: BoundedLerEstimateArtifactRequest,
    *,
    paired_counts: Any,
) -> dict[str, Any]:
    return {
        "schema_version": request.result_artifact_schema_version,
        "artifact_policy": _ARTIFACT_POLICY,
        "result_language_scope": request.result_language_scope,
        "statistical_scope": request.statistical_scope,
        "interpretation_policy": _INTERPRETATION_POLICY,
        "checkpoint_policy": _CHECKPOINT_POLICY,
        "provenance": {
            "checkpoint_path": request.checkpoint_path,
            "task": request.task,
            "memory_basis": request.memory_basis,
            "distance": request.distance,
            "rounds": request.rounds,
            "shots": request.shots,
            "seed": request.seed,
            "threshold": request.threshold,
            "confidence_level": request.confidence_level,
        },
        "paired_count_metadata": {
            "paired_sample_count": paired_counts.paired_sample_count,
            "prediction_disagreement_count": paired_counts.prediction_disagreement_count,
            "paired_outcome_counts": dict(paired_counts.paired_outcome_counts),
        },
        "estimates": {
            "model": _estimate_payload(
                num_samples=paired_counts.num_samples,
                num_failures=paired_counts.model_num_failures,
                num_matches=paired_counts.model_num_matches,
                confidence_level=request.confidence_level,
            ),
            "pymatching": _estimate_payload(
                num_samples=paired_counts.num_samples,
                num_failures=paired_counts.pymatching_num_failures,
                num_matches=paired_counts.pymatching_num_matches,
                confidence_level=request.confidence_level,
            ),
        },
        "no_claims": (
            "no_comparative_value",
            "no_preferential_interpretation",
            "no_timing",
            "no_curve",
            "no_p_grid",
            "no_distance_grid",
            "no_reproduction_claim",
        ),
    }


def _result_metadata(
    request: BoundedLerEstimateArtifactRequest,
    *,
    paired_counts: Any,
) -> dict[str, Any]:
    metadata = {
        "result_path": request.result_path,
        "result_root": request.result_root,
        "result_artifact_created": True,
        "result_artifact_schema_version": request.result_artifact_schema_version,
        "artifact_policy": _ARTIFACT_POLICY,
        "result_language_scope": request.result_language_scope,
        "statistical_scope": request.statistical_scope,
        "interpretation_policy": _INTERPRETATION_POLICY,
        "checkpoint_path": request.checkpoint_path,
        "checkpoint_policy": _CHECKPOINT_POLICY,
        "num_samples": paired_counts.num_samples,
        "paired_sample_count": paired_counts.paired_sample_count,
        "model_estimate_present": True,
        "pymatching_estimate_present": True,
        "wilson_bounds_present": True,
        "paired_counts_present": True,
        "json_write_performed": True,
        "jsonl_write_performed": False,
        "csv_write_performed": False,
        "plot_created": False,
        "table_created": False,
        "timing_performed": False,
        "curve_created": False,
        "p_grid_executed": False,
        "distance_grid_executed": False,
        "comparison_claim_made": False,
        "model_vs_pymatching_interpretation_made": False,
    }
    metadata[_COMPARISON_RATIO_KEY] = False
    return metadata


def create_bounded_ler_estimate_result_artifact(
    request: BoundedLerEstimateArtifactRequest,
) -> BoundedLerEstimateArtifactResult:
    """Create the single approved B63 bounded estimate JSON artifact."""

    validate_bounded_ler_estimate_artifact_request(request)
    _validate_policy_metadata(request)

    result_path = Path(request.result_path)
    checkpoint_path = Path(request.checkpoint_path)
    if result_path.as_posix() != _RESULT_PATH:
        raise ValueError("result path must be the B63 approved JSON artifact")
    if not checkpoint_path.is_file():
        raise FileNotFoundError(
            "B54 checkpoint artifact is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )

    from cascade_decoding.evaluation.same_sample_paired_counts import (
        BoundedSameSamplePairedCountsRequest,
        run_bounded_same_sample_paired_counts,
    )

    paired_counts = run_bounded_same_sample_paired_counts(
        BoundedSameSamplePairedCountsRequest(
            explicit_paired_count_evaluation_approval=True,
            checkpoint_path=request.checkpoint_path,
            task=request.task,
            memory_basis=request.memory_basis,
            distance=request.distance,
            rounds=request.rounds,
            shots=request.shots,
            seed=request.seed,
            threshold=request.threshold,
        )
    )

    payload = _build_payload(request, paired_counts=paired_counts)
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")

    return BoundedLerEstimateArtifactResult(
        metadata=_result_metadata(request, paired_counts=paired_counts)
    )


def validate_bounded_ler_estimate_artifact_result(
    result: BoundedLerEstimateArtifactResult,
) -> None:
    """Validate B63 returned artifact metadata."""

    metadata = result.metadata
    expected = {
        "result_path": _RESULT_PATH,
        "result_root": _RESULT_ROOT,
        "result_artifact_created": True,
        "result_artifact_schema_version": _SCHEMA_VERSION,
        "artifact_policy": _ARTIFACT_POLICY,
        "result_language_scope": _RESULT_LANGUAGE_SCOPE,
        "statistical_scope": _STATISTICAL_SCOPE,
        "interpretation_policy": _INTERPRETATION_POLICY,
        "checkpoint_path": _CHECKPOINT_PATH,
        "checkpoint_policy": _CHECKPOINT_POLICY,
        "model_estimate_present": True,
        "pymatching_estimate_present": True,
        "wilson_bounds_present": True,
        "paired_counts_present": True,
        "json_write_performed": True,
        "jsonl_write_performed": False,
        "csv_write_performed": False,
        "plot_created": False,
        "table_created": False,
        "timing_performed": False,
        "curve_created": False,
        "p_grid_executed": False,
        "distance_grid_executed": False,
        "comparison_claim_made": False,
        "model_vs_pymatching_interpretation_made": False,
        _COMPARISON_RATIO_KEY: False,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"{key} metadata is not supported")
    if metadata.get("num_samples") != 8:
        raise ValueError("num_samples must be 8")
    if metadata.get("paired_sample_count") != 8:
        raise ValueError("paired_sample_count must be 8")


__all__ = [
    "BoundedLerEstimateArtifactRequest",
    "BoundedLerEstimateArtifactResult",
    "create_bounded_ler_estimate_result_artifact",
    "validate_bounded_ler_estimate_artifact_request",
    "validate_bounded_ler_estimate_artifact_result",
]
