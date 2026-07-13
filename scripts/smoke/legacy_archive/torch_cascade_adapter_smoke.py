"""Smoke check for optional Torch Cascade-faithful DecodeResult adapter."""

import torch

from cascade_decoding.adapters.torch_cascade_adapter import (
    TorchCascadeFaithfulAdapter,
    TorchCascadeFaithfulAdapterConfig,
)
from cascade_decoding.data import DecodeBatch, DecodeResult
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import TorchCascadeSurfaceConfig


def _pred_obs_shape(pred_obs: object) -> tuple[int, int]:
    rows = tuple(pred_obs)
    if not rows:
        raise AssertionError("pred_obs must be non-empty")
    width = len(rows[0])
    for row in rows:
        if len(row) != width:
            raise AssertionError("pred_obs rows must have equal width")
    return (len(rows), width)


def _assert_boolean_like(pred_obs: object) -> None:
    for row in pred_obs:
        for value in row:
            assert isinstance(value, bool)


def _adapter_smoke() -> None:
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
            batch = DecodeBatch(
                dets=detector_lattice,
                gt_obs=((0,) * geometry.num_obs,) * 2,
                num_obs=geometry.num_obs,
                geometry=geometry,
            )
            adapter = TorchCascadeFaithfulAdapter(
                geometry=geometry,
                config=TorchCascadeFaithfulAdapterConfig(
                    model_config=TorchCascadeSurfaceConfig(
                        hidden_dim=16,
                        num_conv_layers=2,
                        conv_kernel_size=3,
                        temporal_aggregation="last",
                    )
                ),
            )

            with torch.no_grad():
                logits = adapter.model(detector_lattice)
            assert tuple(logits.shape) == (2, geometry.num_obs)
            assert logits.is_floating_point()

            result = adapter.decode(batch)
            assert isinstance(result, DecodeResult)
            assert _pred_obs_shape(result.pred_obs) == (2, geometry.num_obs)
            _assert_boolean_like(result.pred_obs)
            assert result.logits is None
            assert result.confidence is None


def main() -> int:
    _adapter_smoke()
    print("torch CascadeFaithfulAdapter DecodeResult smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
