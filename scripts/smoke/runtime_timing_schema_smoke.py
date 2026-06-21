"""Smoke checks for dependency-free runtime timing schema."""

from cascade_decoding.benchmark import (
    RuntimeTimingProtocol,
    RuntimeTimingRecord,
    RuntimeTimingScope,
    make_tiny_runtime_timing_schema_record,
    validate_runtime_timing_record,
)


def _expect_value_error(callback) -> None:
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _make_scope(**overrides) -> RuntimeTimingScope:
    values = {
        "component": "model_forward",
        "task": "surface_code:rotated_memory_x",
        "memory_basis": "X_MEMORY",
        "distance": 3,
        "rounds": 3,
        "shots": 4,
        "batch_size": 1,
        "seed": 0,
        "device_type": "unknown",
        "device_name": "not_selected",
        "dtype": "float32",
        "includes_data_transfer": False,
        "includes_compilation": False,
        "includes_initialization": False,
        "includes_sample_generation": False,
        "includes_dem_construction": False,
        "notes": "schema only",
    }
    values.update(overrides)
    return RuntimeTimingScope(**values)


def _make_protocol(**overrides) -> RuntimeTimingProtocol:
    values = {
        "timer_backend": "not_selected",
        "warmup_count": 0,
        "measured_repetition_count": 0,
        "synchronization_required": False,
        "result_units": "not_measured",
        "result_scope": "schema_only",
    }
    values.update(overrides)
    return RuntimeTimingProtocol(**values)


def _make_record(**overrides) -> RuntimeTimingRecord:
    values = {
        "scope": _make_scope(),
        "protocol": _make_protocol(),
        "measured": False,
        "mean": None,
        "median": None,
        "minimum": None,
        "maximum": None,
        "stddev": None,
        "record_kind": "schema_only",
        "result_language_scope": "no_claim",
    }
    values.update(overrides)
    return RuntimeTimingRecord(**values)


def main() -> None:
    record = make_tiny_runtime_timing_schema_record()
    validate_runtime_timing_record(record)

    assert record.record_kind == "schema_only"
    assert record.result_language_scope == "no_claim"
    assert record.measured is False
    assert record.mean is None
    assert record.median is None
    assert record.minimum is None
    assert record.maximum is None
    assert record.stddev is None

    scope = record.scope
    assert scope.component == "model_forward"
    assert scope.task == "surface_code:rotated_memory_x"
    assert scope.memory_basis == "X_MEMORY"
    assert scope.distance == 3
    assert scope.rounds == 3
    assert scope.shots == 4
    assert scope.batch_size == 1
    assert scope.seed == 0
    assert scope.device_type == "unknown"
    assert scope.device_name == "not_selected"
    assert scope.dtype == "float32"
    assert scope.includes_data_transfer is False
    assert scope.includes_compilation is False
    assert scope.includes_initialization is False
    assert scope.includes_sample_generation is False
    assert scope.includes_dem_construction is False

    protocol = record.protocol
    assert protocol.timer_backend == "not_selected"
    assert protocol.warmup_count == 0
    assert protocol.measured_repetition_count == 0
    assert protocol.synchronization_required is False
    assert protocol.result_units == "not_measured"
    assert protocol.result_scope == "schema_only"

    _expect_value_error(lambda: _make_scope(component="invalid"))
    _expect_value_error(lambda: _make_scope(device_type="invalid"))
    _expect_value_error(lambda: _make_protocol(timer_backend="host_wall_clock"))
    _expect_value_error(lambda: _make_protocol(timer_backend="cuda_event"))
    _expect_value_error(lambda: _make_protocol(warmup_count=1))
    _expect_value_error(lambda: _make_protocol(measured_repetition_count=1))
    _expect_value_error(lambda: _make_protocol(synchronization_required=True))
    _expect_value_error(lambda: _make_protocol(result_units="seconds"))
    _expect_value_error(lambda: _make_record(measured=True))
    _expect_value_error(lambda: _make_record(mean=0.0))
    _expect_value_error(lambda: _make_record(result_language_scope="claim"))

    print("runtime timing schema smoke ok")


if __name__ == "__main__":
    main()
