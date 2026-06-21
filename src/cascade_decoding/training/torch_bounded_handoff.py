"""Optional Torch bounded train/eval handoff smoke runner."""

from __future__ import annotations

from dataclasses import dataclass
import math

import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.data.stim_generator import (
    make_rotated_memory_circuit,
    sample_dets_and_obs,
)
from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
from cascade_decoding.evaluation.torch_bounded_evaluation import (
    BoundedEvaluationConfig,
    run_bounded_small_evaluation_with_model,
)
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)
from cascade_decoding.training.torch_step import torch_train_step


_ALLOWED_TASKS = (
    "surface_code:rotated_memory_x",
    "surface_code:rotated_memory_z",
)
_ALLOWED_MEMORY_BASES = ("X_MEMORY", "Z_MEMORY")
_NOISE = {
    "after_clifford_depolarization": 0.001,
    "after_reset_flip_probability": 0.001,
    "before_measure_flip_probability": 0.001,
    "before_round_data_depolarization": 0.001,
}


@dataclass(frozen=True)
class BoundedTrainEvalHandoffConfig:
    """Config for one bounded in-memory train/eval handoff smoke."""

    task: str
    memory_basis: str
    distance: int
    rounds: int
    train_shots: int
    eval_shots: int
    seed: int
    threshold: float = 0.5
    max_train_steps: int = 2
    learning_rate: float = 1.0e-3
    execution_kind: str = "bounded_train_eval_handoff"
    result_language_scope: str = "no_claim"
    checkpoint_enabled: bool = False
    artifacts_enabled: bool = False
    timing_enabled: bool = False
    pymatching_enabled: bool = False
    statistical_interval_enabled: bool = False
    claim_enabled: bool = False

    def __post_init__(self) -> None:
        validate_bounded_train_eval_handoff_config(self)


@dataclass(frozen=True)
class BoundedTrainEvalHandoffResult:
    """Structured output for one bounded train/eval handoff smoke."""

    config: BoundedTrainEvalHandoffConfig
    update_steps_run: int
    finite_loss_count: int
    evaluation_num_samples: int
    evaluation_num_failures: int
    evaluation_num_matches: int
    evaluation_prediction_shape: tuple[int, ...]
    evaluation_gt_obs_shape: tuple[int, ...]
    result_kind: str = "bounded_train_eval_handoff_smoke"
    result_language_scope: str = "no_claim"
    checkpoint_written: bool = False
    artifacts_written: bool = False
    timing_performed: bool = False
    pymatching_performed: bool = False
    statistical_interval_computed: bool = False
    claim_enabled: bool = False

    def __post_init__(self) -> None:
        validate_bounded_train_eval_handoff_result(self)


def validate_bounded_train_eval_handoff_config(
    config: BoundedTrainEvalHandoffConfig,
) -> None:
    """Validate handoff config and closed safety gates."""

    if config.task not in _ALLOWED_TASKS:
        raise ValueError("task must be a supported rotated memory task")
    if config.memory_basis not in _ALLOWED_MEMORY_BASES:
        raise ValueError("memory_basis must be X_MEMORY or Z_MEMORY")
    if config.distance < 3:
        raise ValueError("distance must be >= 3")
    if config.rounds < 1:
        raise ValueError("rounds must be >= 1")
    if config.train_shots < 1:
        raise ValueError("train_shots must be >= 1")
    if config.eval_shots < 1:
        raise ValueError("eval_shots must be >= 1")
    if config.train_shots > 16:
        raise ValueError("train_shots must be <= 16")
    if config.eval_shots > 16:
        raise ValueError("eval_shots must be <= 16")
    if config.seed < 0:
        raise ValueError("seed must be >= 0")
    if not math.isfinite(config.threshold):
        raise ValueError("threshold must be finite")
    if config.threshold < 0.0 or config.threshold > 1.0:
        raise ValueError("threshold must be in [0.0, 1.0]")
    if config.max_train_steps < 1:
        raise ValueError("max_train_steps must be >= 1")
    if config.max_train_steps > 2:
        raise ValueError("max_train_steps must be <= 2")
    if not math.isfinite(config.learning_rate) or config.learning_rate <= 0.0:
        raise ValueError("learning_rate must be finite and > 0")
    if config.execution_kind != "bounded_train_eval_handoff":
        raise ValueError("execution_kind must be bounded_train_eval_handoff")
    if config.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")
    if config.checkpoint_enabled is not False:
        raise ValueError("checkpoint_enabled must remain False")
    if config.artifacts_enabled is not False:
        raise ValueError("artifacts_enabled must remain False")
    if config.timing_enabled is not False:
        raise ValueError("timing_enabled must remain False")
    if config.pymatching_enabled is not False:
        raise ValueError("pymatching_enabled must remain False")
    if config.statistical_interval_enabled is not False:
        raise ValueError("statistical_interval_enabled must remain False")
    if config.claim_enabled is not False:
        raise ValueError("claim_enabled must remain False")


def validate_bounded_train_eval_handoff_result(
    result: BoundedTrainEvalHandoffResult,
) -> None:
    """Validate handoff result and closed safety gates."""

    validate_bounded_train_eval_handoff_config(result.config)
    if result.update_steps_run < 1:
        raise ValueError("update_steps_run must be >= 1")
    if result.update_steps_run > result.config.max_train_steps:
        raise ValueError("update_steps_run must be <= max_train_steps")
    if result.finite_loss_count != result.update_steps_run:
        raise ValueError("finite_loss_count must equal update_steps_run")
    if result.evaluation_num_samples != result.config.eval_shots:
        raise ValueError("evaluation_num_samples must equal eval_shots")
    if result.evaluation_num_failures < 0:
        raise ValueError("evaluation_num_failures must be >= 0")
    if result.evaluation_num_matches < 0:
        raise ValueError("evaluation_num_matches must be >= 0")
    if (
        result.evaluation_num_failures + result.evaluation_num_matches
        != result.evaluation_num_samples
    ):
        raise ValueError("evaluation counts must sum to evaluation_num_samples")
    if result.evaluation_prediction_shape != result.evaluation_gt_obs_shape:
        raise ValueError("evaluation_prediction_shape must equal evaluation_gt_obs_shape")
    if (
        len(result.evaluation_gt_obs_shape) < 1
        or result.evaluation_gt_obs_shape[0] != result.config.eval_shots
    ):
        raise ValueError("evaluation_gt_obs_shape batch dimension must equal eval_shots")
    if result.result_kind != "bounded_train_eval_handoff_smoke":
        raise ValueError("result_kind must be bounded_train_eval_handoff_smoke")
    if result.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")
    if result.checkpoint_written is not False:
        raise ValueError("checkpoint_written must remain False")
    if result.artifacts_written is not False:
        raise ValueError("artifacts_written must remain False")
    if result.timing_performed is not False:
        raise ValueError("timing_performed must remain False")
    if result.pymatching_performed is not False:
        raise ValueError("pymatching_performed must remain False")
    if result.statistical_interval_computed is not False:
        raise ValueError("statistical_interval_computed must remain False")
    if result.claim_enabled is not False:
        raise ValueError("claim_enabled must remain False")


def make_tiny_bounded_train_eval_handoff_config() -> BoundedTrainEvalHandoffConfig:
    """Create the tiny bounded train/eval handoff config."""

    return BoundedTrainEvalHandoffConfig(
        task="surface_code:rotated_memory_x",
        memory_basis="X_MEMORY",
        distance=3,
        rounds=3,
        train_shots=8,
        eval_shots=8,
        seed=0,
        threshold=0.5,
        max_train_steps=2,
        learning_rate=1.0e-3,
        execution_kind="bounded_train_eval_handoff",
        result_language_scope="no_claim",
        checkpoint_enabled=False,
        artifacts_enabled=False,
        timing_enabled=False,
        pymatching_enabled=False,
        statistical_interval_enabled=False,
        claim_enabled=False,
    )


def _memory_basis_from_string(memory_basis: str) -> MemoryBasis:
    if memory_basis == "X_MEMORY":
        return MemoryBasis.X_MEMORY
    if memory_basis == "Z_MEMORY":
        return MemoryBasis.Z_MEMORY
    raise ValueError("memory_basis must be X_MEMORY or Z_MEMORY")


def _make_train_batch(config: BoundedTrainEvalHandoffConfig):
    sample = sample_dets_and_obs(
        task=config.task,
        distance=config.distance,
        rounds=config.rounds,
        shots=config.train_shots,
        seed=config.seed,
        **_NOISE,
    )
    circuit = make_rotated_memory_circuit(
        task=config.task,
        distance=config.distance,
        rounds=config.rounds,
        **_NOISE,
    )
    geometry = make_rotated_surface_code_geometry(
        distance=config.distance,
        rounds=config.rounds,
        memory_basis=_memory_basis_from_string(config.memory_basis),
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
    return geometry, detector_lattice, gt_obs


def run_bounded_train_eval_handoff(
    config: BoundedTrainEvalHandoffConfig,
) -> BoundedTrainEvalHandoffResult:
    """Run a tiny in-memory update path followed by bounded evaluation."""

    validate_bounded_train_eval_handoff_config(config)
    torch.manual_seed(config.seed)
    geometry, detector_lattice, gt_obs = _make_train_batch(config)
    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )
    criterion = torch.nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=config.learning_rate)

    finite_loss_count = 0
    for _ in range(config.max_train_steps):
        model.train()
        step_result = torch_train_step(
            model,
            detector_lattice,
            gt_obs,
            optimizer,
            criterion,
            check_finite=True,
        )
        if not math.isfinite(step_result.loss):
            raise FloatingPointError("loss must be finite")
        finite_loss_count += 1

    eval_config = BoundedEvaluationConfig(
        task=config.task,
        memory_basis=config.memory_basis,
        distance=config.distance,
        rounds=config.rounds,
        shots=config.eval_shots,
        seed=config.seed,
        threshold=config.threshold,
        max_shots=16,
        execution_kind="bounded_small_evaluation",
        result_language_scope="no_claim",
        timing_enabled=False,
        artifacts_enabled=False,
        pymatching_enabled=False,
        statistical_interval_enabled=False,
        claim_enabled=False,
    )
    evaluation = run_bounded_small_evaluation_with_model(model, eval_config)
    result = BoundedTrainEvalHandoffResult(
        config=config,
        update_steps_run=config.max_train_steps,
        finite_loss_count=finite_loss_count,
        evaluation_num_samples=evaluation.counts.num_samples,
        evaluation_num_failures=evaluation.counts.num_failures,
        evaluation_num_matches=evaluation.counts.num_matches,
        evaluation_prediction_shape=evaluation.prediction_shape,
        evaluation_gt_obs_shape=evaluation.gt_obs_shape,
        result_kind="bounded_train_eval_handoff_smoke",
        result_language_scope="no_claim",
        checkpoint_written=False,
        artifacts_written=False,
        timing_performed=False,
        pymatching_performed=False,
        statistical_interval_computed=False,
        claim_enabled=False,
    )
    validate_bounded_train_eval_handoff_result(result)
    return result


__all__ = [
    "BoundedTrainEvalHandoffConfig",
    "BoundedTrainEvalHandoffResult",
    "make_tiny_bounded_train_eval_handoff_config",
    "run_bounded_train_eval_handoff",
    "validate_bounded_train_eval_handoff_config",
    "validate_bounded_train_eval_handoff_result",
]
