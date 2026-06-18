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
