"""Optional bounded evaluation for the B54 controlled training checkpoint."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from cascade_decoding.checkpoints.torch_io import load_checkpoint_payload
from cascade_decoding.evaluation.torch_bounded_evaluation import (
    BoundedEvaluationConfig,
    run_bounded_small_evaluation_with_model,
    validate_bounded_evaluation_result,
)
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_ARTIFACT_POLICY = "read_existing_untracked_checkpoint_only"
_CHECKPOINT_SCOPE = "bounded_controlled_training_checkpoint"
_EVALUATION_SCOPE = "bounded_controlled_checkpoint_eval_smoke_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"


@dataclass(frozen=True)
class BoundedControlledCheckpointEvalRequest:
    """Request for bounded count-only evaluation of the B54 checkpoint."""

    checkpoint_path: str = _CHECKPOINT_PATH
    explicit_bounded_checkpoint_eval_approval: bool = False
    distance: int = 3
    rounds: int = 3
    eval_shots: int = 8
    seed: int = 0
    threshold: float = 0.5

    def __post_init__(self) -> None:
        validate_bounded_controlled_checkpoint_eval_request(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = Path(value)
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def validate_bounded_controlled_checkpoint_eval_request(
    request: BoundedControlledCheckpointEvalRequest,
) -> None:
    """Validate B55 caps before checkpoint loading."""

    if request.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path must be the B54 bounded checkpoint path")
    _validate_relative_path(request.checkpoint_path, "checkpoint_path")
    if Path(request.checkpoint_path).suffix != ".pt":
        raise ValueError("checkpoint extension must be .pt")
    if request.explicit_bounded_checkpoint_eval_approval is not True:
        raise ValueError("explicit bounded checkpoint eval approval is required")
    if request.distance != 3:
        raise ValueError("distance must be 3")
    if request.rounds != 3:
        raise ValueError("rounds must be 3")
    if request.eval_shots < 1 or request.eval_shots > 8:
        raise ValueError("eval_shots must be in [1, 8]")
    if request.seed != 0:
        raise ValueError("seed must be 0")
    if request.threshold != 0.5:
        raise ValueError("threshold must be 0.5")


def _make_fresh_model(request: BoundedControlledCheckpointEvalRequest):
    geometry = make_rotated_surface_code_geometry(
        distance=request.distance,
        rounds=request.rounds,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    model_config = TorchCascadeSurfaceConfig(
        hidden_dim=16,
        num_conv_layers=2,
        conv_kernel_size=3,
        temporal_aggregation="last",
    )
    model = TorchCascadeSurface(geometry=geometry, config=model_config)
    return model


def run_bounded_controlled_checkpoint_evaluation(
    request: BoundedControlledCheckpointEvalRequest,
) -> dict:
    """Load the B54 checkpoint and run bounded count-only evaluation."""

    validate_bounded_controlled_checkpoint_eval_request(request)
    checkpoint_path = Path(request.checkpoint_path)
    if not checkpoint_path.exists():
        raise FileNotFoundError(
            "B54 checkpoint artifact is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )

    model = _make_fresh_model(request)
    payload = load_checkpoint_payload(checkpoint_path)
    model.load_state_dict(payload["model_state_dict"], strict=True)

    eval_config = BoundedEvaluationConfig(
        task=_TASK,
        memory_basis=_MEMORY_BASIS,
        distance=request.distance,
        rounds=request.rounds,
        shots=request.eval_shots,
        seed=request.seed,
        threshold=request.threshold,
        max_shots=8,
        execution_kind="bounded_small_evaluation",
        result_language_scope=_RESULT_LANGUAGE_SCOPE,
        timing_enabled=False,
        artifacts_enabled=False,
        pymatching_enabled=False,
        statistical_interval_enabled=False,
        claim_enabled=False,
    )
    evaluation = run_bounded_small_evaluation_with_model(model, eval_config)
    validate_bounded_evaluation_result(evaluation)
    return {
        "checkpoint_path": request.checkpoint_path,
        "checkpoint_exists": checkpoint_path.exists(),
        "num_samples": evaluation.counts.num_samples,
        "num_failures": evaluation.counts.num_failures,
        "num_matches": evaluation.counts.num_matches,
        "artifact_policy": _ARTIFACT_POLICY,
        "checkpoint_scope": _CHECKPOINT_SCOPE,
        "evaluation_scope": _EVALUATION_SCOPE,
        "result_language_scope": _RESULT_LANGUAGE_SCOPE,
    }


__all__ = [
    "BoundedControlledCheckpointEvalRequest",
    "run_bounded_controlled_checkpoint_evaluation",
    "validate_bounded_controlled_checkpoint_eval_request",
]
