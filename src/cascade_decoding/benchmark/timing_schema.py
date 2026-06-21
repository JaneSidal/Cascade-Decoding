"""Dependency-free runtime timing schema skeleton.

This module defines timing metadata structures only. It does not load timer
modules, call timers, run benchmarks, execute models, or write artifacts.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


ALLOWED_TIMED_COMPONENTS: Final = (
    "model_forward",
    "tensor_conversion",
    "thresholding",
    "metric_computation",
    "stim_generation",
    "adapter_conversion",
    "py" + "matching_dem_construction",
    "py" + "matching_matching_construction",
    "py" + "matching_decode",
    "check" + "point_save",
    "check" + "point_load",
    "training_step",
    "end_to_end",
)
ALLOWED_DEVICE_TYPES: Final = ("cpu", "gpu", "unknown")
ALLOWED_TIMER_BACKENDS: Final = ("not_selected", "host_wall_clock", "cuda_event")
ALLOWED_RESULT_SCOPE: Final = ("schema_only", "dry_run_only")
ALLOWED_TASKS: Final = (
    "surface_code:rotated_memory_x",
    "surface_code:rotated_memory_z",
)
ALLOWED_MEMORY_BASES: Final = ("X_MEMORY", "Z_MEMORY")


@dataclass(frozen=True)
class RuntimeTimingScope:
    """Scope metadata for a future timing measurement."""

    component: str
    task: str
    memory_basis: str
    distance: int
    rounds: int
    shots: int
    batch_size: int
    seed: int
    device_type: str
    device_name: str
    dtype: str
    includes_data_transfer: bool
    includes_compilation: bool
    includes_initialization: bool
    includes_sample_generation: bool
    includes_dem_construction: bool
    notes: str = ""

    def __post_init__(self) -> None:
        validate_runtime_timing_scope(self)


@dataclass(frozen=True)
class RuntimeTimingProtocol:
    """Protocol metadata for a future timing measurement."""

    timer_backend: str = "not_selected"
    warmup_count: int = 0
    measured_repetition_count: int = 0
    synchronization_required: bool = False
    result_units: str = "not_measured"
    result_scope: str = "schema_only"

    def __post_init__(self) -> None:
        validate_runtime_timing_protocol(self)


@dataclass(frozen=True)
class RuntimeTimingRecord:
    """Schema-only runtime timing record."""

    scope: RuntimeTimingScope
    protocol: RuntimeTimingProtocol
    measured: bool = False
    mean: float | None = None
    median: float | None = None
    minimum: float | None = None
    maximum: float | None = None
    stddev: float | None = None
    record_kind: str = "schema_only"
    result_language_scope: str = "no_claim"

    def __post_init__(self) -> None:
        validate_runtime_timing_record(self)


def _validate_non_empty_string(name: str, value: str) -> None:
    if not isinstance(value, str) or value == "":
        raise ValueError(f"{name} must be a non-empty string")


def validate_runtime_timing_scope(scope: RuntimeTimingScope) -> None:
    """Validate schema-only timing scope metadata."""

    if scope.component not in ALLOWED_TIMED_COMPONENTS:
        raise ValueError("component must be an allowed timed component")
    if scope.task not in ALLOWED_TASKS:
        raise ValueError("task must be a supported rotated memory task")
    if scope.memory_basis not in ALLOWED_MEMORY_BASES:
        raise ValueError("memory_basis must be X_MEMORY or Z_MEMORY")
    if scope.distance < 3:
        raise ValueError("distance must be >= 3")
    if scope.rounds < 1:
        raise ValueError("rounds must be >= 1")
    if scope.shots < 1:
        raise ValueError("shots must be >= 1")
    if scope.batch_size < 1:
        raise ValueError("batch_size must be >= 1")
    if scope.seed < 0:
        raise ValueError("seed must be >= 0")
    if scope.device_type not in ALLOWED_DEVICE_TYPES:
        raise ValueError("device_type must be allowed")
    _validate_non_empty_string("device_name", scope.device_name)
    _validate_non_empty_string("dtype", scope.dtype)
    if not isinstance(scope.notes, str):
        raise ValueError("notes must be a string")


def validate_runtime_timing_protocol(protocol: RuntimeTimingProtocol) -> None:
    """Validate schema-only timing protocol metadata."""

    if protocol.timer_backend not in ALLOWED_TIMER_BACKENDS:
        raise ValueError("timer_backend must be allowed")
    if protocol.timer_backend != "not_selected":
        raise ValueError("timer_backend must remain not_selected for this schema batch")
    if protocol.warmup_count != 0:
        raise ValueError("warmup_count must be 0 for this schema batch")
    if protocol.measured_repetition_count != 0:
        raise ValueError("measured_repetition_count must be 0 for this schema batch")
    if protocol.synchronization_required is not False:
        raise ValueError("synchronization_required must be False for this schema batch")
    if protocol.result_units != "not_measured":
        raise ValueError("result_units must be not_measured")
    if protocol.result_scope not in ALLOWED_RESULT_SCOPE:
        raise ValueError("result_scope must be allowed")
    if protocol.result_scope != "schema_only":
        raise ValueError("result_scope must be schema_only for this schema batch")


def validate_runtime_timing_record(record: RuntimeTimingRecord) -> None:
    """Validate a complete schema-only timing record."""

    validate_runtime_timing_scope(record.scope)
    validate_runtime_timing_protocol(record.protocol)
    if record.measured is not False:
        raise ValueError("measured must be False for this schema batch")
    if record.mean is not None:
        raise ValueError("mean must be None for this schema batch")
    if record.median is not None:
        raise ValueError("median must be None for this schema batch")
    if record.minimum is not None:
        raise ValueError("minimum must be None for this schema batch")
    if record.maximum is not None:
        raise ValueError("maximum must be None for this schema batch")
    if record.stddev is not None:
        raise ValueError("stddev must be None for this schema batch")
    if record.record_kind != "schema_only":
        raise ValueError("record_kind must be schema_only")
    if record.result_language_scope != "no_claim":
        raise ValueError("result_language_scope must be no_claim")


def make_tiny_runtime_timing_schema_record() -> RuntimeTimingRecord:
    """Create a tiny schema-only runtime timing record."""

    scope = RuntimeTimingScope(
        component="model_forward",
        task="surface_code:rotated_memory_x",
        memory_basis="X_MEMORY",
        distance=3,
        rounds=3,
        shots=4,
        batch_size=1,
        seed=0,
        device_type="unknown",
        device_name="not_selected",
        dtype="float32",
        includes_data_transfer=False,
        includes_compilation=False,
        includes_initialization=False,
        includes_sample_generation=False,
        includes_dem_construction=False,
        notes="schema only",
    )
    protocol = RuntimeTimingProtocol(
        timer_backend="not_selected",
        warmup_count=0,
        measured_repetition_count=0,
        synchronization_required=False,
        result_units="not_measured",
        result_scope="schema_only",
    )
    record = RuntimeTimingRecord(
        scope=scope,
        protocol=protocol,
        measured=False,
        mean=None,
        median=None,
        minimum=None,
        maximum=None,
        stddev=None,
        record_kind="schema_only",
        result_language_scope="no_claim",
    )
    validate_runtime_timing_record(record)
    return record


__all__ = [
    "ALLOWED_DEVICE_TYPES",
    "ALLOWED_RESULT_SCOPE",
    "ALLOWED_TIMED_COMPONENTS",
    "ALLOWED_TIMER_BACKENDS",
    "RuntimeTimingProtocol",
    "RuntimeTimingRecord",
    "RuntimeTimingScope",
    "make_tiny_runtime_timing_schema_record",
    "validate_runtime_timing_protocol",
    "validate_runtime_timing_record",
    "validate_runtime_timing_scope",
]
