# B177PSXTR Loss and LER Trend Training Diagnostic

This is diagnostic only. It is not a paper-level LER claim, not a baseline comparison, and not a runtime benchmark.

Epoch 0 checkpoint was omitted because this checkpoint payload records trained epoch metadata.

## Training Sweep Summary
### d=3
- Train loss decreased: epoch 1=0.69809306, epoch 100=0.69663727
- Validation loss decreased: epoch 1=0.69871706, epoch 100=0.69673884
- Final validation accuracy=0.45898438, positive_precision=0.43638677, positive_recall=0.75550661, positive_f1=0.55322581, balanced_accuracy=0.48915681
- Best validation-loss epoch: 100 (0.69673884)
- Best balanced-accuracy epoch: 81 (0.50243064)
### d=5
- Train loss decreased: epoch 1=0.70032835, epoch 100=0.69867605
- Validation loss decreased: epoch 1=0.69748545, epoch 100=0.69616729
- Final validation accuracy=0.50292969, positive_precision=0.50292969, positive_recall=1.0, positive_f1=0.66926576, balanced_accuracy=0.5
- Best validation-loss epoch: 100 (0.69616729)
- Best balanced-accuracy epoch: 1 (0.5)

## Scheduled Checkpoint LER Diagnostic
- d=3 epoch=10: failures=110/200, observed_failure_rate=0.55, Wilson95=[0.48075615, 0.61735932]
- d=3 epoch=20: failures=110/200, observed_failure_rate=0.55, Wilson95=[0.48075615, 0.61735932]
- d=3 epoch=40: failures=110/200, observed_failure_rate=0.55, Wilson95=[0.48075615, 0.61735932]
- d=3 epoch=60: failures=99/200, observed_failure_rate=0.495, Wilson95=[0.42645845, 0.56373]
- d=3 epoch=80: failures=103/200, observed_failure_rate=0.515, Wilson95=[0.44610849, 0.58332615]
- d=3 epoch=100: failures=108/200, observed_failure_rate=0.54, Wilson95=[0.47082289, 0.60766948]
- Best LER epoch: 60 (0.495)
- d=3 previous gate LER comparison: B176=0.5, B177=0.495, delta=-0.005 (improved)
- d=5 epoch=10: failures=104/200, observed_failure_rate=0.52, Wilson95=[0.45103785, 0.58820834]
- d=5 epoch=20: failures=113/200, observed_failure_rate=0.565, Wilson95=[0.49570736, 0.63184274]
- d=5 epoch=40: failures=106/200, observed_failure_rate=0.53, Wilson95=[0.46091683, 0.59795245]
- d=5 epoch=60: failures=107/200, observed_failure_rate=0.535, Wilson95=[0.46586647, 0.60281436]
- d=5 epoch=80: failures=105/200, observed_failure_rate=0.525, Wilson95=[0.45597396, 0.59308377]
- d=5 epoch=100: failures=97/200, observed_failure_rate=0.485, Wilson95=[0.41667385, 0.55389151]
- Best LER epoch: 100 (0.485)
- d=5 previous gate LER comparison: B176=0.53, B177=0.485, delta=-0.045 (improved)

## Diagnostic Questions
### d=3
- Does train loss decrease? decreased.
- Does validation loss decrease? decreased.
- Is there overfitting? not clear from this bounded run.
- Does balanced accuracy move away from 0.5? best=0.50243064.
- Does positive recall collapse to 0 or 1? min=0.75550661, max=0.89867841.
- Does bounded LER improve as epochs increase? decreased.
- Does validation loss correlate with bounded LER? start_pair=(0.69851899, 0.55), end_pair=(0.69673884, 0.54).
- Best checkpoint epoch by LER: 60.
- Best checkpoint epoch by validation balanced accuracy: 81.
- Do those selections agree? False.
### d=5
- Does train loss decrease? decreased.
- Does validation loss decrease? decreased.
- Is there overfitting? not clear from this bounded run.
- Does balanced accuracy move away from 0.5? best=0.5.
- Does positive recall collapse to 0 or 1? min=1.0, max=1.0.
- Does bounded LER improve as epochs increase? decreased.
- Does validation loss correlate with bounded LER? start_pair=(0.69735175, 0.52), end_pair=(0.69616729, 0.485).
- Best checkpoint epoch by LER: 100.
- Best checkpoint epoch by validation balanced accuracy: 1.
- Do those selections agree? False.
- Next gate recommendation: threshold/class-balance and label/score interpretation diagnostic.

## Artifacts
- `artifacts/training_diagnostics/loss_ler_trend_training_metrics.json`
- `artifacts/tables/loss_ler_trend_training_metrics_table.csv`
- `artifacts/plots/loss_ler_trend_loss_curve.png`
- `artifacts/plots/loss_ler_trend_accuracy_curve.png`
- `artifacts/plots/loss_ler_trend_positive_metrics_curve.png`
- `artifacts/plots/loss_ler_trend_balanced_accuracy_curve.png`
- `artifacts/plots/loss_ler_trend_ler_curve.png`
- `artifacts/plots/loss_ler_trend_loss_vs_ler_scatter.png`
- `artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler.json`
- `artifacts/tables/loss_ler_trend_checkpoint_ler_table.csv`
- `artifacts/reports/loss_ler_trend_training_diagnostic_report.md`
- `artifacts/ler_diagnostics/loss_ler_trend_checkpoint_ler_per_sample.jsonl`
- `artifacts/checkpoints/loss_ler_trend_d3_epoch_010.pt`
- `artifacts/checkpoints/loss_ler_trend_d3_epoch_020.pt`
- `artifacts/checkpoints/loss_ler_trend_d3_epoch_040.pt`
- `artifacts/checkpoints/loss_ler_trend_d3_epoch_060.pt`
- `artifacts/checkpoints/loss_ler_trend_d3_epoch_080.pt`
- `artifacts/checkpoints/loss_ler_trend_d3_epoch_100.pt`
- `artifacts/checkpoints/loss_ler_trend_d5_epoch_010.pt`
- `artifacts/checkpoints/loss_ler_trend_d5_epoch_020.pt`
- `artifacts/checkpoints/loss_ler_trend_d5_epoch_040.pt`
- `artifacts/checkpoints/loss_ler_trend_d5_epoch_060.pt`
- `artifacts/checkpoints/loss_ler_trend_d5_epoch_080.pt`
- `artifacts/checkpoints/loss_ler_trend_d5_epoch_100.pt`

## Limitations
- bounded diagnostic only
- not a paper-level LER claim
- not a baseline comparison
- not a runtime benchmark
- single deterministic seed
- LER diagnostic uses scheduled checkpoints only
- epoch 0 checkpoint was omitted because this checkpoint schema stores trained epoch metadata

## B178 plot readability repair
- Plots were regenerated from existing JSON artifacts.
- No training was rerun.
- No LER diagnostic was rerun.
- Metrics are unchanged from B177.
- Regenerated plots now include axis labels, tick labels, legends, titles, and grids.
