"""Composition helpers for Stim supervised detector batches."""

from dataclasses import dataclass

from cascade_decoding.adapters.stim_batch import (
    observable_bits_to_float_labels,
    split_dets_and_obs,
)
from cascade_decoding.adapters.stim_lattice import detector_bits_to_detector_lattice


@dataclass(frozen=True)
class StimSupervisedBatch:
    """Container for supervised tensors derived from Stim dets_and_obs samples."""

    detector_lattice: object
    gt_obs: object
    detector_bits: object
    observable_bits: object


def dets_and_obs_to_supervised_batch(
    dets_and_obs,
    *,
    num_detectors: int,
    num_observables: int,
    detector_lattice_shape,
    detector_lattice_coords,
) -> StimSupervisedBatch:
    """Compose split, label conversion, and valid-site lattice mapping."""

    detector_bits, observable_bits = split_dets_and_obs(
        dets_and_obs,
        num_detectors,
        num_observables,
    )
    gt_obs = observable_bits_to_float_labels(observable_bits)
    detector_lattice = detector_bits_to_detector_lattice(
        detector_bits,
        detector_lattice_shape,
        detector_lattice_coords,
    )
    return StimSupervisedBatch(
        detector_lattice=detector_lattice,
        gt_obs=gt_obs,
        detector_bits=detector_bits,
        observable_bits=observable_bits,
    )


__all__ = [
    "StimSupervisedBatch",
    "dets_and_obs_to_supervised_batch",
]
