# B171PSXTR Metric Input Bundle Refresh

## Purpose
Refresh metric input bundle records from B158 target records and B170 persisted prediction/score records without computing metrics.

## Target input artifact used
`artifacts/per_sample_diagnostics/bounded_retry_after_target_payload_final_status_consolidation.json`

## B170 persisted prediction/score artifact used
`artifacts/per_sample_diagnostics/bounded_prediction_score_export_persisted_after_validation_repair.json`

## Input target record count
8

## Input prediction/score record count
8

## Metric-ready count
8

## Metric-blocked count
0

## Remaining blocker
none

## Generated artifact paths
- `artifacts/per_sample_diagnostics/metric_input_bundle_refresh_from_persisted_prediction_score_export.json`
- `artifacts/tables/metric_input_bundle_refresh_from_persisted_prediction_score_export_table.csv`
- `artifacts/reports/metric_input_bundle_refresh_from_persisted_prediction_score_export_report.md`

## Safety
- Metrics were not computed.
- Prediction/score were not recomputed in this gate.
- Prediction/score were not derived from target values.
- Raw tensor export, docs regeneration, source zip regeneration, and evidence zip creation did not occur.
