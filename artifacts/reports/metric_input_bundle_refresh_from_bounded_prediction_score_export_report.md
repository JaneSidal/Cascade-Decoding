# B169PSXTR Metric Input Bundle Refresh

## Purpose
Refresh metric input bundle records from persisted target and bounded prediction/score export records without computing metrics.

## Target input artifact used
`artifacts/per_sample_diagnostics/bounded_retry_after_target_payload_final_status_consolidation.json`

## Prediction/score input artifact used
`artifacts/per_sample_diagnostics/bounded_prediction_score_export_execution.json`

## Input target record count
8

## Input prediction/score record count
8

## Metric-ready count
0

## Metric-blocked count
8

## Remaining blocker
prediction_score_export_values_unavailable

## Generated artifact paths
- `artifacts/per_sample_diagnostics/metric_input_bundle_refresh_from_bounded_prediction_score_export.json`
- `artifacts/tables/metric_input_bundle_refresh_from_bounded_prediction_score_export_table.csv`
- `artifacts/reports/metric_input_bundle_refresh_from_bounded_prediction_score_export_report.md`

## Safety
- Metrics were not computed.
- Prediction/score were not recomputed in this gate.
- Prediction/score were not derived from target values.
- Raw tensor export, docs regeneration, source zip regeneration, and evidence zip creation did not occur.
