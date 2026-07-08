"""Run current paper-axis diagnostic extraction."""

from __future__ import annotations

import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.evaluation.paper_axis_diagnostics import (  # noqa: E402
    run_paper_axis_diagnostics,
)


def main() -> None:
    artifact = run_paper_axis_diagnostics()
    print(json.dumps(artifact, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
