"""Public BB syndrome-extraction schedule helpers.

This module is the stable import surface for BB CNOT scheduling. The
implementation currently lives in ``geometry`` to keep this migration small;
future schedule changes should move here without changing callers.
"""

from __future__ import annotations

from cascade_decoding.codes.bb.geometry import (
    BBTermLayer,
    BBTermLayerSchedule,
    make_bb_term_layer_schedule,
)


__all__ = [
    "BBTermLayer",
    "BBTermLayerSchedule",
    "make_bb_term_layer_schedule",
]
