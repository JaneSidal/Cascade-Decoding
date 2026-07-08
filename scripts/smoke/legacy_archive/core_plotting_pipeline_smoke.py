"""Smoke for core observable-decoder diagnostic plots."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.evaluation.plot_training_diagnostics import (  # noqa: E402
    PLOT_PATHS,
    generate_training_diagnostic_plots,
    validate_plot_artifact,
)


def _assert_png(path: Path) -> None:
    data = path.read_bytes()
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(data) > 100


def main() -> None:
    artifact = generate_training_diagnostic_plots()
    validate_plot_artifact(artifact)
    for path in PLOT_PATHS.values():
        full_path = REPO_ROOT / path
        assert full_path.is_file()
        _assert_png(full_path)
    assert all(value is False for value in artifact["claim_flags"].values())
    print("core plotting pipeline smoke ok")


if __name__ == "__main__":
    main()
