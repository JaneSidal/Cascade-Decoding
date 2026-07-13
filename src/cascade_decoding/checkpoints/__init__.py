"""Torch-free checkpoint schema helpers."""

from cascade_decoding.checkpoints.schema import (
    CHECKPOINT_SCHEMA_VERSION,
    OPTIONAL_CHECKPOINT_FIELDS,
    REQUIRED_CHECKPOINT_FIELDS,
    make_minimal_checkpoint_payload,
    validate_checkpoint_payload,
)

__all__ = [
    "CHECKPOINT_SCHEMA_VERSION",
    "OPTIONAL_CHECKPOINT_FIELDS",
    "REQUIRED_CHECKPOINT_FIELDS",
    "load_checkpoint_payload",
    "make_minimal_checkpoint_payload",
    "save_checkpoint_payload",
    "validate_checkpoint_payload",
]


def __getattr__(name: str):
    if name in {"load_checkpoint_payload", "save_checkpoint_payload"}:
        from cascade_decoding.checkpoints import torch_io as _torch_io

        return getattr(_torch_io, name)
    raise AttributeError(name)
