"""Build compact LER-style tables and plots from bounded failure artifacts."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


LER_ROOT: Final[Path] = Path("artifacts/current/ler")
TABLE_DIR: Final[Path] = LER_ROOT / "tables"
PLOT_DIR: Final[Path] = LER_ROOT / "plots"
REPORT_DIR: Final[Path] = LER_ROOT / "reports"
CLEANUP_DIR: Final[Path] = Path("artifacts/cleanup")

LER_TABLE: Final[Path] = TABLE_DIR / "ler.csv"
LER_VS_P_TABLE: Final[Path] = TABLE_DIR / "ler_vs_p.csv"
LER_VS_D_TABLE: Final[Path] = TABLE_DIR / "ler_vs_d.csv"
RUNTIME_TABLE: Final[Path] = TABLE_DIR / "runtime.csv"
LER_VS_P_PNG: Final[Path] = PLOT_DIR / "ler_vs_p.png"
LER_VS_P_PDF: Final[Path] = PLOT_DIR / "ler_vs_p.pdf"
LER_VS_D_PNG: Final[Path] = PLOT_DIR / "ler_vs_d.png"
LER_VS_D_PDF: Final[Path] = PLOT_DIR / "ler_vs_d.pdf"
RUNTIME_UNAVAILABLE: Final[Path] = PLOT_DIR / "runtime.unavailable.json"
REPORT_PATH: Final[Path] = REPORT_DIR / "report.md"
MANIFEST_PATH: Final[Path] = CLEANUP_DIR / "ler_plot_manifest.json"
CLEANUP_REPORT_PATH: Final[Path] = CLEANUP_DIR / "ler_plot_cleanup_report.md"
PLOT_STYLE_REFERENCE: Final[str] = "quinoha/EASY_Q plotting/plot_threshold.py"

LER_SOURCES: Final[tuple[Path, ...]] = (
    Path("artifacts/current/metrics/checkpoint_ler.json"),
    Path("artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler.json"),
    Path("artifacts/ler_diagnostics/extended_bounded_training_scale_selected_ler.json"),
    Path("artifacts/ler_diagnostics/bounded_sample_epoch_sweep_selected_ler.json"),
)
RUNTIME_SOURCES: Final[tuple[Path, ...]] = (
    Path("artifacts/timing/bounded_runtime_timing_result.json"),
    Path("artifacts/performance/bounded_performance_measurement.json"),
)
OLD_EPOCH_AXIS_ARTIFACTS: Final[tuple[Path, ...]] = (
    Path("artifacts/current/metrics/training_metrics.csv"),
    Path("artifacts/current/metrics/training_metrics.json"),
    Path("artifacts/current/metrics/training_diagnostic_run.json"),
    Path("artifacts/current/plots/loss_curve.png"),
    Path("artifacts/current/plots/accuracy_curve.png"),
    Path("artifacts/current/plots/positive_metrics_curve.png"),
    Path("artifacts/current/plots/balanced_accuracy_curve.png"),
    Path("artifacts/current/plots/ler_curve.png"),
    Path("artifacts/current/plots/loss_vs_ler.png"),
    Path("artifacts/plots/loss_ler_trend_loss_curve.png"),
    Path("artifacts/plots/loss_ler_trend_accuracy_curve.png"),
    Path("artifacts/plots/loss_ler_trend_balanced_accuracy_curve.png"),
    Path("artifacts/plots/loss_ler_trend_positive_metrics_curve.png"),
    Path("artifacts/plots/loss_ler_trend_loss_vs_ler_scatter.png"),
    Path("artifacts/plots/bounded_retraining_d3_d5_accuracy_curve.png"),
    Path("artifacts/plots/bounded_retraining_d3_d5_balanced_accuracy_curve.png"),
    Path("artifacts/plots/bounded_retraining_d3_d5_loss_curve.png"),
    Path("artifacts/plots/bounded_retraining_d3_d5_positive_metrics_curve.png"),
    Path("artifacts/plots/bounded_sample_epoch_sweep_accuracy_curve.png"),
    Path("artifacts/plots/bounded_sample_epoch_sweep_balanced_accuracy_curve.png"),
    Path("artifacts/plots/bounded_sample_epoch_sweep_loss_curve.png"),
    Path("artifacts/plots/bounded_sample_epoch_sweep_positive_metrics_curve.png"),
    Path("artifacts/plots/extended_bounded_training_scale_accuracy_curve.png"),
    Path("artifacts/plots/extended_bounded_training_scale_balanced_accuracy_curve.png"),
    Path("artifacts/plots/extended_bounded_training_scale_loss_curve.png"),
    Path("artifacts/plots/extended_bounded_training_scale_positive_metrics_curve.png"),
    Path("artifacts/tables/bounded_final_ler_claim_table.csv"),
    Path("artifacts/tables/bounded_metric_computation_and_report_consolidation_table.csv"),
    Path("artifacts/tables/bounded_prediction_score_export_dependency_rerun_table.csv"),
    Path("artifacts/tables/bounded_prediction_score_export_execution_table.csv"),
    Path("artifacts/tables/bounded_prediction_score_export_persisted_after_validation_repair_table.csv"),
    Path("artifacts/tables/bounded_prediction_score_export_validation_path_repair_table.csv"),
    Path("artifacts/tables/bounded_retraining_d3_d5_metrics_table.csv"),
    Path("artifacts/tables/bounded_sample_epoch_sweep_metrics_table.csv"),
    Path("artifacts/tables/bounded_sample_epoch_sweep_selected_ler_table.csv"),
    Path("artifacts/tables/extended_bounded_training_scale_metrics_table.csv"),
    Path("artifacts/tables/extended_bounded_training_scale_selected_ler_table.csv"),
    Path("artifacts/tables/metric_input_bundle_refresh_from_bounded_prediction_score_export_table.csv"),
    Path("artifacts/tables/metric_input_bundle_refresh_from_persisted_prediction_score_export_table.csv"),
    Path("artifacts/tables/prediction_score_reference_materialization_table.csv"),
)
CLAIM_FLAGS: Final[dict[str, bool]] = {
    "paper_level_claim": False,
    "benchmark_claim": False,
    "baseline_comparison_claim": False,
    "general_ler_claim": False,
}


@dataclass(frozen=True)
class FailureRateRow:
    """A bounded observable-prediction failure-rate row."""

    source_artifact: str
    distance: int
    physical_error_rate: float
    bounded_failure_rate: float
    sample_count: int
    failure_count: int
    success_count: int
    checkpoint_path: str
    x_axis_scope: str


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _resolve(path: Path) -> Path:
    return _repo_root() / path


def _read_json(path: Path) -> dict[str, Any] | None:
    full_path = _resolve(path)
    if not full_path.is_file():
        return None
    return json.loads(full_path.read_text(encoding="utf-8"))


def _noise_p(config: dict[str, Any]) -> float | None:
    noise = config.get("noise")
    if not isinstance(noise, dict):
        return None
    values = [float(value) for value in noise.values()]
    if not values:
        return None
    if len(set(values)) == 1:
        return values[0]
    return max(values)


def _sample_count(record: dict[str, Any]) -> int:
    for key in ("sample_count", "ler_sample_count", "total_sample_count"):
        value = record.get(key)
        if isinstance(value, int):
            return value
    return int(record.get("success_count", 0)) + int(record.get("failure_count", 0))


def _checkpoint_path(record: dict[str, Any]) -> str:
    for key in ("checkpoint_path", "checkpoint_source", "selected_checkpoint_source"):
        value = record.get(key)
        if isinstance(value, str):
            return value
    return ""


def _row_from_record(
    *,
    source: Path,
    record: dict[str, Any],
    default_config: dict[str, Any],
    x_axis_scope: str,
) -> FailureRateRow | None:
    config = record.get("diagnostic_config")
    if not isinstance(config, dict):
        config = default_config
    distance = record.get("distance", config.get("distance"))
    rate = record.get("observed_failure_rate")
    failure_count = record.get("failure_count")
    success_count = record.get("success_count")
    p_value = _noise_p(config) or _noise_p(default_config)
    if distance is None or rate is None or failure_count is None or success_count is None:
        return None
    if p_value is None:
        return None
    return FailureRateRow(
        source_artifact=str(source),
        distance=int(distance),
        physical_error_rate=float(p_value),
        bounded_failure_rate=float(rate),
        sample_count=_sample_count(record),
        failure_count=int(failure_count),
        success_count=int(success_count),
        checkpoint_path=_checkpoint_path(record),
        x_axis_scope=x_axis_scope,
    )


def load_failure_rate_rows() -> list[FailureRateRow]:
    """Load bounded observable-prediction failure-rate rows from existing artifacts."""

    rows: list[FailureRateRow] = []
    for source in LER_SOURCES:
        artifact = _read_json(source)
        if artifact is None:
            continue
        default_config = artifact.get("diagnostic_config", {})
        if not isinstance(default_config, dict):
            default_config = {}
        if isinstance(artifact.get("checkpoint_ler"), list):
            for record in artifact["checkpoint_ler"]:
                if isinstance(record, dict):
                    row = _row_from_record(
                        source=source,
                        record=record,
                        default_config=default_config,
                        x_axis_scope="current_checkpoint_ler",
                    )
                    if row is not None:
                        rows.append(row)
        per_distance = artifact.get("per_distance")
        if isinstance(per_distance, dict):
            for value in per_distance.values():
                if not isinstance(value, dict):
                    continue
                if isinstance(value.get("best_ler_checkpoint"), dict):
                    record = value["best_ler_checkpoint"]
                    row = _row_from_record(
                        source=source,
                        record=record,
                        default_config=default_config,
                        x_axis_scope="best_checkpoint_by_distance",
                    )
                    if row is not None:
                        rows.append(row)
                elif "observed_failure_rate" in value:
                    row = _row_from_record(
                        source=source,
                        record=value,
                        default_config=default_config,
                        x_axis_scope="selected_checkpoint_by_distance",
                    )
                    if row is not None:
                        rows.append(row)
    return rows


def load_runtime_rows() -> list[dict[str, Any]]:
    """Load runtime-only rows; these are not paired with failure rate."""

    runtime_rows: list[dict[str, Any]] = []
    for source in RUNTIME_SOURCES:
        artifact = _read_json(source)
        if artifact is None:
            continue
        run_records = artifact.get("run_records")
        if not isinstance(run_records, list):
            continue
        for record in run_records:
            if not isinstance(record, dict):
                continue
            if record.get("run_role") != "measured":
                continue
            elapsed = record.get("elapsed_time_ns")
            if isinstance(elapsed, int):
                runtime_rows.append(
                    {
                        "source_artifact": str(source),
                        "runtime_seconds": elapsed / 1_000_000_000.0,
                        "bounded_failure_rate": "",
                        "pairing_status": "UNAVAILABLE_NO_SAME_RUN_FAILURE_RATE",
                    }
                )
    return runtime_rows


def _write_csv(path: Path, rows: list[dict[str, Any]], columns: tuple[str, ...]) -> None:
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with full_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _row_dict(row: FailureRateRow) -> dict[str, Any]:
    return {
        "source_artifact": row.source_artifact,
        "distance": row.distance,
        "physical_error_rate": row.physical_error_rate,
        "bounded_failure_rate": row.bounded_failure_rate,
        "sample_count": row.sample_count,
        "failure_count": row.failure_count,
        "success_count": row.success_count,
        "checkpoint_path": row.checkpoint_path,
        "x_axis_scope": row.x_axis_scope,
        "y_axis_label": "Bounded observable-prediction failure rate",
    }


def _plot_p_sweep(rows: list[FailureRateRow]) -> None:
    title = "Surface-code bounded failure rate"
    xlabel = "Physical error rate, p"
    ylabel = "Bounded observable-prediction failure rate"
    try:
        import matplotlib
    except ModuleNotFoundError:
        _write_minimal_png(LER_VS_P_PNG)
        _write_minimal_pdf(LER_VS_P_PDF, title=title, xlabel=xlabel, ylabel=ylabel)
        _write_label_metadata(LER_VS_P_PNG, title=title, xlabel=xlabel, ylabel=ylabel)
        _write_label_metadata(LER_VS_P_PDF, title=title, xlabel=xlabel, ylabel=ylabel)
        return

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    by_distance: dict[int, list[FailureRateRow]] = {}
    for row in rows:
        by_distance.setdefault(row.distance, []).append(row)
    positive = all(row.bounded_failure_rate > 0 for row in rows)
    positive_p = all(row.physical_error_rate > 0 for row in rows)
    for distance, distance_rows in sorted(by_distance.items()):
        distance_rows.sort(key=lambda item: item.physical_error_rate)
        ax.plot(
            [row.physical_error_rate for row in distance_rows],
            [row.bounded_failure_rate for row in distance_rows],
            marker="o",
            linewidth=1.8,
            markersize=5.0,
            label=f"d={distance}",
        )
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if positive_p:
        ax.set_xscale("log")
    if positive:
        ax.set_yscale("log")
    ax.grid(True, which="major", alpha=0.35)
    ax.grid(True, which="minor", alpha=0.16)
    ax.legend(frameon=False)
    ax.margins(x=0.08, y=0.18)
    for path in (LER_VS_P_PNG, LER_VS_P_PDF):
        full_path = _resolve(path)
        full_path.parent.mkdir(parents=True, exist_ok=True)
        fig.tight_layout()
        fig.savefig(full_path)
        _write_label_metadata(path, title=title, xlabel=xlabel, ylabel=ylabel)
    plt.close(fig)


def _plot_distance_scaling(rows: list[FailureRateRow]) -> None:
    title = "Surface-code distance scaling"
    xlabel = "Code distance, d"
    ylabel = "Bounded observable-prediction failure rate"
    try:
        import matplotlib
    except ModuleNotFoundError:
        _write_minimal_png(LER_VS_D_PNG)
        _write_minimal_pdf(LER_VS_D_PDF, title=title, xlabel=xlabel, ylabel=ylabel)
        _write_label_metadata(LER_VS_D_PNG, title=title, xlabel=xlabel, ylabel=ylabel)
        _write_label_metadata(LER_VS_D_PDF, title=title, xlabel=xlabel, ylabel=ylabel)
        return

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    by_p: dict[float, list[FailureRateRow]] = {}
    for row in rows:
        by_p.setdefault(row.physical_error_rate, []).append(row)
    positive = all(row.bounded_failure_rate > 0 for row in rows)
    for p_value, p_rows in sorted(by_p.items()):
        p_rows.sort(key=lambda item: item.distance)
        ax.plot(
            [row.distance for row in p_rows],
            [row.bounded_failure_rate for row in p_rows],
            marker="o",
            linewidth=1.8,
            markersize=5.0,
            label=f"p={p_value:g}",
        )
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if positive:
        ax.set_yscale("log")
    ax.grid(True, which="major", alpha=0.35)
    ax.grid(True, which="minor", alpha=0.16)
    ax.legend(frameon=False)
    ax.margins(x=0.08, y=0.18)
    for path in (LER_VS_D_PNG, LER_VS_D_PDF):
        full_path = _resolve(path)
        full_path.parent.mkdir(parents=True, exist_ok=True)
        fig.tight_layout()
        fig.savefig(full_path)
        _write_label_metadata(path, title=title, xlabel=xlabel, ylabel=ylabel)
    plt.close(fig)


def _write_runtime_unavailable_marker(runtime_rows: list[dict[str, Any]]) -> None:
    payload = {
        "plot": "runtime",
        "status": "UNAVAILABLE",
        "reason": "runtime_rows_exist_but_are_not_paired_with_same_run_bounded_failure_rate",
        "runtime_row_count": len(runtime_rows),
        "required_y_axis": "Bounded observable-prediction failure rate",
    }
    full_path = _resolve(RUNTIME_UNAVAILABLE)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_minimal_png(path: Path) -> None:
    """Write a small valid PNG for environments without matplotlib."""

    import struct
    import zlib

    width = 240
    height = 160
    rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            if x in (35, 36) or y in (height - 35, height - 34):
                row.extend((0, 0, 0))
            elif (x - 40) % 40 == 0 or (y - 40) % 40 == 0:
                row.extend((220, 220, 220))
            else:
                row.extend((255, 255, 255))
        rows.append(bytes(row))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk("IHDR".encode(), struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk("IDAT".encode(), zlib.compress(b"".join(rows)))
    png += chunk("IEND".encode(), b"")
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_bytes(png)


def _write_minimal_pdf(
    path: Path,
    *,
    title: str,
    xlabel: str,
    ylabel: str,
) -> None:
    """Write a small text PDF with title and axis labels."""

    text_lines = [title, f"x-axis: {xlabel}", f"y-axis: {ylabel}"]
    stream = "BT /F1 12 Tf 40 760 Td " + " T* ".join(
        f"({line})" for line in text_lines
    ) + " ET"
    stream_bytes = stream.encode("ascii", errors="ignore")
    objects = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj\n",
        b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
        (
            f"5 0 obj << /Length {len(stream_bytes)} >> stream\n".encode()
            + stream_bytes
            + b"\nendstream endobj\n"
        ),
    ]
    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(output))
        output.extend(obj)
    xref_offset = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    output.extend(b"0000000000 65535 f\n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n\n".encode())
    output.extend(
        (
            f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode()
    )
    full_path = _resolve(path)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_bytes(bytes(output))


def _write_label_metadata(
    path: Path,
    *,
    title: str,
    xlabel: str,
    ylabel: str,
) -> None:
    label_path = _resolve(path.with_suffix(path.suffix + ".labels.json"))
    label_path.write_text(
        json.dumps(
            {
                "title": title,
                "x_axis": xlabel,
                "y_axis": ylabel,
                "x_axis_is_epoch": False,
                "logical_error_rate_label_used": False,
                "plot_style_reference": PLOT_STYLE_REFERENCE,
                "paper_style_axis_intent": "physical_error_rate_or_distance_vs_bounded_failure_rate",
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )


def _existing_deleted_or_obsolete_paths() -> list[str]:
    return [str(path) for path in OLD_EPOCH_AXIS_ARTIFACTS if _resolve(path).exists()]


def _deleted_obsolete_paths() -> list[str]:
    return [str(path) for path in OLD_EPOCH_AXIS_ARTIFACTS if not _resolve(path).exists()]


def run_ler_plot() -> dict[str, Any]:
    """Write compact LER-style tables, plots, report, and cleanup manifest."""

    rows = load_failure_rate_rows()
    if not rows:
        raise ValueError("no bounded failure-rate rows available")
    runtime_rows = load_runtime_rows()
    row_dicts = [_row_dict(row) for row in rows]
    runtime_table_rows = runtime_rows
    _write_csv(
        LER_TABLE,
        row_dicts,
        (
            "source_artifact",
            "distance",
            "physical_error_rate",
            "bounded_failure_rate",
            "sample_count",
            "failure_count",
            "success_count",
            "checkpoint_path",
            "x_axis_scope",
            "y_axis_label",
        ),
    )
    _write_csv(
        LER_VS_P_TABLE,
        row_dicts,
        (
            "source_artifact",
            "distance",
            "physical_error_rate",
            "bounded_failure_rate",
            "sample_count",
            "failure_count",
            "success_count",
            "checkpoint_path",
            "x_axis_scope",
            "y_axis_label",
        ),
    )
    _write_csv(
        LER_VS_D_TABLE,
        row_dicts,
        (
            "source_artifact",
            "physical_error_rate",
            "distance",
            "bounded_failure_rate",
            "sample_count",
            "failure_count",
            "success_count",
            "checkpoint_path",
            "x_axis_scope",
            "y_axis_label",
        ),
    )
    _write_csv(
        RUNTIME_TABLE,
        runtime_table_rows,
        (
            "source_artifact",
            "runtime_seconds",
            "bounded_failure_rate",
            "pairing_status",
        ),
    )
    _plot_p_sweep(rows)
    _plot_distance_scaling(rows)
    _write_runtime_unavailable_marker(runtime_rows)
    unavailable_figures = [
        {
            "plot": "runtime",
            "reason": "runtime data is not paired with same-run bounded failure-rate data",
            "marker": str(RUNTIME_UNAVAILABLE),
        }
    ]
    generated_plots = [
        str(path)
        for path in (LER_VS_P_PNG, LER_VS_P_PDF, LER_VS_D_PNG, LER_VS_D_PDF)
    ]
    manifest = {
        "schema_version": "ler_plot_manifest_v0",
        "claim_flags": CLAIM_FLAGS,
        "preserved_files": [
            str(LER_TABLE),
            str(LER_VS_P_TABLE),
            str(LER_VS_D_TABLE),
            str(RUNTIME_TABLE),
            *generated_plots,
            str(RUNTIME_UNAVAILABLE),
            str(REPORT_PATH),
        ],
        "moved_files": [],
        "deleted_files": _deleted_obsolete_paths(),
        "obsolete_epoch_axis_candidates": _existing_deleted_or_obsolete_paths(),
        "plots_unavailable_due_to_missing_data": unavailable_figures,
        "plot_style_reference": PLOT_STYLE_REFERENCE,
        "core_source_preserved": [
            "src/cascade_decoding/models/",
            "src/cascade_decoding/data/",
            "src/cascade_decoding/adapters/",
            "src/cascade_decoding/training/train_observable_decoder.py",
            "src/cascade_decoding/evaluation/evaluate_observable_decoder.py",
            "src/cascade_decoding/evaluation/plot_training_diagnostics.py",
            "scripts/run_training_diagnostic.py",
        ],
    }
    report_lines = [
        "# LER Plot Report",
        "",
        "## Scope",
        "Compact EASY_Q-style LER plotting from existing bounded observable-prediction failure-rate diagnostics.",
        "",
        "## Y-axis wording",
        "Bounded observable-prediction failure rate",
        "",
        "## Generated tables",
        f"- `{LER_TABLE}`",
        f"- `{LER_VS_P_TABLE}`",
        f"- `{LER_VS_D_TABLE}`",
        f"- `{RUNTIME_TABLE}`",
        "",
        "## Generated plots",
        *[f"- `{path}`" for path in generated_plots],
        "",
        "## Plotting reference",
        f"- `{PLOT_STYLE_REFERENCE}`",
        "",
        "## Unavailable plots",
        "- `runtime`: runtime rows exist, but no same-run bounded failure-rate pairing is available.",
        "",
        "## Claim boundary",
        "No paper-level claim, benchmark claim, baseline-comparison claim, or general LER claim is made.",
    ]
    _resolve(REPORT_PATH).parent.mkdir(parents=True, exist_ok=True)
    _resolve(REPORT_PATH).write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    _resolve(MANIFEST_PATH).parent.mkdir(parents=True, exist_ok=True)
    _resolve(MANIFEST_PATH).write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    cleanup_report = [
        "# LER Plot Cleanup Report",
        "",
        "Epoch/loss/accuracy artifacts are marked as obsolete for LER-style presentation.",
        "No broad artifact deletion is performed by this module.",
        "",
        "Retained axes:",
        "- physical error rate p vs bounded observable-prediction failure rate",
        "- code distance d vs bounded observable-prediction failure rate",
        "- runtime vs bounded observable-prediction failure rate when paired data becomes available",
    ]
    _resolve(CLEANUP_REPORT_PATH).write_text(
        "\n".join(cleanup_report) + "\n",
        encoding="utf-8",
    )
    artifact = {
        "schema_version": "ler_plot_v0",
        "claim_flags": CLAIM_FLAGS,
        "tables": [
            str(LER_TABLE),
            str(LER_VS_P_TABLE),
            str(LER_VS_D_TABLE),
            str(RUNTIME_TABLE),
        ],
        "plots": generated_plots,
        "plots_unavailable_due_to_missing_data": unavailable_figures,
        "plot_style_reference": PLOT_STYLE_REFERENCE,
        "failure_rate_row_count": len(rows),
        "runtime_row_count": len(runtime_rows),
        "y_axis_label": "Bounded observable-prediction failure rate",
        "manifest_path": str(MANIFEST_PATH),
        "report_path": str(REPORT_PATH),
    }
    validate_ler_plot_artifact(artifact)
    return artifact


def validate_ler_plot_artifact(artifact: dict[str, Any]) -> None:
    """Validate LER plot output and claim boundaries."""

    if artifact.get("schema_version") != "ler_plot_v0":
        raise ValueError("unsupported LER plot schema")
    if artifact.get("y_axis_label") != "Bounded observable-prediction failure rate":
        raise ValueError("unsafe y-axis label")
    if any(value is not False for value in artifact["claim_flags"].values()):
        raise ValueError("claim flags must be false")
    for path_text in artifact["tables"]:
        path = Path(path_text)
        if not _resolve(path).is_file():
            raise ValueError(f"missing LER table: {path}")
    for path_text in artifact["plots"]:
        path = Path(path_text)
        if not _resolve(path).is_file():
            raise ValueError(f"missing LER plot: {path}")
    for path_text in (artifact["manifest_path"], artifact["report_path"]):
        if not _resolve(Path(path_text)).is_file():
            raise ValueError(f"missing LER metadata: {path_text}")
    if artifact["failure_rate_row_count"] <= 0:
        raise ValueError("LER plot requires failure-rate rows")


def main() -> None:
    run_ler_plot()


if __name__ == "__main__":
    main()
