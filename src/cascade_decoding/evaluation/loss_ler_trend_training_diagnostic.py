"""B177 loss and LER trend training diagnostic."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import io
import json
import math
from pathlib import Path
import struct
from typing import Any, Final
import zlib

import torch

from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
from cascade_decoding.checkpoints.schema import make_minimal_checkpoint_payload
from cascade_decoding.checkpoints.torch_io import load_checkpoint_payload, save_checkpoint_payload
from cascade_decoding.data.stim_generator import make_rotated_memory_circuit, sample_dets_and_obs
from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


SCHEMA_VERSION: Final[str] = "loss_ler_trend_training_diagnostic_v0"
LER_SCHEMA_VERSION: Final[str] = "loss_ler_trend_checkpoint_ler_v0"
GATE: Final[str] = "B177PSXTR"
CURRENT_HEAD: Final[str] = "6e1d090f8d82274d4aab018e210d16fcfcb0431f"
CLAIM_SCOPE: Final[str] = "diagnostic only"
DISTANCES: Final[tuple[int, int]] = (3, 5)
SWEEP_CONFIGS: Final[tuple[dict[str, int | str], ...]] = (
    {"config_id": "G", "train_sample_count": 2048, "validation_sample_count": 1024, "epochs": 100},
)
CHECKPOINT_EPOCHS: Final[tuple[int, ...]] = (10, 20, 40, 60, 80, 100)
EPOCH_ZERO_CHECKPOINT_SUPPORTED: Final[bool] = False
SEED: Final[int] = 1770
LER_SAMPLE_COUNT: Final[int] = 200
TASK: Final[str] = "surface_code:rotated_memory_x"
NOISE: Final[dict[str, float]] = {
    "after_clifford_depolarization": 0.05,
    "after_reset_flip_probability": 0.05,
    "before_measure_flip_probability": 0.05,
    "before_round_data_depolarization": 0.05,
}
MODEL_CONFIG: Final[dict[str, int | str]] = {
    "hidden_dim": 8,
    "num_conv_layers": 1,
    "conv_kernel_size": 3,
    "temporal_aggregation": "last",
}

TRAINING_JSON_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/loss_ler_trend_training_metrics.json"
)
TRAINING_CSV_PATH: Final[Path] = Path(
    "artifacts/tables/loss_ler_trend_training_metrics_table.csv"
)
LOSS_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/loss_ler_trend_loss_curve.png"
)
ACCURACY_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/loss_ler_trend_accuracy_curve.png"
)
POSITIVE_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/loss_ler_trend_positive_metrics_curve.png"
)
BALANCED_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/loss_ler_trend_balanced_accuracy_curve.png"
)
LER_JSON_PATH: Final[Path] = Path(
    "artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler.json"
)
LER_CSV_PATH: Final[Path] = Path(
    "artifacts/tables/loss_ler_trend_checkpoint_ler_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/loss_ler_trend_training_diagnostic_report.md"
)
PER_SAMPLE_PATH: Final[Path] = Path(
    "artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler_per_sample.jsonl"
)
LER_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/loss_ler_trend_ler_curve.png"
)
LOSS_VS_LER_PLOT_PATH: Final[Path] = Path(
    "artifacts/plots/loss_ler_trend_loss_vs_ler_scatter.png"
)
CHECKPOINT_PATHS: Final[dict[tuple[int, int], Path]] = {
    (distance, epoch): Path(
        f"artifacts/checkpoints/loss_ler_trend_d{distance}_epoch_{epoch:03d}.pt"
    )
    for distance in DISTANCES
    for epoch in CHECKPOINT_EPOCHS
}
B176_BASELINES: Final[dict[str, dict[str, float]]] = {
    "d3": {"balanced_accuracy": 0.5226912, "observed_failure_rate": 0.5},
    "d5": {"balanced_accuracy": 0.5, "observed_failure_rate": 0.53},
}
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    TRAINING_JSON_PATH,
    TRAINING_CSV_PATH,
    LOSS_PLOT_PATH,
    ACCURACY_PLOT_PATH,
    POSITIVE_PLOT_PATH,
    BALANCED_PLOT_PATH,
    LER_PLOT_PATH,
    LOSS_VS_LER_PLOT_PATH,
    LER_JSON_PATH,
    LER_CSV_PATH,
    REPORT_PATH,
    PER_SAMPLE_PATH,
    *tuple(CHECKPOINT_PATHS.values()),
)
LIMITATIONS: Final[list[str]] = [
    "bounded diagnostic only",
    "not a paper-level LER claim",
    "not a baseline comparison",
    "not a runtime benchmark",
    "single deterministic seed",
    "LER diagnostic uses scheduled checkpoints only",
    "epoch 0 checkpoint was omitted because this checkpoint schema stores trained epoch metadata",
]


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _write_text(path: Path, text: str) -> None:
    full_path = _root() / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(text, encoding="utf-8")


def _safe_ratio(numerator: int, denominator: int) -> float:
    if denominator == 0:
        return 0.0
    return numerator / denominator


def _round(value: float) -> float:
    return round(float(value), 8)


def _binary_metrics(logits: torch.Tensor, targets: torch.Tensor) -> dict[str, Any]:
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
    return {
        "accuracy": correct / total,
        "positive_precision": precision,
        "positive_recall": recall,
        "positive_f1": f1,
        "balanced_accuracy": (tpr + tnr) / 2,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
    }


def _make_supervised_tensors(*, distance: int, shots: int, seed: int):
    rounds = distance
    geometry = make_rotated_surface_code_geometry(
        distance=distance,
        rounds=rounds,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    circuit = make_rotated_memory_circuit(
        task=TASK,
        distance=distance,
        rounds=rounds,
        **NOISE,
    )
    supervised = None
    for seed_offset in range(25):
        sample = sample_dets_and_obs(
            task=TASK,
            distance=distance,
            rounds=rounds,
            shots=shots,
            seed=seed + seed_offset,
            **NOISE,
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
    if supervised is None:
        raise ValueError("bounded sample must contain both classes")
    return (
        geometry,
        torch.as_tensor(supervised.detector_lattice, dtype=torch.float32),
        torch.as_tensor(supervised.gt_obs, dtype=torch.float32),
    )


def _make_model(geometry) -> TorchCascadeSurface:
    return TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=int(MODEL_CONFIG["hidden_dim"]),
            num_conv_layers=int(MODEL_CONFIG["num_conv_layers"]),
            conv_kernel_size=int(MODEL_CONFIG["conv_kernel_size"]),
            temporal_aggregation=str(MODEL_CONFIG["temporal_aggregation"]),
        ),
    )


def _checkpoint_payload(
    *,
    distance: int,
    config: dict[str, Any],
    geometry,
    model: TorchCascadeSurface,
    final_epoch: dict[str, Any],
) -> dict[str, Any]:
    return make_minimal_checkpoint_payload(
        git_commit=CURRENT_HEAD,
        model_class="TorchCascadeSurface",
        model_config=dict(MODEL_CONFIG),
        model_state_dict=model.state_dict(),
        training_config={
            "gate": GATE,
            "config_id": config["config_id"],
            "epochs": config["epochs"],
            "train_sample_count": config["train_sample_count"],
            "validation_sample_count": config["validation_sample_count"],
            "seed": SEED,
            "final_epoch": final_epoch,
        },
        geometry_config={
            "distance": geometry.distance,
            "rounds": geometry.rounds,
            "memory_basis": geometry.memory_basis.value,
            "detector_lattice_shape": geometry.detector_lattice_shape,
            "num_obs": geometry.num_obs,
        },
        data_config={"task": TASK, "noise": dict(NOISE), "sweep": "loss_ler_trend"},
        task_config={"task": TASK},
        threshold_config={"threshold": 0.0, "logit_threshold_rule": "logits >= 0"},
        dependency_versions={"torch": str(torch.__version__)},
        random_seed_info={"seed": SEED},
        notes="B177 loss/LER trend checkpoint; no paper-level claim.",
    )


def _train_one_config(distance: int, config: dict[str, Any]) -> dict[str, Any]:
    torch.manual_seed(SEED + distance * 100 + ord(str(config["config_id"])[0]))
    geometry, train_x, train_y = _make_supervised_tensors(
        distance=distance,
        shots=int(config["train_sample_count"]),
        seed=SEED + distance * 1000 + int(config["epochs"]),
    )
    val_geometry, val_x, val_y = _make_supervised_tensors(
        distance=distance,
        shots=int(config["validation_sample_count"]),
        seed=SEED + distance * 1000 + int(config["epochs"]) + 500,
    )
    if val_geometry.detector_lattice_shape != geometry.detector_lattice_shape:
        raise ValueError("validation geometry mismatch")
    model = _make_model(geometry)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.001)
    criterion = torch.nn.BCEWithLogitsLoss()
    epochs: list[dict[str, Any]] = []
    checkpoints: list[dict[str, Any]] = []
    for epoch in range(1, int(config["epochs"]) + 1):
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
        epoch_row = {
            "distance": distance,
            "config_id": config["config_id"],
            "epoch": epoch,
            "train_sample_count": config["train_sample_count"],
            "validation_sample_count": config["validation_sample_count"],
            "train_loss": _round(float(train_loss.detach().cpu().item())),
            "validation_loss": _round(float(val_loss.detach().cpu().item())),
            "train_accuracy": _round(train_metrics["accuracy"]),
            "validation_accuracy": _round(val_metrics["accuracy"]),
            "positive_precision": _round(val_metrics["positive_precision"]),
            "positive_recall": _round(val_metrics["positive_recall"]),
            "positive_f1": _round(val_metrics["positive_f1"]),
            "balanced_accuracy": _round(val_metrics["balanced_accuracy"]),
            "tp": val_metrics["tp"],
            "tn": val_metrics["tn"],
            "fp": val_metrics["fp"],
            "fn": val_metrics["fn"],
        }
        epochs.append(epoch_row)
        if epoch in CHECKPOINT_EPOCHS:
            checkpoint_path = CHECKPOINT_PATHS[(distance, epoch)]
            checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
            save_checkpoint_payload(
                _checkpoint_payload(
                    distance=distance,
                    config=config,
                    geometry=geometry,
                    model=model,
                    final_epoch=epoch_row,
                ),
                _root() / checkpoint_path,
            )
            checkpoints.append(
                {
                    "distance": distance,
                    "config_id": config["config_id"],
                    "epoch": epoch,
                    "checkpoint_path": str(checkpoint_path),
                    "validation_loss": epoch_row["validation_loss"],
                    "balanced_accuracy": epoch_row["balanced_accuracy"],
                }
            )
    return {
        "config_id": config["config_id"],
        "checkpoint_schedule": list(CHECKPOINT_EPOCHS),
        "checkpoints": checkpoints,
        "epochs": epochs,
        "final_epoch": epochs[-1],
    }


def _selection_key(config_result: dict[str, Any]) -> tuple[float, float, float, int]:
    final = config_result["final_epoch"]
    return (
        float(final["balanced_accuracy"]),
        float(final["positive_f1"]),
        -float(final["validation_loss"]),
        int(final["epoch"]),
    )


def _select_checkpoint(config_results: list[dict[str, Any]]) -> dict[str, Any]:
    selected = max(config_results, key=_selection_key)
    final = selected["final_epoch"]
    return {
        "config_id": selected["config_id"],
        "checkpoint_path": selected["checkpoint_path"],
        "selection_reason": (
            "highest validation balanced_accuracy, then highest positive_f1, "
            "then lowest validation_loss, then latest epoch"
        ),
        "selection_metrics": {
            "validation_balanced_accuracy": final["balanced_accuracy"],
            "positive_f1": final["positive_f1"],
            "validation_loss": final["validation_loss"],
            "epoch": final["epoch"],
        },
    }


def _wilson_interval(failures: int, total: int, z: float = 1.959963984540054) -> dict[str, float]:
    if total <= 0:
        raise ValueError("sample_count must be positive")
    p_hat = failures / total
    denominator = 1 + z * z / total
    center = (p_hat + z * z / (2 * total)) / denominator
    margin = z * math.sqrt((p_hat * (1 - p_hat) + z * z / (4 * total)) / total) / denominator
    return {
        "lower": _round(max(0.0, center - margin)),
        "upper": _round(min(1.0, center + margin)),
    }


def _load_selected_model(checkpoint_path: str):
    payload = load_checkpoint_payload(_root() / checkpoint_path)
    geometry_config = payload["geometry_config"]
    geometry = make_rotated_surface_code_geometry(
        distance=int(geometry_config["distance"]),
        rounds=int(geometry_config["rounds"]),
        memory_basis=MemoryBasis.X_MEMORY,
    )
    model = _make_model(geometry)
    model.load_state_dict(payload["model_state_dict"])
    model.eval()
    return payload, model


def _run_ler_for_checkpoint(
    *,
    distance: int,
    checkpoint_epoch: int,
    checkpoint_path: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    _, model = _load_selected_model(checkpoint_path)
    _, eval_x, eval_y = _make_supervised_tensors(
        distance=distance,
        shots=LER_SAMPLE_COUNT,
        seed=SEED + distance * 10000 + checkpoint_epoch,
    )
    with torch.no_grad():
        logits = model(eval_x)
    predictions = (logits >= 0).to(dtype=torch.int64)
    targets = eval_y.to(dtype=torch.int64)
    matches = predictions == targets
    success_count = int(matches.sum().detach().cpu().item())
    failure_count = int(targets.numel() - success_count)
    records = []
    for index in range(targets.shape[0]):
        target = int(targets[index, 0].detach().cpu().item())
        prediction = int(predictions[index, 0].detach().cpu().item())
        records.append(
            {
                "distance": distance,
                "sample_index": index,
                "target": target,
                "prediction": prediction,
                "success": prediction == target,
                "failure": prediction != target,
                "checkpoint_epoch": checkpoint_epoch,
                "checkpoint_path": checkpoint_path,
            }
        )
    interval = _wilson_interval(failure_count, LER_SAMPLE_COUNT)
    return (
        {
            "checkpoint_source": checkpoint_path,
            "checkpoint_epoch": checkpoint_epoch,
            "diagnostic_config": {
                "distance": distance,
                "rounds": distance,
                "task": TASK,
                "noise": dict(NOISE),
                "seed": SEED + distance * 10000 + checkpoint_epoch,
            },
            "ler_sample_count": LER_SAMPLE_COUNT,
            "success_count": success_count,
            "failure_count": failure_count,
            "observed_failure_rate": _round(failure_count / LER_SAMPLE_COUNT),
            "wilson_95_ci": interval,
        },
        records,
    )


def _write_png(path: Path, pixels: list[list[tuple[int, int, int]]]) -> None:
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
        + chunk(b"IHDR", struct.pack(">IIBBBBB", len(pixels[0]), len(pixels), 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, level=0))
        + chunk(b"IEND", b"")
    )
    full_path = _root() / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_bytes(png)


def _draw_line(pixels: list[list[tuple[int, int, int]]], points: list[tuple[int, int]], color: tuple[int, int, int]) -> None:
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

FONT_5x7: Final[dict[str, tuple[int, ...]]] = {
    "A": (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "B": (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    "C": (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "D": (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    "E": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "F": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    "G": (0b01111, 0b10000, 0b10000, 0b10011, 0b10001, 0b10001, 0b01110),
    "H": (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "I": (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "J": (0b00111, 0b00010, 0b00010, 0b00010, 0b10010, 0b10010, 0b01100),
    "K": (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    "L": (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "M": (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    "N": (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "O": (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "P": (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    "Q": (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    "R": (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "S": (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "T": (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "U": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "V": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    "W": (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001),
    "X": (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    "Y": (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    "Z": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    "0": (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": (0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0b01000, 0b11111),
    "3": (0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    "4": (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    "6": (0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    "-": (0b00000, 0b00000, 0b00000, 0b11111, 0b00000, 0b00000, 0b00000),
    "=": (0b00000, 0b11111, 0b00000, 0b11111, 0b00000, 0b00000, 0b00000),
    "/": (0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b00000, 0b00000),
    ".": (0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b01100),
    ",": (0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b01100, 0b00100),
    "(": (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ")": (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
}


def _set_pixel(pixels: list[list[tuple[int, int, int]]], x: int, y: int, color: tuple[int, int, int]) -> None:
    if 0 <= y < len(pixels) and 0 <= x < len(pixels[0]):
        pixels[y][x] = color


def _fill_rect(pixels: list[list[tuple[int, int, int]]], x: int, y: int, width: int, height: int, color: tuple[int, int, int]) -> None:
    for dy in range(height):
        for dx in range(width):
            _set_pixel(pixels, x + dx, y + dy, color)


def _draw_text(pixels: list[list[tuple[int, int, int]]], x: int, y: int, text: str, color: tuple[int, int, int] = (0, 0, 0)) -> int:
    x_offset = x
    for char in text.upper():
        if char == " ":
            x_offset += 6
            continue
        bitmap = FONT_5x7.get(char)
        if bitmap is None:
            x_offset += 6
            continue
        for row_index, row_bits in enumerate(bitmap):
            for col_index in range(5):
                if (row_bits >> (4 - col_index)) & 1:
                    _set_pixel(pixels, x_offset + col_index, y + row_index, color)
        x_offset += 6
    return x_offset


def _draw_text_centered(pixels: list[list[tuple[int, int, int]]], left: int, right: int, y: int, text: str, color: tuple[int, int, int] = (0, 0, 0)) -> None:
    text_width = sum(6 for _ in text)
    x = left + max(0, ((right - left + 1) - text_width) // 2)
    _draw_text(pixels, x, y, text, color)


def _try_import_matplotlib() -> Any | None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt
    except Exception:
        return None


def _plot_metric(training: dict[str, Any], path: Path, keys: tuple[str, ...], *, fixed_range: tuple[float, float] | None = None) -> None:
    plt = _try_import_matplotlib()
    if plt is not None:
        _plot_metric_matplotlib(training, path, keys, fixed_range=fixed_range)
    else:
        _plot_metric_fallback(training, path, keys, fixed_range=fixed_range)


def _plot_metric_matplotlib(training: dict[str, Any], path: Path, keys: tuple[str, ...], *, fixed_range: tuple[float, float] | None = None) -> None:
    plt = _try_import_matplotlib()
    if plt is None:
        _plot_metric_fallback(training, path, keys, fixed_range=fixed_range)
        return

    label_map = {
        "train_loss": "train loss",
        "validation_loss": "validation loss",
        "train_accuracy": "train accuracy",
        "validation_accuracy": "validation accuracy",
        "positive_precision": "positive precision",
        "positive_recall": "positive recall",
        "positive_f1": "positive f1",
        "balanced_accuracy": "balanced accuracy",
    }
    fig, ax = plt.subplots(figsize=(10, 6))
    for distance in DISTANCES:
        rows = training["per_distance"][f"d{distance}"]["per_config"]["G"]["epochs"]
        epochs = [int(row["epoch"]) for row in rows]
        for key in keys:
            values = [float(row[key]) for row in rows]
            label = f"d={distance} {label_map.get(key, key)}"
            linestyle = "--" if key.startswith("validation_") else "-"
            marker = "o"
            ax.plot(epochs, values, label=label, linestyle=linestyle, marker=marker)
    if keys == ("train_accuracy", "validation_accuracy") or keys == ("positive_precision", "positive_recall", "positive_f1") or keys == ("balanced_accuracy",):
        ax.set_ylim(0.0, 1.0)
    if keys == ("balanced_accuracy",):
        ax.axhline(0.5, color="gray", linestyle="--", linewidth=1, label="random/biased baseline")
    title_map = {
        ("train_loss", "validation_loss"): "B177 Loss Trend",
        ("train_accuracy", "validation_accuracy"): "B177 Accuracy Trend",
        ("positive_precision", "positive_recall", "positive_f1"): "B177 Positive-Class Metrics",
        ("balanced_accuracy",): "B177 Balanced Accuracy Trend",
    }
    title = title_map.get(keys, "B177 Diagnostic Plot")
    y_label_map = {
        ("train_loss", "validation_loss"): "BCE loss",
        ("train_accuracy", "validation_accuracy"): "Accuracy",
        ("positive_precision", "positive_recall", "positive_f1"): "Metric value",
        ("balanced_accuracy",): "Balanced accuracy",
    }
    ax.set_title(title)
    ax.set_xlabel("Epoch")
    ax.set_ylabel(y_label_map.get(keys, "Value"))
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(_root() / path, dpi=160)
    plt.close(fig)


def _plot_metric_fallback(training: dict[str, Any], path: Path, keys: tuple[str, ...], *, fixed_range: tuple[float, float] | None = None) -> None:
    width, height = 760, 420
    left, right, top, bottom = 80, width - 28, 42, height - 60
    pixels = [[(255, 255, 255) for _ in range(width)] for _ in range(height)]
    plot_width = right - left
    plot_height = bottom - top
    for x in range(left, right + 1):
        _set_pixel(pixels, x, bottom, (0, 0, 0))
    for y in range(top, bottom + 1):
        _set_pixel(pixels, left, y, (0, 0, 0))

    label_map = {
        "train_loss": "train loss",
        "validation_loss": "validation loss",
        "train_accuracy": "train accuracy",
        "validation_accuracy": "validation accuracy",
        "positive_precision": "positive precision",
        "positive_recall": "positive recall",
        "positive_f1": "positive f1",
        "balanced_accuracy": "balanced accuracy",
    }
    series = []
    for distance in DISTANCES:
        rows = training["per_distance"][f"d{distance}"]["per_config"]["G"]["epochs"]
        for key in keys:
            series.append((rows, key, f"d={distance} {label_map.get(key, key)}"))
    values = [float(row[key]) for rows, key, _ in series for row in rows]
    if fixed_range is None:
        min_value, max_value = min(values), max(values)
        if min_value == max_value:
            min_value -= 0.1
            max_value += 0.1
    else:
        min_value, max_value = fixed_range
    if keys == ("train_accuracy", "validation_accuracy") or keys == ("positive_precision", "positive_recall", "positive_f1") or keys == ("balanced_accuracy",):
        min_value, max_value = 0.0, 1.0
    max_epoch = max(int(row["epoch"]) for rows, _, _ in series for row in rows)

    y_ticks = []
    if max_value > min_value:
        tick_step = (max_value - min_value) / 5
        y_ticks = [min_value + i * tick_step for i in range(6)]
    x_ticks = [1, 20, 40, 60, 80, 100]
    if keys == ("train_accuracy", "validation_accuracy") or keys == ("positive_precision", "positive_recall", "positive_f1") or keys == ("balanced_accuracy",):
        y_ticks = [i * 0.2 for i in range(6)]

    grid_color = (230, 230, 230)
    for y_tick in y_ticks:
        y = bottom - round((y_tick - min_value) / (max_value - min_value) * plot_height)
        for x in range(left + 1, right + 1):
            _set_pixel(pixels, x, y, grid_color)
        for dx in range(-3, 1):
            _set_pixel(pixels, left + dx, y, (0, 0, 0))
        _draw_text(pixels, 8, y - 3, f"{y_tick:.2f}")
    for x_tick in x_ticks:
        x = left + round((x_tick - 1) / max(1, max_epoch - 1) * plot_width)
        for y in range(bottom - 3, bottom + 1):
            _set_pixel(pixels, x, y, (0, 0, 0))
        label = str(x_tick)
        _draw_text(pixels, x - len(label) * 3, bottom + 6, label)

    colors = ((31, 119, 180), (255, 127, 14), (44, 160, 44), (214, 39, 40), (148, 103, 189), (140, 86, 75))
    legend_x = left + 8
    legend_y = top + 6
    for index, (rows, key, label) in enumerate(series):
        points = []
        for row in rows:
            x = left + round((int(row["epoch"]) - 1) / max(1, max_epoch - 1) * plot_width)
            y = bottom - round((float(row[key]) - min_value) / (max_value - min_value) * plot_height)
            points.append((x, y))
        color = colors[index % len(colors)]
        _draw_line(pixels, points, color)
        for x, y in points:
            _fill_rect(pixels, x - 1, y - 1, 3, 3, color)
        _fill_rect(pixels, legend_x, legend_y + index * 12, 10, 2, color)
        _draw_text(pixels, legend_x + 14, legend_y + index * 12 - 1, label)

    title_map = {
        ("train_loss", "validation_loss"): "B177 Loss Trend",
        ("train_accuracy", "validation_accuracy"): "B177 Accuracy Trend",
        ("positive_precision", "positive_recall", "positive_f1"): "B177 Positive-Class Metrics",
        ("balanced_accuracy",): "B177 Balanced Accuracy Trend",
    }
    title = title_map.get(keys, "B177 Diagnostic Plot")
    y_label_map = {
        ("train_loss", "validation_loss"): "BCE loss",
        ("train_accuracy", "validation_accuracy"): "Accuracy",
        ("positive_precision", "positive_recall", "positive_f1"): "Metric value",
        ("balanced_accuracy",): "Balanced accuracy",
    }
    _draw_text_centered(pixels, left, right, 4, title)
    _draw_text_centered(pixels, left, right, height - 12, "Epoch")
    _draw_text(pixels, 8, top + plot_height // 2 - 10, y_label_map.get(keys, "Value"))
    if keys == ("balanced_accuracy",):
        baseline_y = bottom - round((0.5 - min_value) / (max_value - min_value) * plot_height)
        for x in range(left + 1, right + 1):
            _set_pixel(pixels, x, baseline_y, (128, 128, 128))
        _draw_text(pixels, left + 8, baseline_y - 10, "random/biased baseline")
    _write_png(path, pixels)


def _try_load_json(path: Path) -> dict[str, Any]:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _plot_ler_curve(ler: dict[str, Any]) -> None:
    plt = _try_import_matplotlib()
    if plt is not None:
        _plot_ler_curve_matplotlib(ler, plt)
    else:
        _plot_ler_curve_fallback(ler)


def _plot_ler_curve_matplotlib(ler: dict[str, Any], plt: Any) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))
    for distance in DISTANCES:
        rows = ler["per_distance"][f"d{distance}"]["checkpoint_ler"]
        epochs = [int(row["checkpoint_epoch"]) for row in rows]
        rates = [float(row["observed_failure_rate"]) for row in rows]
        lower_err = [float(row["observed_failure_rate"]) - float(row["wilson_95_ci"]["lower"]) for row in rows]
        upper_err = [float(row["wilson_95_ci"]["upper"]) - float(row["observed_failure_rate"]) for row in rows]
        ax.errorbar(epochs, rates, yerr=[lower_err, upper_err], marker="o", capsize=4, label=f"d={distance}")
    ax.axhline(0.5, color="gray", linestyle="--", linewidth=1, label="random/biased baseline")
    ax.set_title("B177 Bounded Observable-Prediction Failure Trend")
    ax.set_xlabel("Checkpoint epoch")
    ax.set_ylabel("Observed failure rate")
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks([10, 20, 40, 60, 80, 100])
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(_root() / LER_PLOT_PATH, dpi=160)
    plt.close(fig)


def _plot_ler_curve_fallback(ler: dict[str, Any]) -> None:
    width, height = 760, 420
    left, right, top, bottom = 80, width - 28, 42, height - 60
    pixels = [[(255, 255, 255) for _ in range(width)] for _ in range(height)]
    plot_width = right - left
    plot_height = bottom - top
    for x in range(left, right + 1):
        _set_pixel(pixels, x, bottom, (0, 0, 0))
    for y in range(top, bottom + 1):
        _set_pixel(pixels, left, y, (0, 0, 0))

    colors = ((31, 119, 180), (214, 39, 40), (44, 160, 44), (148, 103, 189))
    series = []
    for distance in DISTANCES:
        rows = ler["per_distance"][f"d{distance}"]["checkpoint_ler"]
        series.append((rows, f"d={distance}"))
    x_values = [float(row["checkpoint_epoch"]) for rows, _ in series for row in rows]
    y_values = [float(row["observed_failure_rate"]) for rows, _ in series for row in rows]
    min_x, max_x = min(x_values), max(x_values)
    min_y, max_y = 0.0, 1.0
    for y_tick in [i * 0.2 for i in range(6)]:
        y = bottom - round((y_tick - min_y) / (max_y - min_y) * plot_height)
        for x in range(left + 1, right + 1):
            _set_pixel(pixels, x, y, (230, 230, 230))
        for dx in range(-3, 1):
            _set_pixel(pixels, left + dx, y, (0, 0, 0))
        _draw_text(pixels, 8, y - 3, f"{y_tick:.1f}")
    x_ticks = [10, 20, 40, 60, 80, 100]
    for x_tick in x_ticks:
        x = left + round((x_tick - min_x) / max(1.0, max_x - min_x) * plot_width)
        for y in range(bottom - 3, bottom + 1):
            _set_pixel(pixels, x, y, (0, 0, 0))
        _draw_text(pixels, x - 6, bottom + 6, str(x_tick))
    legend_x = left + 8
    legend_y = top + 6
    for index, (rows, label) in enumerate(series):
        point_color = colors[index % len(colors)]
        points = []
        for row in rows:
            x = left + round((float(row["checkpoint_epoch"]) - min_x) / max(1.0, max_x - min_x) * plot_width)
            y = bottom - round((float(row["observed_failure_rate"]) - min_y) / (max_y - min_y) * plot_height)
            points.append((x, y))
        _draw_line(pixels, points, point_color)
        for (x, y), row in zip(points, rows, strict=True):
            _fill_rect(pixels, x - 1, y - 1, 3, 3, point_color)
            y_low = bottom - round((float(row["wilson_95_ci"]["lower"]) - min_y) / (max_y - min_y) * plot_height)
            y_high = bottom - round((float(row["wilson_95_ci"]["upper"]) - min_y) / (max_y - min_y) * plot_height)
            _draw_line(pixels, [(x, y_low), (x, y_high)], point_color)
            for dx in (-2, 2):
                _draw_line(pixels, [(x + dx, y_low), (x - dx, y_low)], point_color)
                _draw_line(pixels, [(x + dx, y_high), (x - dx, y_high)], point_color)
        _fill_rect(pixels, legend_x, legend_y + index * 12, 10, 2, point_color)
        _draw_text(pixels, legend_x + 14, legend_y + index * 12 - 1, label)
    baseline_y = bottom - round((0.5 - min_y) / (max_y - min_y) * plot_height)
    for x in range(left + 1, right + 1):
        _set_pixel(pixels, x, baseline_y, (128, 128, 128))
    _draw_text(pixels, left + 8, baseline_y - 10, "random/biased baseline")
    _draw_text_centered(pixels, left, right, 4, "B177 Bounded Observable-Prediction Failure Trend")
    _draw_text_centered(pixels, left, right, height - 12, "Checkpoint epoch")
    _draw_text(pixels, 8, top + plot_height // 2 - 10, "Observed failure rate")
    _write_png(LER_PLOT_PATH, pixels)


def _plot_loss_vs_ler(training: dict[str, Any], ler: dict[str, Any]) -> None:
    plt = _try_import_matplotlib()
    if plt is not None:
        _plot_loss_vs_ler_matplotlib(training, ler, plt)
    else:
        _plot_loss_vs_ler_fallback(training, ler)


def _plot_loss_vs_ler_matplotlib(training: dict[str, Any], ler: dict[str, Any], plt: Any) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))
    for distance in DISTANCES:
        rows = []
        for row in ler["per_distance"][f"d{distance}"]["checkpoint_ler"]:
            training_row = _training_row_by_epoch(training, distance, int(row["checkpoint_epoch"]))
            rows.append((training_row["validation_loss"], row["observed_failure_rate"], int(row["checkpoint_epoch"])))
        xs = [float(x) for x, _, _ in rows]
        ys = [float(y) for _, y, _ in rows]
        ax.scatter(xs, ys, label=f"d={distance}", marker="o")
        for x, y, epoch in rows:
            ax.text(x, y + 0.01, str(epoch), fontsize=8, ha="center")
    ax.set_title("B177 Validation Loss vs Bounded Failure Rate")
    ax.set_xlabel("Validation loss")
    ax.set_ylabel("Observed failure rate")
    ax.set_ylim(0.0, 1.0)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(_root() / LOSS_VS_LER_PLOT_PATH, dpi=160)
    plt.close(fig)


def _plot_loss_vs_ler_fallback(training: dict[str, Any], ler: dict[str, Any]) -> None:
    width, height = 760, 420
    left, right, top, bottom = 80, width - 28, 42, height - 60
    pixels = [[(255, 255, 255) for _ in range(width)] for _ in range(height)]
    plot_width = right - left
    plot_height = bottom - top
    for x in range(left, right + 1):
        _set_pixel(pixels, x, bottom, (0, 0, 0))
    for y in range(top, bottom + 1):
        _set_pixel(pixels, left, y, (0, 0, 0))

    series = []
    x_values = []
    for distance in DISTANCES:
        points = []
        for row in ler["per_distance"][f"d{distance}"]["checkpoint_ler"]:
            training_row = _training_row_by_epoch(training, distance, int(row["checkpoint_epoch"]))
            x_values.append(float(training_row["validation_loss"]))
            points.append(
                {
                    "x_value": float(training_row["validation_loss"]),
                    "value": float(row["observed_failure_rate"]),
                    "epoch": int(row["checkpoint_epoch"]),
                }
            )
        series.append((points, f"d={distance}"))
    min_x, max_x = min(x_values), max(x_values)
    min_y, max_y = 0.0, 1.0
    y_ticks = [i * 0.2 for i in range(6)]
    for y_tick in y_ticks:
        y = bottom - round((y_tick - min_y) / (max_y - min_y) * plot_height)
        for x in range(left + 1, right + 1):
            _set_pixel(pixels, x, y, (230, 230, 230))
        for dx in range(-3, 1):
            _set_pixel(pixels, left + dx, y, (0, 0, 0))
        _draw_text(pixels, 8, y - 3, f"{y_tick:.1f}")
    x_ticks = [min_x, (min_x + max_x) / 2, max_x]
    for x_tick in x_ticks:
        x = left + round((x_tick - min_x) / max(1.0, max_x - min_x) * plot_width)
        for y in range(bottom - 3, bottom + 1):
            _set_pixel(pixels, x, y, (0, 0, 0))
        _draw_text(pixels, x - 10, bottom + 6, f"{x_tick:.3f}")
    colors = ((31, 119, 180), (214, 39, 40))
    legend_x = left + 8
    legend_y = top + 6
    for index, (points, label) in enumerate(series):
        color = colors[index % len(colors)]
        plot_points = []
        for row in points:
            x = left + round((row["x_value"] - min_x) / max(1.0, max_x - min_x) * plot_width)
            y = bottom - round((row["value"] - min_y) / (max_y - min_y) * plot_height)
            plot_points.append((x, y, row["epoch"]))
        for x, y, epoch in plot_points:
            _fill_rect(pixels, x - 1, y - 1, 3, 3, color)
            _draw_text(pixels, x + 4, y - 8, str(epoch))
        _fill_rect(pixels, legend_x, legend_y + index * 12, 10, 2, color)
        _draw_text(pixels, legend_x + 14, legend_y + index * 12 - 1, label)
    _draw_text_centered(pixels, left, right, 4, "B177 Validation Loss vs Bounded Failure Rate")
    _draw_text_centered(pixels, left, right, height - 12, "Validation loss")
    _draw_text(pixels, 8, top + plot_height // 2 - 10, "Observed failure rate")
    _write_png(LOSS_VS_LER_PLOT_PATH, pixels)


def _plot_rows(
    path: Path,
    series: list[tuple[list[dict[str, Any]], str]],
    *,
    x_key: str = "epoch",
    fixed_range: tuple[float, float] | None = None,
) -> None:
    plt = _try_import_matplotlib()
    if plt is not None:
        _plot_rows_matplotlib(path, series, x_key=x_key, fixed_range=fixed_range, plt=plt)
    else:
        _plot_rows_fallback(path, series, x_key=x_key, fixed_range=fixed_range)


def _plot_rows_matplotlib(
    path: Path,
    series: list[tuple[list[dict[str, Any]], str]],
    *,
    x_key: str = "epoch",
    fixed_range: tuple[float, float] | None = None,
    plt: Any,
) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))
    for rows, label in series:
        x_values = [float(row[x_key]) for row in rows]
        y_values = [float(row["value"]) for row in rows]
        if any("wilson_95_ci" in row for row in rows):
            lower_err = [float(row["value"]) - float(row["wilson_95_ci"]["lower"]) for row in rows]
            upper_err = [float(row["wilson_95_ci"]["upper"]) - float(row["value"]) for row in rows]
            ax.errorbar(x_values, y_values, yerr=[lower_err, upper_err], marker="o", capsize=4, label=label)
        else:
            ax.scatter(x_values, y_values, label=label, marker="o")
            for x, y, row in zip(x_values, y_values, rows):
                if "epoch" in row:
                    ax.text(x, y + 0.01, str(int(row["epoch"])), fontsize=8, ha="center")
    if fixed_range is not None:
        ax.set_ylim(*fixed_range)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(_root() / path, dpi=160)
    plt.close(fig)


def _plot_rows_fallback(
    path: Path,
    series: list[tuple[list[dict[str, Any]], str]],
    *,
    x_key: str = "epoch",
    fixed_range: tuple[float, float] | None = None,
) -> None:
    width, height = 760, 420
    left, right, top, bottom = 80, width - 28, 42, height - 60
    pixels = [[(255, 255, 255) for _ in range(width)] for _ in range(height)]
    plot_width = right - left
    plot_height = bottom - top
    for x in range(left, right + 1):
        _set_pixel(pixels, x, bottom, (0, 0, 0))
    for y in range(top, bottom + 1):
        _set_pixel(pixels, left, y, (0, 0, 0))
    x_values = [float(row[x_key]) for rows, _ in series for row in rows]
    y_values = [float(row["value"]) for rows, _ in series for row in rows]
    min_x, max_x = min(x_values), max(x_values)
    if fixed_range is None:
        min_y, max_y = min(y_values), max(y_values)
        if min_y == max_y:
            min_y -= 0.1
            max_y += 0.1
    else:
        min_y, max_y = fixed_range
    colors = ((31, 119, 180), (214, 39, 40), (44, 160, 44), (148, 103, 189))
    y_ticks = [min_y + i * (max_y - min_y) / 5 for i in range(6)]
    for y_tick in y_ticks:
        y = bottom - round((y_tick - min_y) / (max_y - min_y) * plot_height)
        for x in range(left + 1, right + 1):
            _set_pixel(pixels, x, y, (230, 230, 230))
        for dx in range(-3, 1):
            _set_pixel(pixels, left + dx, y, (0, 0, 0))
        _draw_text(pixels, 8, y - 3, f"{y_tick:.2f}")
    ticks = [min_x, (min_x + max_x) / 2, max_x]
    for tick in ticks:
        x = left + round((tick - min_x) / max(1.0, max_x - min_x) * plot_width)
        for y in range(bottom - 3, bottom + 1):
            _set_pixel(pixels, x, y, (0, 0, 0))
        _draw_text(pixels, x - 10, bottom + 6, f"{tick:.3f}")
    legend_x = left + 8
    legend_y = top + 6
    for index, (rows, label) in enumerate(series):
        color = colors[index % len(colors)]
        for row in rows:
            x = left + round((float(row[x_key]) - min_x) / max(1.0, max_x - min_x) * plot_width)
            y = bottom - round((float(row["value"]) - min_y) / (max_y - min_y) * plot_height)
            _fill_rect(pixels, x - 1, y - 1, 3, 3, color)
            if "epoch" in row:
                _draw_text(pixels, x + 4, y - 8, str(int(row["epoch"])))
        _fill_rect(pixels, legend_x, legend_y + index * 12, 10, 2, color)
        _draw_text(pixels, legend_x + 14, legend_y + index * 12 - 1, label)
    _draw_text_centered(pixels, left, right, 4, "B177 Validation Loss vs Bounded Failure Rate")
    _draw_text_centered(pixels, left, right, height - 12, "Validation loss")
    _draw_text(pixels, 8, top + plot_height // 2 - 10, "Observed failure rate")
    _write_png(path, pixels)


def _all_epoch_rows(training: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for distance in DISTANCES:
        for config in SWEEP_CONFIGS:
            rows.extend(training["per_distance"][f"d{distance}"]["per_config"][str(config["config_id"])]["epochs"])
    return rows


def _build_training_artifact() -> dict[str, Any]:
    per_distance = {}
    for distance in DISTANCES:
        config_results = [_train_one_config(distance, dict(SWEEP_CONFIGS[0]))]
        per_distance[f"d{distance}"] = {
            "per_config": {str(result["config_id"]): result for result in config_results},
        }
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "gate": GATE,
        "purpose": "loss and LER trend training diagnostic",
        "claim_scope": CLAIM_SCOPE,
        "paper_level_claim": False,
        "benchmark_claim": False,
        "baseline_comparison_claim": False,
        "general_ler_claim": False,
        "runtime_budget_status": "completed_bounded_config_g",
        "epoch_zero_checkpoint_supported": EPOCH_ZERO_CHECKPOINT_SUPPORTED,
        "epoch_zero_checkpoint_note": "epoch 0 omitted because checkpoint payload stores trained epoch metadata",
        "distances": list(DISTANCES),
        "seed": SEED,
        "sweep_configs": [dict(config) for config in SWEEP_CONFIGS],
        "checkpoint_schedule": list(CHECKPOINT_EPOCHS),
        "per_distance": per_distance,
        "per_config": {
            str(config["config_id"]): dict(config) for config in SWEEP_CONFIGS
        },
        "per_epoch_metrics": _all_epoch_rows({"per_distance": per_distance}),
        "b176_reference": B176_BASELINES,
        "limitations": list(LIMITATIONS),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
    }
    validate_training_artifact(artifact)
    return artifact


def _build_ler_artifact(training: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    per_distance = {}
    previous_gate_comparison = {}
    per_sample_records = []
    for distance in DISTANCES:
        checkpoint_results = []
        for checkpoint in training["per_distance"][f"d{distance}"]["per_config"]["G"]["checkpoints"]:
            result, records = _run_ler_for_checkpoint(
                distance=distance,
                checkpoint_epoch=int(checkpoint["epoch"]),
                checkpoint_path=str(checkpoint["checkpoint_path"]),
            )
            checkpoint_results.append(result)
            per_sample_records.extend(records)
        per_distance[f"d{distance}"] = {
            "checkpoint_ler": checkpoint_results,
            "best_ler_checkpoint": min(
                checkpoint_results,
                key=lambda row: (float(row["observed_failure_rate"]), int(row["checkpoint_epoch"])),
            ),
        }
        baseline = B176_BASELINES[f"d{distance}"]
        best_failure_rate = float(per_distance[f"d{distance}"]["best_ler_checkpoint"]["observed_failure_rate"])
        delta = _round(best_failure_rate - baseline["observed_failure_rate"])
        previous_gate_comparison[f"d{distance}"] = {
            "b176_observed_failure_rate": baseline["observed_failure_rate"],
            "b177_best_observed_failure_rate": _round(best_failure_rate),
            "observed_failure_rate_delta": delta,
            "observed_failure_rate_direction": (
                "improved" if delta < 0 else "regressed" if delta > 0 else "unchanged"
            ),
        }
    total_failures = sum(
        row["failure_count"]
        for distance_row in per_distance.values()
        for row in distance_row["checkpoint_ler"]
    )
    total_samples = sum(
        row["ler_sample_count"]
        for distance_row in per_distance.values()
        for row in distance_row["checkpoint_ler"]
    )
    artifact = {
        "schema_version": LER_SCHEMA_VERSION,
        "gate": GATE,
        "purpose": "bounded LER diagnostic over scheduled training checkpoints",
        "claim_scope": CLAIM_SCOPE,
        "paper_level_claim": False,
        "benchmark_claim": False,
        "baseline_comparison_claim": False,
        "general_ler_claim": False,
        "per_distance": per_distance,
        "diagnostic_config": {
            "ler_sample_count": LER_SAMPLE_COUNT,
            "checkpoint_schedule": list(CHECKPOINT_EPOCHS),
            "task": TASK,
            "noise": dict(NOISE),
        },
        "ler_sample_count_per_checkpoint": LER_SAMPLE_COUNT,
        "total_sample_count": total_samples,
        "success_count": total_samples - total_failures,
        "failure_count": total_failures,
        "observed_failure_rate": _round(total_failures / total_samples),
        "wilson_95_ci": _wilson_interval(total_failures, total_samples),
        "previous_gate_comparison": previous_gate_comparison,
        "limitations": list(LIMITATIONS),
        "per_sample_artifact": str(PER_SAMPLE_PATH),
    }
    validate_ler_artifact(artifact)
    return artifact, per_sample_records


def _write_training_csv(training: dict[str, Any]) -> None:
    columns = (
        "gate", "distance", "config_id", "epoch", "train_sample_count",
        "validation_sample_count", "train_loss", "validation_loss",
        "train_accuracy", "validation_accuracy", "positive_precision",
        "positive_recall", "positive_f1", "balanced_accuracy", "tp", "tn", "fp", "fn",
    )
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in training["per_epoch_metrics"]:
        writer.writerow({"gate": GATE, **row})
    _write_text(TRAINING_CSV_PATH, output.getvalue())


def _write_ler_csv(ler: dict[str, Any]) -> None:
    columns = (
        "gate", "distance", "checkpoint_epoch", "checkpoint_source", "ler_sample_count",
        "success_count", "failure_count", "observed_failure_rate",
        "wilson_lower", "wilson_upper",
    )
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for key, distance_row in ler["per_distance"].items():
        for row in distance_row["checkpoint_ler"]:
            writer.writerow(
                {
                    "gate": GATE,
                    "distance": key,
                    "checkpoint_epoch": row["checkpoint_epoch"],
                    "checkpoint_source": row["checkpoint_source"],
                    "ler_sample_count": row["ler_sample_count"],
                    "success_count": row["success_count"],
                    "failure_count": row["failure_count"],
                    "observed_failure_rate": row["observed_failure_rate"],
                    "wilson_lower": row["wilson_95_ci"]["lower"],
                    "wilson_upper": row["wilson_95_ci"]["upper"],
                }
            )
    _write_text(LER_CSV_PATH, output.getvalue())


def _training_row_by_epoch(training: dict[str, Any], distance: int, epoch: int) -> dict[str, Any]:
    rows = training["per_distance"][f"d{distance}"]["per_config"]["G"]["epochs"]
    return next(row for row in rows if int(row["epoch"]) == epoch)


def _best_training_row(training: dict[str, Any], distance: int, key: str, *, reverse: bool) -> dict[str, Any]:
    rows = training["per_distance"][f"d{distance}"]["per_config"]["G"]["epochs"]
    return sorted(rows, key=lambda row: float(row[key]), reverse=reverse)[0]


def _trend_direction(values: list[float]) -> str:
    if values[-1] < values[0]:
        return "decreased"
    if values[-1] > values[0]:
        return "increased"
    return "unchanged"


def _write_report(training: dict[str, Any], ler: dict[str, Any]) -> None:
    lines = [
        "# B177PSXTR Loss and LER Trend Training Diagnostic",
        "",
        "This is diagnostic only. It is not a paper-level LER claim, not a baseline comparison, and not a runtime benchmark.",
        "",
        "Epoch 0 checkpoint was omitted because this checkpoint payload records trained epoch metadata.",
        "",
        "## Training Sweep Summary",
    ]
    for distance in DISTANCES:
        lines.append(f"### d={distance}")
        rows = training["per_distance"][f"d{distance}"]["per_config"]["G"]["epochs"]
        train_losses = [float(row["train_loss"]) for row in rows]
        validation_losses = [float(row["validation_loss"]) for row in rows]
        best_loss = _best_training_row(training, distance, "validation_loss", reverse=False)
        best_balanced = _best_training_row(training, distance, "balanced_accuracy", reverse=True)
        final = rows[-1]
        lines.append(
            f"- Train loss {_trend_direction(train_losses)}: epoch 1={train_losses[0]}, epoch 100={train_losses[-1]}"
        )
        lines.append(
            f"- Validation loss {_trend_direction(validation_losses)}: epoch 1={validation_losses[0]}, epoch 100={validation_losses[-1]}"
        )
        lines.append(
            f"- Final validation accuracy={final['validation_accuracy']}, positive_precision={final['positive_precision']}, "
            f"positive_recall={final['positive_recall']}, positive_f1={final['positive_f1']}, "
            f"balanced_accuracy={final['balanced_accuracy']}"
        )
        lines.append(
            f"- Best validation-loss epoch: {best_loss['epoch']} ({best_loss['validation_loss']})"
        )
        lines.append(
            f"- Best balanced-accuracy epoch: {best_balanced['epoch']} ({best_balanced['balanced_accuracy']})"
        )
    lines.extend(["", "## Scheduled Checkpoint LER Diagnostic"])
    for distance in DISTANCES:
        rows = ler["per_distance"][f"d{distance}"]["checkpoint_ler"]
        best_ler = ler["per_distance"][f"d{distance}"]["best_ler_checkpoint"]
        comparison = ler["previous_gate_comparison"][f"d{distance}"]
        for row in rows:
            lines.append(
                f"- d={distance} epoch={row['checkpoint_epoch']}: failures={row['failure_count']}/{row['ler_sample_count']}, "
                f"observed_failure_rate={row['observed_failure_rate']}, "
                f"Wilson95=[{row['wilson_95_ci']['lower']}, {row['wilson_95_ci']['upper']}]"
            )
        lines.append(
            f"- Best LER epoch: {best_ler['checkpoint_epoch']} ({best_ler['observed_failure_rate']})"
        )
        lines.append(
            f"- d={distance} previous gate LER comparison: B176={comparison['b176_observed_failure_rate']}, "
            f"B177={comparison['b177_best_observed_failure_rate']}, "
            f"delta={comparison['observed_failure_rate_delta']} "
            f"({comparison['observed_failure_rate_direction']})"
        )
    lines.extend(["", "## Diagnostic Questions"])
    for distance in DISTANCES:
        rows = training["per_distance"][f"d{distance}"]["per_config"]["G"]["epochs"]
        ler_rows = ler["per_distance"][f"d{distance}"]["checkpoint_ler"]
        best_ler = ler["per_distance"][f"d{distance}"]["best_ler_checkpoint"]
        best_balanced = _best_training_row(training, distance, "balanced_accuracy", reverse=True)
        best_loss = _best_training_row(training, distance, "validation_loss", reverse=False)
        recall_values = [float(row["positive_recall"]) for row in rows]
        loss_at_checkpoints = [
            float(_training_row_by_epoch(training, distance, int(row["checkpoint_epoch"]))["validation_loss"])
            for row in ler_rows
        ]
        ler_values = [float(row["observed_failure_rate"]) for row in ler_rows]
        lines.append(f"### d={distance}")
        lines.append(f"- Does train loss decrease? {_trend_direction([float(row['train_loss']) for row in rows])}.")
        lines.append(f"- Does validation loss decrease? {_trend_direction([float(row['validation_loss']) for row in rows])}.")
        lines.append(
            f"- Is there overfitting? {'possible' if rows[-1]['validation_loss'] > best_loss['validation_loss'] and rows[-1]['train_loss'] <= rows[0]['train_loss'] else 'not clear from this bounded run'}."
        )
        lines.append(f"- Does balanced accuracy move away from 0.5? best={best_balanced['balanced_accuracy']}.")
        lines.append(
            f"- Does positive recall collapse to 0 or 1? min={_round(min(recall_values))}, max={_round(max(recall_values))}."
        )
        lines.append(f"- Does bounded LER improve as epochs increase? {_trend_direction(ler_values)}.")
        lines.append(
            f"- Does validation loss correlate with bounded LER? start_pair=({loss_at_checkpoints[0]}, {ler_values[0]}), "
            f"end_pair=({loss_at_checkpoints[-1]}, {ler_values[-1]})."
        )
        lines.append(f"- Best checkpoint epoch by LER: {best_ler['checkpoint_epoch']}.")
        lines.append(f"- Best checkpoint epoch by validation balanced accuracy: {best_balanced['epoch']}.")
        lines.append(
            f"- Do those selections agree? {int(best_ler['checkpoint_epoch']) == int(best_balanced['epoch'])}."
        )
    lines.append("- Next gate recommendation: threshold/class-balance and label/score interpretation diagnostic.")
    lines.extend(["", "## Artifacts"])
    lines.extend(f"- `{path}`" for path in GENERATED_ARTIFACT_PATHS)
    lines.extend(["", "## Limitations"])
    lines.extend(f"- {item}" for item in LIMITATIONS)
    _write_text(REPORT_PATH, "\n".join(lines) + "\n")


def validate_training_artifact(artifact: dict[str, Any]) -> None:
    required = {
        "schema_version", "gate", "purpose", "claim_scope", "paper_level_claim",
        "benchmark_claim", "baseline_comparison_claim", "general_ler_claim",
        "distances", "sweep_configs", "per_distance", "per_config",
        "per_epoch_metrics", "checkpoint_schedule", "limitations",
    }
    if not required <= set(artifact):
        raise ValueError("B177 training artifact schema mismatch")
    if artifact["distances"] != [3, 5]:
        raise ValueError("B177 distances mismatch")
    if artifact["checkpoint_schedule"] != list(CHECKPOINT_EPOCHS):
        raise ValueError("B177 checkpoint schedule mismatch")
    if any(artifact[key] is not False for key in ("paper_level_claim", "benchmark_claim", "baseline_comparison_claim", "general_ler_claim")):
        raise ValueError("B177 claim flags must be false")
    for row in artifact["per_epoch_metrics"]:
        for key in ("train_loss", "validation_loss"):
            if not math.isfinite(float(row[key])):
                raise ValueError(f"non-finite loss: {key}")
        for key in ("train_accuracy", "validation_accuracy", "positive_precision", "positive_recall", "positive_f1", "balanced_accuracy"):
            if not 0.0 <= float(row[key]) <= 1.0:
                raise ValueError(f"metric out of range: {key}")
        for key in ("tp", "tn", "fp", "fn"):
            if not isinstance(row[key], int) or row[key] < 0:
                raise ValueError(f"invalid confusion count: {key}")
    for distance in DISTANCES:
        checkpoints = artifact["per_distance"][f"d{distance}"]["per_config"]["G"]["checkpoints"]
        if [row["epoch"] for row in checkpoints] != list(CHECKPOINT_EPOCHS):
            raise ValueError("B177 checkpoint epochs mismatch")
        for checkpoint in checkpoints:
            if not (_root() / checkpoint["checkpoint_path"]).is_file():
                raise FileNotFoundError(checkpoint["checkpoint_path"])


def validate_ler_artifact(artifact: dict[str, Any]) -> None:
    required = {
        "schema_version", "gate", "purpose", "claim_scope", "paper_level_claim",
        "benchmark_claim", "baseline_comparison_claim", "general_ler_claim",
        "per_distance", "diagnostic_config", "ler_sample_count_per_checkpoint", "success_count",
        "failure_count", "observed_failure_rate", "wilson_95_ci", "limitations",
    }
    if not required <= set(artifact):
        raise ValueError("B177 LER artifact schema mismatch")
    if any(artifact[key] is not False for key in ("paper_level_claim", "benchmark_claim", "baseline_comparison_claim", "general_ler_claim")):
        raise ValueError("B177 LER claim flags must be false")
    for distance_row in artifact["per_distance"].values():
        epochs = [row["checkpoint_epoch"] for row in distance_row["checkpoint_ler"]]
        if epochs != list(CHECKPOINT_EPOCHS):
            raise ValueError("LER checkpoint schedule mismatch")
        for row in distance_row["checkpoint_ler"]:
            if row["ler_sample_count"] <= 0:
                raise ValueError("ler_sample_count must be positive")
            if row["success_count"] + row["failure_count"] != row["ler_sample_count"]:
                raise ValueError("LER count mismatch")
            rate = row["observed_failure_rate"]
            lower = row["wilson_95_ci"]["lower"]
            upper = row["wilson_95_ci"]["upper"]
            if not (0.0 <= lower <= rate <= upper <= 1.0):
                raise ValueError("Wilson interval mismatch")


def validate_generated_files() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if not (_root() / path).is_file():
            raise FileNotFoundError(str(path))


def run_loss_ler_trend_training_diagnostic() -> dict[str, Any]:
    training = _build_training_artifact()
    ler, per_sample_records = _build_ler_artifact(training)
    _write_text(TRAINING_JSON_PATH, json.dumps(training, indent=2, sort_keys=True) + "\n")
    _write_training_csv(training)
    _plot_metric(training, LOSS_PLOT_PATH, ("train_loss", "validation_loss"))
    _plot_metric(training, ACCURACY_PLOT_PATH, ("train_accuracy", "validation_accuracy"), fixed_range=(0.0, 1.0))
    _plot_metric(training, POSITIVE_PLOT_PATH, ("positive_precision", "positive_recall", "positive_f1"), fixed_range=(0.0, 1.0))
    _plot_metric(training, BALANCED_PLOT_PATH, ("balanced_accuracy",), fixed_range=(0.0, 1.0))
    _plot_ler_curve(ler)
    _plot_loss_vs_ler(training, ler)
    _write_text(LER_JSON_PATH, json.dumps(ler, indent=2, sort_keys=True) + "\n")
    _write_ler_csv(ler)
    _write_text(PER_SAMPLE_PATH, "".join(json.dumps(row, sort_keys=True) + "\n" for row in per_sample_records))
    _write_report(training, ler)
    validate_generated_files()
    return {"training": training, "ler": ler}


def regenerate_loss_ler_trend_plots_from_existing_artifacts() -> dict[str, Any]:
    training = _try_load_json(TRAINING_JSON_PATH)
    ler = _try_load_json(LER_JSON_PATH)
    validate_training_artifact(training)
    validate_ler_artifact(ler)

    plot_paths = [
        LOSS_PLOT_PATH,
        ACCURACY_PLOT_PATH,
        POSITIVE_PLOT_PATH,
        BALANCED_PLOT_PATH,
        LER_PLOT_PATH,
        LOSS_VS_LER_PLOT_PATH,
    ]
    _plot_metric(training, LOSS_PLOT_PATH, ("train_loss", "validation_loss"))
    _plot_metric(
        training,
        ACCURACY_PLOT_PATH,
        ("train_accuracy", "validation_accuracy"),
        fixed_range=(0.0, 1.0),
    )
    _plot_metric(
        training,
        POSITIVE_PLOT_PATH,
        ("positive_precision", "positive_recall", "positive_f1"),
        fixed_range=(0.0, 1.0),
    )
    _plot_metric(training, BALANCED_PLOT_PATH, ("balanced_accuracy",), fixed_range=(0.0, 1.0))
    _plot_ler_curve(ler)
    _plot_loss_vs_ler(training, ler)

    for path in plot_paths:
        if not (_root() / path).is_file():
            raise FileNotFoundError(str(path))
    return {
        "training_rerun": False,
        "ler_rerun": False,
        "plots_regenerated": [str(path) for path in plot_paths],
    }


def main() -> None:
    run_loss_ler_trend_training_diagnostic()


if __name__ == "__main__":
    main()
