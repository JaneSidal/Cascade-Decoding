# B173PSXTR Bounded Final LER-Style Claim

## Purpose
Construct a final bounded diagnostic LER-style claim from the B172 bounded metric artifact without recomputing metrics.

## Input
- B172 metric artifact: `artifacts/per_sample_diagnostics/bounded_metric_computation_and_report_consolidation.json`

## Final Bounded Diagnostic Claim
- Claim scope: `bounded_8_record_diagnostic_ler_like_error_rate_only`
- Claim sample count: 8
- Bounded diagnostic error rate: 0.5
- Bounded 8-record diagnostic LER-like error rate: 0.5
- Bounded exact-match accuracy: 0.5
- Exact claim text: The bounded 8-record diagnostic LER-like error rate is 0.5, with bounded exact-match accuracy 0.5, using only the B172 bounded diagnostic metric artifact; this is not paper-level LER, not a benchmark, and not a performance claim.

## Bounded Metric Result
- Correct count: 4
- Incorrect count: 4
- Error count: 4
- Accuracy: 0.5
- Error rate: 0.5

## Confusion Count Interpretation
- Confusion counts: {'fn': 4, 'fp': 0, 'tn': 4, 'tp': 0}
- The B172 bounded result has FN=4 and TP=0, so broader claims require separate follow-up inspection.

## Claim Limitations
- only 8 bounded records
- not paper-level LER
- not benchmark
- not performance claim
- not d=7
- not threshold sweep
- not full dataset
- not larger-scale evaluation

## Recommended Next Actions
- inspect FN=4 / TP=0 behavior before making broader claims
- optionally run a larger bounded sample in a separate execution gate
- optionally compute confidence intervals only in a separate gate
- optionally plot bounded diagnostic outputs
- do not use this 8-record diagnostic as final paper-level LER

## Generated Artifacts
- `artifacts/per_sample_diagnostics/bounded_final_ler_claim.json`
- `artifacts/tables/bounded_final_ler_claim_table.csv`
- `artifacts/reports/bounded_final_ler_claim_report.md`

## Explicit Scope Statements
- Metrics were not recomputed in B173.
- This is not paper-level LER.
- This is not a performance claim.
- This is not a benchmark.
- No model inference, checkpoint loading, torch/Stim/PyMatching execution, training, benchmarking, d=7 work, paper comparison, raw tensor export, docs regeneration, source zip regeneration, or evidence zip occurred.
