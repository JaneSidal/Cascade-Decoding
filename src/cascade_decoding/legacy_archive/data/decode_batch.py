"""Benchmark decode batch schema stubs."""

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass
class DecodeBatch:
    """Benchmark batch container.

    Canonical benchmark ``dets`` are conceptually shaped ``(B, num_dets)``.
    Ground-truth logical observable labels ``gt_obs`` are conceptually shaped
    ``(B, num_obs)``.
    """

    dets: Any
    gt_obs: Any
    num_obs: int
    metadata: Mapping[str, Any] | None = None
    sample_ids: Any | None = None
    dem: Any | None = None
    geometry: Any | None = None


@dataclass
class DecodeResult:
    """Benchmark decode result container.

    Predicted logical observable bits ``pred_obs`` are conceptually shaped
    ``(B, num_obs)``.
    """

    pred_obs: Any
    logits: Any | None = None
    confidence: Any | None = None
    metadata: Mapping[str, Any] | None = None


__all__ = ["DecodeBatch", "DecodeResult"]
