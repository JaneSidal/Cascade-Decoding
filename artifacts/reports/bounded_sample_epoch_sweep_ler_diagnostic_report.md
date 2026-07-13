# B175PSXTR Bounded Sample/Epoch Sweep and LER Diagnostic

This is diagnostic only. It is not a paper-level LER claim, not a baseline comparison, and not a runtime benchmark.

## Training Sweep Summary
### d=3
- Config A: val_balanced=0.5, positive_f1=0.60869565, val_loss=0.71043444
- Config B: val_balanced=0.5, positive_f1=0.64550265, val_loss=0.71068603
- Config C: val_balanced=0.5, positive_f1=0.63829787, val_loss=0.73586994
- Selected checkpoint: `artifacts/checkpoints/bounded_sweep_d3_config_b.pt`
### d=5
- Config A: val_balanced=0.5, positive_f1=0.72, val_loss=0.69497025
- Config B: val_balanced=0.5, positive_f1=0.0, val_loss=0.69381589
- Config C: val_balanced=0.52222222, positive_f1=0.65745856, val_loss=0.69312936
- Selected checkpoint: `artifacts/checkpoints/bounded_sweep_d5_config_c.pt`

## Selected Checkpoint LER Diagnostic
- d=3: failures=55/100, observed_failure_rate=0.55, Wilson95=[0.45244603, 0.64385462]
- d=5: failures=59/100, observed_failure_rate=0.59, Wilson95=[0.4920143, 0.68132687]

## Artifacts
- `artifacts/training_diagnostics/bounded_sample_epoch_sweep_metrics.json`
- `artifacts/tables/bounded_sample_epoch_sweep_metrics_table.csv`
- `artifacts/plots/bounded_sample_epoch_sweep_loss_curve.png`
- `artifacts/plots/bounded_sample_epoch_sweep_accuracy_curve.png`
- `artifacts/plots/bounded_sample_epoch_sweep_positive_metrics_curve.png`
- `artifacts/plots/bounded_sample_epoch_sweep_balanced_accuracy_curve.png`
- `artifacts/ler_diagnostics/bounded_sample_epoch_sweep_selected_ler.json`
- `artifacts/tables/bounded_sample_epoch_sweep_selected_ler_table.csv`
- `artifacts/reports/bounded_sample_epoch_sweep_ler_diagnostic_report.md`
- `artifacts/ler_diagnostics/bounded_sample_epoch_sweep_selected_ler_per_sample.jsonl`
- `artifacts/checkpoints/bounded_sweep_d3_config_a.pt`
- `artifacts/checkpoints/bounded_sweep_d3_config_b.pt`
- `artifacts/checkpoints/bounded_sweep_d3_config_c.pt`
- `artifacts/checkpoints/bounded_sweep_d5_config_a.pt`
- `artifacts/checkpoints/bounded_sweep_d5_config_b.pt`
- `artifacts/checkpoints/bounded_sweep_d5_config_c.pt`

## Limitations
- bounded diagnostic only
- not a paper-level LER claim
- not a baseline comparison
- not a runtime benchmark
- single deterministic seed
- LER diagnostic uses selected checkpoints only
