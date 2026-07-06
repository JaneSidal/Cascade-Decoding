# B176PSXTR Extended Bounded Training Scale Diagnostic

This is diagnostic only. It is not a paper-level LER claim, not a baseline comparison, and not a runtime benchmark.

Config F was not run in this bounded pass; only Config D and Config E were executed.

## Training Sweep Summary
### d=3
- Config D: val_balanced=0.5226912, positive_f1=0.58404075, val_loss=0.69290066
- Config E: val_balanced=0.5, positive_f1=0.63010033, val_loss=0.72374797
- Selected checkpoint: `artifacts/checkpoints/extended_bounded_training_d3_config_d.pt`
- Previous gate balanced accuracy comparison: B175=0.5, B176=0.5226912, delta=0.0226912 (improved)
### d=5
- Config D: val_balanced=0.5, positive_f1=0.0, val_loss=0.7003364
- Config E: val_balanced=0.5, positive_f1=0.65792923, val_loss=0.71127707
- Selected checkpoint: `artifacts/checkpoints/extended_bounded_training_d5_config_e.pt`
- Previous gate balanced accuracy comparison: B175=0.52222222, B176=0.5, delta=-0.02222222 (regressed)

## Selected Checkpoint LER Diagnostic
- d=3: failures=100/200, observed_failure_rate=0.5, Wilson95=[0.43136086, 0.56863914]
- d=3 previous gate LER comparison: B175=0.55, B176=0.5, delta=-0.05 (improved)
- d=5: failures=106/200, observed_failure_rate=0.53, Wilson95=[0.46091683, 0.59795245]
- d=5 previous gate LER comparison: B175=0.59, B176=0.53, delta=-0.06 (improved)

## Artifacts
- `artifacts/training_diagnostics/extended_bounded_training_scale_metrics.json`
- `artifacts/tables/extended_bounded_training_scale_metrics_table.csv`
- `artifacts/plots/extended_bounded_training_scale_loss_curve.png`
- `artifacts/plots/extended_bounded_training_scale_accuracy_curve.png`
- `artifacts/plots/extended_bounded_training_scale_positive_metrics_curve.png`
- `artifacts/plots/extended_bounded_training_scale_balanced_accuracy_curve.png`
- `artifacts/ler_diagnostics/extended_bounded_training_scale_selected_ler.json`
- `artifacts/tables/extended_bounded_training_scale_selected_ler_table.csv`
- `artifacts/reports/extended_bounded_training_scale_diagnostic_report.md`
- `artifacts/ler_diagnostics/extended_bounded_training_scale_selected_ler_per_sample.jsonl`
- `artifacts/checkpoints/extended_bounded_training_d3_config_d.pt`
- `artifacts/checkpoints/extended_bounded_training_d3_config_e.pt`
- `artifacts/checkpoints/extended_bounded_training_d5_config_d.pt`
- `artifacts/checkpoints/extended_bounded_training_d5_config_e.pt`

## Limitations
- bounded diagnostic only
- not a paper-level LER claim
- not a baseline comparison
- not a runtime benchmark
- single deterministic seed
- LER diagnostic uses selected checkpoints only
- optional config F was not run in this bounded pass
