# B174PSXTR Bounded Retraining Diagnostic Curves

## Purpose
This is bounded retraining diagnostic only. It checks whether the model learns at all under a small d=3/d=5 setup.

## Scope
- This does not establish paper-level LER.
- This does not establish superiority over PyMatching.
- This does not establish runtime performance.
- This does not compare against published paper results.

## Status
- Status: `unavailable_missing_runtime_dependency`
- Missing imports: ['torch', 'stim']
- Failed preconditions: ['bounded retraining requires torch and stim runtime imports']
- Recommended repair boundary: install or activate the repository runtime with torch and stim, then rerun B174PSXTR without changing claim scope
- Train/validation curves were not computed and no learning claim is made.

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
