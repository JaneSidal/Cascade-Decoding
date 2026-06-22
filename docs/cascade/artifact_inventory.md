# Artifact Inventory

## Purpose

`artifacts/` is untracked generated output storage for controlled smoke-scale
workflow artifacts.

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
| `artifacts/reports/` | Approved generated report drafts. |

## Current Allowed Files

Exactly these ten artifact files are allowed in the final bounded artifact
pipeline state:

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
```

All ten files must remain untracked and uncommitted.

## Compatibility Removal And Recreation

Some older smoke scripts assume later artifacts are absent. Audits may
temporarily remove approved untracked artifacts and recreate them in the
approved order. This compatibility workflow is allowed only inside an audit
prompt that explicitly authorizes it.

Compatibility cleanup must end with the exact approved artifact inventory
restored.

## Forbidden Artifact Classes

The final bounded artifact state must reject:

```text
extra .pt files
.pth files
.ckpt files
extra .json files
extra .jsonl files
extra .csv files
extra .svg files
extra .md files outside approved reports
plots outside approved paths
tables outside approved paths
reports outside approved paths
logs
caches
sidecars
manifests
backup files
temporary files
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
