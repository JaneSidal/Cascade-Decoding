"""Smoke check for optional Torch logits threshold utility."""

import torch

from cascade_decoding.adapters.torch_prediction import (
    TorchThresholdPredictionConfig,
    torch_logits_to_pred_obs,
)
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


def _direct_threshold_smoke() -> None:
    logits = torch.tensor(
        [
            [-1.0, 0.0, 1.0],
            [0.1, -0.1, 2.0],
        ],
        dtype=torch.float32,
    )

    pred_obs = torch_logits_to_pred_obs(logits=logits)
    expected = torch.tensor(
        [
            [False, False, True],
            [True, False, True],
        ],
        dtype=torch.bool,
    )

    assert tuple(pred_obs.shape) == tuple(logits.shape)
    assert pred_obs.dtype == torch.bool
    assert pred_obs.device == logits.device
    assert torch.equal(pred_obs, expected)

    pred_obs = torch_logits_to_pred_obs(
        logits=logits,
        config=TorchThresholdPredictionConfig(threshold=0.5),
    )
    expected = torch.tensor(
        [
            [False, False, True],
            [False, False, True],
        ],
        dtype=torch.bool,
    )
    assert torch.equal(pred_obs, expected)


def _integrated_model_usage_smoke() -> None:
    for distance in (3, 5):
        for memory_basis in (MemoryBasis.X_MEMORY, MemoryBasis.Z_MEMORY):
            geometry = make_rotated_surface_code_geometry(
                distance=distance,
                rounds=distance,
                memory_basis=memory_basis,
            )
            detector_lattice = torch.zeros(
                (2, *geometry.detector_lattice_shape),
                dtype=torch.float32,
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

            logits = model(detector_lattice)
            assert tuple(logits.shape) == (2, geometry.num_obs)
            assert logits.is_floating_point()

            pred_obs = torch_logits_to_pred_obs(logits=logits)
            assert tuple(pred_obs.shape) == tuple(logits.shape)
            assert pred_obs.dtype == torch.bool
            assert pred_obs.device == logits.device


def main() -> int:
    _direct_threshold_smoke()
    _integrated_model_usage_smoke()
    print("torch prediction threshold smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
