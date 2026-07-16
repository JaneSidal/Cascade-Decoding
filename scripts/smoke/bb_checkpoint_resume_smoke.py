"""Compare uninterrupted and resumed BB training checkpoints exactly."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import torch


sys.dont_write_bytecode = True
REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.checkpoints import load_checkpoint_payload  # noqa: E402


def _assert_equal(left: object, right: object, path: str) -> None:
    if isinstance(left, torch.Tensor):
        if not isinstance(right, torch.Tensor) or not torch.equal(left, right):
            raise AssertionError(f"tensor mismatch at {path}")
        return
    if isinstance(left, dict):
        if not isinstance(right, dict) or left.keys() != right.keys():
            raise AssertionError(f"dict keys mismatch at {path}")
        for key in left:
            _assert_equal(left[key], right[key], f"{path}.{key}")
        return
    if isinstance(left, (list, tuple)):
        if not isinstance(right, type(left)) or len(left) != len(right):
            raise AssertionError(f"sequence mismatch at {path}")
        for index, (left_item, right_item) in enumerate(zip(left, right, strict=True)):
            _assert_equal(left_item, right_item, f"{path}[{index}]")
        return
    if left != right:
        raise AssertionError(f"value mismatch at {path}: {left!r} != {right!r}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("continuous", type=Path)
    parser.add_argument("resumed", type=Path)
    args = parser.parse_args()
    continuous = load_checkpoint_payload(args.continuous)
    resumed = load_checkpoint_payload(args.resumed)
    assert continuous["step"] == resumed["step"]
    for field in (
        "model_state_dict",
        "optimizer_state_dict",
        "scheduler_state_dict",
        "ema_model_state_dict",
    ):
        if field in continuous or field in resumed:
            _assert_equal(continuous.get(field), resumed.get(field), field)
    print(f"bb checkpoint resume exact match ok step={continuous['step']}")


if __name__ == "__main__":
    main()
