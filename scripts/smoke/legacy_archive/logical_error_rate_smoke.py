"""Smoke check for pure-Python logical error rate utility."""

from cascade_decoding.data import DecodeBatch, DecodeResult
from cascade_decoding.metrics.logical_error_rate import (
    logical_error_rate_from_decode_result,
    logical_error_rate_from_obs,
)


def _assert_raises_value_error(func) -> None:
    try:
        func()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _direct_metric_smoke() -> None:
    assert logical_error_rate_from_obs(
        pred_obs=((False,), (True,)),
        gt_obs=((False,), (True,)),
    ) == 0.0
    assert logical_error_rate_from_obs(
        pred_obs=((True,), (False,)),
        gt_obs=((False,), (True,)),
    ) == 1.0
    assert logical_error_rate_from_obs(
        pred_obs=((False,), (False,)),
        gt_obs=((False,), (True,)),
    ) == 0.5
    assert logical_error_rate_from_obs(
        pred_obs=((False, False), (False, True), (True, True)),
        gt_obs=((False, False), (True, True), (True, False)),
    ) == 2 / 3
    assert logical_error_rate_from_obs(
        pred_obs=((0, 1), (1, 0)),
        gt_obs=((0, 1), (0, 0)),
    ) == 0.5


def _decode_result_wrapper_smoke() -> None:
    batch = DecodeBatch(
        dets=((0,), (1,)),
        gt_obs=((False,), (True,)),
        num_obs=1,
    )
    result = DecodeResult(pred_obs=((False,), (False,)))

    assert logical_error_rate_from_decode_result(
        batch=batch,
        result=result,
    ) == 0.5


def _validation_smoke() -> None:
    _assert_raises_value_error(
        lambda: logical_error_rate_from_obs(
            pred_obs=((False,),),
            gt_obs=((False,), (True,)),
        )
    )
    _assert_raises_value_error(
        lambda: logical_error_rate_from_obs(
            pred_obs=((False, True),),
            gt_obs=((False,),),
        )
    )
    _assert_raises_value_error(
        lambda: logical_error_rate_from_obs(
            pred_obs=(),
            gt_obs=((False,),),
        )
    )


def main() -> int:
    _direct_metric_smoke()
    _decode_result_wrapper_smoke()
    _validation_smoke()
    print("logical error rate smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
