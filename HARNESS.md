# HARNESS.md

## Purpose

This harness keeps the Cascade-Decoding clean-room reference project aligned across GPT, Codex, and the user.

The repository begins as documentation-only.

---

## Work Harness

Core files:

```text
AGENTS.md
HARNESS.md
CASCADE_DECODING_MASTER_PLAN.md
docs/gpt_context.md
docs/prompts.md
docs/discovery_log.md
docs/interface_spec.md
docs/codeflow.md
docs/rfc/
```

Purpose:

```text
preserve project direction
prevent implementation drift
record decisions before code
keep benchmark and model interfaces separate
```

---

## Phase A: Paper And Interface Discovery

Goal:

```text
define the paper-faithful Cascade interface for Surface Code memory decoding
```

Outputs:

```text
docs/discovery_log.md
docs/interface_spec.md
docs/rfc/
```

Rule:

```text
No implementation.
```

---

## Phase B: RFC Approval

Goal:

```text
approve benchmark contract
approve model internal interface
approve geometry and mask contracts
```

Rule:

```text
No implementation until RFC approval.
```

---

## Phase C: PyTorch Reference Implementation

Future phase only.

Goal:

```text
minimal paper-faithful PyTorch reference implementation
```

This phase is not approved by the initial scaffold.

---

## Phase D: Bounded Artifact Pipeline

Status:

```text
larger-scale benchmark track audited complete through Audit-067I
```

The bounded artifact pipeline is a controlled workflow. It may create approved
untracked artifacts under `artifacts/`, but it must not be treated as a paper
reproduction, benchmark conclusion, performance conclusion, or
model-vs-baseline conclusion.

The current final bounded report, measured-comparison report, repository
performance report, internal baseline interpretation report, and larger-scale
benchmark report are generated artifacts, not project documentation.

Measured-comparison extension workflow:

```text
controlled paper-reference metadata
comparability matrix
measured-comparison report draft
final claim-language audit
```

This extension records paper-reference metadata and condition-alignment status
only. Metric-level comparison remains closed, paper-result recreation is not
assessed, and future protocol is required before any aligned comparison or
reproduction protocol.

Repository performance extension workflow:

```text
approval gate
execution artifact
summary artifact
report draft
claim-language audit
```

B77-B80 remain repository-internal and descriptive-only under current artifacts.
The B78, B79, and B80 artifacts are untracked generated outputs and must not be
committed. They do not authorize repository performance claims, model-vs-baseline
better/worse claims, paper comparison, or paper reproduction claims.

Internal baseline interpretation workflow:

```text
approval
interpretation artifact
interpretation report
claim-language audit
```

B83, B84, and B85 remain repository-internal and descriptive-only/no-claim. The
B84 and B85 artifacts are untracked generated outputs and must not be committed.
They do not authorize repository performance claims, model-vs-baseline
better/worse claims, statistical significance claims, paper comparison, or paper
reproduction claims.

Larger-scale benchmark workflow:

```text
approval gate
controlled execution artifact
integrated summary/report/table/plot/presentation artifacts
claim-language audit
docs refresh
```

B87 is approval-only and creates no artifact. B88 executes exactly the approved
first-stage larger-scale benchmark cases and creates exactly one execution
artifact. B89I reads only the audited B88 execution artifact and creates
summary/report/table/plot/presentation artifacts. B87/B88/B89I artifacts remain
untracked.

Inventory-sensitive smoke guidance:

```text
B87 expects 22-artifact state
B88 creates 23-artifact state
B89I creates 28-artifact state
```

Bounded retraining diagnostics workflow:

```text
B96TR:
  approval gate for bounded d=3,d=5 retraining with curve plotting

B97TRI:
  controlled bounded retraining/debug execution
  generates train/validation loss and accuracy curves
  no optional debug checkpoint created

B98TRR:
  interpretation/report integration from audited B97TRI artifacts
  no retraining re-run
  no evaluation re-run

audits:
  Audit-074TR
  Audit-075TRI
  Audit-076TRR
```

B97TRI and B98TRR artifacts remain untracked generated outputs. The optional
debug checkpoint remains absent. `artifacts/` and
`CASCADE_DECODING_MD_SOURCE.zip` must never be staged unless a later prompt
explicitly changes policy.

Bounded retraining diagnostics inventory guidance:

```text
B96TR expects 46-artifact state
B97TRI creates 53-artifact state
B98TRR creates 55-artifact state
Audit-076TRR validates 55-artifact state
```

Docs commits come before zip regeneration. Audit-only tasks do not commit.
Never use `git add .`, `git add -A`, or `git clean` for these workflows.

---

## Execution Safety

Use tmux for long Codex batch and audit work when connected over SSH:

```text
cd /home/siyeon/EASY_LAB/QEC/Cascade-Decoding
tmux new -s qec
```

Detach without stopping:

```text
Ctrl+b then d
```

Reattach:

```text
tmux attach -t qec
```

If a `qec` session already exists, inspect it before starting another long
validation job.

---

## Prompt And Token Strategy

Use the prompt size that matches the risk boundary:

| Prompt type | Use when |
| --- | --- |
| Full prompt | A new approval gate, new artifact class, new source capability, or new claim boundary is introduced. |
| Compact prompt | A routine audit repeats already-established gates. |
| Repair or delta prompt | A corrected audit setup, compatibility issue, or narrow recovery task is needed. |

Do not compress away hard gates such as artifact inventory, tracked-file scope,
namespace/import boundaries, and claim-language restrictions.

---

## Git And Artifact Rules

Never use:

```text
git add .
git add -A
git clean
```

Stage only explicitly authorized paths. Do not stage generated artifacts or the
markdown source zip unless a later prompt explicitly approves that action.

Untracked generated outputs:

```text
artifacts/
CASCADE_DECODING_MD_SOURCE.zip
```

Docs batches that change Markdown must regenerate
`CASCADE_DECODING_MD_SOURCE.zip` after the docs commit. The regenerated zip must
remain untracked and uncommitted. Docs commits come before zip regeneration.

Docs-batch order:

```text
edit approved docs only
validate docs diff
commit docs only
regenerate CASCADE_DECODING_MD_SOURCE.zip
leave artifacts/ and zip untracked
```

---

## Audit And Implementation Separation

Implementation batches may modify only the files explicitly authorized by the
prompt. Audit-only tasks must not modify tracked files or commit.

Audit compatibility workflows may temporarily remove and recreate approved
untracked artifacts when legacy smoke scripts require a clean artifact
inventory. That compatibility handling is not a source-code change and must end
with the approved artifact set restored.

Inventory-sensitive smokes must run only in their expected artifact state:

```text
B89I smoke: 28-artifact state
B88 smoke: 23-artifact state
B87 smoke: 22-artifact state
B85 smoke: 22-artifact state
B84 smoke: 21-artifact state
B82 smoke: 20-artifact state
B80 smoke: 17-artifact state
B79 smoke: 16-artifact state
B78 smoke: 15-artifact state
B77 smoke: 14-artifact state
```

`bounded_same_sample_paired_counts_smoke.py` must be treated as optional-heavy
and run in the `ising` conda environment.

Legacy noisy smoke scripts may print pre-existing diagnostic lines. Treat those
as compatibility exceptions only when the command exits successfully and the
final non-empty stdout line is the expected smoke `ok` line.

New controlled smokes should use strict one-line stdout. Legacy noisy smoke
exceptions remain limited to known legacy scripts and must not be expanded
without an explicit audit or repair prompt.

---

## Token And Output Management

Reports should be concise by default.

Do not paste full logs, full diffs, or full file contents unless required.

For long work, report:

```text
commands
exit codes
key result lines
changed files
next prompt
```
