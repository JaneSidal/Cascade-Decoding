"""Optional bounded persistent checkpoint handoff smoke helper."""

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
from cascade_decoding.training.torch_step import torch_train_step


_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_ARTIFACT_ROOT = "artifacts/checkpoints"
_CHECKPOINT_FILENAME = "checkpoint_bounded_smoke_handoff.pt"
_ARTIFACT_POLICY = "untracked_not_for_commit"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_NOISE = {
    "after_clifford_depolarization": 0.001,
    "after_reset_flip_probability": 0.001,
    "before_measure_flip_probability": 0.001,
    "before_round_data_depolarization": 0.001,
}


@dataclass(frozen=True)
class BoundedPersistentCheckpointRequest:
    """Request for one bounded persistent checkpoint smoke handoff."""

    artifact_root: str = _ARTIFACT_ROOT
    checkpoint_filename: str = _CHECKPOINT_FILENAME
    explicit_persistent_checkpoint_approval: bool = False
    max_train_steps: int = 2
    train_shots: int = 8
    eval_shots: int = 8
    distance: int = 3
    rounds: int = 3
    seed: int = 0
    threshold: float = 0.5

    def __post_init__(self) -> None:
        validate_bounded_persistent_checkpoint_request(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = Path(value)
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def validate_bounded_persistent_checkpoint_request(
    request: BoundedPersistentCheckpointRequest,
) -> None:
    """Validate B51 caps before any filesystem touch."""

    if request.artifact_root != _ARTIFACT_ROOT:
        raise ValueError("artifact_root must be artifacts/checkpoints")
    if request.checkpoint_filename != _CHECKPOINT_FILENAME:
        raise ValueError("checkpoint_filename must be checkpoint_bounded_smoke_handoff.pt")
    _validate_relative_path(request.artifact_root, "artifact_root")
    _validate_relative_path(request.checkpoint_filename, "checkpoint_filename")
    if Path(request.checkpoint_filename).suffix != ".pt":
        raise ValueError("checkpoint extension must be .pt")
    if request.explicit_persistent_checkpoint_approval is not True:
        raise ValueError("explicit persistent checkpoint approval is required")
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


def _checkpoint_path(request: BoundedPersistentCheckpointRequest) -> Path:
    return Path(request.artifact_root) / request.checkpoint_filename


def _make_model_and_geometry(request: BoundedPersistentCheckpointRequest):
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


def _make_train_tensors(request: BoundedPersistentCheckpointRequest, geometry):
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


def _run_bounded_updates(request, model, detector_lattice, gt_obs) -> int:
    criterion = torch.nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=1.0e-3)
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
            "smoke_only": True,
        },
        geometry_config={
            "distance": geometry.distance,
            "rounds": geometry.rounds,
            "memory_basis": geometry.memory_basis.value,
            "detector_lattice_shape": geometry.detector_lattice_shape,
            "num_obs": geometry.num_obs,
        },
        data_config={
            "sample_source": "bounded_persistent_smoke",
            "eval_shots": request.eval_shots,
        },
        task_config={"task": _TASK, "memory_basis": _MEMORY_BASIS},
        threshold_config={"threshold": request.threshold},
        dependency_versions={"torch": str(torch.__version__)},
        random_seed_info={"torch_manual_seed": request.seed},
        notes="bounded persistent smoke checkpoint only",
    )
    validate_checkpoint_payload(payload)
    return payload


def _load_fresh_model(checkpoint_path: Path, geometry, model_config):
    loaded = load_checkpoint_payload(checkpoint_path)
    validate_checkpoint_payload(loaded)
    fresh_model = TorchCascadeSurface(geometry=geometry, config=model_config)
    fresh_model.load_state_dict(loaded["model_state_dict"], strict=True)
    return fresh_model


def run_bounded_persistent_checkpoint_handoff(
    request: BoundedPersistentCheckpointRequest,
) -> dict:
    """Create one explicitly approved bounded smoke checkpoint artifact."""

    validate_bounded_persistent_checkpoint_request(request)
    checkpoint_path = _checkpoint_path(request)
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
        raise RuntimeError("checkpoint artifact was not created")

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
        "artifact_policy": _ARTIFACT_POLICY,
        "result_language_scope": _RESULT_LANGUAGE_SCOPE,
    }


__all__ = [
    "BoundedPersistentCheckpointRequest",
    "run_bounded_persistent_checkpoint_handoff",
    "validate_bounded_persistent_checkpoint_request",
]
