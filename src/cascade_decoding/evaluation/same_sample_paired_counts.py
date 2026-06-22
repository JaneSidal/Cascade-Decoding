"""Bounded same-sample paired count metadata."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_EVALUATION_SCOPE = "bounded_same_sample_paired_counts_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_ARTIFACT_POLICY = "no_new_result_artifacts"
_CHECKPOINT_POLICY = "read_existing_untracked_checkpoint_only"
_INTERPRETATION_POLICY = "paired_counts_only_no_comparison_claim"


@dataclass(frozen=True)
class BoundedSameSamplePairedCountsRequest:
    """Request for bounded same-sample paired count metadata."""

    explicit_paired_count_evaluation_approval: bool
    checkpoint_path: str = _CHECKPOINT_PATH
    task: str = _TASK
    memory_basis: str = _MEMORY_BASIS
    distance: int = 3
    rounds: int = 3
    shots: int = 8
    seed: int = 0
    threshold: float = 0.5
    evaluation_scope: str = _EVALUATION_SCOPE
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE

    def __post_init__(self) -> None:
        validate_bounded_same_sample_paired_counts_request(self)


@dataclass(frozen=True)
class BoundedSameSamplePairedCountsResult:
    """Bounded same-sample paired count metadata."""

    checkpoint_path: str
    checkpoint_exists: bool
    task: str
    memory_basis: str
    distance: int
    rounds: int
    shots: int
    seed: int
    threshold: float
    num_samples: int
    paired_sample_count: int
    model_num_failures: int
    model_num_matches: int
    pymatching_num_failures: int
    pymatching_num_matches: int
    prediction_disagreement_count: int
    paired_outcome_counts: dict[str, int]
    paired_outcome_count_total: int
    artifact_policy: str = _ARTIFACT_POLICY
    checkpoint_policy: str = _CHECKPOINT_POLICY
    evaluation_scope: str = _EVALUATION_SCOPE
    result_language_scope: str = _RESULT_LANGUAGE_SCOPE
    interpretation_policy: str = _INTERPRETATION_POLICY
    json_write_performed: bool = False
    jsonl_write_performed: bool = False
    csv_write_performed: bool = False
    result_artifact_created: bool = False
    timing_performed: bool = False
    comparison_claim_made: bool = False
    model_vs_pymatching_interpretation_made: bool = False

    def __post_init__(self) -> None:
        validate_bounded_same_sample_paired_counts_result(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = Path(value)
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def validate_bounded_same_sample_paired_counts_request(
    request: BoundedSameSamplePairedCountsRequest,
) -> None:
    """Validate B62 request caps before optional dependency-heavy work."""

    if request.explicit_paired_count_evaluation_approval is not True:
        raise ValueError("explicit paired-count evaluation approval is required")
    if request.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path must be the B54 bounded checkpoint path")
    _validate_relative_path(request.checkpoint_path, "checkpoint_path")
    if Path(request.checkpoint_path).suffix != ".pt":
        raise ValueError("checkpoint extension must be .pt")
    if request.task != _TASK:
        raise ValueError("task must be surface_code:rotated_memory_x")
    if request.memory_basis != _MEMORY_BASIS:
        raise ValueError("memory_basis must be X_MEMORY")
    if request.distance != 3:
        raise ValueError("distance must be 3")
    if request.rounds != 3:
        raise ValueError("rounds must be 3")
    if request.shots < 1 or request.shots > 8:
        raise ValueError("shots must be in [1, 8]")
    if request.seed != 0:
        raise ValueError("seed must be 0")
    if request.threshold != 0.5:
        raise ValueError("threshold must be 0.5")
    if request.evaluation_scope != _EVALUATION_SCOPE:
        raise ValueError("evaluation_scope must be bounded_same_sample_paired_counts_only")
    if request.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")


def _as_int(value) -> int:
    return int(value.sum().item())


def run_bounded_same_sample_paired_counts(
    request: BoundedSameSamplePairedCountsRequest,
) -> BoundedSameSamplePairedCountsResult:
    """Run bounded same-sample paired count metadata."""

    validate_bounded_same_sample_paired_counts_request(request)
    checkpoint_path = Path(request.checkpoint_path)
    if not checkpoint_path.exists():
        raise FileNotFoundError(
            "B54 checkpoint artifact is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )

    import pymatching
    import torch

    from cascade_decoding.adapters.torch_prediction import (
        TorchThresholdPredictionConfig,
        torch_logits_to_pred_obs,
    )
    from cascade_decoding.checkpoints.torch_io import load_checkpoint_payload
    from cascade_decoding.evaluation.torch_pymatching_same_sample_baseline import (
        BoundedSameSamplePyMatchingBaselineRequest,
        _make_model_and_inputs,
        _normalize_pred_obs,
    )

    baseline_request = BoundedSameSamplePyMatchingBaselineRequest(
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
    circuit, supervised, model = _make_model_and_inputs(baseline_request)
    payload = load_checkpoint_payload(checkpoint_path)
    model.load_state_dict(payload["model_state_dict"], strict=True)

    detector_lattice = torch.as_tensor(supervised.detector_lattice, dtype=torch.float32)
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.bool)

    model.eval()
    with torch.no_grad():
        logits = model(detector_lattice)
    model_pred_obs = torch_logits_to_pred_obs(
        logits=logits,
        config=TorchThresholdPredictionConfig(threshold=request.threshold),
    )

    dem = circuit.detector_error_model(decompose_errors=True)
    matching = pymatching.Matching.from_detector_error_model(dem)
    matching_pred_obs = matching.decode_batch(supervised.detector_bits)
    pymatching_pred_obs = _normalize_pred_obs(
        matching_pred_obs,
        shots=request.shots,
        num_obs=gt_obs.shape[1],
    )

    model_sample_failures = (model_pred_obs != gt_obs).any(dim=1)
    pymatching_sample_failures = (pymatching_pred_obs != gt_obs).any(dim=1)
    both_failure_count = _as_int(model_sample_failures & pymatching_sample_failures)
    both_match_count = _as_int(~model_sample_failures & ~pymatching_sample_failures)
    model_failure_pymatching_match_count = _as_int(
        model_sample_failures & ~pymatching_sample_failures
    )
    model_match_pymatching_failure_count = _as_int(
        ~model_sample_failures & pymatching_sample_failures
    )
    model_num_failures = _as_int(model_sample_failures)
    pymatching_num_failures = _as_int(pymatching_sample_failures)
    num_samples = int(gt_obs.shape[0])
    paired_outcome_counts = {
        "both_match_count": both_match_count,
        "both_failure_count": both_failure_count,
        "model_failure_pymatching_match_count": model_failure_pymatching_match_count,
        "model_match_pymatching_failure_count": model_match_pymatching_failure_count,
    }
    prediction_disagreement_count = (
        model_failure_pymatching_match_count + model_match_pymatching_failure_count
    )

    return BoundedSameSamplePairedCountsResult(
        checkpoint_path=request.checkpoint_path,
        checkpoint_exists=checkpoint_path.exists(),
        task=request.task,
        memory_basis=request.memory_basis,
        distance=request.distance,
        rounds=request.rounds,
        shots=request.shots,
        seed=request.seed,
        threshold=request.threshold,
        num_samples=num_samples,
        paired_sample_count=num_samples,
        model_num_failures=model_num_failures,
        model_num_matches=num_samples - model_num_failures,
        pymatching_num_failures=pymatching_num_failures,
        pymatching_num_matches=num_samples - pymatching_num_failures,
        prediction_disagreement_count=prediction_disagreement_count,
        paired_outcome_counts=paired_outcome_counts,
        paired_outcome_count_total=sum(paired_outcome_counts.values()),
        artifact_policy=_ARTIFACT_POLICY,
        checkpoint_policy=_CHECKPOINT_POLICY,
        evaluation_scope=request.evaluation_scope,
        result_language_scope=request.result_language_scope,
        interpretation_policy=_INTERPRETATION_POLICY,
        json_write_performed=False,
        jsonl_write_performed=False,
        csv_write_performed=False,
        result_artifact_created=False,
        timing_performed=False,
        comparison_claim_made=False,
        model_vs_pymatching_interpretation_made=False,
    )


def validate_bounded_same_sample_paired_counts_result(
    result: BoundedSameSamplePairedCountsResult,
) -> None:
    """Validate B62 paired count metadata."""

    if result.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path is not supported")
    if result.checkpoint_exists is not True:
        raise ValueError("checkpoint_exists must be True")
    if result.task != _TASK:
        raise ValueError("task is not supported")
    if result.memory_basis != _MEMORY_BASIS:
        raise ValueError("memory_basis is not supported")
    if result.distance != 3:
        raise ValueError("distance must be 3")
    if result.rounds != 3:
        raise ValueError("rounds must be 3")
    if result.shots != 8:
        raise ValueError("shots must be 8")
    if result.seed != 0:
        raise ValueError("seed must be 0")
    if result.threshold != 0.5:
        raise ValueError("threshold must be 0.5")
    if result.num_samples != result.shots:
        raise ValueError("num_samples must equal shots")
    if result.paired_sample_count != result.num_samples:
        raise ValueError("paired_sample_count must equal num_samples")
    if result.model_num_failures + result.model_num_matches != result.num_samples:
        raise ValueError("model counts must sum to num_samples")
    if result.pymatching_num_failures + result.pymatching_num_matches != result.num_samples:
        raise ValueError("pymatching counts must sum to num_samples")
    expected_count_keys = {
        "both_match_count",
        "both_failure_count",
        "model_failure_pymatching_match_count",
        "model_match_pymatching_failure_count",
    }
    if set(result.paired_outcome_counts) != expected_count_keys:
        raise ValueError("paired_outcome_counts keys are not supported")
    if any(value < 0 for value in result.paired_outcome_counts.values()):
        raise ValueError("paired_outcome_counts must be non-negative")
    if result.paired_outcome_count_total != sum(result.paired_outcome_counts.values()):
        raise ValueError("paired_outcome_count_total must equal paired count sum")
    if result.paired_outcome_count_total != result.num_samples:
        raise ValueError("paired_outcome_count_total must equal num_samples")
    if result.prediction_disagreement_count < 0:
        raise ValueError("prediction_disagreement_count must be >= 0")
    if result.prediction_disagreement_count > result.num_samples:
        raise ValueError("prediction_disagreement_count must be <= num_samples")
    expected_disagreements = (
        result.paired_outcome_counts["model_failure_pymatching_match_count"]
        + result.paired_outcome_counts["model_match_pymatching_failure_count"]
    )
    if result.prediction_disagreement_count != expected_disagreements:
        raise ValueError("prediction_disagreement_count must equal off-diagonal count")
    if result.artifact_policy != _ARTIFACT_POLICY:
        raise ValueError("artifact_policy is not supported")
    if result.checkpoint_policy != _CHECKPOINT_POLICY:
        raise ValueError("checkpoint_policy is not supported")
    if result.evaluation_scope != _EVALUATION_SCOPE:
        raise ValueError("evaluation_scope is not supported")
    if result.result_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("result_language_scope must be no_claim")
    if result.interpretation_policy != _INTERPRETATION_POLICY:
        raise ValueError("interpretation_policy is not supported")
    if result.json_write_performed is not False:
        raise ValueError("json_write_performed must be False")
    if result.jsonl_write_performed is not False:
        raise ValueError("jsonl_write_performed must be False")
    if result.csv_write_performed is not False:
        raise ValueError("csv_write_performed must be False")
    if result.result_artifact_created is not False:
        raise ValueError("result_artifact_created must be False")
    if result.timing_performed is not False:
        raise ValueError("timing_performed must be False")
    if result.comparison_claim_made is not False:
        raise ValueError("comparison_claim_made must be False")
    if result.model_vs_pymatching_interpretation_made is not False:
        raise ValueError("model_vs_pymatching_interpretation_made must be False")


__all__ = [
    "BoundedSameSamplePairedCountsRequest",
    "BoundedSameSamplePairedCountsResult",
    "run_bounded_same_sample_paired_counts",
    "validate_bounded_same_sample_paired_counts_request",
    "validate_bounded_same_sample_paired_counts_result",
]
