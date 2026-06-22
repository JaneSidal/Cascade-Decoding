"""Optional bounded evaluation prep for an existing persistent checkpoint."""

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


_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt"
_ARTIFACT_POLICY = "read_existing_untracked_checkpoint_only"
_EVALUATION_SCOPE = "bounded_smoke_prep_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"


@dataclass(frozen=True)
class PersistentCheckpointEvalPrepRequest:
    """Request for bounded persistent checkpoint evaluation preparation."""

    checkpoint_path: str = _CHECKPOINT_PATH
    eval_shots: int = 8
    distance: int = 3
    rounds: int = 3
    seed: int = 0
    threshold: float = 0.5
    explicit_checkpoint_eval_prep_approval: bool = False

    def __post_init__(self) -> None:
        validate_persistent_checkpoint_eval_prep_request(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = Path(value)
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def validate_persistent_checkpoint_eval_prep_request(
    request: PersistentCheckpointEvalPrepRequest,
) -> None:
    """Validate B52 request caps before checkpoint loading."""

    if request.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path must be the B51 bounded checkpoint path")
    _validate_relative_path(request.checkpoint_path, "checkpoint_path")
    if Path(request.checkpoint_path).suffix != ".pt":
        raise ValueError("checkpoint extension must be .pt")
    if request.explicit_checkpoint_eval_prep_approval is not True:
        raise ValueError("explicit checkpoint eval prep approval is required")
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


def _make_fresh_model(request: PersistentCheckpointEvalPrepRequest):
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


def run_persistent_checkpoint_eval_prep(
    request: PersistentCheckpointEvalPrepRequest,
) -> dict:
    """Load the approved B51 checkpoint and run bounded evaluation prep."""

    validate_persistent_checkpoint_eval_prep_request(request)
    checkpoint_path = Path(request.checkpoint_path)
    if not checkpoint_path.exists():
        raise FileNotFoundError(
            "B51 checkpoint artifact is required; run "
            "scripts/smoke/bounded_persistent_checkpoint_smoke.py first"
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
        "result_language_scope": _RESULT_LANGUAGE_SCOPE,
        "evaluation_scope": _EVALUATION_SCOPE,
    }


__all__ = [
    "PersistentCheckpointEvalPrepRequest",
    "run_persistent_checkpoint_eval_prep",
    "validate_persistent_checkpoint_eval_prep_request",
]
