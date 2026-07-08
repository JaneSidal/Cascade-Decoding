"""Plot current bounded LER-style diagnostics."""

from __future__ import annotations

import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parent
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.evaluation.ler_plot import (  # noqa: E402
    run_ler_plot,
)


def main() -> None:
    try:
        artifact = run_ler_plot()
    except ValueError as exc:
        if str(exc) != "no bounded failure-rate rows available":
            raise
        print(
            "No LER rows found. Run training/evaluation first, for example:\n"
            "  PYTHONPATH=src python scripts/run_training_diagnostic.py\n"
            "Then rerun:\n"
            "  PYTHONPATH=src python evaluate.py"
        )
        raise SystemExit(2) from exc
    print(json.dumps(artifact, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
