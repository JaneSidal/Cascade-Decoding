"""Optional bounded controlled training execution smoke helper."""

from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path

import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.checkpoints.schema import (
    make_minimal_checkpoint_payload,
    validate_checkpoint_payload,
)
from cascade_decoding.checkpoints.torch_io import (
    load_checkpoint_payload,
    save_checkpoint_payload,
)
from cascade_decoding.data.stim_generator import (
    make_rotated_memory_circuit,
    sample_dets_and_obs,
)
from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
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
from cascade_decoding.training.real_training_approval import (
    build_real_training_approval_plan,
    make_bounded_controlled_candidate_config,
)
from cascade_decoding.training.torch_step import torch_train_step


_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_ARTIFACT_POLICY = "untracked_not_for_commit"
_TRAINING_SCOPE = "bounded_controlled_smoke_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_NOISE = {
    "after_clifford_depolarization": 0.001,
    "after_reset_flip_probability": 0.001,
    "before_measure_flip_probability": 0.001,
    "before_round_data_depolarization": 0.001,
}


@dataclass(frozen=True)
class BoundedControlledTrainingRequest:
    """Request for one explicitly approved bounded controlled training smoke."""

    checkpoint_path: str = _CHECKPOINT_PATH
    explicit_bounded_training_execution_approval: bool = False
    explicit_persistent_checkpoint_write_approval: bool = False
    distance: int = 3
    rounds: int = 3
    train_shots: int = 8
    eval_shots: int = 8
    max_train_steps: int = 2
    seed: int = 0
    threshold: float = 0.5
    learning_rate: float = 1.0e-3

    def __post_init__(self) -> None:
        validate_bounded_controlled_training_request(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = Path(value)
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def validate_bounded_controlled_training_request(
    request: BoundedControlledTrainingRequest,
) -> None:
    """Validate B54 caps and approvals before filesystem access."""

    if request.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path must be the B54 bounded checkpoint path")
    _validate_relative_path(request.checkpoint_path, "checkpoint_path")
    if Path(request.checkpoint_path).suffix != ".pt":
        raise ValueError("checkpoint extension must be .pt")
    if request.explicit_bounded_training_execution_approval is not True:
        raise ValueError("explicit bounded training execution approval is required")
    if request.explicit_persistent_checkpoint_write_approval is not True:
        raise ValueError("explicit persistent checkpoint write approval is required")
    if request.distance != 3:
        raise ValueError("distance must be 3")
    if request.rounds != 3:
        raise ValueError("rounds must be 3")
    if request.train_shots < 1 or request.train_shots > 8:
        raise ValueError("train_shots must be in [1, 8]")
    if request.eval_shots < 1 or request.eval_shots > 8:
        raise ValueError("eval_shots must be in [1, 8]")
    if request.max_train_steps < 1 or request.max_train_steps > 2:
        raise ValueError("max_train_steps must be in [1, 2]")
    if request.seed != 0:
        raise ValueError("seed must be 0")
    if request.threshold != 0.5:
        raise ValueError("threshold must be 0.5")
    if not math.isfinite(request.learning_rate) or request.learning_rate <= 0.0:
        raise ValueError("learning_rate must be finite and > 0")
    if request.learning_rate > 1.0e-3:
        raise ValueError("learning_rate must be <= 1.0e-3")


def _validate_b53_bounded_candidate_metadata(
    request: BoundedControlledTrainingRequest,
) -> None:
    plan = build_real_training_approval_plan(make_bounded_controlled_candidate_config())
    if plan.training_scope != "bounded_controlled_candidate":
        raise ValueError("B53 plan must be bounded_controlled_candidate")
    if plan.real_training_allowed is not False:
        raise ValueError("B53 real training gate must remain closed")
    if plan.bounded_controlled_training_allowed is not False:
        raise ValueError("B53 bounded controlled gate must remain closed")
    if plan.checkpoint_write_allowed is not False:
        raise ValueError("B53 checkpoint write gate must remain closed")
    if plan.result_artifact_write_allowed is not False:
        raise ValueError("B53 result artifact gate must remain closed")
    if plan.benchmark_execution_allowed is not False:
        raise ValueError("B53 benchmark execution gate must remain closed")
    if plan.pymatching_comparison_allowed is not False:
        raise ValueError("B53 PyMatching gate must remain closed")
    if plan.timing_allowed is not False:
        raise ValueError("B53 timing gate must remain closed")
    if plan.claim_language_scope != _RESULT_LANGUAGE_SCOPE:
        raise ValueError("B53 claim language scope must remain no_claim")
    if plan.planned_checkpoint_path != request.checkpoint_path:
        raise ValueError("B53 planned checkpoint path must match B54 request")
    if plan.distance != request.distance or plan.rounds != request.rounds:
        raise ValueError("B53 geometry caps must match B54 request")
    if plan.max_train_steps < request.max_train_steps:
        raise ValueError("B54 max_train_steps must not exceed B53 metadata")
    if plan.max_train_shots < request.train_shots:
        raise ValueError("B54 train_shots must not exceed B53 metadata")
    if plan.max_eval_shots < request.eval_shots:
        raise ValueError("B54 eval_shots must not exceed B53 metadata")
    if plan.seed != request.seed or plan.threshold != request.threshold:
        raise ValueError("B53 seed/threshold caps must match B54 request")
    if not plan.required_future_gates:
        raise ValueError("B53 future gates metadata must be non-empty")
    if not plan.blocked_reasons:
        raise ValueError("B53 blocked reasons metadata must be non-empty")


def _make_model_and_geometry(request: BoundedControlledTrainingRequest):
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
    return geometry, model_config, model


def _make_train_tensors(request: BoundedControlledTrainingRequest, geometry):
    sample = sample_dets_and_obs(
        task=_TASK,
        distance=request.distance,
        rounds=request.rounds,
        shots=request.train_shots,
        seed=request.seed,
        **_NOISE,
    )
    circuit = make_rotated_memory_circuit(
        task=_TASK,
        distance=request.distance,
        rounds=request.rounds,
        **_NOISE,
    )
    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=_detector_lattice_coords(circuit),
    )
    detector_lattice = torch.as_tensor(supervised.detector_lattice, dtype=torch.float32)
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.float32)
    return detector_lattice, gt_obs


def _run_bounded_updates(
    request: BoundedControlledTrainingRequest,
    model,
    detector_lattice,
    gt_obs,
) -> int:
    criterion = torch.nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=request.learning_rate)
    finite_loss_count = 0
    for _ in range(request.max_train_steps):
        model.train()
        step = torch_train_step(
            model,
            detector_lattice,
            gt_obs,
            optimizer,
            criterion,
            check_finite=True,
        )
        if not math.isfinite(step.loss):
            raise FloatingPointError("loss must be finite")
        finite_loss_count += 1
    return finite_loss_count


def _make_checkpoint_payload(request, geometry, model_config, model):
    payload = make_minimal_checkpoint_payload(
        git_commit="smoke",
        model_class="TorchCascadeSurface",
        model_config={
            "hidden_dim": model_config.hidden_dim,
            "num_conv_layers": model_config.num_conv_layers,
            "conv_kernel_size": model_config.conv_kernel_size,
            "temporal_aggregation": model_config.temporal_aggregation,
        },
        model_state_dict=model.state_dict(),
        training_config={
            "max_train_steps": request.max_train_steps,
            "train_shots": request.train_shots,
            "training_scope": _TRAINING_SCOPE,
        },
        geometry_config={
            "distance": geometry.distance,
            "rounds": geometry.rounds,
            "memory_basis": geometry.memory_basis.value,
            "detector_lattice_shape": geometry.detector_lattice_shape,
            "num_obs": geometry.num_obs,
        },
        data_config={
            "sample_source": "bounded_controlled_training_smoke",
            "eval_shots": request.eval_shots,
        },
        task_config={"task": _TASK, "memory_basis": _MEMORY_BASIS},
        threshold_config={"threshold": request.threshold},
        dependency_versions={"torch": str(torch.__version__)},
        random_seed_info={"torch_manual_seed": request.seed},
        notes="bounded controlled training smoke checkpoint only",
    )
    validate_checkpoint_payload(payload)
    return payload


def _load_fresh_model(checkpoint_path: Path, geometry, model_config):
    payload = load_checkpoint_payload(checkpoint_path)
    validate_checkpoint_payload(payload)
    fresh_model = TorchCascadeSurface(geometry=geometry, config=model_config)
    fresh_model.load_state_dict(payload["model_state_dict"], strict=True)
    return fresh_model


def run_bounded_controlled_training(
    request: BoundedControlledTrainingRequest,
) -> dict:
    """Run one explicitly approved bounded controlled training smoke."""

    validate_bounded_controlled_training_request(request)
    _validate_b53_bounded_candidate_metadata(request)
    checkpoint_path = Path(request.checkpoint_path)
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)

    torch.manual_seed(request.seed)
    geometry, model_config, model = _make_model_and_geometry(request)
    detector_lattice, gt_obs = _make_train_tensors(request, geometry)
    finite_loss_count = _run_bounded_updates(request, model, detector_lattice, gt_obs)
    if finite_loss_count != request.max_train_steps:
        raise RuntimeError("all bounded update losses must be finite")

    payload = _make_checkpoint_payload(request, geometry, model_config, model)
    save_checkpoint_payload(payload, checkpoint_path)
    if not checkpoint_path.exists():
        raise RuntimeError("B54 checkpoint artifact was not created")

    loaded_model = _load_fresh_model(checkpoint_path, geometry, model_config)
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
    evaluation = run_bounded_small_evaluation_with_model(loaded_model, eval_config)
    validate_bounded_evaluation_result(evaluation)
    return {
        "checkpoint_path": str(checkpoint_path),
        "checkpoint_exists": checkpoint_path.exists(),
        "num_samples": evaluation.counts.num_samples,
        "num_failures": evaluation.counts.num_failures,
        "num_matches": evaluation.counts.num_matches,
        "max_train_steps": request.max_train_steps,
        "train_shots": request.train_shots,
        "eval_shots": request.eval_shots,
        "artifact_policy": _ARTIFACT_POLICY,
        "training_scope": _TRAINING_SCOPE,
        "result_language_scope": _RESULT_LANGUAGE_SCOPE,
    }


__all__ = [
    "BoundedControlledTrainingRequest",
    "run_bounded_controlled_training",
    "validate_bounded_controlled_training_request",
]
