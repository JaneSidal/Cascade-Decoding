"""Smoke for B178 plot-only loss/LER trend regeneration."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from cascade_decoding.evaluation.legacy import loss_ler_trend_training_diagnostic as b177


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _claim_flags_false(artifact: dict[str, object]) -> bool:
    return all(
        artifact[key] is False
        for key in (
            "paper_level_claim",
            "benchmark_claim",
            "baseline_comparison_claim",
            "general_ler_claim",
        )
    )


def main() -> None:
    root = Path.cwd()
    training_json_path = root / b177.TRAINING_JSON_PATH
    ler_json_path = root / b177.LER_JSON_PATH
    checkpoint_paths = [root / path for path in b177.CHECKPOINT_PATHS.values()]
    plot_paths = [
        root / b177.LOSS_PLOT_PATH,
        root / b177.ACCURACY_PLOT_PATH,
        root / b177.POSITIVE_PLOT_PATH,
        root / b177.BALANCED_PLOT_PATH,
        root / b177.LER_PLOT_PATH,
        root / b177.LOSS_VS_LER_PLOT_PATH,
    ]

    before_training_hash = _sha256(training_json_path)
    before_ler_hash = _sha256(ler_json_path)
    before_checkpoint_hashes = {path: _sha256(path) for path in checkpoint_paths}

    summary = b177.regenerate_loss_ler_trend_plots_from_existing_artifacts()

    assert summary["training_rerun"] is False
    assert summary["ler_rerun"] is False
    assert summary["plots_regenerated"] == [str(path.relative_to(root)) for path in plot_paths]
    for path in plot_paths:
        assert path.is_file(), str(path)
        assert path.stat().st_size > 10_000, str(path)
    assert _sha256(training_json_path) == before_training_hash
    assert _sha256(ler_json_path) == before_ler_hash
    assert {path: _sha256(path) for path in checkpoint_paths} == before_checkpoint_hashes

    training = json.loads(training_json_path.read_text(encoding="utf-8"))
    ler = json.loads(ler_json_path.read_text(encoding="utf-8"))
    assert _claim_flags_false(training)
    assert _claim_flags_false(ler)

    matplotlib_available = b177._try_import_matplotlib() is not None
    print(
        "loss ler trend plot regeneration smoke ok; "
        f"matplotlib_available={matplotlib_available}"
    )


if __name__ == "__main__":
    main()
