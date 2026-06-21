"""Tiny candidate execution smoke with closed benchmark gates."""

import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.adapters.torch_prediction import torch_logits_to_pred_obs
from cascade_decoding.benchmark import (
    build_benchmark_candidate_dry_run,
    make_tiny_benchmark_candidate_config,
    validate_benchmark_candidate_config,
    validate_benchmark_candidate_dry_run_plan,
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


_NOISE = {
    "after_clifford_depolarization": 0.001,
    "after_reset_flip_probability": 0.001,
    "before_measure_flip_probability": 0.001,
    "before_round_data_depolarization": 0.001,
}


def _flat_values(value) -> set:
    return set(value.reshape(-1).tolist())


def _assert_tiny_case(case) -> None:
    assert case.index == 0
    assert case.task == "surface_code:rotated_memory_x"
    assert case.memory_basis == "X_MEMORY"
    assert case.distance == 3
    assert case.rounds == 3
    assert case.shots_per_seed == 4
    assert case.seed_count == 1
    assert case.total_shots == 4
    assert case.noise_point_count == 1
    assert case.model_source_kind == "synthetic_schema_only"
    assert case.baseline_enabled is False
    assert case.baseline_type == "none"
    assert case.timing_enabled is False
    assert case.artifacts_enabled is False
    assert case.execution_enabled is False
    assert case.claims_enabled is False
    assert case.candidate_kind == "schema_only"
    assert case.result_language_scope == "no_claim"


def main() -> int:
    torch.manual_seed(0)

    config = make_tiny_benchmark_candidate_config()
    validate_benchmark_candidate_config(config)
    plan = build_benchmark_candidate_dry_run(config)
    validate_benchmark_candidate_dry_run_plan(plan)

    assert plan.dry_run_kind == "candidate_dry_run"
    assert plan.execution_performed is False
    assert plan.timing_performed is False
    assert plan.artifacts_written is False
    assert plan.claims_enabled is False
    assert plan.case_count == 1
    assert len(plan.cases) == 1

    case = plan.cases[0]
    _assert_tiny_case(case)

    sample = sample_dets_and_obs(
        task=case.task,
        distance=case.distance,
        rounds=case.rounds,
        shots=case.total_shots,
        seed=config.seed_list[0],
        **_NOISE,
    )
    assert sample.shots == case.total_shots
    assert sample.seed == config.seed_list[0]
    assert sample.dets_and_obs.shape == (
        case.total_shots,
        sample.num_detectors + sample.num_observables,
    )

    circuit = make_rotated_memory_circuit(
        task=case.task,
        distance=case.distance,
        rounds=case.rounds,
        **_NOISE,
    )
    geometry = make_rotated_surface_code_geometry(
        distance=case.distance,
        rounds=case.rounds,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    detector_lattice_coords = _detector_lattice_coords(circuit)

    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=detector_lattice_coords,
    )
    assert supervised.detector_lattice.shape == (
        case.total_shots,
        *geometry.detector_lattice_shape,
    )
    assert supervised.gt_obs.shape == (case.total_shots, geometry.num_obs)
    assert _flat_values(supervised.gt_obs).issubset({0.0, 1.0})

    detector_lattice = torch.as_tensor(
        supervised.detector_lattice,
        dtype=torch.float32,
    )
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.bool)
    assert detector_lattice.shape[0] == case.total_shots
    assert gt_obs.shape[0] == detector_lattice.shape[0]

    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )

    with torch.no_grad():
        logits = model(detector_lattice)

    assert logits.shape == gt_obs.shape
    assert logits.shape[0] == gt_obs.shape[0]
    assert torch.isfinite(logits).all().item()

    pred_obs = torch_logits_to_pred_obs(logits=logits)
    assert pred_obs.shape == gt_obs.shape
    assert pred_obs.dtype == torch.bool

    mismatch_count = int((pred_obs != gt_obs).sum().item())
    assert 0 <= mismatch_count <= case.total_shots

    print("benchmark candidate tiny execution smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
