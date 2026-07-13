"""Cascade-faithful adapter shape-only boundary smoke."""

from dataclasses import dataclass
from typing import Sequence

from cascade_decoding.data.decode_batch import DecodeBatch
from cascade_decoding.geometry.types import SurfaceCodeGeometry
from cascade_decoding.models import (
    CascadeSurfaceShapeConfig,
    cascade_surface_shape_trace,
)


@dataclass(frozen=True)
class CascadeFaithfulAdapterShapeConfig:
    """Shape-only configuration for CascadeFaithfulAdapter boundary smoke."""

    hidden_dim: int
    num_layers: int


@dataclass(frozen=True)
class CascadeFaithfulAdapterShapeTrace:
    """Shape-only trace from benchmark batch to model boundary."""

    batch_dets_shape: tuple[int, int]
    batch_gt_obs_shape: tuple[int, int] | None
    detector_lattice_shape: tuple[int, int, int, int]
    model_logits_shape: tuple[int, int]
    expected_pred_obs_shape: tuple[int, int]


def _sequence_shape_2d(
    value: Sequence[Sequence[object]],
    *,
    name: str,
) -> tuple[int, int]:
    if not value:
        raise ValueError(f"{name} must be non-empty")
    width = len(value[0])
    for row in value:
        if len(row) != width:
            raise ValueError(f"every {name} row must have the same length")
    return (len(value), width)


def cascade_faithful_adapter_shape_trace(
    *,
    batch: DecodeBatch,
    geometry: SurfaceCodeGeometry,
    config: CascadeFaithfulAdapterShapeConfig,
) -> CascadeFaithfulAdapterShapeTrace:
    """Trace shapes from ``DecodeBatch`` to expected ``pred_obs`` shape."""

    if batch.num_obs != geometry.num_obs:
        raise ValueError("batch num_obs must equal geometry num_obs")
    if config.hidden_dim <= 0:
        raise ValueError("hidden_dim must be positive")
    if config.num_layers <= 0:
        raise ValueError("num_layers must be positive")

    batch_dets_shape = _sequence_shape_2d(batch.dets, name="batch.dets")
    batch_size, num_detectors = batch_dets_shape
    if num_detectors != geometry.num_detectors:
        raise ValueError("batch dets width must equal geometry num_detectors")

    if batch.gt_obs is None:
        batch_gt_obs_shape = None
    else:
        batch_gt_obs_shape = _sequence_shape_2d(batch.gt_obs, name="batch.gt_obs")
        if batch_gt_obs_shape[0] != batch_size:
            raise ValueError("batch gt_obs row count must equal dets row count")
        if batch_gt_obs_shape[1] != geometry.num_obs:
            raise ValueError("batch gt_obs width must equal geometry num_obs")

    detector_lattice_shape = (batch_size, *geometry.detector_lattice_shape)
    model_trace = cascade_surface_shape_trace(
        detector_lattice_shape=detector_lattice_shape,
        geometry=geometry,
        config=CascadeSurfaceShapeConfig(
            hidden_dim=config.hidden_dim,
            num_obs=geometry.num_obs,
            num_layers=config.num_layers,
        ),
    )
    model_logits_shape = model_trace.logits_shape

    return CascadeFaithfulAdapterShapeTrace(
        batch_dets_shape=batch_dets_shape,
        batch_gt_obs_shape=batch_gt_obs_shape,
        detector_lattice_shape=detector_lattice_shape,
        model_logits_shape=model_logits_shape,
        expected_pred_obs_shape=model_logits_shape,
    )


__all__ = [
    "CascadeFaithfulAdapterShapeConfig",
    "CascadeFaithfulAdapterShapeTrace",
    "cascade_faithful_adapter_shape_trace",
]
