"""Optional PyTorch Cascade-faithful DecodeResult adapter."""

from dataclasses import dataclass

import torch

from cascade_decoding.adapters.torch_prediction import (
    TorchThresholdPredictionConfig,
    torch_logits_to_pred_obs,
)
from cascade_decoding.data import DecodeBatch, DecodeResult
from cascade_decoding.geometry import SurfaceCodeGeometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


@dataclass(frozen=True)
class TorchCascadeFaithfulAdapterConfig:
    """Configuration for the optional Torch Cascade-faithful adapter."""

    model_config: TorchCascadeSurfaceConfig
    threshold_config: TorchThresholdPredictionConfig = TorchThresholdPredictionConfig()


class TorchCascadeFaithfulAdapter:
    """Adapt an already-lattice-shaped DecodeBatch into a DecodeResult."""

    geometry: SurfaceCodeGeometry
    config: TorchCascadeFaithfulAdapterConfig
    model: TorchCascadeSurface

    def __init__(
        self,
        *,
        geometry: SurfaceCodeGeometry,
        config: TorchCascadeFaithfulAdapterConfig,
        model: TorchCascadeSurface | None = None,
    ) -> None:
        if geometry.num_obs <= 0:
            raise ValueError("geometry num_obs must be positive")
        if len(geometry.detector_lattice_shape) != 3:
            raise ValueError("geometry detector_lattice_shape must have rank 3")
        if any(dim <= 0 for dim in geometry.detector_lattice_shape):
            raise ValueError("geometry detector_lattice_shape dimensions must be positive")

        self.geometry = geometry
        self.config = config
        self.model = (
            model
            if model is not None
            else TorchCascadeSurface(
                geometry=geometry,
                config=config.model_config,
            )
        )

    def decode(self, batch: DecodeBatch) -> DecodeResult:
        """Return thresholded observable predictions for a lattice-shaped batch."""

        if batch.dets is None:
            raise ValueError("batch.dets must be populated")
        if batch.num_obs != self.geometry.num_obs:
            raise ValueError("batch num_obs must equal geometry num_obs")

        detector_lattice = torch.as_tensor(batch.dets, dtype=torch.float32)
        if detector_lattice.ndim != 4:
            raise ValueError("batch.dets must have rank 4")
        if any(dim <= 0 for dim in detector_lattice.shape):
            raise ValueError("batch.dets dimensions must be positive")
        expected_shape = (int(detector_lattice.shape[0]), *self.geometry.detector_lattice_shape)
        if tuple(int(dim) for dim in detector_lattice.shape) != expected_shape:
            raise ValueError("batch.dets shape must match geometry detector lattice shape")

        if batch.gt_obs is not None:
            gt_obs = torch.as_tensor(batch.gt_obs)
            if tuple(int(dim) for dim in gt_obs.shape) != (
                int(detector_lattice.shape[0]),
                self.geometry.num_obs,
            ):
                raise ValueError("batch.gt_obs shape must be (B, num_obs)")

        with torch.no_grad():
            logits = self.model(detector_lattice)
            pred_obs = torch_logits_to_pred_obs(
                logits=logits,
                config=self.config.threshold_config,
            )

        return DecodeResult(
            pred_obs=tuple(
                tuple(bool(value) for value in row)
                for row in pred_obs.detach().cpu().tolist()
            )
        )


__all__ = [
    "TorchCascadeFaithfulAdapterConfig",
    "TorchCascadeFaithfulAdapter",
]
