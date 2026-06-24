# Artifact Inventory

## Purpose

`artifacts/` is untracked generated output storage for controlled workflow
artifacts.

Artifacts are not committed because they are generated outputs, can be
environment-specific, and are governed by approval gates rather than source
history. Source code and documentation remain the tracked project record.

## Directory Roles

| Directory | Role |
| --- | --- |
| `artifacts/checkpoints/` | Approved bounded checkpoint handoff outputs. |
| `artifacts/results/` | Approved bounded JSON or JSONL result artifacts. |
| `artifacts/tables/` | Approved neutral CSV presentation tables. |
| `artifacts/plots/` | Approved neutral SVG presentation plots. |
| `artifacts/timing/` | Approved raw timing records. |
| `artifacts/reports/` | Approved generated report drafts and presentation notes. |
| `artifacts/performance/` | Approved bounded performance-measurement metadata artifact. |
| `artifacts/paper_references/` | Approved controlled paper-reference metadata artifact. |
| `artifacts/comparability/` | Approved controlled comparability matrix artifact. |
| `artifacts/repository_performance/` | Approved repository-internal descriptive evaluation and summary artifacts. |
| `artifacts/larger_scale_benchmark/` | Approved repository-internal larger-scale benchmark descriptive artifacts. |
| `artifacts/training_diagnostics/` | Approved repository-internal bounded retraining diagnostic and interpretation artifacts. |

## Current Allowed Files

The current approved artifact inventory count is fifty-five in the bounded
retraining diagnostics track state. The documented allowed paths include:

```text
artifacts/checkpoints/checkpoint_bounded_smoke_handoff.pt
artifacts/checkpoints/checkpoint_bounded_controlled_training.pt
artifacts/results/bounded_same_sample_statistical_summary.json
artifacts/results/future_ler_estimate.json
artifacts/results/future_ler_curve.jsonl
artifacts/tables/bounded_ler_single_point_table.csv
artifacts/plots/bounded_ler_single_point_plot.svg
artifacts/reports/bounded_ler_single_point_report.md
artifacts/timing/bounded_runtime_timing_result.json
artifacts/reports/final_bounded_report_draft.md
artifacts/performance/bounded_performance_measurement.json
artifacts/paper_references/controlled_paper_reference_extraction.json
artifacts/comparability/controlled_comparability_matrix.json
artifacts/reports/measured_comparison_report_draft.md
artifacts/repository_performance/controlled_repository_performance_evaluation.json
artifacts/repository_performance/controlled_repository_performance_summary.json
artifacts/reports/repository_performance_report_draft.md
artifacts/tables/repository_performance_descriptive_table.csv
artifacts/plots/repository_performance_descriptive_plot.svg
artifacts/reports/repository_performance_presentation_note.md
artifacts/repository_performance/internal_baseline_interpretation.json
artifacts/reports/internal_baseline_interpretation_report_draft.md
artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json
artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json
artifacts/reports/larger_scale_benchmark_report_draft.md
artifacts/tables/larger_scale_benchmark_descriptive_table.csv
artifacts/plots/larger_scale_benchmark_descriptive_plot.svg
artifacts/reports/larger_scale_benchmark_presentation_note.md
artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json
artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json
artifacts/tables/bounded_retraining_curve_metrics_table.csv
artifacts/plots/bounded_retraining_loss_curve.svg
artifacts/plots/bounded_retraining_accuracy_curve.svg
artifacts/plots/bounded_retraining_positive_metrics_curve.svg
artifacts/reports/bounded_retraining_curve_diagnostic_report_draft.md
artifacts/training_diagnostics/controlled_bounded_retraining_curve_interpretation.json
artifacts/reports/bounded_retraining_curve_interpretation_report.md
```

All approved inventory files must remain untracked and uncommitted.

## Measured-Comparison Artifact Roles

`artifacts/paper_references/controlled_paper_reference_extraction.json`
records controlled paper-reference metadata only. It is untracked and is not a
repo-vs-paper comparison result.

`artifacts/comparability/controlled_comparability_matrix.json` records a
controlled comparability matrix. It is untracked, condition-alignment only, and
does not authorize metric comparison.

`artifacts/reports/measured_comparison_report_draft.md` records a controlled
measured-comparison report draft. It is untracked and limited to
condition-alignment and non-comparability under current artifacts. It does not
claim paper reproduction, repository performance, or paper-result recreation.

## Repository Performance Artifact Roles

`artifacts/repository_performance/controlled_repository_performance_evaluation.json`
records B78 repository-internal raw/descriptive evaluation records. It is
untracked, contains no paper comparison, and makes no performance claim.

`artifacts/repository_performance/controlled_repository_performance_summary.json`
records the B79 descriptive summary derived from B78 records. It is untracked,
contains no paper comparison, and makes no performance claim.

`artifacts/reports/repository_performance_report_draft.md` records the B80
controlled repository performance report draft. It is untracked and limited to
repository-internal descriptive reporting. It makes no paper comparison, no
paper reproduction claim, and no repository performance claim. Its
claim-language boundary is audited through Audit-058.

`artifacts/repository_performance/internal_baseline_interpretation.json` records
the B84 interpretation artifact. It is repository-internal, descriptive-only,
untracked, and makes no performance claim or better/worse claim.

`artifacts/reports/internal_baseline_interpretation_report_draft.md` records the
B85 interpretation report. It is repository-internal, descriptive-only,
untracked, and claim-language audited through Audit-063.

## Larger-Scale Benchmark Artifact Roles

`artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_evaluation.json`
records the B88 execution artifact for the repository-internal larger-scale
descriptive benchmark. It is untracked and audited by Audit-066. It makes no
performance claim, no better/worse claim, and no paper comparison.

`artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json`
records the B89I summary artifact. It is repository-internal
descriptive-only/no-claim, untracked, and audited by Audit-067I.

`artifacts/reports/larger_scale_benchmark_report_draft.md` records the B89I
integrated report draft. It is repository-internal descriptive-only/no-claim,
untracked, and claim-language audited by Audit-067I.

`artifacts/tables/larger_scale_benchmark_descriptive_table.csv` records the
B89I descriptive table. It is repository-internal descriptive-only/no-claim,
untracked, and audited by Audit-067I.

`artifacts/plots/larger_scale_benchmark_descriptive_plot.svg` records the B89I
descriptive SVG plot. It is repository-internal descriptive-only/no-claim,
untracked, and audited by Audit-067I.

`artifacts/reports/larger_scale_benchmark_presentation_note.md` records the
B89I safe presentation note. It is repository-internal
descriptive-only/no-claim, untracked, and audited by Audit-067I.

## Bounded Retraining Diagnostics Artifact Roles

`artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json`
records the B97TRI bounded retraining history artifact. It is
repository-internal descriptive-only/no-claim, untracked, audited by
Audit-075TRI, records loss and accuracy curves as available, and makes no
production checkpoint claim.

`artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json`
records the B97TRI bounded retraining summary artifact. It is
repository-internal descriptive-only/no-claim, untracked, and audited by
Audit-075TRI.

`artifacts/tables/bounded_retraining_curve_metrics_table.csv` records the
B97TRI bounded retraining diagnostic table. It is repository-internal
descriptive-only/no-claim, untracked, and audited by Audit-075TRI.

`artifacts/plots/bounded_retraining_loss_curve.svg` records the B97TRI
train/validation loss curve plot. It is repository-internal
descriptive-only/no-claim, untracked, and audited by Audit-075TRI.

`artifacts/plots/bounded_retraining_accuracy_curve.svg` records the B97TRI
train/validation accuracy curve plot. It is repository-internal
descriptive-only/no-claim, untracked, and audited by Audit-075TRI.

`artifacts/plots/bounded_retraining_positive_metrics_curve.svg` records the
B97TRI positive/partial metric curve plot. It is repository-internal
descriptive-only/no-claim, untracked, and audited by Audit-075TRI.

`artifacts/reports/bounded_retraining_curve_diagnostic_report_draft.md` records
the B97TRI bounded retraining diagnostic report draft. It is
repository-internal descriptive-only/no-claim, untracked, and audited by
Audit-075TRI.

`artifacts/training_diagnostics/controlled_bounded_retraining_curve_interpretation.json`
records the B98TRR bounded retraining curve interpretation artifact. It is
repository-internal descriptive-only/no-claim, untracked, and audited by
Audit-076TRR.

`artifacts/reports/bounded_retraining_curve_interpretation_report.md` records
the B98TRR bounded retraining curve interpretation report. It is
repository-internal descriptive-only/no-claim, untracked, and audited by
Audit-076TRR.

The optional debug checkpoint remains absent:

```text
artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt
```

## Compatibility Removal And Recreation

Some older smoke scripts assume later artifacts are absent. Audits may
temporarily remove approved untracked artifacts and recreate them in the
approved order. This compatibility workflow is allowed only inside an audit
prompt that explicitly authorizes it.

Compatibility cleanup must end with the exact approved artifact inventory
restored.

## Forbidden Artifact Classes

The current artifact state must reject:

```text
extra .pt files
.pth files
.ckpt files
extra .json files
extra .jsonl files
extra .csv files
extra .svg files
extra .md files outside approved reports
extra timing files
extra performance sidecars
repository-performance sidecars outside approved paths
larger-scale benchmark sidecars outside approved paths
paper-comparison sidecars
plots outside approved paths
tables outside approved paths
reports outside approved paths
checkpoints outside approved paths
logs
caches
sidecars
manifests
backup files
temporary files
generated PDFs
generated HTML files
unapproved plot or table formats
```

No artifact path may be staged or committed unless a later prompt explicitly
changes policy.

## GitHub Push Safety

`git push` sends tracked files only. Under current policy:

```text
tracked source and docs may be pushed
artifacts/ remains untracked
CASCADE_DECODING_MD_SOURCE.zip remains untracked
```

Before pushing, verify:

```text
git status --short
git ls-files | grep -E '^(artifacts/|CASCADE_DECODING_MD_SOURCE\.zip$)' || true
```

The grep should produce no output under the current policy.
