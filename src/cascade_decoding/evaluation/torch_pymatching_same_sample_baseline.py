"""Optional same-sample model and PyMatching count metadata helper."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pymatching
import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.adapters.torch_prediction import (
    TorchThresholdPredictionConfig,
    torch_logits_to_pred_obs,
)
from cascade_decoding.checkpoints.torch_io import load_checkpoint_payload
from cascade_decoding.data.stim_generator import (
    make_rotated_memory_circuit,
    sample_dets_and_obs,
)
from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


_CHECKPOINT_PATH = "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
_ARTIFACT_POLICY = "read_existing_untracked_checkpoint_only"
_CHECKPOINT_SCOPE = "bounded_controlled_training_checkpoint"
_EVALUATION_SCOPE = "bounded_same_sample_pymatching_baseline_smoke_only"
_RESULT_LANGUAGE_SCOPE = "no_claim"
_TASK = "surface_code:rotated_memory_x"
_MEMORY_BASIS = "X_MEMORY"
_NOISE = {
    "after_clifford_depolarization": 0.001,
    "after_reset_flip_probability": 0.001,
    "before_measure_flip_probability": 0.001,
    "before_round_data_depolarization": 0.001,
}


@dataclass(frozen=True)
class BoundedSameSamplePyMatchingBaselineRequest:
    """Request for bounded same-sample count metadata."""

    checkpoint_path: str = _CHECKPOINT_PATH
    explicit_same_sample_baseline_approval: bool = False
    task: str = _TASK
    memory_basis: str = _MEMORY_BASIS
    distance: int = 3
    rounds: int = 3
    shots: int = 8
    seed: int = 0
    threshold: float = 0.5

    def __post_init__(self) -> None:
        validate_bounded_same_sample_pymatching_baseline_request(self)


def _has_path_traversal(value: str) -> bool:
    return any(part in ("", ".", "..") for part in value.replace("\\", "/").split("/"))


def _validate_relative_path(value: str, field_name: str) -> None:
    path = Path(value)
    if path.is_absolute():
        raise ValueError(f"{field_name} must be relative")
    if _has_path_traversal(value):
        raise ValueError(f"{field_name} must not contain traversal")


def validate_bounded_same_sample_pymatching_baseline_request(
    request: BoundedSameSamplePyMatchingBaselineRequest,
) -> None:
    """Validate B56 request caps before checkpoint or sample work."""

    if request.checkpoint_path != _CHECKPOINT_PATH:
        raise ValueError("checkpoint_path must be the B54 bounded checkpoint path")
    _validate_relative_path(request.checkpoint_path, "checkpoint_path")
    if Path(request.checkpoint_path).suffix != ".pt":
        raise ValueError("checkpoint extension must be .pt")
    if request.explicit_same_sample_baseline_approval is not True:
        raise ValueError("explicit same-sample baseline approval is required")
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


def _make_model_and_inputs(request: BoundedSameSamplePyMatchingBaselineRequest):
    sample = sample_dets_and_obs(
        task=request.task,
        distance=request.distance,
        rounds=request.rounds,
        shots=request.shots,
        seed=request.seed,
        **_NOISE,
    )
    circuit = make_rotated_memory_circuit(
        task=request.task,
        distance=request.distance,
        rounds=request.rounds,
        **_NOISE,
    )
    geometry = make_rotated_surface_code_geometry(
        distance=request.distance,
        rounds=request.rounds,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=_detector_lattice_coords(circuit),
    )
    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )
    return circuit, supervised, model


def _normalize_pred_obs(value, *, shots: int, num_obs: int):
    shape = getattr(value, "shape", None)
    if shape == (shots,) and num_obs == 1:
        value = value.reshape((shots, 1))
    if value.shape != (shots, num_obs):
        raise ValueError("prediction shape must match observable shape")
    return torch.as_tensor(value, dtype=torch.bool)


def _count_sample_failures(pred_obs: torch.Tensor, gt_obs: torch.Tensor) -> tuple[int, int]:
    if pred_obs.shape != gt_obs.shape:
        raise ValueError("pred_obs and gt_obs shapes must match")
    sample_failures = (pred_obs != gt_obs).any(dim=1)
    num_failures = int(sample_failures.sum().item())
    num_samples = int(gt_obs.shape[0])
    return num_failures, num_samples - num_failures


def run_bounded_same_sample_pymatching_baseline(
    request: BoundedSameSamplePyMatchingBaselineRequest,
) -> dict:
    """Run bounded same-sample count metadata for model and PyMatching paths."""

    validate_bounded_same_sample_pymatching_baseline_request(request)
    checkpoint_path = Path(request.checkpoint_path)
    if not checkpoint_path.exists():
        raise FileNotFoundError(
            "B54 checkpoint artifact is required; run "
            "scripts/smoke/bounded_controlled_training_smoke.py first"
        )

    circuit, supervised, model = _make_model_and_inputs(request)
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
    model_failures, model_matches = _count_sample_failures(model_pred_obs, gt_obs)

    dem = circuit.detector_error_model(decompose_errors=True)
    matching = pymatching.Matching.from_detector_error_model(dem)
    matching_pred_obs = matching.decode_batch(supervised.detector_bits)
    pymatching_pred_obs = _normalize_pred_obs(
        matching_pred_obs,
        shots=request.shots,
        num_obs=gt_obs.shape[1],
    )
    pymatching_failures, pymatching_matches = _count_sample_failures(
        pymatching_pred_obs,
        gt_obs,
    )
    prediction_disagreement_count = int(
        (model_pred_obs != pymatching_pred_obs).any(dim=1).sum().item()
    )

    return {
        "checkpoint_path": request.checkpoint_path,
        "checkpoint_exists": checkpoint_path.exists(),
        "num_samples": int(gt_obs.shape[0]),
        "model_num_failures": model_failures,
        "model_num_matches": model_matches,
        "pymatching_num_failures": pymatching_failures,
        "pymatching_num_matches": pymatching_matches,
        "paired_sample_count": int(gt_obs.shape[0]),
        "prediction_disagreement_count": prediction_disagreement_count,
        "artifact_policy": _ARTIFACT_POLICY,
        "checkpoint_scope": _CHECKPOINT_SCOPE,
        "evaluation_scope": _EVALUATION_SCOPE,
        "result_language_scope": _RESULT_LANGUAGE_SCOPE,
    }


__all__ = [
    "BoundedSameSamplePyMatchingBaselineRequest",
    "run_bounded_same_sample_pymatching_baseline",
    "validate_bounded_same_sample_pymatching_baseline_request",
]
