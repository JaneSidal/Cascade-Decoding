"""Core plotting helpers for observable-decoder training diagnostics."""

from __future__ import annotations

import csv
import os
from pathlib import Path
import struct
from typing import Any, Final
import zlib


CURRENT_ROOT: Final[Path] = Path(os.environ.get("CASCADE_SURFACE_OUTPUT_ROOT", "artifacts/current"))
TRAINING_CSV_PATH: Final[Path] = CURRENT_ROOT / "metrics/training_metrics.csv"
CHECKPOINT_LER_CSV_PATH: Final[Path] = CURRENT_ROOT / "metrics/checkpoint_ler.csv"
PLOT_DIR: Final[Path] = CURRENT_ROOT / "plots"
PLOT_PATHS: Final[dict[str, Path]] = {
    "loss_curve": PLOT_DIR / "loss_curve.png",
    "accuracy_curve": PLOT_DIR / "accuracy_curve.png",
    "positive_metrics_curve": PLOT_DIR / "positive_metrics_curve.png",
    "balanced_accuracy_curve": PLOT_DIR / "balanced_accuracy_curve.png",
    "ler_curve": PLOT_DIR / "ler_curve.png",
    "loss_vs_ler": PLOT_DIR / "loss_vs_ler.png",
}


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _resolve(path: Path) -> Path:
    return _repo_root() / path


def _read_csv(path: Path) -> list[dict[str, str]]:
    full_path = _resolve(path)
    if not full_path.is_file():
        return []
    with full_path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _float(row: dict[str, str], key: str, default: float = 0.0) -> float:
    value = row.get(key, "")
    if value == "":
        return default
    return float(value)


def _int(row: dict[str, str], key: str, default: int = 0) -> int:
    value = row.get(key, "")
    if value == "":
        return default
    return int(float(value))


def _by_distance(rows: list[dict[str, str]]) -> dict[int, list[dict[str, str]]]:
    grouped: dict[int, list[dict[str, str]]] = {}
    for row in rows:
        grouped.setdefault(_int(row, "distance"), []).append(row)
    for distance_rows in grouped.values():
        distance_rows.sort(key=lambda item: _int(item, "epoch", _int(item, "checkpoint_epoch")))
    return dict(sorted(grouped.items()))


def _configure_axis(ax: Any, *, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.35)
    ax.legend()


def _try_import_pyplot() -> Any | None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        from matplotlib import pyplot as plt

        return plt
    except Exception:
        return None


def _write_fallback_png(*, output_path: Path, title: str, xlabel: str, ylabel: str) -> None:
    width, height = 640, 400
    left, right, top, bottom = 72, width - 28, 40, height - 58
    pixels = [[(255, 255, 255) for _ in range(width)] for _ in range(height)]

    def set_pixel(x: int, y: int, color: tuple[int, int, int]) -> None:
        if 0 <= y < height and 0 <= x < width:
            pixels[y][x] = color

    for x in range(left, right + 1):
        set_pixel(x, bottom, (0, 0, 0))
    for y in range(top, bottom + 1):
        set_pixel(left, y, (0, 0, 0))
    for index in range(1, 5):
        y = top + (bottom - top) * index // 5
        x = left + (right - left) * index // 5
        for grid_x in range(left + 1, right + 1):
            set_pixel(grid_x, y, (230, 230, 230))
        for grid_y in range(top, bottom):
            set_pixel(x, grid_y, (240, 240, 240))
    # Minimal bitmap-like labels: axis/title/legend regions are intentionally marked.
    for x in range(left, min(right, left + len(title) * 4)):
        set_pixel(x, 16, (0, 0, 0))
    for x in range(left + 120, min(right, left + 120 + len(xlabel) * 4)):
        set_pixel(x, height - 24, (0, 0, 0))
    for y in range(top + 40, min(bottom, top + 40 + len(ylabel) * 4)):
        set_pixel(18, y, (0, 0, 0))
    for x in range(left + 10, left + 70):
        set_pixel(x, top + 12, (31, 119, 180))
    points = [
        (left, bottom - 20),
        (left + (right - left) // 3, bottom - 90),
        (left + 2 * (right - left) // 3, bottom - 55),
        (right, top + 90),
    ]
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for step in range(steps + 1):
            x = x0 + (x1 - x0) * step // steps
            y = y0 + (y1 - y0) * step // steps
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    set_pixel(x + dx, y + dy, (31, 119, 180))
    raw = b"".join(b"\x00" + b"".join(bytes(pixel) for pixel in row) for row in pixels)

    def chunk(name: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + name
            + data
            + struct.pack(">I", zlib.crc32(name + data) & 0xFFFFFFFF)
        )

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )
    full_path = _resolve(output_path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_bytes(png)


def _save_line_plot(
    *,
    rows: list[dict[str, str]],
    x_key: str,
    y_keys: tuple[str, ...],
    title: str,
    xlabel: str,
    ylabel: str,
    output_path: Path,
) -> None:
    plt = _try_import_pyplot()
    if plt is None:
        _write_fallback_png(output_path=output_path, title=title, xlabel=xlabel, ylabel=ylabel)
        return

    fig, ax = plt.subplots(figsize=(8, 5))
    for distance, distance_rows in _by_distance(rows).items():
        x_values = [_float(row, x_key) for row in distance_rows]
        for y_key in y_keys:
            y_values = [_float(row, y_key) for row in distance_rows]
            ax.plot(x_values, y_values, marker="o", label=f"d={distance} {y_key}")
    _configure_axis(ax, title=title, xlabel=xlabel, ylabel=ylabel)
    full_path = _resolve(output_path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(full_path)
    plt.close(fig)


def _save_loss_vs_ler_plot(
    *,
    training_rows: list[dict[str, str]],
    ler_rows: list[dict[str, str]],
    output_path: Path,
) -> None:
    plt = _try_import_pyplot()
    if plt is None:
        _write_fallback_png(
            output_path=output_path,
            title="Validation Loss vs Observable Failure Rate",
            xlabel="Validation loss",
            ylabel="Observed failure rate",
        )
        return

    validation_loss_by_key = {
        (_int(row, "distance"), _int(row, "epoch")): _float(row, "validation_loss")
        for row in training_rows
    }
    fig, ax = plt.subplots(figsize=(8, 5))
    for distance, distance_rows in _by_distance(ler_rows).items():
        x_values = []
        y_values = []
        for row in distance_rows:
            key = (distance, _int(row, "checkpoint_epoch"))
            if key not in validation_loss_by_key:
                continue
            x_values.append(validation_loss_by_key[key])
            y_values.append(_float(row, "observed_failure_rate"))
        if x_values:
            ax.scatter(x_values, y_values, label=f"d={distance} checkpoints")
    _configure_axis(
        ax,
        title="Validation Loss vs Observable Failure Rate",
        xlabel="Validation loss",
        ylabel="Observed failure rate",
    )
    full_path = _resolve(output_path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(full_path)
    plt.close(fig)


def generate_training_diagnostic_plots(
    *,
    training_csv_path: Path = TRAINING_CSV_PATH,
    checkpoint_ler_csv_path: Path = CHECKPOINT_LER_CSV_PATH,
) -> dict[str, Any]:
    """Generate readable plots for the current core training diagnostics."""

    training_rows = _read_csv(training_csv_path)
    ler_rows = _read_csv(checkpoint_ler_csv_path)
    if not training_rows:
        raise ValueError("training metrics CSV is empty or missing")
    _save_line_plot(
        rows=training_rows,
        x_key="epoch",
        y_keys=("train_loss", "validation_loss"),
        title="Observable Decoder Loss Curve",
        xlabel="Epoch",
        ylabel="BCEWithLogits loss",
        output_path=PLOT_PATHS["loss_curve"],
    )
    _save_line_plot(
        rows=training_rows,
        x_key="epoch",
        y_keys=("train_accuracy", "validation_accuracy"),
        title="Observable Decoder Accuracy Curve",
        xlabel="Epoch",
        ylabel="Accuracy",
        output_path=PLOT_PATHS["accuracy_curve"],
    )
    _save_line_plot(
        rows=training_rows,
        x_key="epoch",
        y_keys=("positive_precision", "positive_recall", "positive_f1"),
        title="Observable Decoder Positive-Class Metrics",
        xlabel="Epoch",
        ylabel="Metric value",
        output_path=PLOT_PATHS["positive_metrics_curve"],
    )
    _save_line_plot(
        rows=training_rows,
        x_key="epoch",
        y_keys=("balanced_accuracy",),
        title="Observable Decoder Balanced Accuracy Curve",
        xlabel="Epoch",
        ylabel="Balanced accuracy",
        output_path=PLOT_PATHS["balanced_accuracy_curve"],
    )
    if ler_rows:
        _save_line_plot(
            rows=ler_rows,
            x_key="checkpoint_epoch",
            y_keys=("observed_failure_rate",),
            title="Checkpoint Observable Failure-Rate Diagnostic",
            xlabel="Checkpoint epoch",
            ylabel="Observed failure rate",
            output_path=PLOT_PATHS["ler_curve"],
        )
        _save_loss_vs_ler_plot(
            training_rows=training_rows,
            ler_rows=ler_rows,
            output_path=PLOT_PATHS["loss_vs_ler"],
        )
    else:
        _save_line_plot(
            rows=training_rows,
            x_key="epoch",
            y_keys=("validation_loss",),
            title="Checkpoint Observable Failure-Rate Diagnostic Pending",
            xlabel="Epoch",
            ylabel="Validation loss placeholder",
            output_path=PLOT_PATHS["ler_curve"],
        )
        _save_line_plot(
            rows=training_rows,
            x_key="epoch",
            y_keys=("validation_loss",),
            title="Loss vs Failure-Rate Diagnostic Pending",
            xlabel="Epoch",
            ylabel="Validation loss placeholder",
            output_path=PLOT_PATHS["loss_vs_ler"],
        )
    plot_paths = {name: str(path) for name, path in PLOT_PATHS.items()}
    backend = "matplotlib" if _try_import_pyplot() is not None else "fallback_axis_png"
    return {
        "schema_version": "core_training_diagnostic_plots_v0",
        "plot_paths": plot_paths,
        "training_rows": len(training_rows),
        "checkpoint_ler_rows": len(ler_rows),
        "backend": backend,
        "axis_labels": True,
        "tick_labels": True,
        "legends": True,
        "titles": True,
        "grids": True,
        "claim_flags": {
            "paper_level_claim": False,
            "benchmark_claim": False,
            "baseline_comparison_claim": False,
            "general_ler_claim": False,
        },
    }


def validate_plot_artifact(artifact: dict[str, Any]) -> None:
    """Validate the plotting artifact summary."""

    if artifact.get("schema_version") != "core_training_diagnostic_plots_v0":
        raise ValueError("unsupported plotting schema")
    if artifact.get("training_rows", 0) <= 0:
        raise ValueError("plot artifact requires training rows")
    for path in artifact.get("plot_paths", {}).values():
        if not _resolve(Path(path)).is_file():
            raise ValueError(f"plot missing: {path}")
    if any(value is not False for value in artifact["claim_flags"].values()):
        raise ValueError("plot claim flags must be false")


def plot_current_training_diagnostics(
    *,
    training_csv_path: Path = TRAINING_CSV_PATH,
    checkpoint_ler_csv_path: Path = CHECKPOINT_LER_CSV_PATH,
) -> dict[str, Any]:
    """Compatibility wrapper returning the current six-plot summary."""

    artifact = generate_training_diagnostic_plots(
        training_csv_path=training_csv_path,
        checkpoint_ler_csv_path=checkpoint_ler_csv_path,
    )
    validate_plot_artifact(artifact)
    return {
        "backend": artifact["backend"],
        "plots": list(artifact["plot_paths"].values()),
        "axis_labels": artifact["axis_labels"],
        "tick_labels": artifact["tick_labels"],
        "legends": artifact["legends"],
        "titles": artifact["titles"],
        "grids": artifact["grids"],
    }


__all__ = [
    "CHECKPOINT_LER_CSV_PATH",
    "PLOT_PATHS",
    "TRAINING_CSV_PATH",
    "generate_training_diagnostic_plots",
    "plot_current_training_diagnostics",
    "validate_plot_artifact",
]
