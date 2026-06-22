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
measured-comparison pipeline audited complete through Audit-053
```

The bounded artifact pipeline is a controlled smoke-scale workflow. It may
create approved untracked artifacts under `artifacts/`, but it must not be
treated as a paper reproduction, benchmark conclusion, performance conclusion,
or model-vs-PyMatching conclusion.

The current final bounded report is an existing-artifact draft. It remains a
generated artifact, not project documentation.

Measured-comparison extension workflow:

```text
controlled paper-reference metadata
comparability matrix
measured-comparison report draft
final claim-language audit
```

This extension is a controlled documentation and artifact boundary. It records
paper-reference metadata and condition-alignment status only. Metric-level
comparison remains closed, paper-result recreation is not assessed, and future
protocol is required before any aligned comparison or reproduction protocol.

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
remain untracked and uncommitted.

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
prompt. Audit tasks must not modify tracked files or commit.

Audit compatibility workflows may temporarily remove and recreate approved
untracked artifacts when legacy smoke scripts require a clean artifact
inventory. That compatibility handling is not a source-code change and must end
with the approved artifact set restored.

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
