"""Optional torch-based checkpoint payload I/O."""

from __future__ import annotations

from pathlib import Path

import torch

from cascade_decoding.checkpoints.schema import validate_checkpoint_payload


def save_checkpoint_payload(payload: dict, path: str | Path) -> None:
    """Validate and save a checkpoint payload to an existing parent path."""

    validate_checkpoint_payload(payload)
    checkpoint_path = Path(path)
    if not checkpoint_path.parent.exists():
        raise ValueError("checkpoint parent directory must exist")
    torch.save(payload, checkpoint_path)


def load_checkpoint_payload(path: str | Path, *, map_location: str = "cpu") -> dict:
    """Load and validate a trusted tempfile checkpoint payload."""

    checkpoint_path = Path(path)
    try:
        payload = torch.load(
            checkpoint_path,
            map_location=map_location,
            weights_only=True,
        )
    except TypeError:
        payload = torch.load(checkpoint_path, map_location=map_location)
    validate_checkpoint_payload(payload)
    return payload


__all__ = [
    "load_checkpoint_payload",
    "save_checkpoint_payload",
]
