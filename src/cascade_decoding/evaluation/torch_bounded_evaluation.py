"""Optional Torch bounded evaluation runner for smoke validation."""

from __future__ import annotations

from dataclasses import dataclass
import math

import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.adapters.torch_prediction import (
    TorchThresholdPredictionConfig,
    torch_logits_to_pred_obs,
)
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
class BoundedEvaluationConfig:
    """Configuration for one bounded small evaluation smoke run."""

    task: str
    memory_basis: str
    distance: int
    rounds: int
    shots: int
    seed: int
    threshold: float = 0.5
    max_shots: int = 16
    execution_kind: str = "bounded_small_evaluation"
    result_language_scope: str = "no_claim"
    timing_enabled: bool = False
    artifacts_enabled: bool = False
    pymatching_enabled: bool = False
    statistical_interval_enabled: bool = False
    claim_enabled: bool = False

    def __post_init__(self) -> None:
        validate_bounded_evaluation_config(self)


@dataclass(frozen=True)
class BoundedEvaluationCounts:
    """Sample-level match/failure counts for smoke validation."""

    num_samples: int
    num_failures: int
    num_matches: int

    def __post_init__(self) -> None:
        validate_bounded_evaluation_counts(self)


@dataclass(frozen=True)
class BoundedEvaluationResult:
    """Structured output for a bounded small evaluation smoke run."""

    config: BoundedEvaluationConfig
    counts: BoundedEvaluationCounts
    logits_shape: tuple[int, ...]
    prediction_shape: tuple[int, ...]
    gt_obs_shape: tuple[int, ...]
    detector_lattice_shape: tuple[int, ...]
    result_kind: str = "bounded_small_evaluation_smoke"
    result_language_scope: str = "no_claim"
    timing_performed: bool = False
    artifacts_written: bool = False
    pymatching_performed: bool = False
    statistical_interval_computed: bool = False
    claim_enabled: bool = False

    def __post_init__(self) -> None:
        validate_bounded_evaluation_result(self)


def validate_bounded_evaluation_config(config: BoundedEvaluationConfig) -> None:
    """Validate bounded evaluation config and closed safety gates."""

    if config.task not in _ALLOWED_TASKS:
        raise ValueError("task must be a supported rotated memory task")
    if config.memory_basis not in _ALLOWED_MEMORY_BASES:
        raise ValueError("memory_basis must be X_MEMORY or Z_MEMORY")
    if config.distance < 3:
        raise ValueError("distance must be >= 3")
    if config.rounds < 1:
        raise ValueError("rounds must be >= 1")
    if config.shots < 1:
        raise ValueError("shots must be >= 1")
    if config.max_shots < 1:
        raise ValueError("max_shots must be >= 1")
    if config.shots > config.max_shots:
        raise ValueError("shots must be <= max_shots")
    if config.seed < 0:
        raise ValueError("seed must be >= 0")
    if not math.isfinite(config.threshold):
        raise ValueError("threshold must be finite")
    if config.threshold < 0.0 or config.threshold > 1.0:
        raise ValueError("threshold must be in [0.0, 1.0]")
    if config.execution_kind != "bounded_small_evaluation":
        raise ValueError("execution_kind must be bounded_small_evaluation")
    if config.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")
    if config.timing_enabled is not False:
        raise ValueError("timing_enabled must remain False")
    if config.artifacts_enabled is not False:
        raise ValueError("artifacts_enabled must remain False")
    if config.pymatching_enabled is not False:
        raise ValueError("pymatching_enabled must remain False")
    if config.statistical_interval_enabled is not False:
        raise ValueError("statistical_interval_enabled must remain False")
    if config.claim_enabled is not False:
        raise ValueError("claim_enabled must remain False")


def validate_bounded_evaluation_counts(counts: BoundedEvaluationCounts) -> None:
    """Validate sample-level integer counts."""

    if counts.num_samples < 1:
        raise ValueError("num_samples must be >= 1")
    if counts.num_failures < 0:
        raise ValueError("num_failures must be >= 0")
    if counts.num_matches < 0:
        raise ValueError("num_matches must be >= 0")
    if counts.num_failures + counts.num_matches != counts.num_samples:
        raise ValueError("num_failures + num_matches must equal num_samples")


def validate_bounded_evaluation_result(result: BoundedEvaluationResult) -> None:
    """Validate bounded evaluation result shape metadata and closed gates."""

    validate_bounded_evaluation_config(result.config)
    validate_bounded_evaluation_counts(result.counts)
    if result.result_kind != "bounded_small_evaluation_smoke":
        raise ValueError("result_kind must be bounded_small_evaluation_smoke")
    if result.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")
    if result.timing_performed is not False:
        raise ValueError("timing_performed must remain False")
    if result.artifacts_written is not False:
        raise ValueError("artifacts_written must remain False")
    if result.pymatching_performed is not False:
        raise ValueError("pymatching_performed must remain False")
    if result.statistical_interval_computed is not False:
        raise ValueError("statistical_interval_computed must remain False")
    if result.claim_enabled is not False:
        raise ValueError("claim_enabled must remain False")
    if len(result.logits_shape) < 1 or result.logits_shape[0] != result.config.shots:
        raise ValueError("logits_shape batch dimension must equal shots")
    if result.prediction_shape != result.gt_obs_shape:
        raise ValueError("prediction_shape must equal gt_obs_shape")
    if len(result.gt_obs_shape) < 1 or result.gt_obs_shape[0] != result.config.shots:
        raise ValueError("gt_obs_shape batch dimension must equal shots")
    if (
        len(result.detector_lattice_shape) < 1
        or result.detector_lattice_shape[0] != result.config.shots
    ):
        raise ValueError("detector_lattice_shape batch dimension must equal shots")


def make_tiny_bounded_evaluation_config() -> BoundedEvaluationConfig:
    """Create the tiny bounded small evaluation smoke config."""

    return BoundedEvaluationConfig(
        task="surface_code:rotated_memory_x",
        memory_basis="X_MEMORY",
        distance=3,
        rounds=3,
        shots=8,
        seed=0,
        threshold=0.5,
        max_shots=16,
        execution_kind="bounded_small_evaluation",
        result_language_scope="no_claim",
        timing_enabled=False,
        artifacts_enabled=False,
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


def run_bounded_small_evaluation(
    config: BoundedEvaluationConfig,
) -> BoundedEvaluationResult:
    """Run one bounded optional Torch evaluation smoke path."""

    validate_bounded_evaluation_config(config)
    sample = sample_dets_and_obs(
        task=config.task,
        distance=config.distance,
        rounds=config.rounds,
        shots=config.shots,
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
    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )
    return _run_bounded_small_evaluation_with_model_and_inputs(
        model=model,
        config=config,
        sample=sample,
        circuit=circuit,
        geometry=geometry,
    )


def run_bounded_small_evaluation_with_model(
    model,
    config: BoundedEvaluationConfig,
) -> BoundedEvaluationResult:
    """Run one bounded optional evaluation path with an existing model."""

    validate_bounded_evaluation_config(config)
    sample = sample_dets_and_obs(
        task=config.task,
        distance=config.distance,
        rounds=config.rounds,
        shots=config.shots,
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
    return _run_bounded_small_evaluation_with_model_and_inputs(
        model=model,
        config=config,
        sample=sample,
        circuit=circuit,
        geometry=geometry,
    )


def _run_bounded_small_evaluation_with_model_and_inputs(
    *,
    model,
    config: BoundedEvaluationConfig,
    sample,
    circuit,
    geometry,
) -> BoundedEvaluationResult:
    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=_detector_lattice_coords(circuit),
    )

    detector_lattice = torch.as_tensor(
        supervised.detector_lattice,
        dtype=torch.float32,
    )
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.bool)

    model.eval()

    with torch.no_grad():
        logits = model(detector_lattice)
    pred_obs = torch_logits_to_pred_obs(
        logits=logits,
        config=TorchThresholdPredictionConfig(threshold=config.threshold),
    )

    sample_failures = (pred_obs != gt_obs).any(dim=1)
    num_failures = int(sample_failures.sum().item())
    num_samples = int(gt_obs.shape[0])
    counts = BoundedEvaluationCounts(
        num_samples=num_samples,
        num_failures=num_failures,
        num_matches=num_samples - num_failures,
    )
    result = BoundedEvaluationResult(
        config=config,
        counts=counts,
        logits_shape=tuple(logits.shape),
        prediction_shape=tuple(pred_obs.shape),
        gt_obs_shape=tuple(gt_obs.shape),
        detector_lattice_shape=tuple(detector_lattice.shape),
        result_kind="bounded_small_evaluation_smoke",
        result_language_scope="no_claim",
        timing_performed=False,
        artifacts_written=False,
        pymatching_performed=False,
        statistical_interval_computed=False,
        claim_enabled=False,
    )
    validate_bounded_evaluation_result(result)
    return result


__all__ = [
    "BoundedEvaluationConfig",
    "BoundedEvaluationCounts",
    "BoundedEvaluationResult",
    "make_tiny_bounded_evaluation_config",
    "run_bounded_small_evaluation",
    "run_bounded_small_evaluation_with_model",
    "validate_bounded_evaluation_config",
    "validate_bounded_evaluation_counts",
    "validate_bounded_evaluation_result",
]
