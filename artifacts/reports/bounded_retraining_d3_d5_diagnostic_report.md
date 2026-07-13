# B174PSXTR Bounded Retraining Diagnostic Curves

## Purpose
This is bounded retraining diagnostic only. It checks whether the model learns at all under a small d=3/d=5 setup.

## Scope
- This does not establish paper-level LER.
- This does not establish superiority over PyMatching.
- This does not establish runtime performance.
- This does not compare against published paper results.

## Status
- Status: `completed_bounded_retraining_diagnostic_curves`
- Real bounded retraining executed: yes
## d=3 Summary
- Epochs: 3
- Train loss: 0.74215817 -> 0.74159807
- Validation loss: 0.72201937 -> 0.72162879
- Train accuracy: 0.3125 -> 0.3125
- Validation accuracy: 0.375 -> 0.375
- Final positive precision/recall/F1: 0.375 / 1.0 / 0.54545455
- Final balanced accuracy: 0.5
## d=5 Summary
- Epochs: 3
- Train loss: 0.8064009 -> 0.80433607
- Validation loss: 0.66237938 -> 0.66255039
- Train accuracy: 0.3125 -> 0.3125
- Validation accuracy: 0.625 -> 0.625
- Final positive precision/recall/F1: 0.0 / 0.0 / 0.0
- Final balanced accuracy: 0.5

## Positive-Class Behavior
Previous bounded diagnostic had TP=0 and FN=4; this gate explicitly flags positive precision, recall, F1, and balanced accuracy.

## Generated Artifacts
- `artifacts/training_diagnostics/bounded_retraining_d3_d5_metrics.json`
- `artifacts/tables/bounded_retraining_d3_d5_metrics_table.csv`
- `artifacts/plots/bounded_retraining_d3_d5_loss_curve.png`
- `artifacts/plots/bounded_retraining_d3_d5_accuracy_curve.png`
- `artifacts/plots/bounded_retraining_d3_d5_positive_metrics_curve.png`
- `artifacts/plots/bounded_retraining_d3_d5_balanced_accuracy_curve.png`
- `artifacts/reports/bounded_retraining_d3_d5_diagnostic_report.md`

## Limitations
- bounded diagnostic only
- small sample count
- small epoch count
- not a paper-level LER claim
- not a baseline comparison
- not a runtime benchmark

## Next Gate
B175PSXTR - bounded LER diagnostic from selected retrained checkpoint
