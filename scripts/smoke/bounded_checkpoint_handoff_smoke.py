"""Smoke check for tempfile-only bounded checkpoint handoff."""

from pathlib import Path
import math
import tempfile

import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.checkpoints import (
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
from cascade_decoding.training.torch_bounded_handoff import (
    make_tiny_bounded_train_eval_handoff_config,
    validate_bounded_train_eval_handoff_config,
)
from cascade_decoding.training.torch_step import torch_train_step


_NOISE = {
    "after_clifford_depolarization": 0.001,
    "after_reset_flip_probability": 0.001,
    "before_measure_flip_probability": 0.001,
    "before_round_data_depolarization": 0.001,
}


def _make_model_and_config():
    handoff_config = make_tiny_bounded_train_eval_handoff_config()
    validate_bounded_train_eval_handoff_config(handoff_config)
    assert handoff_config.task == "surface_code:rotated_memory_x"
    assert handoff_config.memory_basis == "X_MEMORY"
    assert handoff_config.distance == 3
    assert handoff_config.rounds == 3
    assert handoff_config.train_shots <= 8
    assert handoff_config.eval_shots <= 8
    assert handoff_config.seed == 0
    assert handoff_config.threshold == 0.5
    assert 1 <= handoff_config.max_train_steps <= 2
    assert handoff_config.checkpoint_enabled is False
    assert handoff_config.artifacts_enabled is False
    assert handoff_config.timing_enabled is False
    assert handoff_config.pymatching_enabled is False
    assert handoff_config.statistical_interval_enabled is False
    assert handoff_config.claim_enabled is False

    geometry = make_rotated_surface_code_geometry(
        distance=handoff_config.distance,
        rounds=handoff_config.rounds,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    model_config = TorchCascadeSurfaceConfig(
        hidden_dim=16,
        num_conv_layers=2,
        conv_kernel_size=3,
        temporal_aggregation="last",
    )
    model = TorchCascadeSurface(geometry=geometry, config=model_config)
    return handoff_config, geometry, model_config, model


def _make_train_tensors(config, geometry):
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
    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=_detector_lattice_coords(circuit),
    )
    detector_lattice = torch.as_tensor(supervised.detector_lattice, dtype=torch.float32)
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.float32)
    assert detector_lattice.shape == (
        config.train_shots,
        *geometry.detector_lattice_shape,
    )
    assert gt_obs.shape == (config.train_shots, geometry.num_obs)
    return detector_lattice, gt_obs


def _run_bounded_updates(config, model, detector_lattice, gt_obs) -> list[float]:
    criterion = torch.nn.BCEWithLogitsLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=config.learning_rate)
    losses = []
    for _ in range(config.max_train_steps):
        model.train()
        step = torch_train_step(
            model,
            detector_lattice,
            gt_obs,
            optimizer,
            criterion,
            check_finite=True,
        )
        assert math.isfinite(step.loss)
        assert step.gradients_finite is True
        assert step.parameters_finite is True
        losses.append(step.loss)
    assert 1 <= len(losses) <= 2
    return losses


def _checkpoint_payload(config, geometry, model_config, model):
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
            "execution_kind": config.execution_kind,
            "max_train_steps": config.max_train_steps,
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
            "train_shots": config.train_shots,
            "eval_shots": config.eval_shots,
            "sample_source": "bounded_smoke",
        },
        task_config={"task": config.task},
        threshold_config={"threshold": config.threshold},
        dependency_versions={"torch": str(torch.__version__)},
        random_seed_info={"torch_manual_seed": config.seed},
        notes="",
    )
    validate_checkpoint_payload(payload)
    return payload


def _load_fresh_model(checkpoint_path: Path, geometry, model_config):
    loaded = load_checkpoint_payload(checkpoint_path)
    validate_checkpoint_payload(loaded)
    fresh_model = TorchCascadeSurface(geometry=geometry, config=model_config)
    fresh_model.load_state_dict(loaded["model_state_dict"], strict=True)
    return fresh_model


def _validate_loaded_model_evaluation(config, model) -> None:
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
    result = run_bounded_small_evaluation_with_model(model, eval_config)
    validate_bounded_evaluation_result(result)
    assert result.result_kind == "bounded_small_evaluation_smoke"
    assert result.result_language_scope == "no_claim"
    assert result.counts.num_samples == config.eval_shots
    assert result.counts.num_failures + result.counts.num_matches == config.eval_shots
    assert result.prediction_shape == result.gt_obs_shape
    assert result.gt_obs_shape[0] == config.eval_shots
    assert result.timing_performed is False
    assert result.artifacts_written is False
    assert result.pymatching_performed is False
    assert result.statistical_interval_computed is False
    assert result.claim_enabled is False


def main() -> int:
    torch.manual_seed(0)
    config, geometry, model_config, model = _make_model_and_config()
    detector_lattice, gt_obs = _make_train_tensors(config, geometry)
    losses = _run_bounded_updates(config, model, detector_lattice, gt_obs)
    assert all(math.isfinite(loss) for loss in losses)

    checkpoint_path = None
    with tempfile.TemporaryDirectory() as tempdir:
        temp_root = Path(tempdir).resolve()
        checkpoint_path = temp_root / "bounded_checkpoint_handoff.pt"
        payload = _checkpoint_payload(config, geometry, model_config, model)
        save_checkpoint_payload(payload, checkpoint_path)
        assert checkpoint_path.exists()
        assert checkpoint_path.resolve().parent == temp_root

        loaded_model = _load_fresh_model(checkpoint_path, geometry, model_config)
        _validate_loaded_model_evaluation(config, loaded_model)

    assert checkpoint_path is not None
    assert not checkpoint_path.exists()
    print("bounded checkpoint handoff smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
