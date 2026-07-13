"""Smoke for B178 GPT training/model/LER analysis bundle packaging."""

from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZipFile

from cascade_decoding.evaluation.legacy import gpt_training_model_ler_analysis_bundle as b178


def main() -> None:
    root = Path.cwd()
    manifest = b178.build_gpt_training_model_ler_analysis_bundle()
    b178.validate_gpt_training_model_ler_analysis_bundle(manifest)

    bundle_path = root / b178.BUNDLE_PATH
    manifest_path = root / b178.MANIFEST_PATH
    readme_path = root / b178.README_PATH
    prompt_path = root / b178.PROMPT_PATH
    checkpoint_manifest_path = root / b178.CHECKPOINT_MANIFEST_PATH

    assert bundle_path.is_file()
    assert manifest_path.is_file()
    assert readme_path.is_file()
    assert prompt_path.is_file()
    assert checkpoint_manifest_path.is_file()

    persisted_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert persisted_manifest["gate"] == "B178PSXTR"
    assert persisted_manifest["paper_level_claim"] is False
    assert persisted_manifest["benchmark_claim"] is False
    assert persisted_manifest["baseline_comparison_claim"] is False
    assert persisted_manifest["general_ler_claim"] is False
    assert isinstance(persisted_manifest["missing_expected_files"], list)

    checkpoint_manifest = json.loads(checkpoint_manifest_path.read_text(encoding="utf-8"))
    assert checkpoint_manifest["checkpoint_binaries_included_in_main_bundle"] is False
    assert checkpoint_manifest["checkpoint_count"] > 0
    for row in checkpoint_manifest["checkpoints"]:
        assert row["exists"] is True
        assert row["size_bytes"] > 0
        assert len(row["sha256"]) == 64

    with ZipFile(bundle_path) as archive:
        names = set(archive.namelist())
        assert "src/cascade_decoding/models/torch_cascade.py" in names
        assert "src/cascade_decoding/evaluation/legacy/loss_ler_trend_training_diagnostic.py" in names
        assert "artifacts/training_diagnostics/loss_ler_trend_training_metrics.json" in names
        assert "artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler.json" in names
        assert "artifacts/plots/loss_ler_trend_ler_curve.png" in names
        assert "artifacts/plots/loss_ler_trend_loss_curve.png" in names
        assert "artifacts/reports/loss_ler_trend_training_diagnostic_report.md" in names
        assert b178.CHECKPOINT_MANIFEST_PATH.as_posix() in names
        assert b178.README_PATH.as_posix() in names
        assert b178.PROMPT_PATH.as_posix() in names
        assert not any("__pycache__" in name or name.endswith(".pyc") for name in names)
        assert not any(name.endswith(".pt") for name in names)
        assert "CASCADE_DECODING_MD_SOURCE.zip" not in names

    print("gpt training model ler analysis bundle smoke ok")


if __name__ == "__main__":
    main()
