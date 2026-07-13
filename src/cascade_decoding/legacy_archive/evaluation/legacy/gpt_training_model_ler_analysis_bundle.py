"""B178 GPT analysis bundle packaging for training/model/LER diagnostics."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any, Final
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


SCHEMA_VERSION: Final[str] = "gpt_training_model_ler_analysis_bundle_v0"
CHECKPOINT_SCHEMA_VERSION: Final[str] = "gpt_training_model_ler_checkpoint_manifest_v0"
GATE: Final[str] = "B178PSXTR"
CURRENT_HEAD: Final[str] = "4d2244356d8f85e09ea8e48535e658cbc5d61fb7"
CURRENT_HEAD_SUBJECT: Final[str] = "chore: add loss ler trend training diagnostic"
CLAIM_SCOPE: Final[str] = "analysis packaging only"

ANALYSIS_DIR: Final[Path] = Path("artifacts/analysis_bundles")
BUNDLE_PATH: Final[Path] = ANALYSIS_DIR / "gpt_training_model_ler_analysis_bundle.zip"
MANIFEST_PATH: Final[Path] = ANALYSIS_DIR / "gpt_training_model_ler_analysis_manifest.json"
README_PATH: Final[Path] = ANALYSIS_DIR / "gpt_training_model_ler_analysis_readme.md"
PROMPT_PATH: Final[Path] = ANALYSIS_DIR / "gpt_training_model_ler_analysis_prompt.md"
CHECKPOINT_MANIFEST_PATH: Final[Path] = ANALYSIS_DIR / "gpt_training_model_ler_checkpoint_manifest.json"

SOURCE_FILES: Final[tuple[str, ...]] = (
    "pyproject.toml",
    "README.md",
    "src/cascade_decoding/models/torch_cascade.py",
    "src/cascade_decoding/training/torch_bounded_controlled_training.py",
    "src/cascade_decoding/training/torch_step.py",
    "src/cascade_decoding/data/stim_generator.py",
    "src/cascade_decoding/data/stim_surface_adapter.py",
    "src/cascade_decoding/adapters/stim_supervised.py",
    "src/cascade_decoding/checkpoints/schema.py",
    "src/cascade_decoding/checkpoints/torch_io.py",
    "src/cascade_decoding/geometry/surface_code.py",
    "src/cascade_decoding/evaluation/bounded_ler_estimate.py",
    "src/cascade_decoding/evaluation/bounded_metric_computation_and_report_consolidation.py",
    "src/cascade_decoding/evaluation/prediction_target_pairing_readiness.py",
    "src/cascade_decoding/evaluation/legacy/bounded_retraining_diagnostic_curves.py",
    "src/cascade_decoding/evaluation/legacy/bounded_sample_epoch_sweep_ler_diagnostic.py",
    "src/cascade_decoding/evaluation/legacy/extended_bounded_training_scale_diagnostic.py",
    "src/cascade_decoding/evaluation/legacy/loss_ler_trend_training_diagnostic.py",
    "scripts/smoke/legacy/bounded_retraining_diagnostic_curves_smoke.py",
    "scripts/smoke/legacy/bounded_sample_epoch_sweep_ler_diagnostic_smoke.py",
    "scripts/smoke/legacy/extended_bounded_training_scale_diagnostic_smoke.py",
    "scripts/smoke/legacy/loss_ler_trend_training_diagnostic_smoke.py",
)

DIAGNOSTIC_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/training_diagnostics/bounded_retraining_d3_d5_metrics.json",
    "artifacts/tables/bounded_retraining_d3_d5_metrics_table.csv",
    "artifacts/plots/bounded_retraining_d3_d5_loss_curve.png",
    "artifacts/plots/bounded_retraining_d3_d5_accuracy_curve.png",
    "artifacts/plots/bounded_retraining_d3_d5_positive_metrics_curve.png",
    "artifacts/plots/bounded_retraining_d3_d5_balanced_accuracy_curve.png",
    "artifacts/reports/bounded_retraining_d3_d5_diagnostic_report.md",
    "artifacts/training_diagnostics/bounded_sample_epoch_sweep_metrics.json",
    "artifacts/tables/bounded_sample_epoch_sweep_metrics_table.csv",
    "artifacts/plots/bounded_sample_epoch_sweep_loss_curve.png",
    "artifacts/plots/bounded_sample_epoch_sweep_accuracy_curve.png",
    "artifacts/plots/bounded_sample_epoch_sweep_positive_metrics_curve.png",
    "artifacts/plots/bounded_sample_epoch_sweep_balanced_accuracy_curve.png",
    "artifacts/ler_diagnostics/bounded_sample_epoch_sweep_selected_ler.json",
    "artifacts/ler_diagnostics/bounded_sample_epoch_sweep_selected_ler_per_sample.jsonl",
    "artifacts/tables/bounded_sample_epoch_sweep_selected_ler_table.csv",
    "artifacts/reports/bounded_sample_epoch_sweep_ler_diagnostic_report.md",
    "artifacts/training_diagnostics/extended_bounded_training_scale_metrics.json",
    "artifacts/tables/extended_bounded_training_scale_metrics_table.csv",
    "artifacts/plots/extended_bounded_training_scale_loss_curve.png",
    "artifacts/plots/extended_bounded_training_scale_accuracy_curve.png",
    "artifacts/plots/extended_bounded_training_scale_positive_metrics_curve.png",
    "artifacts/plots/extended_bounded_training_scale_balanced_accuracy_curve.png",
    "artifacts/ler_diagnostics/extended_bounded_training_scale_selected_ler.json",
    "artifacts/ler_diagnostics/extended_bounded_training_scale_selected_ler_per_sample.jsonl",
    "artifacts/tables/extended_bounded_training_scale_selected_ler_table.csv",
    "artifacts/reports/extended_bounded_training_scale_diagnostic_report.md",
    "artifacts/training_diagnostics/loss_ler_trend_training_metrics.json",
    "artifacts/tables/loss_ler_trend_training_metrics_table.csv",
    "artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler.json",
    "artifacts/tables/loss_ler_trend_checkpoint_ler_table.csv",
    "artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler_per_sample.jsonl",
    "artifacts/plots/loss_ler_trend_loss_curve.png",
    "artifacts/plots/loss_ler_trend_accuracy_curve.png",
    "artifacts/plots/loss_ler_trend_positive_metrics_curve.png",
    "artifacts/plots/loss_ler_trend_balanced_accuracy_curve.png",
    "artifacts/plots/loss_ler_trend_ler_curve.png",
    "artifacts/plots/loss_ler_trend_loss_vs_ler_scatter.png",
    "artifacts/reports/loss_ler_trend_training_diagnostic_report.md",
)

HIGH_PRIORITY_ZIP_MEMBERS: Final[tuple[str, ...]] = (
    "src/cascade_decoding/models/torch_cascade.py",
    "src/cascade_decoding/data/stim_generator.py",
    "src/cascade_decoding/adapters/stim_supervised.py",
    "src/cascade_decoding/evaluation/legacy/loss_ler_trend_training_diagnostic.py",
    "artifacts/training_diagnostics/loss_ler_trend_training_metrics.json",
    "artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler.json",
    "artifacts/plots/loss_ler_trend_ler_curve.png",
    "artifacts/plots/loss_ler_trend_loss_curve.png",
    "artifacts/reports/loss_ler_trend_training_diagnostic_report.md",
)

CHECKPOINT_GLOBS: Final[tuple[str, ...]] = (
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt",
    "artifacts/checkpoints/bounded_sweep_d*_config_*.pt",
    "artifacts/checkpoints/extended_bounded_training_d*_config_*.pt",
    "artifacts/checkpoints/loss_ler_trend_d*_epoch_*.pt",
)

GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    BUNDLE_PATH,
    MANIFEST_PATH,
    README_PATH,
    PROMPT_PATH,
    CHECKPOINT_MANIFEST_PATH,
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write_text(path: Path, text: str) -> None:
    full_path = _root() / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(text, encoding="utf-8")


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    _write_text(path, json.dumps(payload, indent=2, sort_keys=True) + "\n")


def _existing_and_missing(paths: tuple[str, ...]) -> tuple[list[str], list[str]]:
    existing: list[str] = []
    missing: list[str] = []
    root = _root()
    for rel_path in paths:
        if (root / rel_path).is_file():
            existing.append(rel_path)
        else:
            missing.append(rel_path)
    return existing, missing


def _checkpoint_kind(path: Path) -> dict[str, Any]:
    name = path.name
    parts = name.replace(".pt", "").split("_")
    distance = None
    epoch = None
    config = None
    for part in parts:
        if part.startswith("d") and part[1:].isdigit():
            distance = int(part[1:])
        if part.isdigit():
            epoch = int(part)
    if "config" in parts:
        index = parts.index("config")
        if index + 1 < len(parts):
            config = parts[index + 1].upper()
    return {"distance": distance, "epoch": epoch, "config": config}


def _build_checkpoint_manifest() -> dict[str, Any]:
    root = _root()
    paths = sorted({path for pattern in CHECKPOINT_GLOBS for path in root.glob(pattern)})
    records = []
    for path in paths:
        rel_path = path.relative_to(root).as_posix()
        stat = path.stat()
        parsed = _checkpoint_kind(path)
        records.append(
            {
                "path": rel_path,
                "exists": True,
                "size_bytes": stat.st_size,
                "modified_time_utc": datetime.fromtimestamp(
                    stat.st_mtime, tz=timezone.utc
                ).isoformat(),
                "sha256": _sha256(path),
                "distance": parsed["distance"],
                "epoch": parsed["epoch"],
                "config": parsed["config"],
                "included_in_main_bundle": False,
            }
        )
    return {
        "schema_version": CHECKPOINT_SCHEMA_VERSION,
        "gate": GATE,
        "purpose": "checkpoint metadata for GPT analysis bundle",
        "checkpoint_binaries_included_in_main_bundle": False,
        "checkpoint_count": len(records),
        "checkpoints": records,
    }


def _readme_text() -> str:
    return """# GPT Training/Model/LER Analysis Bundle

This bundle exists to support external GPT/code review analysis of the bounded Cascade-Decoding training and LER diagnostic path before running additional training.

## Current Status

- B174 real bounded retraining succeeded.
- B175 sample/epoch sweep, checkpoint persistence, and selected-checkpoint LER diagnostic succeeded.
- B176 extended bounded training scale diagnostic succeeded.
- B177 loss/LER trend diagnostic succeeded.

## Key Observed Issue

- Validation loss decreases slightly.
- Balanced accuracy remains near 0.5.
- LER remains around 0.48 to 0.55 in bounded diagnostics.
- d5 positive recall collapsed to 1.0 in B177.
- Loss and LER are not reliably aligned across checkpoints.

## Questions For GPT Analysis

- Is the model architecture too weak or misaligned?
- Is the training target/label definition correct?
- Is score/logit interpretation correct?
- Is threshold 0.5 appropriate?
- Is there class imbalance?
- Is BCE loss appropriate?
- Should pos_weight or class-balanced loss be tested?
- Should checkpoint selection use LER instead of validation loss/balanced accuracy?
- Is the current LER-like diagnostic definition aligned with actual logical failure?

## Recommended Next Gates

- threshold/class-balance diagnostic
- label/score interpretation diagnostic
- weighted-loss training diagnostic
- same-sample baseline comparison

This is analysis packaging only. It is not a paper-level LER claim, not a baseline comparison, and not a runtime benchmark.
"""


def _prompt_text() -> str:
    return """Attached zip is a Cascade-Decoding/QEC training/model/LER diagnostic analysis bundle.

Analyze the bundle and answer:

1. Explain the current training pipeline.
2. Explain the model architecture and output semantics.
3. Explain the loss function and target semantics.
4. Explain the evaluation/LER diagnostic path.
5. Identify why loss decreases but balanced accuracy remains near 0.5.
6. Identify why LER does not improve strongly.
7. Check for likely label/score/threshold mismatch.
8. Check for class imbalance.
9. Check whether checkpoint selection is appropriate.
10. Recommend the next 3 implementation gates.

Separate confirmed facts from hypotheses. Cite file paths as evidence. Do not make paper-level performance claims.
"""


def _write_bundle(zip_members: list[str]) -> None:
    root = _root()
    bundle_path = root / BUNDLE_PATH
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(bundle_path, "w", compression=ZIP_DEFLATED) as archive:
        for rel_path in sorted(zip_members):
            if "__pycache__" in rel_path or rel_path.endswith(".pyc"):
                raise ValueError(f"forbidden cache file in bundle: {rel_path}")
            info = ZipInfo(rel_path)
            info.date_time = (2026, 1, 1, 0, 0, 0)
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (root / rel_path).read_bytes())


def build_gpt_training_model_ler_analysis_bundle() -> dict[str, Any]:
    source_files, missing_source = _existing_and_missing(SOURCE_FILES)
    artifact_files, missing_artifacts = _existing_and_missing(DIAGNOSTIC_ARTIFACTS)

    checkpoint_manifest = _build_checkpoint_manifest()
    _write_json(CHECKPOINT_MANIFEST_PATH, checkpoint_manifest)
    _write_text(README_PATH, _readme_text())
    _write_text(PROMPT_PATH, _prompt_text())

    zip_members = [
        *source_files,
        *artifact_files,
        CHECKPOINT_MANIFEST_PATH.as_posix(),
        README_PATH.as_posix(),
        PROMPT_PATH.as_posix(),
    ]
    _write_bundle(zip_members)

    bundle_full_path = _root() / BUNDLE_PATH
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "gate": GATE,
        "purpose": "GPT analysis bundle for training model and LER diagnostics",
        "current_head": CURRENT_HEAD,
        "current_head_subject": CURRENT_HEAD_SUBJECT,
        "claim_scope": CLAIM_SCOPE,
        "paper_level_claim": False,
        "benchmark_claim": False,
        "baseline_comparison_claim": False,
        "general_ler_claim": False,
        "included_files": sorted(zip_members),
        "missing_expected_files": sorted(missing_source + missing_artifacts),
        "checkpoint_manifest_path": CHECKPOINT_MANIFEST_PATH.as_posix(),
        "bundle_path": BUNDLE_PATH.as_posix(),
        "bundle_sha256": _sha256(bundle_full_path),
        "bundle_size_bytes": bundle_full_path.stat().st_size,
        "checkpoint_binaries_included_in_main_bundle": False,
        "notes": [
            "No training executed",
            "No LER diagnostic executed",
            "No baseline comparison executed",
            "No runtime benchmark executed",
        ],
    }
    _write_json(MANIFEST_PATH, manifest)
    validate_gpt_training_model_ler_analysis_bundle(manifest)
    return manifest


def validate_gpt_training_model_ler_analysis_bundle(manifest: dict[str, Any]) -> None:
    root = _root()
    for path in GENERATED_ARTIFACT_PATHS:
        if not (root / path).is_file():
            raise FileNotFoundError(str(path))
    if manifest["gate"] != GATE:
        raise ValueError("B178 manifest gate mismatch")
    if any(
        manifest[key] is not False
        for key in (
            "paper_level_claim",
            "benchmark_claim",
            "baseline_comparison_claim",
            "general_ler_claim",
        )
    ):
        raise ValueError("B178 claim flags must be false")
    if manifest["bundle_sha256"] != _sha256(root / BUNDLE_PATH):
        raise ValueError("bundle sha256 mismatch")
    with ZipFile(root / BUNDLE_PATH) as archive:
        names = set(archive.namelist())
        forbidden = [
            name for name in names if "__pycache__" in name or name.endswith(".pyc") or name.startswith(".git/")
        ]
        if forbidden:
            raise ValueError(f"forbidden files included in bundle: {forbidden}")
        for rel_path in HIGH_PRIORITY_ZIP_MEMBERS:
            if (root / rel_path).is_file() and rel_path not in names:
                raise ValueError(f"missing high-priority bundle member: {rel_path}")
        if CHECKPOINT_MANIFEST_PATH.as_posix() not in names:
            raise ValueError("checkpoint manifest missing from zip")


def main() -> None:
    build_gpt_training_model_ler_analysis_bundle()


if __name__ == "__main__":
    main()
