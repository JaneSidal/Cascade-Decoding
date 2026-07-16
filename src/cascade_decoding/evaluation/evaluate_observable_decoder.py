"""Core observable-decoder checkpoint evaluation."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path
from typing import Any, Callable, Final

import torch

from cascade_decoding.checkpoints.torch_io import load_checkpoint_payload
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.surface.cascade_surface_decoder import (
    CascadeSurfaceDecoder,
    CascadeSurfaceDecoderConfig,
)
from cascade_decoding.training.train_observable_decoder import (
    CURRENT_ROOT,
    DEFAULT_NOISE,
    TASK,
    _git_head,
    _repo_root,
    _round,
    make_supervised_tensors,
)


CHECKPOINT_LER_JSON_PATH: Final[Path] = CURRENT_ROOT / "metrics/checkpoint_ler.json"
CHECKPOINT_LER_CSV_PATH: Final[Path] = CURRENT_ROOT / "metrics/checkpoint_ler.csv"


def _resolve(path: Path) -> Path:
    return _repo_root() / path


def _emit(progress: Callable[[str], None] | None, message: str) -> None:
    if progress is not None:
        progress(message)


def wilson_interval(failures: int, total: int, z: float = 1.959963984540054) -> dict[str, float]:
    """Compute Wilson 95 percent interval for a failure fraction."""

    if total <= 0:
        raise ValueError("total must be positive")
    p_hat = failures / total
    denominator = 1.0 + z * z / total
    center = (p_hat + z * z / (2.0 * total)) / denominator
    margin = z * ((p_hat * (1.0 - p_hat) + z * z / (4.0 * total)) / total) ** 0.5 / denominator
    return {
        "lower": _round(max(0.0, center - margin)),
        "upper": _round(min(1.0, center + margin)),
    }


def _load_model_from_checkpoint(checkpoint_path: Path) -> tuple[dict[str, Any], CascadeSurfaceDecoder]:
    payload = load_checkpoint_payload(_resolve(checkpoint_path))
    geometry_config = payload["geometry_config"]
    model_config = payload["model_config"]
    geometry = make_rotated_surface_code_geometry(
        distance=int(geometry_config["distance"]),
        rounds=int(geometry_config["rounds"]),
        memory_basis=MemoryBasis.X_MEMORY,
    )
    model = CascadeSurfaceDecoder(
        geometry=geometry,
        config=CascadeSurfaceDecoderConfig(
            hidden_dim=int(model_config["hidden_dim"]),
            num_conv_layers=int(model_config["num_conv_layers"]),
            conv_kernel_size=int(model_config.get("conv_kernel_size", 3)),
            bottleneck_ratio=int(model_config.get("bottleneck_ratio", 4)),
            temporal_aggregation=str(model_config.get("temporal_aggregation", "last")),
        ),
    )
    state_dict = dict(payload["model_state_dict"])
    if any(key.startswith("backbone.") for key in state_dict):
        state_dict = {
            (
                "surface_conv." + key.removeprefix("backbone.")
                if key.startswith("backbone.")
                else key
            ): value
            for key, value in state_dict.items()
        }
    model.load_state_dict(state_dict)
    model.eval()
    return payload, model


def evaluate_checkpoint(
    *,
    checkpoint_path: Path,
    distance: int,
    checkpoint_epoch: int,
    samples: int,
    seed: int,
    threshold: float = 0.0,
    task: str = TASK,
    noise: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Evaluate one checkpoint on a bounded observable-prediction sample."""

    payload, model = _load_model_from_checkpoint(checkpoint_path)
    geometry_config = payload["geometry_config"]
    rounds = int(geometry_config["rounds"])
    noise_config = dict(DEFAULT_NOISE if noise is None else noise)
    _, eval_x, eval_y = make_supervised_tensors(
        distance=distance,
        rounds=rounds,
        shots=samples,
        seed=seed,
        task=task,
        noise=noise_config,
    )
    with torch.no_grad():
        logits = model(eval_x)
    predictions = (logits >= threshold).to(dtype=torch.int64)
    targets = eval_y.to(dtype=torch.int64)
    failures = int((predictions != targets).sum().detach().cpu().item())
    total = int(targets.numel())
    interval = wilson_interval(failures, total)
    return {
        "distance": distance,
        "checkpoint_epoch": checkpoint_epoch,
        "checkpoint_path": str(checkpoint_path),
        "threshold": threshold,
        "sample_count": total,
        "success_count": total - failures,
        "failure_count": failures,
        "observed_failure_rate": _round(failures / total),
        "wilson_95_ci": interval,
        "diagnostic_config": {
            "task": task,
            "rounds": rounds,
            "seed": seed,
            "noise": noise_config,
        },
    }


def run_checkpoint_ler_evaluation(
    *,
    checkpoints: list[dict[str, Any]],
    samples: int,
    seed: int,
    threshold: float = 0.0,
    threshold_sweep: tuple[float, ...] | None = None,
    task: str = TASK,
    noise: dict[str, float] | None = None,
    progress: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Evaluate scheduled checkpoints and write current LER-like diagnostics."""

    if samples < 1:
        raise ValueError("samples must be positive")
    thresholds = (threshold,) if threshold_sweep is None else tuple(threshold_sweep)
    if not thresholds:
        raise ValueError("thresholds must be non-empty")
    rows = []
    _emit(
        progress,
        f"eval start checkpoints={len(checkpoints)} samples={samples} thresholds={list(thresholds)}",
    )
    for checkpoint in checkpoints:
        for threshold_value in thresholds:
            row = evaluate_checkpoint(
                checkpoint_path=Path(str(checkpoint["checkpoint_path"])),
                distance=int(checkpoint["distance"]),
                checkpoint_epoch=int(checkpoint["epoch"]),
                samples=samples,
                seed=seed + int(checkpoint["distance"]) * 10000 + int(checkpoint["epoch"]),
                threshold=float(threshold_value),
                task=task,
                noise=noise,
            )
            rows.append(row)
            _emit(
                progress,
                (
                    "eval checkpoint "
                    f"d={row['distance']} epoch={row['checkpoint_epoch']} "
                    f"threshold={row['threshold']} failures={row['failure_count']} "
                    f"shots={row['sample_count']} observed_failure_rate={row['observed_failure_rate']}"
                ),
            )
    artifact = {
        "schema_version": "core_checkpoint_ler_v0",
        "pipeline": "core_observable_decoder",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "current_head": _git_head(),
        "claim_scope": "diagnostic only",
        "paper_level_claim": False,
        "benchmark_claim": False,
        "baseline_comparison_claim": False,
        "general_ler_claim": False,
        "sample_count_per_checkpoint": samples,
        "thresholds": list(thresholds),
        "checkpoint_ler": rows,
        "paths": {
            "checkpoint_ler_json": str(CHECKPOINT_LER_JSON_PATH),
            "checkpoint_ler_csv": str(CHECKPOINT_LER_CSV_PATH),
        },
    }
    validate_checkpoint_ler_artifact(artifact)
    _write_json(CHECKPOINT_LER_JSON_PATH, artifact)
    _write_csv(CHECKPOINT_LER_CSV_PATH, rows)
    _emit(progress, f"eval saved json={CHECKPOINT_LER_JSON_PATH} csv={CHECKPOINT_LER_CSV_PATH}")
    return artifact


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    columns = (
        "distance",
        "checkpoint_epoch",
        "checkpoint_path",
        "threshold",
        "sample_count",
        "success_count",
        "failure_count",
        "observed_failure_rate",
        "wilson_lower",
        "wilson_upper",
    )
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(
            {
                "distance": row["distance"],
                "checkpoint_epoch": row["checkpoint_epoch"],
                "checkpoint_path": row["checkpoint_path"],
                "threshold": row["threshold"],
                "sample_count": row["sample_count"],
                "success_count": row["success_count"],
                "failure_count": row["failure_count"],
                "observed_failure_rate": row["observed_failure_rate"],
                "wilson_lower": row["wilson_95_ci"]["lower"],
                "wilson_upper": row["wilson_95_ci"]["upper"],
            }
        )
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(output.getvalue(), encoding="utf-8")


def validate_checkpoint_ler_artifact(artifact: dict[str, Any]) -> None:
    """Validate core checkpoint LER-like diagnostic artifact."""

    required = {"schema_version", "pipeline", "claim_scope", "sample_count_per_checkpoint", "checkpoint_ler"}
    if not required <= set(artifact):
        raise ValueError("checkpoint LER artifact schema mismatch")
    if artifact["schema_version"] != "core_checkpoint_ler_v0":
        raise ValueError("unsupported checkpoint LER schema")
    if any(
        artifact[key] is not False
        for key in ("paper_level_claim", "benchmark_claim", "baseline_comparison_claim", "general_ler_claim")
    ):
        raise ValueError("claim flags must be false")
    for row in artifact["checkpoint_ler"]:
        if row["sample_count"] <= 0:
            raise ValueError("sample_count must be positive")
        if row["success_count"] + row["failure_count"] != row["sample_count"]:
            raise ValueError("success/failure counts do not sum to sample_count")
        rate = float(row["observed_failure_rate"])
        lower = float(row["wilson_95_ci"]["lower"])
        upper = float(row["wilson_95_ci"]["upper"])
        if not 0.0 <= lower <= rate <= upper <= 1.0:
            raise ValueError("Wilson interval must contain observed failure rate")


__all__ = [
    "CHECKPOINT_LER_CSV_PATH",
    "CHECKPOINT_LER_JSON_PATH",
    "evaluate_checkpoint",
    "run_checkpoint_ler_evaluation",
    "validate_checkpoint_ler_artifact",
    "wilson_interval",
]
