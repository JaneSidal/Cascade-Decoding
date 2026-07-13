"""Smoke for compact LER plotting."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.evaluation.ler_plot import (  # noqa: E402
    LER_TABLE,
    LER_VS_D_PDF,
    LER_VS_D_PNG,
    LER_VS_D_TABLE,
    LER_VS_P_PDF,
    LER_VS_P_PNG,
    LER_VS_P_TABLE,
    MANIFEST_PATH,
    REPORT_PATH,
    RUNTIME_TABLE,
    RUNTIME_UNAVAILABLE,
    load_failure_rate_rows,
    run_ler_plot,
    validate_ler_plot_artifact,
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
    if not load_failure_rate_rows():
        print("evaluate smoke ok")
        return

    artifact = run_ler_plot()
    validate_ler_plot_artifact(artifact)

    assert artifact["schema_version"] == "ler_plot_v0"
    assert artifact["tables"][0] == str(LER_TABLE)
    assert (REPO_ROOT / LER_TABLE).is_file()
    assert (REPO_ROOT / LER_VS_P_TABLE).is_file()
    assert (REPO_ROOT / LER_VS_D_TABLE).is_file()
    assert (REPO_ROOT / RUNTIME_TABLE).is_file()
    assert (REPO_ROOT / REPORT_PATH).is_file()
    assert (REPO_ROOT / MANIFEST_PATH).is_file()
    assert (REPO_ROOT / RUNTIME_UNAVAILABLE).is_file()

    p_rows = _read_csv(LER_VS_P_TABLE)
    d_rows = _read_csv(LER_VS_D_TABLE)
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

    _assert_png(LER_VS_P_PNG)
    _assert_png(LER_VS_D_PNG)
    _assert_pdf(LER_VS_P_PDF)
    _assert_pdf(LER_VS_D_PDF)
    for plot_path in (LER_VS_P_PNG, LER_VS_P_PDF, LER_VS_D_PNG, LER_VS_D_PDF):
        labels = json.loads(
            (REPO_ROOT / plot_path.with_suffix(plot_path.suffix + ".labels.json"))
            .read_text(encoding="utf-8")
        )
        assert labels["x_axis_is_epoch"] is False
        assert labels["logical_error_rate_label_used"] is False
        assert labels["y_axis"] == "Bounded observable-prediction failure rate"

    report_text = (REPO_ROOT / REPORT_PATH).read_text(encoding="utf-8")
    assert "Bounded observable-prediction failure rate" in report_text
    assert "Logical error rate" not in report_text
    assert "No paper-level claim" in report_text

    marker = json.loads((REPO_ROOT / RUNTIME_UNAVAILABLE).read_text(encoding="utf-8"))
    assert marker["status"] == "UNAVAILABLE"
    assert "same_run_bounded_failure_rate" in marker["reason"]

    manifest = json.loads((REPO_ROOT / MANIFEST_PATH).read_text(encoding="utf-8"))
    assert manifest["claim_flags"]["paper_level_claim"] is False
    assert manifest["claim_flags"]["benchmark_claim"] is False
    assert manifest["claim_flags"]["baseline_comparison_claim"] is False
    assert manifest["claim_flags"]["general_ler_claim"] is False
    assert manifest["core_source_preserved"]
    print("evaluate smoke ok")


if __name__ == "__main__":
    main()
