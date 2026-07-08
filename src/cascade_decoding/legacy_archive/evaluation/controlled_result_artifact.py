"""Controlled bounded result artifact creation."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path, PurePosixPath
from typing import Any, Final


_RESULT_ROOT = "artifacts/results"
_RESULT_PATH = "artifacts/results/bounded_same_sample_statistical_summary.json"
_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_STATISTICAL_SCOPE = "bounded_same_sample_summary_result_artifact"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_SCHEMA_VERSION = "bounded_same_sample_statistical_summary_result_v0"
_ARTIFACT_POLICY = "controlled_b61_result_artifact_creation"
_INTERPRETATION_POLICY = "counts_and_intervals_only_no_comparison_claim"
_CHECKPOINT_POLICY = "read_existing_untracked_checkpoint_only"
_POLICY_MODE = "bounded_summary_json_candidate"


@dataclass(frozen=True)
class ControlledResultArtifactRequest:
    """Request for controlled B61 result artifact creation."""

    explicit_result_artifact_creation_approval: bool
    explicit_bounded_same_sample_execution_approval: bool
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
        validate_controlled_result_artifact_request(self)


@dataclass(frozen=True)
class ControlledResultArtifactResult:
    """Metadata returned after controlled B61 artifact creation."""

    result_path: str
    result_root: str
    result_artifact_created: bool
    result_artifact_schema_version: str
    artifact_policy: str
    result_language_scope: str
    statistical_scope: str
    interpretation_policy: str
    checkpoint_path: str
    checkpoint_policy: str
    num_samples: int
    paired_sample_count: int
    model_summary_present: bool
    pymatching_summary_present: bool
    wilson_bounds_present: bool
    json_write_performed: bool
    jsonl_write_performed: bool
    csv_write_performed: bool
    plot_created: bool
    table_created: bool
    timing_performed: bool
    comparison_claim_made: bool
    model_vs_pymatching_interpretation_made: bool

    def __post_init__(self) -> None:
        validate_controlled_result_artifact_result(self)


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


def validate_controlled_result_artifact_request(
    request: ControlledResultArtifactRequest,
) -> None:
    """Validate B61 request caps before filesystem access."""

    if request.explicit_result_artifact_creation_approval is not True:
        raise ValueError("explicit result artifact creation approval is required")
    if request.explicit_bounded_same_sample_execution_approval is not True:
        raise ValueError("explicit bounded same-sample execution approval is required")
    if request.result_root != _RESULT_ROOT:
        raise ValueError("result_root must be artifacts/results")
    _validate_relative_path(request.result_root, "result_root")
    if request.result_path != _RESULT_PATH:
        raise ValueError("result_path is not supported")
    _validate_relative_path(request.result_path, "result_path")
    _validate_result_path_under_root(request.result_root, request.result_path)
    if PurePosixPath(request.result_path).suffix != ".json":
        raise ValueError("result_path extension must be .json")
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
        raise ValueError("statistical_scope must be bounded_same_sample_summary_result_artifact")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if request.result_artifact_schema_version != _SCHEMA_VERSION:
        raise ValueError("result_artifact_schema_version is not supported")


def _summary_to_payload(summary: Any) -> dict[str, int | float]:
    return {
        "num_samples": summary.num_samples,
        "num_failures": summary.num_failures,
        "num_matches": summary.num_matches,
        "failure_probability_estimate": summary.failure_probability_estimate,
        "wilson_lower": summary.wilson_lower,
        "wilson_upper": summary.wilson_upper,
        "confidence_level": summary.confidence_level,
    }


def _build_payload(
    request: ControlledResultArtifactRequest,
    *,
    baseline: dict[str, Any],
    summary: Any,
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
        "same_sample_metadata": {
            "paired_sample_count": baseline["paired_sample_count"],
            "prediction_disagreement_count": baseline["prediction_disagreement_count"],
        },
        "summaries": {
            "model": _summary_to_payload(summary.model_summary),
            "pymatching": _summary_to_payload(summary.pymatching_summary),
        },
        "no_claims": (
            "no_ler_key",
            "no_comparative_value",
            "no_preferential_interpretation",
            "no_timing",
            "no_reproduction_claim",
        ),
    }


def _validate_policy_metadata(request: ControlledResultArtifactRequest) -> None:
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


def create_bounded_same_sample_statistical_summary_result_artifact(
    request: ControlledResultArtifactRequest,
) -> ControlledResultArtifactResult:
    """Create the single approved B61 bounded statistical summary JSON artifact."""

    validate_controlled_result_artifact_request(request)
    _validate_policy_metadata(request)

    result_path = Path(request.result_path)
    checkpoint_path = Path(request.checkpoint_path)
    if result_path.as_posix() != _RESULT_PATH:
        raise ValueError("result path must be the B61 approved JSON artifact")
    if not checkpoint_path.is_file():
        raise FileNotFoundError(
            "B54 checkpoint artifact is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )

    from cascade_decoding.evaluation.same_sample_statistical_summary import (
        SameSampleStatisticalSummaryRequest,
        build_same_sample_statistical_summary,
    )
    from cascade_decoding.evaluation.torch_pymatching_same_sample_baseline import (
        BoundedSameSamplePyMatchingBaselineRequest,
        run_bounded_same_sample_pymatching_baseline,
    )

    baseline = run_bounded_same_sample_pymatching_baseline(
        BoundedSameSamplePyMatchingBaselineRequest(
            checkpoint_path=request.checkpoint_path,
            explicit_same_sample_baseline_approval=True,
            task=request.task,
            memory_basis=request.memory_basis,
            distance=request.distance,
            rounds=request.rounds,
            shots=request.shots,
            seed=request.seed,
            threshold=request.threshold,
        )
    )
    summary = build_same_sample_statistical_summary(
        SameSampleStatisticalSummaryRequest(
            explicit_statistical_summary_approval=True,
            num_samples=baseline["num_samples"],
            model_num_failures=baseline["model_num_failures"],
            model_num_matches=baseline["model_num_matches"],
            pymatching_num_failures=baseline["pymatching_num_failures"],
            pymatching_num_matches=baseline["pymatching_num_matches"],
            paired_sample_count=baseline["paired_sample_count"],
            prediction_disagreement_count=baseline["prediction_disagreement_count"],
            confidence_level=request.confidence_level,
            result_language_scope=request.result_language_scope,
        )
    )
    payload = _build_payload(request, baseline=baseline, summary=summary)

    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    result = ControlledResultArtifactResult(
        result_path=request.result_path,
        result_root=request.result_root,
        result_artifact_created=result_path.is_file(),
        result_artifact_schema_version=request.result_artifact_schema_version,
        artifact_policy=_ARTIFACT_POLICY,
        result_language_scope=request.result_language_scope,
        statistical_scope=request.statistical_scope,
        interpretation_policy=_INTERPRETATION_POLICY,
        checkpoint_path=request.checkpoint_path,
        checkpoint_policy=_CHECKPOINT_POLICY,
        num_samples=summary.num_samples,
        paired_sample_count=summary.paired_sample_count,
        model_summary_present=summary.model_summary is not None,
        pymatching_summary_present=summary.pymatching_summary is not None,
        wilson_bounds_present=True,
        json_write_performed=True,
        jsonl_write_performed=False,
        csv_write_performed=False,
        plot_created=False,
        table_created=False,
        timing_performed=False,
        comparison_claim_made=False,
        model_vs_pymatching_interpretation_made=False,
    )
    validate_controlled_result_artifact_result(result)
    return result


def validate_controlled_result_artifact_result(
    result: ControlledResultArtifactResult,
) -> None:
    """Validate B61 return metadata."""

    if result.result_path != _RESULT_PATH:
        raise ValueError("result_path is not supported")
    if result.result_root != _RESULT_ROOT:
        raise ValueError("result_root is not supported")
    if result.result_artifact_created is not True:
        raise ValueError("result_artifact_created must be True")
    if result.result_artifact_schema_version != _SCHEMA_VERSION:
        raise ValueError("result_artifact_schema_version is not supported")
    if result.artifact_policy != _ARTIFACT_POLICY:
        raise ValueError("artifact_policy is not supported")
    if result.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if result.statistical_scope != _STATISTICAL_SCOPE:
        raise ValueError("statistical_scope is not supported")
    if result.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if result.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path is not supported")
    if result.checkpoint_policy != _CHECKPOINT_POLICY:
        raise ValueError("checkpoint_policy is not supported")
    if result.num_samples != 8:
        raise ValueError("num_samples must be 8")
    if result.paired_sample_count != 8:
        raise ValueError("paired_sample_count must be 8")
    if result.model_summary_present is not True:
        raise ValueError("model_summary_present must be True")
    if result.pymatching_summary_present is not True:
        raise ValueError("pymatching_summary_present must be True")
    if result.wilson_bounds_present is not True:
        raise ValueError("wilson_bounds_present must be True")
    if result.json_write_performed is not True:
        raise ValueError("json_write_performed must be True")
    if result.jsonl_write_performed is not False:
        raise ValueError("jsonl_write_performed must be False")
    if result.csv_write_performed is not False:
        raise ValueError("csv_write_performed must be False")
    if result.plot_created is not False:
        raise ValueError("plot_created must be False")
    if result.table_created is not False:
        raise ValueError("table_created must be False")
    if result.timing_performed is not False:
        raise ValueError("timing_performed must be False")
    if result.comparison_claim_made is not False:
        raise ValueError("comparison_claim_made must be False")
    if result.model_vs_pymatching_interpretation_made is not False:
        raise ValueError("model_vs_pymatching_interpretation_made must be False")


__all__ = [
    "ControlledResultArtifactRequest",
    "ControlledResultArtifactResult",
    "create_bounded_same_sample_statistical_summary_result_artifact",
    "validate_controlled_result_artifact_request",
    "validate_controlled_result_artifact_result",
]
