"""Pure-Python logical error rate metric utilities."""

from collections.abc import Sequence

from cascade_decoding.data import DecodeBatch, DecodeResult

ObsBits = Sequence[Sequence[bool | int]]


def _validate_obs_bits(
    value: ObsBits,
    *,
    name: str,
) -> tuple[tuple[bool, ...], ...]:
    if not value:
        raise ValueError(f"{name} must be non-empty")

    rows = []
    width: int | None = None
    for row in value:
        if not row:
            raise ValueError(f"{name} rows must be non-empty")
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError(f"{name} rows must have equal observable dimension")
        rows.append(tuple(bool(bit) for bit in row))

    return tuple(rows)


def logical_error_rate_from_obs(
    *,
    pred_obs: ObsBits,
    gt_obs: ObsBits,
) -> float:
    """Return mean sample failure rate from predicted and ground-truth obs bits."""

    pred_rows = _validate_obs_bits(pred_obs, name="pred_obs")
    gt_rows = _validate_obs_bits(gt_obs, name="gt_obs")

    if len(pred_rows) != len(gt_rows):
        raise ValueError("pred_obs and gt_obs batch sizes must match")

    failures = 0
    for pred_row, gt_row in zip(pred_rows, gt_rows, strict=True):
        if len(pred_row) != len(gt_row):
            raise ValueError("pred_obs and gt_obs observable dimensions must match")
        if any(pred_bit != gt_bit for pred_bit, gt_bit in zip(pred_row, gt_row, strict=True)):
            failures += 1

    return failures / len(pred_rows)


def logical_error_rate_from_decode_result(
    *,
    batch: DecodeBatch,
    result: DecodeResult,
) -> float:
    """Return logical error rate from a DecodeBatch and DecodeResult."""

    if batch.gt_obs is None:
        raise ValueError("batch.gt_obs must be populated")
    if result.pred_obs is None:
        raise ValueError("result.pred_obs must be populated")

    return logical_error_rate_from_obs(
        pred_obs=result.pred_obs,
        gt_obs=batch.gt_obs,
    )


__all__ = [
    "logical_error_rate_from_obs",
    "logical_error_rate_from_decode_result",
]
