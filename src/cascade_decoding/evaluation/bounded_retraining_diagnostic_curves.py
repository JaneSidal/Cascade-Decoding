"""B174 bounded retraining diagnostic curves or unavailable diagnosis."""

from __future__ import annotations

import csv
import importlib.util
import io
import json
import math
from pathlib import Path
import struct
from typing import Any, Final
import zlib


SCHEMA_VERSION: Final[str] = "bounded_retraining_diagnostic_curves_v0"
GATE: Final[str] = "B174PSXTR"
PURPOSE: Final[str] = "bounded retraining diagnostic curves"
CLAIM_SCOPE: Final[str] = "diagnostic only"
CURRENT_HEAD: Final[str] = "a455f776050aab0d400a11934a651b87c3c08d4b"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
DISTANCES: Final[tuple[int, int]] = (3, 5)
TRAINING_CONFIG: Final[dict[str, int]] = {
    "max_epochs": 3,
    "train_sample_count": 16,
    "validation_sample_count": 16,
    "batch_size": 8,
    "seed": 1740,
}
LIMITATIONS: Final[tuple[str, ...]] = (
    "bounded diagnostic only",
    "small sample count",
    "small epoch count",
    "not a paper-level LER claim",
    "not a baseline comparison",
    "not a runtime benchmark",
)

JSON_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/bounded_retraining_d3_d5_metrics.json"
)
CSV_PATH: Final[Path] = Path(
    "artifacts/tables/bounded_retraining_d3_d5_metrics_table.csv"
)
LOSS_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/bounded_retraining_d3_d5_loss_curve.png"
)
ACCURACY_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/bounded_retraining_d3_d5_accuracy_curve.png"
)
POSITIVE_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/bounded_retraining_d3_d5_positive_metrics_curve.png"
)
BALANCED_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/bounded_retraining_d3_d5_balanced_accuracy_curve.png"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_retraining_d3_d5_diagnostic_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    CSV_PATH,
    LOSS_PLOT_PATH,
    ACCURACY_PLOT_PATH,
    POSITIVE_PLOT_PATH,
    BALANCED_PLOT_PATH,
    REPORT_PATH,
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "gate",
    "distance",
    "epoch",
    "train_loss",
    "validation_loss",
    "train_accuracy",
    "validation_accuracy",
    "positive_precision",
    "positive_recall",
    "positive_f1",
    "balanced_accuracy",
    "tp",
    "tn",
    "fp",
    "fn",
    "train_sample_count",
    "validation_sample_count",
    "batch_size",
    "seed",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _write_text(path: Path, text: str) -> None:
    full_path = _root() / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(text, encoding="utf-8")


def _write_bytes(path: Path, content: bytes) -> None:
    full_path = _root() / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_bytes(content)


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B174 artifact already exists: {path}")


def _missing_imports() -> list[str]:
    required = ("torch", "stim")
    return [name for name in required if importlib.util.find_spec(name) is None]


def _blank_png() -> bytes:
    # 1x1 transparent PNG used only as an unavailable diagnostic placeholder.
    return (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
        b"\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4"
        b"\x89\x00\x00\x00\rIDATx\x9cc````\x00\x00\x00\x05"
        b"\x00\x01\xa5\xf6E@\x00\x00\x00\x00IEND\xaeB`\x82"
    )


def _safe_ratio(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return 0.0
    return numerator / denominator


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(float(value))


def _binary_metrics(logits: Any, targets: Any) -> dict[str, Any]:
    import torch

    predictions = (logits >= 0).to(dtype=torch.int64)
    target_bits = targets.to(dtype=torch.int64)
    total = int(target_bits.numel())
    correct = int((predictions == target_bits).sum().detach().cpu().item())
    tp = int(((predictions == 1) & (target_bits == 1)).sum().detach().cpu().item())
    tn = int(((predictions == 0) & (target_bits == 0)).sum().detach().cpu().item())
    fp = int(((predictions == 1) & (target_bits == 0)).sum().detach().cpu().item())
    fn = int(((predictions == 0) & (target_bits == 1)).sum().detach().cpu().item())
    precision = _safe_ratio(tp, tp + fp)
    recall = _safe_ratio(tp, tp + fn)
    f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
    tpr = _safe_ratio(tp, tp + fn)
    tnr = _safe_ratio(tn, tn + fp)
    balanced = (tpr + tnr) / 2
    return {
        "accuracy": correct / total,
        "positive_precision": precision,
        "positive_recall": recall,
        "positive_f1": f1,
        "balanced_accuracy": balanced,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
    }


def _make_supervised_tensors(*, distance: int, shots: int, seed: int):
    import torch

    from cascade_decoding.adapters.stim_supervised import (
        dets_and_obs_to_supervised_batch,
    )
    from cascade_decoding.data.stim_generator import (
        make_rotated_memory_circuit,
        sample_dets_and_obs,
    )
    from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
    from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry

    task = "surface_code:rotated_memory_x"
    rounds = distance
    noise = {
        "after_clifford_depolarization": 0.05,
        "after_reset_flip_probability": 0.05,
        "before_measure_flip_probability": 0.05,
        "before_round_data_depolarization": 0.05,
    }
    geometry = make_rotated_surface_code_geometry(
        distance=distance,
        rounds=rounds,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    circuit = make_rotated_memory_circuit(
        task=task,
        distance=distance,
        rounds=rounds,
        **noise,
    )
    supervised = None
    sample = None
    for seed_offset in range(20):
        sample = sample_dets_and_obs(
            task=task,
            distance=distance,
            rounds=rounds,
            shots=shots,
            seed=seed + seed_offset,
            **noise,
        )
        candidate = dets_and_obs_to_supervised_batch(
            sample.dets_and_obs,
            num_detectors=sample.num_detectors,
            num_observables=sample.num_observables,
            detector_lattice_shape=geometry.detector_lattice_shape,
            detector_lattice_coords=_detector_lattice_coords(circuit),
        )
        gt_obs = torch.as_tensor(candidate.gt_obs, dtype=torch.float32)
        positives = int((gt_obs == 1).sum().detach().cpu().item())
        negatives = int((gt_obs == 0).sum().detach().cpu().item())
        if positives > 0 and negatives > 0:
            supervised = candidate
            break
    if supervised is None or sample is None:
        raise ValueError("bounded diagnostic sample must contain both label classes")
    return (
        geometry,
        torch.as_tensor(supervised.detector_lattice, dtype=torch.float32),
        torch.as_tensor(supervised.gt_obs, dtype=torch.float32),
    )


def _round_metric(value: float | None) -> float | None:
    if value is None:
        return None
    return round(float(value), 8)


def _train_distance(distance: int) -> list[dict[str, Any]]:
    import torch

    from cascade_decoding.models.torch_cascade import (
        TorchCascadeSurface,
        TorchCascadeSurfaceConfig,
    )

    torch.manual_seed(TRAINING_CONFIG["seed"] + distance)
    train_geometry, train_x, train_y = _make_supervised_tensors(
        distance=distance,
        shots=TRAINING_CONFIG["train_sample_count"],
        seed=TRAINING_CONFIG["seed"] + distance * 10,
    )
    val_geometry, val_x, val_y = _make_supervised_tensors(
        distance=distance,
        shots=TRAINING_CONFIG["validation_sample_count"],
        seed=TRAINING_CONFIG["seed"] + distance * 10 + 1,
    )
    if val_geometry.detector_lattice_shape != train_geometry.detector_lattice_shape:
        raise ValueError("validation geometry mismatch")
    model = TorchCascadeSurface(
        geometry=train_geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=8,
            num_conv_layers=1,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )
    optimizer = torch.optim.SGD(model.parameters(), lr=0.001)
    criterion = torch.nn.BCEWithLogitsLoss()
    epochs: list[dict[str, Any]] = []
    for epoch in range(1, TRAINING_CONFIG["max_epochs"] + 1):
        model.train()
        optimizer.zero_grad()
        train_logits = model(train_x)
        train_loss = criterion(train_logits, train_y)
        if train_loss.ndim != 0 or not torch.isfinite(train_loss).item():
            raise FloatingPointError("train loss must be finite")
        train_metrics = _binary_metrics(train_logits.detach(), train_y)
        train_loss.backward()
        optimizer.step()

        model.eval()
        with torch.no_grad():
            val_logits = model(val_x)
            val_loss = criterion(val_logits, val_y)
        if val_loss.ndim != 0 or not torch.isfinite(val_loss).item():
            raise FloatingPointError("validation loss must be finite")
        val_metrics = _binary_metrics(val_logits.detach(), val_y)
        epochs.append(
            {
                "epoch": epoch,
                "train_loss": _round_metric(float(train_loss.detach().cpu().item())),
                "validation_loss": _round_metric(float(val_loss.detach().cpu().item())),
                "train_accuracy": _round_metric(train_metrics["accuracy"]),
                "validation_accuracy": _round_metric(val_metrics["accuracy"]),
                "positive_precision": _round_metric(
                    val_metrics["positive_precision"]
                ),
                "positive_recall": _round_metric(val_metrics["positive_recall"]),
                "positive_f1": _round_metric(val_metrics["positive_f1"]),
                "balanced_accuracy": _round_metric(val_metrics["balanced_accuracy"]),
                "tp": val_metrics["tp"],
                "tn": val_metrics["tn"],
                "fp": val_metrics["fp"],
                "fn": val_metrics["fn"],
            }
        )
    return epochs


def _build_unavailable_artifact(missing_imports: list[str]) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "gate": GATE,
        "purpose": PURPOSE,
        "status": "unavailable_missing_runtime_dependency",
        "actual_retraining_executed": False,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "claim_scope": CLAIM_SCOPE,
        "paper_level_claim": False,
        "benchmark_claim": False,
        "ler_claim": False,
        "distances": list(DISTANCES),
        "training_config": dict(TRAINING_CONFIG),
        "per_distance": {
            "d3": {"epochs": [], "status": "unavailable_missing_runtime_dependency"},
            "d5": {"epochs": [], "status": "unavailable_missing_runtime_dependency"},
        },
        "plots": {
            "loss_curve": str(LOSS_PLOT_PATH),
            "accuracy_curve": str(ACCURACY_PLOT_PATH),
            "positive_metrics_curve": str(POSITIVE_PLOT_PATH),
            "balanced_accuracy_curve": str(BALANCED_PLOT_PATH),
        },
        "limitations": list(LIMITATIONS),
        "unavailable_diagnostic": {
            "missing_imports": missing_imports,
            "missing_files": [],
            "failed_preconditions": [
                "bounded retraining requires torch and stim runtime imports"
            ],
            "inspected_source_paths": [
                "src/cascade_decoding/training/torch_step.py",
                "src/cascade_decoding/models/torch_cascade.py",
                "src/cascade_decoding/data/stim_generator.py",
                "src/cascade_decoding/adapters/stim_supervised.py",
            ],
            "recommended_repair_boundary": (
                "install or activate the repository runtime with torch and stim, "
                "then rerun B174PSXTR without changing claim scope"
            ),
        },
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
    }


def _build_available_artifact() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "gate": GATE,
        "purpose": PURPOSE,
        "status": "completed_bounded_retraining_diagnostic_curves",
        "actual_retraining_executed": True,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "claim_scope": CLAIM_SCOPE,
        "paper_level_claim": False,
        "benchmark_claim": False,
        "ler_claim": False,
        "distances": list(DISTANCES),
        "training_config": dict(TRAINING_CONFIG),
        "per_distance": {
            f"d{distance}": {"epochs": _train_distance(distance)}
            for distance in DISTANCES
        },
        "plots": {
            "loss_curve": str(LOSS_PLOT_PATH),
            "accuracy_curve": str(ACCURACY_PLOT_PATH),
            "positive_metrics_curve": str(POSITIVE_PLOT_PATH),
            "balanced_accuracy_curve": str(BALANCED_PLOT_PATH),
        },
        "limitations": list(LIMITATIONS),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
    }


def _metric_rows(artifact: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for distance in DISTANCES:
        for epoch in artifact["per_distance"][f"d{distance}"]["epochs"]:
            rows.append(
                {
                    "gate": GATE,
                    "distance": distance,
                    "epoch": epoch["epoch"],
                    "train_loss": epoch["train_loss"],
                    "validation_loss": epoch["validation_loss"],
                    "train_accuracy": epoch["train_accuracy"],
                    "validation_accuracy": epoch["validation_accuracy"],
                    "positive_precision": epoch["positive_precision"],
                    "positive_recall": epoch["positive_recall"],
                    "positive_f1": epoch["positive_f1"],
                    "balanced_accuracy": epoch["balanced_accuracy"],
                    "tp": epoch["tp"],
                    "tn": epoch["tn"],
                    "fp": epoch["fp"],
                    "fn": epoch["fn"],
                    "train_sample_count": TRAINING_CONFIG["train_sample_count"],
                    "validation_sample_count": TRAINING_CONFIG[
                        "validation_sample_count"
                    ],
                    "batch_size": TRAINING_CONFIG["batch_size"],
                    "seed": TRAINING_CONFIG["seed"],
                }
            )
    return rows


def build_metrics_table(artifact: dict[str, Any]) -> str:
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(_metric_rows(artifact))
    return output.getvalue()


def build_report(artifact: dict[str, Any]) -> str:
    status = artifact["status"]
    lines = [
        "# B174PSXTR Bounded Retraining Diagnostic Curves",
        "",
        "## Purpose",
        "This is bounded retraining diagnostic only. It checks whether the model learns at all under a small d=3/d=5 setup.",
        "",
        "## Scope",
        "- This does not establish paper-level LER.",
        "- This does not establish superiority over PyMatching.",
        "- This does not establish runtime performance.",
        "- This does not compare against published paper results.",
        "",
        "## Status",
        f"- Status: `{status}`",
    ]
    if status != "completed_bounded_retraining_diagnostic_curves":
        diag = artifact["unavailable_diagnostic"]
        lines.extend(
            [
                f"- Missing imports: {diag['missing_imports']}",
                f"- Failed preconditions: {diag['failed_preconditions']}",
                f"- Recommended repair boundary: {diag['recommended_repair_boundary']}",
                "- Train/validation curves were not computed and no learning claim is made.",
            ]
        )
    else:
        lines.append("- Real bounded retraining executed: yes")
        for distance in DISTANCES:
            epochs = artifact["per_distance"][f"d{distance}"]["epochs"]
            first = epochs[0]
            last = epochs[-1]
            lines.extend(
                [
                    f"## d={distance} Summary",
                    f"- Epochs: {len(epochs)}",
                    f"- Train loss: {first['train_loss']} -> {last['train_loss']}",
                    f"- Validation loss: {first['validation_loss']} -> {last['validation_loss']}",
                    f"- Train accuracy: {first['train_accuracy']} -> {last['train_accuracy']}",
                    f"- Validation accuracy: {first['validation_accuracy']} -> {last['validation_accuracy']}",
                    f"- Final positive precision/recall/F1: {last['positive_precision']} / {last['positive_recall']} / {last['positive_f1']}",
                    f"- Final balanced accuracy: {last['balanced_accuracy']}",
                ]
            )
    lines.extend(
        [
            "",
            "## Positive-Class Behavior",
            "Previous bounded diagnostic had TP=0 and FN=4; this gate explicitly flags positive precision, recall, F1, and balanced accuracy.",
            "",
            "## Generated Artifacts",
        ]
    )
    lines.extend(f"- `{path}`" for path in GENERATED_ARTIFACT_PATHS)
    lines.extend(
        [
            "",
            "## Limitations",
        ]
    )
    lines.extend(f"- {item}" for item in LIMITATIONS)
    lines.extend(
        [
            "",
            "## Next Gate",
            "B175PSXTR - bounded LER diagnostic from selected retrained checkpoint",
        ]
    )
    return "\n".join(lines) + "\n"


def _plot_with_matplotlib(artifact: dict[str, Any]) -> bool:
    if importlib.util.find_spec("matplotlib") is None:
        return False
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def series(distance: int, key: str) -> tuple[list[int], list[float]]:
        epochs = artifact["per_distance"][f"d{distance}"]["epochs"]
        return [int(row["epoch"]) for row in epochs], [float(row[key]) for row in epochs]

    plot_specs = [
        (LOSS_PLOT_PATH, ("train_loss", "validation_loss"), "loss"),
        (ACCURACY_PLOT_PATH, ("train_accuracy", "validation_accuracy"), "accuracy"),
        (
            POSITIVE_PLOT_PATH,
            ("positive_precision", "positive_recall", "positive_f1"),
            "positive metric value",
        ),
        (BALANCED_PLOT_PATH, ("balanced_accuracy",), "balanced accuracy"),
    ]
    for path, keys, ylabel in plot_specs:
        plt.figure(figsize=(7, 4))
        for distance in DISTANCES:
            for key in keys:
                x, y = series(distance, key)
                plt.plot(x, y, marker="o", label=f"d={distance} {key}")
        plt.xlabel("epoch")
        plt.ylabel(ylabel)
        plt.title(f"B174 bounded d=3/d=5 {ylabel} curve")
        plt.legend()
        plt.tight_layout()
        full_path = _root() / path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(full_path)
        plt.close()
    return True


def _write_png(path: Path, pixels: list[list[tuple[int, int, int]]]) -> None:
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(
        b"\x00" + b"".join(bytes(pixel) for pixel in row) for row in pixels
    )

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
    _write_bytes(path, png)


def _draw_line(
    pixels: list[list[tuple[int, int, int]]],
    points: list[tuple[int, int]],
    color: tuple[int, int, int],
) -> None:
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if 0 <= y < len(pixels) and 0 <= x < len(pixels[0]):
                pixels[y][x] = color
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


def _write_simple_curve_plot(
    artifact: dict[str, Any],
    path: Path,
    keys: tuple[str, ...],
    *,
    fixed_range: tuple[float, float] | None = None,
) -> None:
    width = 640
    height = 360
    left = 52
    right = width - 24
    top = 24
    bottom = height - 42
    pixels = [[(255, 255, 255) for _ in range(width)] for _ in range(height)]
    for x in range(left, right + 1):
        pixels[bottom][x] = (0, 0, 0)
    for y in range(top, bottom + 1):
        pixels[y][left] = (0, 0, 0)
    colors = (
        (31, 119, 180),
        (255, 127, 14),
        (44, 160, 44),
        (214, 39, 40),
        (148, 103, 189),
        (140, 86, 75),
    )
    series_values: list[tuple[str, int, list[float]]] = []
    for distance in DISTANCES:
        epochs = artifact["per_distance"][f"d{distance}"]["epochs"]
        for key in keys:
            series_values.append(
                (key, distance, [float(row[key]) for row in epochs])
            )
    all_values = [value for _, _, values in series_values for value in values]
    if fixed_range is None:
        min_value = min(all_values)
        max_value = max(all_values)
        if min_value == max_value:
            min_value -= 0.1
            max_value += 0.1
    else:
        min_value, max_value = fixed_range
    max_epoch = max(
        int(row["epoch"])
        for distance in DISTANCES
        for row in artifact["per_distance"][f"d{distance}"]["epochs"]
    )
    for index, (_, distance, values) in enumerate(series_values):
        epochs = artifact["per_distance"][f"d{distance}"]["epochs"]
        points = []
        for row, value in zip(epochs, values, strict=True):
            epoch = int(row["epoch"])
            x = left + round((epoch - 1) / max(1, max_epoch - 1) * (right - left))
            y = bottom - round(
                (value - min_value) / (max_value - min_value) * (bottom - top)
            )
            points.append((x, y))
        _draw_line(pixels, points, colors[index % len(colors)])
        for x, y in points:
            for yy in range(y - 2, y + 3):
                for xx in range(x - 2, x + 3):
                    if 0 <= yy < height and 0 <= xx < width:
                        pixels[yy][xx] = colors[index % len(colors)]
    _write_png(path, pixels)


def _plot_with_stdlib(artifact: dict[str, Any]) -> None:
    _write_simple_curve_plot(
        artifact,
        LOSS_PLOT_PATH,
        ("train_loss", "validation_loss"),
    )
    _write_simple_curve_plot(
        artifact,
        ACCURACY_PLOT_PATH,
        ("train_accuracy", "validation_accuracy"),
        fixed_range=(0.0, 1.0),
    )
    _write_simple_curve_plot(
        artifact,
        POSITIVE_PLOT_PATH,
        ("positive_precision", "positive_recall", "positive_f1"),
        fixed_range=(0.0, 1.0),
    )
    _write_simple_curve_plot(
        artifact,
        BALANCED_PLOT_PATH,
        ("balanced_accuracy",),
        fixed_range=(0.0, 1.0),
    )


def _write_plot_artifacts(artifact: dict[str, Any]) -> None:
    if artifact["status"] == "completed_bounded_retraining_diagnostic_curves":
        if _plot_with_matplotlib(artifact):
            return
        _plot_with_stdlib(artifact)
        return
    for path in (LOSS_PLOT_PATH, ACCURACY_PLOT_PATH, POSITIVE_PLOT_PATH, BALANCED_PLOT_PATH):
        _write_bytes(path, _blank_png())


def validate_artifact(artifact: dict[str, Any]) -> None:
    required = {
        "schema_version",
        "gate",
        "purpose",
        "claim_scope",
        "paper_level_claim",
        "benchmark_claim",
        "ler_claim",
        "distances",
        "training_config",
        "per_distance",
        "plots",
        "limitations",
    }
    if not required <= set(artifact):
        raise ValueError("B174 JSON schema mismatch")
    if artifact["gate"] != GATE:
        raise ValueError("B174 gate mismatch")
    if artifact["distances"] != [3, 5]:
        raise ValueError("B174 distance list mismatch")
    if artifact["paper_level_claim"] or artifact["benchmark_claim"] or artifact["ler_claim"]:
        raise ValueError("B174 claim boundary mismatch")
    if artifact.get("status") == "completed_bounded_retraining_diagnostic_curves":
        if artifact.get("actual_retraining_executed") is not True:
            raise ValueError("B174 actual retraining execution flag mismatch")
        for distance in DISTANCES:
            epochs = artifact["per_distance"][f"d{distance}"]["epochs"]
            if not epochs:
                raise ValueError("B174 epoch records missing")
            for row in epochs:
                for key in ("train_loss", "validation_loss"):
                    if not _finite(row[key]):
                        raise ValueError(f"B174 non-finite loss: {key}")
                for key in (
                    "train_accuracy",
                    "validation_accuracy",
                    "positive_precision",
                    "positive_recall",
                    "positive_f1",
                    "balanced_accuracy",
                ):
                    value = row[key]
                    if value is not None and not (0.0 <= float(value) <= 1.0):
                        raise ValueError(f"B174 metric out of range: {key}")
                for key in ("tp", "tn", "fp", "fn"):
                    if not isinstance(row[key], int) or row[key] < 0:
                        raise ValueError(f"B174 invalid confusion count: {key}")
    else:
        if artifact.get("actual_retraining_executed") is not False:
            raise ValueError("B174 unavailable retraining execution flag mismatch")
        diag = artifact.get("unavailable_diagnostic", {})
        if not diag.get("missing_imports") and not diag.get("failed_preconditions"):
            raise ValueError("B174 unavailable diagnostic missing blocker evidence")


def validate_generated_files(artifact: dict[str, Any]) -> None:
    validate_artifact(artifact)
    for path in GENERATED_ARTIFACT_PATHS:
        if not (_root() / path).is_file():
            raise FileNotFoundError(f"B174 generated artifact missing: {path}")


def run_bounded_retraining_diagnostic_curves() -> dict[str, Any]:
    """Run bounded retraining diagnostics or emit structured unavailable evidence."""

    missing = _missing_imports()
    artifact = _build_unavailable_artifact(missing) if missing else _build_available_artifact()
    validate_artifact(artifact)
    _write_text(JSON_PATH, json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    _write_text(CSV_PATH, build_metrics_table(artifact))
    _write_plot_artifacts(artifact)
    _write_text(REPORT_PATH, build_report(artifact))
    validate_generated_files(artifact)
    return artifact


def main() -> None:
    run_bounded_retraining_diagnostic_curves()


if __name__ == "__main__":
    main()
