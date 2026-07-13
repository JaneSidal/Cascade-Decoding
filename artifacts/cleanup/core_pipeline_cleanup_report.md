# B178PSXTR Core Training Pipeline Cleanup Report

## Purpose

Consolidate the repository around a compact model-improvement path for training loss, validation loss, accuracy, balanced accuracy, positive-class metrics, checkpoint observable failure-rate diagnostics, plotting, and report generation.

## Core Pipeline

- `src/cascade_decoding/training/train_observable_decoder.py`
- `src/cascade_decoding/evaluation/evaluate_observable_decoder.py`
- `src/cascade_decoding/evaluation/plot_training_diagnostics.py`
- `scripts/run_training_diagnostic.py`
- `scripts/smoke/core_training_pipeline_smoke.py`
- `scripts/smoke/core_plotting_pipeline_smoke.py`

## Legacy Moves

Gate-specific diagnostic modules and their matching smokes were moved under legacy directories instead of being deleted. This keeps the old audit trail available while moving day-to-day development toward the core script.

## Artifact Layout

Current training diagnostics are written under `artifacts/current/`:

- `metrics/training_metrics.csv`
- `metrics/training_metrics.json`
- `metrics/checkpoint_ler.csv`
- `metrics/checkpoint_ler.json`
- `metrics/training_diagnostic_run.json`
- `plots/loss_curve.png`
- `plots/accuracy_curve.png`
- `plots/balanced_accuracy_curve.png`
- `plots/positive_metrics_curve.png`
- `plots/ler_curve.png`
- `plots/loss_vs_ler.png`
- `checkpoints/d<distance>_epoch_<epoch>.pt`
- `reports/training_diagnostic_report.md`

## Claim Boundary

This cleanup creates a diagnostic pipeline only. It makes no paper-level claim, no benchmark claim, no baseline-comparison claim, no general LER claim, and no performance claim.

## What Remains

The next useful work is to run larger controlled training through `scripts/run_training_diagnostic.py`, inspect loss/accuracy/balanced-accuracy/failure-rate curves, and then improve model/data/training choices based on those curves rather than adding more gate-specific artifact code.
