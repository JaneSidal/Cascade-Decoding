"""Controlled B97TRI bounded retraining curve execution."""

from __future__ import annotations

import copy
import csv
from dataclasses import dataclass
import html
import json
import math
from pathlib import Path
import statistics
from typing import Any, Final

from cascade_decoding.evaluation.bounded_retraining_curve_approval import (
    get_bounded_retraining_curve_approval_metadata,
    validate_bounded_retraining_curve_approval_metadata,
)


SOURCE_APPROVAL_COMMIT: Final[str] = "e5cf278ad1e1694018c0569a5977a084f961adea"
EXECUTION_POLICY: Final[str] = "controlled_b97tri_bounded_retraining_curve_plotting_execution"
HISTORY_SCHEMA: Final[str] = "controlled_bounded_retraining_curve_history_v0"
SUMMARY_SCHEMA: Final[str] = "controlled_bounded_retraining_curve_summary_v0"
SUMMARY_POLICY: Final[str] = f"{EXECUTION_POLICY}_summary"
RETRAINING_SCOPE: Final[str] = "bounded_d3_d5_training_debug_with_curve_plotting"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
HISTORY_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json"
)
CSV_PATH: Final[Path] = Path("artifacts/tables/bounded_retraining_curve_metrics_table.csv")
LOSS_SVG_PATH: Final[Path] = Path("artifacts/plots/bounded_retraining_loss_curve.svg")
ACCURACY_SVG_PATH: Final[Path] = Path("artifacts/plots/bounded_retraining_accuracy_curve.svg")
POSITIVE_SVG_PATH: Final[Path] = Path(
    "artifacts/plots/bounded_retraining_positive_metrics_curve.svg"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_retraining_curve_diagnostic_report_draft.md"
)
OPTIONAL_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    HISTORY_PATH,
    SUMMARY_PATH,
    CSV_PATH,
    LOSS_SVG_PATH,
    ACCURACY_SVG_PATH,
    POSITIVE_SVG_PATH,
    REPORT_PATH,
)
CSV_HEADER: Final[tuple[str, ...]] = (
    "epoch",
    "train_loss",
    "validation_loss",
    "train_accuracy",
    "validation_accuracy",
    "train_positive_precision_if_available",
    "train_positive_recall_if_available",
    "train_positive_f1_if_available",
    "validation_positive_precision_if_available",
    "validation_positive_recall_if_available",
    "validation_positive_f1_if_available",
    "train_balanced_accuracy_if_available",
    "validation_balanced_accuracy_if_available",
    "positive_label_rate_if_available",
    "class_imbalance_ratio_if_available",
    "result_language_scope",
)
CLOSED_CLAIMS: Final[dict[str, bool]] = {
    "no_repository_performance_claim": True,
    "no_model_vs_baseline_better_worse_claim": True,
    "no_statistical_significance_claim": True,
    "no_paper_comparison_claim": True,
    "no_paper_reproduction_claim": True,
    "no_generalization_claim": True,
    "no_speedup_latency_throughput_claim": True,
    "no_lower_higher_ler_claim": True,
    "no_production_ready_checkpoint_claim": True,
}


@dataclass(frozen=True)
class _CaseRuntime:
    case: dict[str, Any]
    validation_case: dict[str, Any]
    geometry: Any
    model: Any
    optimizer: Any
    train_detector_lattice: Any
    train_gt_obs: Any
    validation_detector_lattice: Any
    validation_gt_obs: Any


def _approval_metadata() -> dict[str, Any]:
    metadata = get_bounded_retraining_curve_approval_metadata()
    validate_bounded_retraining_curve_approval_metadata(metadata)
    if metadata["approval_policy"] != "controlled_b96tr_bounded_retraining_curve_plotting_approval_gate":
        raise ValueError("unexpected B96TR approval policy")
    if metadata["future_execution_policy"] != EXECUTION_POLICY:
        raise ValueError("unexpected B97TRI execution policy")
    return metadata


def get_controlled_bounded_retraining_curve_execution_policy() -> dict[str, Any]:
    """Return fixed B97TRI execution policy metadata without side effects."""

    metadata = _approval_metadata()
    return {
        "schema_version": "controlled_bounded_retraining_curve_execution_policy_v0",
        "execution_policy": EXECUTION_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "retraining_scope": RETRAINING_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "repository_internal_only": True,
        "generated_artifact_paths": [str(path) for path in ARTIFACT_PATHS],
        "optional_debug_checkpoint_path": str(OPTIONAL_CHECKPOINT_PATH),
        "optional_debug_checkpoint_created": False,
        "expected_artifact_inventory_count": 53,
        "training_cases": copy.deepcopy(metadata["future_training_cases"]),
        "validation_cases": copy.deepcopy(metadata["future_validation_cases"]),
        "bounded_training_controls": _bounded_training_controls(metadata),
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }


def _bounded_training_controls(metadata: dict[str, Any]) -> dict[str, Any]:
    controls = metadata["training_controls"]
    return {
        "future_max_epochs": controls["future_max_epochs"],
        "future_min_epochs": controls["future_min_epochs"],
        "future_early_stopping_allowed": controls["future_early_stopping_allowed"],
        "future_early_stopping_monitor": controls["future_early_stopping_monitor"],
        "future_training_data_bound_policy": controls["future_training_data_bound_policy"],
        "future_validation_split_required": controls["future_validation_split_required"],
        "future_random_seed_policy": controls["future_random_seed_policy"],
        "future_device_policy": controls["future_device_policy"],
        "future_abort_policy": controls["future_abort_policy"],
        "future_stdout_policy": controls["future_stdout_policy"],
        "actual_max_epochs": 10,
        "actual_min_epochs": 1,
        "actual_epochs": 10,
        "actual_optimizer": "sgd",
        "actual_learning_rate": 0.001,
        "actual_train_shots_per_case": 8,
        "actual_validation_shots_per_case": 8,
        "actual_hidden_dim": 8,
        "actual_num_conv_layers": 1,
        "actual_debug_task": "surface_code:rotated_memory_x",
        "actual_memory_basis": "x_memory",
        "actual_noise_parameter_policy": "physical_error_rate_applied_to_all_stim_noise_arguments",
        "checkpoint_policy": "not_created_in_b97tri",
    }


def _require_finite_number(value: Any, label: str) -> None:
    if not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be numeric")
    if not math.isfinite(float(value)):
        raise ValueError(f"{label} must be finite")


def _round_float(value: Any) -> float | None:
    if value is None:
        return None
    return round(float(value), 8)


def _mean(values: list[float]) -> float:
    if not values:
        raise ValueError("cannot average an empty metric list")
    return round(float(statistics.fmean(values)), 8)


def _maybe_mean(values: list[float | None]) -> float | None:
    present = [float(value) for value in values if value is not None]
    if not present:
        return None
    return round(float(statistics.fmean(present)), 8)


def _safe_ratio(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return float(numerator) / float(denominator)


def _binary_metrics(logits: Any, targets: Any) -> dict[str, float | None]:
    import torch

    predictions = (logits >= 0).to(dtype=torch.int64)
    target_bits = targets.to(dtype=torch.int64)
    total = int(target_bits.numel())
    correct = int((predictions == target_bits).sum().detach().cpu().item())
    positives = int((target_bits == 1).sum().detach().cpu().item())
    negatives = total - positives
    true_positive = int(((predictions == 1) & (target_bits == 1)).sum().detach().cpu().item())
    false_positive = int(((predictions == 1) & (target_bits == 0)).sum().detach().cpu().item())
    false_negative = int(((predictions == 0) & (target_bits == 1)).sum().detach().cpu().item())
    true_negative = int(((predictions == 0) & (target_bits == 0)).sum().detach().cpu().item())
    precision = _safe_ratio(true_positive, true_positive + false_positive)
    recall = _safe_ratio(true_positive, true_positive + false_negative)
    if precision is None or recall is None or precision + recall == 0:
        f1 = None
    else:
        f1 = 2 * precision * recall / (precision + recall)
    true_positive_rate = _safe_ratio(true_positive, positives)
    true_negative_rate = _safe_ratio(true_negative, negatives)
    if true_positive_rate is None or true_negative_rate is None:
        balanced_accuracy = None
    else:
        balanced_accuracy = (true_positive_rate + true_negative_rate) / 2
    if positives == 0 or negatives == 0:
        class_imbalance_ratio = None
    else:
        class_imbalance_ratio = max(positives, negatives) / min(positives, negatives)
    return {
        "accuracy": correct / total,
        "positive_precision": precision,
        "positive_recall": recall,
        "positive_f1": f1,
        "balanced_accuracy": balanced_accuracy,
        "positive_label_rate": positives / total,
        "class_imbalance_ratio": class_imbalance_ratio,
    }


def _make_supervised_tensors(
    *,
    task: str,
    distance: int,
    rounds: int,
    shots: int,
    seed: int,
    physical_error_rate: float,
    memory_basis: Any,
):
    from cascade_decoding.adapters.stim_supervised import dets_and_obs_to_supervised_batch
    from cascade_decoding.data.stim_generator import make_rotated_memory_circuit, sample_dets_and_obs
    from cascade_decoding.data.stim_surface_adapter import _detector_lattice_coords
    from cascade_decoding.geometry import make_rotated_surface_code_geometry
    import torch

    noise = {
        "after_clifford_depolarization": physical_error_rate,
        "after_reset_flip_probability": physical_error_rate,
        "before_measure_flip_probability": physical_error_rate,
        "before_round_data_depolarization": physical_error_rate,
    }
    sample = sample_dets_and_obs(
        task=task,
        distance=distance,
        rounds=rounds,
        shots=shots,
        seed=seed,
        **noise,
    )
    circuit = make_rotated_memory_circuit(
        task=task,
        distance=distance,
        rounds=rounds,
        **noise,
    )
    geometry = make_rotated_surface_code_geometry(
        distance=distance,
        rounds=rounds,
        memory_basis=memory_basis,
    )
    supervised = dets_and_obs_to_supervised_batch(
        sample.dets_and_obs,
        num_detectors=sample.num_detectors,
        num_observables=sample.num_observables,
        detector_lattice_shape=geometry.detector_lattice_shape,
        detector_lattice_coords=_detector_lattice_coords(circuit),
    )
    detector_lattice = torch.as_tensor(supervised.detector_lattice, dtype=torch.float32)
    gt_obs = torch.as_tensor(supervised.gt_obs, dtype=torch.float32)
    if tuple(detector_lattice.shape[1:]) != geometry.detector_lattice_shape:
        raise ValueError("detector lattice shape does not match geometry")
    if tuple(gt_obs.shape) != (shots, geometry.num_obs):
        raise ValueError("gt_obs shape does not match geometry")
    return geometry, detector_lattice, gt_obs


def _case_seed(case: dict[str, Any], *, validation: bool) -> int:
    distance = int(case["distance"])
    p_index = 1 if float(case["physical_error_rate"]) == 0.001 else 3
    base = 9700 + distance * 100 + p_index
    return base + (500 if validation else 0)


def _prepare_runtime_cases(metadata: dict[str, Any]) -> list[_CaseRuntime]:
    from cascade_decoding.geometry import MemoryBasis
    from cascade_decoding.models.torch_cascade import TorchCascadeSurface, TorchCascadeSurfaceConfig
    import torch

    task = "surface_code:rotated_memory_x"
    memory_basis = MemoryBasis.X_MEMORY
    runtimes: list[_CaseRuntime] = []
    validation_by_suffix = {
        case["case_id"].replace("bounded_retrain_val_", ""): case
        for case in metadata["future_validation_cases"]
    }
    torch.manual_seed(9700)
    for case in metadata["future_training_cases"]:
        suffix = case["case_id"].replace("bounded_retrain_", "")
        validation_case = validation_by_suffix[suffix]
        geometry, train_lattice, train_gt = _make_supervised_tensors(
            task=task,
            distance=int(case["distance"]),
            rounds=int(case["rounds"]),
            shots=8,
            seed=_case_seed(case, validation=False),
            physical_error_rate=float(case["physical_error_rate"]),
            memory_basis=memory_basis,
        )
        validation_geometry, validation_lattice, validation_gt = _make_supervised_tensors(
            task=task,
            distance=int(validation_case["distance"]),
            rounds=int(validation_case["rounds"]),
            shots=8,
            seed=_case_seed(validation_case, validation=True),
            physical_error_rate=float(validation_case["physical_error_rate"]),
            memory_basis=memory_basis,
        )
        if validation_geometry.detector_lattice_shape != geometry.detector_lattice_shape:
            raise ValueError("validation geometry must match training geometry")
        model = TorchCascadeSurface(
            geometry=geometry,
            config=TorchCascadeSurfaceConfig(
                hidden_dim=8,
                num_conv_layers=1,
                conv_kernel_size=3,
                temporal_aggregation="last",
            ),
        )
        optimizer = torch.optim.SGD(model.parameters(), lr=0.001)
        runtimes.append(
            _CaseRuntime(
                case=case,
                validation_case=validation_case,
                geometry=geometry,
                model=model,
                optimizer=optimizer,
                train_detector_lattice=train_lattice,
                train_gt_obs=train_gt,
                validation_detector_lattice=validation_lattice,
                validation_gt_obs=validation_gt,
            )
        )
    return runtimes


def _train_one_epoch(runtime: _CaseRuntime) -> dict[str, float | None]:
    import torch

    criterion = torch.nn.BCEWithLogitsLoss()
    runtime.model.train()
    runtime.optimizer.zero_grad()
    logits = runtime.model(runtime.train_detector_lattice)
    loss = criterion(logits, runtime.train_gt_obs)
    if loss.ndim != 0 or not torch.isfinite(loss).item():
        raise FloatingPointError("train loss must be finite")
    metrics = _binary_metrics(logits.detach(), runtime.train_gt_obs)
    loss.backward()
    runtime.optimizer.step()
    metrics["loss"] = float(loss.detach().cpu().item())
    return metrics


def _validate_one_epoch(runtime: _CaseRuntime) -> dict[str, float | None]:
    import torch

    criterion = torch.nn.BCEWithLogitsLoss()
    runtime.model.eval()
    with torch.no_grad():
        logits = runtime.model(runtime.validation_detector_lattice)
        loss = criterion(logits, runtime.validation_gt_obs)
    if loss.ndim != 0 or not torch.isfinite(loss).item():
        raise FloatingPointError("validation loss must be finite")
    metrics = _binary_metrics(logits.detach(), runtime.validation_gt_obs)
    metrics["loss"] = float(loss.detach().cpu().item())
    return metrics


def _aggregate_epoch(epoch: int, train_metrics: list[dict[str, float | None]], val_metrics: list[dict[str, float | None]]) -> dict[str, Any]:
    return {
        "epoch": epoch,
        "train_loss": _round_float(_mean([float(metric["loss"]) for metric in train_metrics])),
        "validation_loss": _round_float(_mean([float(metric["loss"]) for metric in val_metrics])),
        "train_accuracy": _round_float(_mean([float(metric["accuracy"]) for metric in train_metrics])),
        "validation_accuracy": _round_float(_mean([float(metric["accuracy"]) for metric in val_metrics])),
        "train_positive_precision_if_available": _round_float(
            _maybe_mean([metric["positive_precision"] for metric in train_metrics])
        ),
        "train_positive_recall_if_available": _round_float(
            _maybe_mean([metric["positive_recall"] for metric in train_metrics])
        ),
        "train_positive_f1_if_available": _round_float(
            _maybe_mean([metric["positive_f1"] for metric in train_metrics])
        ),
        "validation_positive_precision_if_available": _round_float(
            _maybe_mean([metric["positive_precision"] for metric in val_metrics])
        ),
        "validation_positive_recall_if_available": _round_float(
            _maybe_mean([metric["positive_recall"] for metric in val_metrics])
        ),
        "validation_positive_f1_if_available": _round_float(
            _maybe_mean([metric["positive_f1"] for metric in val_metrics])
        ),
        "train_balanced_accuracy_if_available": _round_float(
            _maybe_mean([metric["balanced_accuracy"] for metric in train_metrics])
        ),
        "validation_balanced_accuracy_if_available": _round_float(
            _maybe_mean([metric["balanced_accuracy"] for metric in val_metrics])
        ),
        "positive_label_rate_if_available": _round_float(
            _maybe_mean(
                [metric["positive_label_rate"] for metric in train_metrics]
                + [metric["positive_label_rate"] for metric in val_metrics]
            )
        ),
        "class_imbalance_ratio_if_available": _round_float(
            _maybe_mean(
                [metric["class_imbalance_ratio"] for metric in train_metrics]
                + [metric["class_imbalance_ratio"] for metric in val_metrics]
            )
        ),
    }


def run_controlled_bounded_retraining_curve_plotting_execution() -> dict[str, Any]:
    """Run the fixed B97TRI bounded retraining/debug path in memory."""

    metadata = _approval_metadata()
    controls = _bounded_training_controls(metadata)
    runtimes = _prepare_runtime_cases(metadata)
    epoch_records = []
    for epoch in range(1, controls["actual_epochs"] + 1):
        train_metrics = [_train_one_epoch(runtime) for runtime in runtimes]
        validation_metrics = [_validate_one_epoch(runtime) for runtime in runtimes]
        epoch_records.append(_aggregate_epoch(epoch, train_metrics, validation_metrics))

    metric_flags = _metric_availability_flags(epoch_records)
    missing_reasons = _missing_metric_reasons(metric_flags)
    history = {
        "schema_version": HISTORY_SCHEMA,
        "artifact_policy": EXECUTION_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "retraining_scope": RETRAINING_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "repository_internal_only": True,
        "target_environment": TARGET_ENVIRONMENT,
        "training_execution_allowed_by_b96tr": True,
        "optional_debug_checkpoint_created": False,
        "training_cases": copy.deepcopy(metadata["future_training_cases"]),
        "validation_cases": copy.deepcopy(metadata["future_validation_cases"]),
        "bounded_training_controls": controls,
        "epoch_records": epoch_records,
        "metric_availability_flags": metric_flags,
        "missing_metric_reasons": missing_reasons,
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }
    validate_controlled_bounded_retraining_curve_history_artifact(history)
    summary = _build_summary(history)
    validate_controlled_bounded_retraining_curve_summary_artifact(summary)
    return {"history": history, "summary": summary, "status": "execution_complete_no_metric_stdout"}


def _metric_availability_flags(epoch_records: list[dict[str, Any]]) -> dict[str, bool]:
    return {
        "loss_curve_available": all(
            record["train_loss"] is not None and record["validation_loss"] is not None
            for record in epoch_records
        ),
        "accuracy_curve_available": all(
            record["train_accuracy"] is not None and record["validation_accuracy"] is not None
            for record in epoch_records
        ),
        "positive_class_metrics_available": any(
            record["train_positive_precision_if_available"] is not None
            or record["validation_positive_precision_if_available"] is not None
            for record in epoch_records
        ),
        "balanced_accuracy_available": any(
            record["train_balanced_accuracy_if_available"] is not None
            or record["validation_balanced_accuracy_if_available"] is not None
            for record in epoch_records
        ),
        "per_sample_export_created": False,
    }


def _missing_metric_reasons(flags: dict[str, bool]) -> list[dict[str, str]]:
    reasons = []
    if not flags["positive_class_metrics_available"]:
        reasons.append(
            {
                "metric_group": "positive_class_metrics",
                "reason": "positive class metrics unavailable for the bounded sampled labels",
            }
        )
    if not flags["balanced_accuracy_available"]:
        reasons.append(
            {
                "metric_group": "balanced_accuracy",
                "reason": "balanced accuracy unavailable for the bounded sampled labels",
            }
        )
    if not flags["per_sample_export_created"]:
        reasons.append(
            {
                "metric_group": "per_sample_export",
                "reason": "per-sample export is not approved in B97TRI",
            }
        )
    return reasons


def _best_epoch(records: list[dict[str, Any]], field: str, *, maximize: bool) -> dict[str, Any]:
    selected = records[0]
    for record in records[1:]:
        if maximize:
            if record[field] > selected[field]:
                selected = record
        elif record[field] < selected[field]:
            selected = record
    return selected


def _build_summary(history: dict[str, Any]) -> dict[str, Any]:
    records = history["epoch_records"]
    best_loss = _best_epoch(records, "validation_loss", maximize=False)
    best_accuracy = _best_epoch(records, "validation_accuracy", maximize=True)
    final = records[-1]
    positive_summary = None
    if history["metric_availability_flags"]["positive_class_metrics_available"]:
        positive_summary = {
            "final_train_positive_precision_if_available": final[
                "train_positive_precision_if_available"
            ],
            "final_train_positive_recall_if_available": final["train_positive_recall_if_available"],
            "final_train_positive_f1_if_available": final["train_positive_f1_if_available"],
            "final_validation_positive_precision_if_available": final[
                "validation_positive_precision_if_available"
            ],
            "final_validation_positive_recall_if_available": final[
                "validation_positive_recall_if_available"
            ],
            "final_validation_positive_f1_if_available": final[
                "validation_positive_f1_if_available"
            ],
        }
    return {
        "schema_version": SUMMARY_SCHEMA,
        "artifact_policy": SUMMARY_POLICY,
        "source_history_artifact_path": str(HISTORY_PATH),
        "source_approval_policy": history["source_approval_policy"],
        "source_approval_commit": history["source_approval_commit"],
        "retraining_scope": history["retraining_scope"],
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "generated_artifact_paths": [str(path) for path in ARTIFACT_PATHS],
        "final_epoch": final["epoch"],
        "best_validation_loss": best_loss["validation_loss"],
        "best_validation_loss_epoch": best_loss["epoch"],
        "final_train_loss": final["train_loss"],
        "final_validation_loss": final["validation_loss"],
        "best_validation_accuracy_if_available": best_accuracy["validation_accuracy"],
        "best_validation_accuracy_epoch_if_available": best_accuracy["epoch"],
        "final_train_accuracy_if_available": final["train_accuracy"],
        "final_validation_accuracy_if_available": final["validation_accuracy"],
        "positive_metric_summary_if_available": positive_summary,
        "metric_availability_flags": copy.deepcopy(history["metric_availability_flags"]),
        "missing_metric_reasons": copy.deepcopy(history["missing_metric_reasons"]),
        "optional_debug_checkpoint_created": False,
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_HEADER)
        writer.writeheader()
        for record in records:
            row = {key: record.get(key) for key in CSV_HEADER}
            row["result_language_scope"] = RESULT_LANGUAGE_SCOPE
            writer.writerow(row)


def _series_points(records: list[dict[str, Any]], field: str, *, width: int, height: int) -> str | None:
    values = [record[field] for record in records]
    if any(value is None for value in values):
        return None
    floats = [float(value) for value in values]
    low = min(floats)
    high = max(floats)
    span = high - low if high != low else 1.0
    count = len(floats)
    points = []
    for index, value in enumerate(floats):
        x = 50 + (width - 100) * (index / max(count - 1, 1))
        y = 40 + (height - 100) * (1.0 - ((value - low) / span))
        points.append(f"{x:.2f},{y:.2f}")
    return " ".join(points)


def _write_svg(
    path: Path,
    *,
    title: str,
    records: list[dict[str, Any]],
    fields: tuple[tuple[str, str, str], ...],
    unavailable_text: str,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width = 720
    height = 360
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="360" viewBox="0 0 720 360">',
        '<rect width="720" height="360" fill="white"/>',
        f'<text x="24" y="32" font-size="20">{html.escape(title)}</text>',
        '<line x1="50" y1="260" x2="670" y2="260" stroke="black"/>',
        '<line x1="50" y1="40" x2="50" y2="260" stroke="black"/>',
    ]
    available_count = 0
    for index, (field, label, color) in enumerate(fields):
        points = _series_points(records, field, width=width, height=height)
        if points is None:
            continue
        available_count += 1
        lines.append(
            f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>'
        )
        lines.append(
            f'<text x="520" y="{62 + index * 20}" font-size="12" fill="{color}">'
            f"{html.escape(label)}</text>"
        )
    if available_count == 0:
        lines.append(
            f'<text x="80" y="150" font-size="14">{html.escape(unavailable_text)}</text>'
        )
    lines.append(
        '<text x="24" y="334" font-size="12">repository-internal descriptive-only / no-claim</text>'
    )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_report(path: Path, history: dict[str, Any], summary: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(
        [
            "# Controlled bounded retraining curve diagnostic report draft",
            "",
            "## Scope",
            "",
            "This draft is repository-internal descriptive-only/no-claim material.",
            "",
            "## Controlled approval input",
            "",
            "B96TR approval is the controlling input for this bounded retraining debug run.",
            "",
            "## Bounded retraining execution",
            "",
            "Retraining was bounded to d=3,d=5 debug cases.",
            "No d=7 training was run.",
            "The optional debug checkpoint was not created.",
            "",
            "## Generated artifacts",
            "",
            "The generated artifacts are the approved B97TRI JSON, CSV, SVG, and report outputs.",
            "",
            "## Training and validation curves",
            "",
            "Training loss curve, validation loss curve, train accuracy curve, and validation accuracy curve records were captured for repository-internal descriptive-only/no-claim review.",
            "",
            "## Metric availability",
            "",
            "Metric availability and missing metric reasons are recorded in the generated JSON artifacts.",
            "",
            "## Interpretation boundaries",
            "",
            "No paper comparison was opened.",
            "Paper reproduction remains closed.",
            "No repository performance claim is established.",
            "No model-vs-baseline better/worse claim is established.",
            "No statistical significance claim is established.",
            "No speedup/latency/throughput claim is established.",
            "No lower/higher LER claim is established.",
            "No production-ready checkpoint claim is established.",
            "",
            "## Required next audit",
            "",
            "Audit-075TRI is required before any downstream interpretation.",
            "",
            "## Closed claims",
            "",
            "The closed claim flags in the generated artifacts remain true for no-claim boundaries.",
            "",
        ]
    )
    path.write_text(text, encoding="utf-8")
    validate_controlled_bounded_retraining_curve_summary_artifact(summary)
    validate_controlled_bounded_retraining_curve_history_artifact(history)


def write_controlled_bounded_retraining_curve_plotting_artifacts() -> dict[str, Any]:
    """Run B97TRI execution and write exactly the approved artifacts."""

    if OPTIONAL_CHECKPOINT_PATH.exists():
        raise FileExistsError("optional debug checkpoint must not exist before B97TRI")
    existing = {path for path in ARTIFACT_PATHS if path.exists()}
    if existing:
        raise FileExistsError("B97TRI artifacts already exist")
    result = run_controlled_bounded_retraining_curve_plotting_execution()
    history = result["history"]
    summary = result["summary"]
    _write_json(HISTORY_PATH, history)
    _write_json(SUMMARY_PATH, summary)
    _write_csv(CSV_PATH, history["epoch_records"])
    _write_svg(
        LOSS_SVG_PATH,
        title="Bounded retraining loss curve",
        records=history["epoch_records"],
        fields=(
            ("train_loss", "train loss", "#1f77b4"),
            ("validation_loss", "validation loss", "#d62728"),
        ),
        unavailable_text="loss curve unavailable state recorded",
    )
    _write_svg(
        ACCURACY_SVG_PATH,
        title="Bounded retraining accuracy curve",
        records=history["epoch_records"],
        fields=(
            ("train_accuracy", "train accuracy", "#2ca02c"),
            ("validation_accuracy", "validation accuracy", "#9467bd"),
        ),
        unavailable_text="accuracy curve unavailable state recorded",
    )
    _write_svg(
        POSITIVE_SVG_PATH,
        title="Bounded retraining positive metrics curve",
        records=history["epoch_records"],
        fields=(
            ("train_positive_precision_if_available", "train positive precision", "#1f77b4"),
            ("train_positive_recall_if_available", "train positive recall", "#2ca02c"),
            ("train_positive_f1_if_available", "train positive f1", "#ff7f0e"),
            ("validation_positive_precision_if_available", "validation positive precision", "#9467bd"),
            ("validation_positive_recall_if_available", "validation positive recall", "#8c564b"),
            ("validation_positive_f1_if_available", "validation positive f1", "#e377c2"),
            ("train_balanced_accuracy_if_available", "train balanced accuracy", "#7f7f7f"),
            ("validation_balanced_accuracy_if_available", "validation balanced accuracy", "#17becf"),
        ),
        unavailable_text="positive metric unavailable state recorded without invented values",
    )
    _write_report(REPORT_PATH, history, summary)
    validate_controlled_bounded_retraining_curve_generated_files()
    return {
        "status": "written",
        "generated_artifact_count": len(ARTIFACT_PATHS),
        "optional_debug_checkpoint_created": False,
    }


def validate_controlled_bounded_retraining_curve_history_artifact(history: dict[str, Any]) -> None:
    """Validate the B97TRI history artifact schema."""

    required = (
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "source_approval_commit",
        "retraining_scope",
        "result_language_scope",
        "paper_artifact_usage",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "repository_internal_only",
        "target_environment",
        "training_execution_allowed_by_b96tr",
        "optional_debug_checkpoint_created",
        "training_cases",
        "validation_cases",
        "bounded_training_controls",
        "epoch_records",
        "metric_availability_flags",
        "missing_metric_reasons",
        "closed_claims",
    )
    for key in required:
        if key not in history:
            raise ValueError(f"missing history key: {key}")
    if history["schema_version"] != HISTORY_SCHEMA:
        raise ValueError("unexpected history schema")
    if history["artifact_policy"] != EXECUTION_POLICY:
        raise ValueError("unexpected history policy")
    if history["source_approval_commit"] != SOURCE_APPROVAL_COMMIT:
        raise ValueError("unexpected source approval commit")
    if history["result_language_scope"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("unexpected history language scope")
    if history["paper_artifact_usage"] != "none":
        raise ValueError("paper artifact usage must be none")
    if history["paper_comparison_scope"] != "closed":
        raise ValueError("paper comparison must be closed")
    if history["paper_reproduction_scope"] != "closed":
        raise ValueError("paper reproduction must be closed")
    if history["repository_internal_only"] is not True:
        raise ValueError("history must remain repository internal")
    if history["training_execution_allowed_by_b96tr"] is not True:
        raise ValueError("training execution gate must be B96TR-approved")
    if history["optional_debug_checkpoint_created"] is not False:
        raise ValueError("optional checkpoint must not be created")
    metadata = _approval_metadata()
    if history["training_cases"] != metadata["future_training_cases"]:
        raise ValueError("training cases drifted")
    if history["validation_cases"] != metadata["future_validation_cases"]:
        raise ValueError("validation cases drifted")
    records = history["epoch_records"]
    if not isinstance(records, list) or not 1 <= len(records) <= 10:
        raise ValueError("epoch_records length must be in [1, 10]")
    record_keys = set(CSV_HEADER[:-1])
    for expected_epoch, record in enumerate(records, start=1):
        if set(record) != record_keys:
            raise ValueError("epoch record keys drifted")
        if record["epoch"] != expected_epoch:
            raise ValueError("epoch sequence drifted")
        for field in ("train_loss", "validation_loss", "train_accuracy", "validation_accuracy"):
            _require_finite_number(record[field], field)
        for field in record_keys - {"epoch", "train_loss", "validation_loss", "train_accuracy", "validation_accuracy"}:
            value = record[field]
            if value is not None:
                _require_finite_number(value, field)
    flags = history["metric_availability_flags"]
    for key in (
        "loss_curve_available",
        "accuracy_curve_available",
        "positive_class_metrics_available",
        "balanced_accuracy_available",
        "per_sample_export_created",
    ):
        if key not in flags or not isinstance(flags[key], bool):
            raise ValueError("metric availability flags drifted")
    if flags["per_sample_export_created"] is not False:
        raise ValueError("per-sample export must not be created")
    if history["closed_claims"] != CLOSED_CLAIMS:
        raise ValueError("closed claims drifted")


def validate_controlled_bounded_retraining_curve_summary_artifact(summary: dict[str, Any]) -> None:
    """Validate the B97TRI summary artifact schema."""

    required = (
        "schema_version",
        "artifact_policy",
        "source_history_artifact_path",
        "source_approval_policy",
        "source_approval_commit",
        "retraining_scope",
        "result_language_scope",
        "repository_internal_only",
        "generated_artifact_paths",
        "final_epoch",
        "best_validation_loss",
        "best_validation_loss_epoch",
        "final_train_loss",
        "final_validation_loss",
        "best_validation_accuracy_if_available",
        "best_validation_accuracy_epoch_if_available",
        "final_train_accuracy_if_available",
        "final_validation_accuracy_if_available",
        "positive_metric_summary_if_available",
        "metric_availability_flags",
        "missing_metric_reasons",
        "optional_debug_checkpoint_created",
        "closed_claims",
    )
    for key in required:
        if key not in summary:
            raise ValueError(f"missing summary key: {key}")
    if summary["schema_version"] != SUMMARY_SCHEMA:
        raise ValueError("unexpected summary schema")
    if summary["artifact_policy"] != SUMMARY_POLICY:
        raise ValueError("unexpected summary policy")
    if summary["source_history_artifact_path"] != str(HISTORY_PATH):
        raise ValueError("unexpected history source path")
    if summary["generated_artifact_paths"] != [str(path) for path in ARTIFACT_PATHS]:
        raise ValueError("generated artifact path drift")
    if summary["optional_debug_checkpoint_created"] is not False:
        raise ValueError("optional checkpoint must not be created")
    if summary["closed_claims"] != CLOSED_CLAIMS:
        raise ValueError("closed claims drifted")
    for field in (
        "best_validation_loss",
        "final_train_loss",
        "final_validation_loss",
        "best_validation_accuracy_if_available",
        "final_train_accuracy_if_available",
        "final_validation_accuracy_if_available",
    ):
        if summary[field] is not None:
            _require_finite_number(summary[field], field)


def _validate_csv_file(records: list[dict[str, Any]]) -> None:
    with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        rows = list(reader)
    if not rows or tuple(rows[0]) != CSV_HEADER:
        raise ValueError("CSV header drifted")
    if len(rows) != len(records) + 1:
        raise ValueError("CSV row count drifted")
    if not CSV_PATH.read_text(encoding="utf-8").endswith("\n"):
        raise ValueError("CSV must end with newline")


def _validate_svg(path: Path, title: str) -> None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("<svg "):
        raise ValueError("SVG must start with svg root")
    if title not in text:
        raise ValueError("SVG title missing")
    if "repository-internal descriptive-only / no-claim" not in text:
        raise ValueError("SVG footer missing")
    if not text.endswith("\n"):
        raise ValueError("SVG must end with newline")


def _validate_report() -> None:
    text = REPORT_PATH.read_text(encoding="utf-8")
    required = (
        "# Controlled bounded retraining curve diagnostic report draft",
        "## Scope",
        "## Controlled approval input",
        "## Bounded retraining execution",
        "## Generated artifacts",
        "## Training and validation curves",
        "## Metric availability",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
        "Audit-075TRI",
        "No d=7 training was run.",
        "No paper comparison was opened.",
        "Paper reproduction remains closed.",
    )
    for item in required:
        if item not in text:
            raise ValueError(f"report missing required text: {item}")
    if "|" in text:
        raise ValueError("report must not include Markdown tables")


def validate_controlled_bounded_retraining_curve_generated_files() -> None:
    """Validate all B97TRI files on disk."""

    if OPTIONAL_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must not exist")
    for path in ARTIFACT_PATHS:
        if not path.is_file():
            raise FileNotFoundError(str(path))
    history = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    validate_controlled_bounded_retraining_curve_history_artifact(history)
    validate_controlled_bounded_retraining_curve_summary_artifact(summary)
    _validate_csv_file(history["epoch_records"])
    _validate_svg(LOSS_SVG_PATH, "Bounded retraining loss curve")
    _validate_svg(ACCURACY_SVG_PATH, "Bounded retraining accuracy curve")
    _validate_svg(POSITIVE_SVG_PATH, "Bounded retraining positive metrics curve")
    _validate_report()
    artifact_count = sum(1 for path in Path("artifacts").rglob("*") if path.is_file())
    if artifact_count != 53:
        raise ValueError("artifact inventory count must be 53 after B97TRI")


def main() -> int:
    write_controlled_bounded_retraining_curve_plotting_artifacts()
    print("controlled bounded retraining curve plotting execution written")
    return 0


__all__ = [
    "get_controlled_bounded_retraining_curve_execution_policy",
    "run_controlled_bounded_retraining_curve_plotting_execution",
    "write_controlled_bounded_retraining_curve_plotting_artifacts",
    "validate_controlled_bounded_retraining_curve_history_artifact",
    "validate_controlled_bounded_retraining_curve_summary_artifact",
    "validate_controlled_bounded_retraining_curve_generated_files",
]


if __name__ == "__main__":
    raise SystemExit(main())
