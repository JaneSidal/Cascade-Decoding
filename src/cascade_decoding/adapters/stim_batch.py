"""Helpers for splitting Stim detector samples with appended observables."""


def _shape_of(value):
    return getattr(value, "shape", None)


def _validate_counts(num_detectors: int, num_observables: int) -> None:
    if num_detectors < 0:
        raise ValueError("num_detectors must be non-negative")
    if num_observables < 0:
        raise ValueError("num_observables must be non-negative")


def _validate_shape(value, *, num_detectors: int, num_observables: int) -> None:
    shape = _shape_of(value)
    if shape is None:
        return
    if len(shape) != 2:
        raise ValueError("dets_and_obs must be 2D")
    expected_cols = num_detectors + num_observables
    if int(shape[1]) != expected_cols:
        raise ValueError("dets_and_obs column count must equal num_detectors + num_observables")


def split_dets_and_obs(dets_and_obs, num_detectors: int, num_observables: int):
    """Split Stim ``dets_and_obs`` samples into detector and observable bits."""

    _validate_counts(num_detectors, num_observables)
    _validate_shape(
        dets_and_obs,
        num_detectors=num_detectors,
        num_observables=num_observables,
    )

    if hasattr(dets_and_obs, "__getitem__") and _shape_of(dets_and_obs) is not None:
        detector_bits = dets_and_obs[:, :num_detectors]
        observable_bits = dets_and_obs[:, num_detectors:]
        return detector_bits, observable_bits

    detector_bits = []
    observable_bits = []
    expected_cols = num_detectors + num_observables
    for row in dets_and_obs:
        if len(row) != expected_cols:
            raise ValueError("dets_and_obs row length must equal num_detectors + num_observables")
        detector_bits.append(list(row[:num_detectors]))
        observable_bits.append(list(row[num_detectors:]))
    return detector_bits, observable_bits


def _float_nested(value):
    if isinstance(value, (str, bytes)):
        raise TypeError("observable bits must be numeric or boolean")
    try:
        return float(value)
    except TypeError:
        return [_float_nested(item) for item in value]


def observable_bits_to_float_labels(observable_bits):
    """Convert observable bit labels to float-compatible labels without torch."""

    if hasattr(observable_bits, "astype"):
        return observable_bits.astype(float)
    return _float_nested(observable_bits)


__all__ = [
    "observable_bits_to_float_labels",
    "split_dets_and_obs",
]
