"""Smoke check for controlled Stim sample generation."""

from cascade_decoding.data.stim_generator import StimSampleBatch, sample_dets_and_obs


_TASKS = (
    "surface_code:rotated_memory_x",
    "surface_code:rotated_memory_z",
)


def _assert_value_error(func) -> None:
    try:
        func()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _is_bool_like_dtype(value) -> bool:
    dtype = getattr(value, "dtype", None)
    if dtype is None:
        return False
    return getattr(dtype, "kind", None) == "b" or str(dtype) == "bool"


def _sample(task: str) -> StimSampleBatch:
    return sample_dets_and_obs(
        task=task,
        distance=3,
        rounds=3,
        shots=4,
        seed=0,
        after_clifford_depolarization=0.001,
        after_reset_flip_probability=0.001,
        before_measure_flip_probability=0.001,
        before_round_data_depolarization=0.001,
    )


def _assert_equal_array(left, right) -> None:
    assert left.shape == right.shape
    assert bool((left == right).all())


def _run_case(task: str) -> None:
    batch = _sample(task)
    repeat = _sample(task)

    assert isinstance(batch, StimSampleBatch)
    assert batch.task == task
    assert batch.distance == 3
    assert batch.rounds == 3
    assert batch.shots == 4
    assert batch.seed == 0
    assert batch.num_detectors == 24
    assert batch.num_observables == 1
    assert batch.dets_and_obs.shape == (4, 25)
    assert _is_bool_like_dtype(batch.dets_and_obs)
    assert batch.dets_and_obs[:, : batch.num_detectors].shape == (4, 24)
    assert batch.dets_and_obs[:, batch.num_detectors :].shape == (4, 1)
    _assert_equal_array(batch.dets_and_obs, repeat.dets_and_obs)


def _run_invalid_cases() -> None:
    _assert_value_error(lambda: _sample("surface_code:unapproved"))
    _assert_value_error(
        lambda: sample_dets_and_obs(
            task=_TASKS[0],
            distance=1,
            rounds=3,
            shots=4,
            seed=0,
        )
    )
    _assert_value_error(
        lambda: sample_dets_and_obs(
            task=_TASKS[0],
            distance=3,
            rounds=0,
            shots=4,
            seed=0,
        )
    )
    _assert_value_error(
        lambda: sample_dets_and_obs(
            task=_TASKS[0],
            distance=3,
            rounds=3,
            shots=0,
            seed=0,
        )
    )
    _assert_value_error(
        lambda: sample_dets_and_obs(
            task=_TASKS[0],
            distance=3,
            rounds=3,
            shots=4,
            seed=-1,
        )
    )
    _assert_value_error(
        lambda: sample_dets_and_obs(
            task=_TASKS[0],
            distance=3,
            rounds=3,
            shots=4,
            seed=0,
            after_clifford_depolarization=-0.001,
        )
    )


def main() -> int:
    for task in _TASKS:
        _run_case(task)
    _run_invalid_cases()
    print("stim generator shape smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
