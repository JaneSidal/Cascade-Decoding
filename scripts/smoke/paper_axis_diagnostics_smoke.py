"""Smoke for paper-axis bounded failure-rate diagnostics."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.evaluation.paper_axis_diagnostics import (  # noqa: E402
    DISTANCE_TABLE,
    FIG1_PDF,
    FIG1_PNG,
    FIG2_PDF,
    FIG2_PNG,
    FIG3_UNAVAILABLE,
    MANIFEST_PATH,
    P_SWEEP_TABLE,
    REPORT_PATH,
    RUNTIME_TABLE,
    run_paper_axis_diagnostics,
    validate_paper_axis_artifact,
)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with (REPO_ROOT / path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _assert_png(path: Path) -> None:
    data = (REPO_ROOT / path).read_bytes()
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(data) > 100


def _assert_pdf(path: Path) -> None:
    data = (REPO_ROOT / path).read_bytes()
    assert data.startswith(b"%PDF")
    assert len(data) > 100


def main() -> None:
    artifact = run_paper_axis_diagnostics()
    validate_paper_axis_artifact(artifact)

    assert (REPO_ROOT / P_SWEEP_TABLE).is_file()
    assert (REPO_ROOT / DISTANCE_TABLE).is_file()
    assert (REPO_ROOT / RUNTIME_TABLE).is_file()
    assert (REPO_ROOT / REPORT_PATH).is_file()
    assert (REPO_ROOT / MANIFEST_PATH).is_file()
    assert (REPO_ROOT / FIG3_UNAVAILABLE).is_file()

    p_rows = _read_csv(P_SWEEP_TABLE)
    d_rows = _read_csv(DISTANCE_TABLE)
    runtime_rows = _read_csv(RUNTIME_TABLE)
    assert p_rows
    assert d_rows
    assert "epoch" not in p_rows[0]
    assert "epoch" not in d_rows[0]
    assert all(
        row["y_axis_label"] == "Bounded observable-prediction failure rate"
        for row in p_rows
    )
    assert all(
        row["y_axis_label"] == "Bounded observable-prediction failure rate"
        for row in d_rows
    )
    assert runtime_rows
    assert all(
        row["pairing_status"] == "UNAVAILABLE_NO_SAME_RUN_FAILURE_RATE"
        for row in runtime_rows
    )

    _assert_png(FIG1_PNG)
    _assert_png(FIG2_PNG)
    _assert_pdf(FIG1_PDF)
    _assert_pdf(FIG2_PDF)
    for figure_path in (FIG1_PNG, FIG1_PDF, FIG2_PNG, FIG2_PDF):
        labels = json.loads(
            (REPO_ROOT / figure_path.with_suffix(figure_path.suffix + ".labels.json"))
            .read_text(encoding="utf-8")
        )
        assert labels["x_axis_is_epoch"] is False
        assert labels["logical_error_rate_label_used"] is False
        assert labels["y_axis"] == "Bounded observable-prediction failure rate"

    report_text = (REPO_ROOT / REPORT_PATH).read_text(encoding="utf-8")
    assert "Bounded observable-prediction failure rate" in report_text
    assert "Logical error rate" not in report_text
    assert "No paper-level claim" in report_text

    marker = json.loads((REPO_ROOT / FIG3_UNAVAILABLE).read_text(encoding="utf-8"))
    assert marker["status"] == "UNAVAILABLE"
    assert "same_run_bounded_failure_rate" in marker["reason"]

    manifest = json.loads((REPO_ROOT / MANIFEST_PATH).read_text(encoding="utf-8"))
    assert manifest["claim_flags"]["paper_level_claim"] is False
    assert manifest["claim_flags"]["benchmark_claim"] is False
    assert manifest["claim_flags"]["baseline_comparison_claim"] is False
    assert manifest["claim_flags"]["general_ler_claim"] is False
    assert manifest["core_source_preserved"]
    print("paper axis diagnostics smoke ok")


if __name__ == "__main__":
    main()
