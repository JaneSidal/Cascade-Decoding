# B172PSXTR Bounded Metric Computation and Report Consolidation

## Purpose
Compute bounded diagnostic metrics over exactly the 8 B171 metric-ready records and consolidate the report in the same gate.

## Input
- Metric input bundle: `artifacts/per_sample_diagnostics/metric_input_bundle_refresh_from_persisted_prediction_score_export.json`
- Target payload value source: `artifacts/per_sample_diagnostics/retry_after_target_payload_materialization.json`
- Metric scope: `bounded_8_record_diagnostic_only`

## Bounded Counts
- Bounded record count: 8
- Metric-ready count: 8
- Computed metric count: 8
- Blocked count: 0

## Computed Metrics
- Correct count: 4
- Incorrect count: 4
- Accuracy: 0.5
- Error count: 4
- Error rate: 0.5
- Binary metric status: COMPUTED
- Confusion counts: {'tp': 0, 'tn': 4, 'fp': 0, 'fn': 4}
- Precision: None
- Recall: 0.0
- F1: None
- Balanced accuracy: 0.5

## Generated Artifacts
- `artifacts/per_sample_diagnostics/bounded_metric_computation_and_report_consolidation.json`
- `artifacts/tables/bounded_metric_computation_and_report_consolidation_table.csv`
- `artifacts/reports/bounded_metric_computation_and_report_consolidation_report.md`

## Scope Statements
- This is a bounded diagnostic metric over 8 records only.
- This is not a paper comparison.
- This is not a performance claim.
- No model inference, checkpoint loading, torch/Stim/PyMatching execution, training, benchmarking, d=7 work, raw tensor export, docs regeneration, source zip regeneration, or evidence zip occurred.
