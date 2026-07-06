# B163PSXTR Prediction Score Reference Materialization

## Purpose
Materialize prediction/score reference records only from existing caller/source-supplied values carried by the B162 producer route.

## B162 producer route used
`artifacts/per_sample_diagnostics/prediction_score_reference_producer_wiring.json`

## Materialized count
0

## Blocked count
8

## Remaining blocker
prediction_score_references_unavailable

## Generated artifact paths
- `artifacts/per_sample_diagnostics/prediction_score_reference_materialization.json`
- `artifacts/tables/prediction_score_reference_materialization_table.csv`
- `artifacts/reports/prediction_score_reference_materialization_report.md`

## Safety checks
- No prediction or score values were invented, generated, repaired, or computed.
- No metrics, inference, checkpoint loading, torch, Stim, PyMatching, docs regeneration, zip regeneration, or evidence zip occurred.
- No raw tensor export occurred.
