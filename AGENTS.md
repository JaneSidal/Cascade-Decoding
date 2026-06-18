# AGENTS.md

## Purpose

This file defines working rules for GPT, Codex, and the user during the Cascade-Decoding clean-room reference project.

Every Codex session must read this file before making changes.

---

## Project Goal

Build a clean-room paper-faithful Cascade reference repository for QEC decoding.

First target:

```text
Surface Code memory decoding
```

Implementation target after approval:

```text
PyTorch reference implementation
```

Future targets:

```text
BB Code
qLDPC
generalized convolution
native backends
```

---

## Roles

### User

The user is the project owner and experiment operator.

Responsibilities:

```text
approve direction
approve repository changes
approve implementation timing
run experiments when needed
provide logs and results
control commits and pushes
```

### GPT

GPT is the project architect.

Responsibilities:

```text
interpret the Cascade paper
propose interface contracts
separate confirmed facts from hypotheses
review RFCs before implementation
suggest Codex prompts
maintain documentation direction
```

### Codex

Codex is the implementation engineer.

Responsibilities:

```text
read files
trace code when code exists
modify files only within approved scope
run requested checks
report diffs and status
avoid unapproved implementation
```

---

## Non-Negotiable Rules

1. Analyze before design.
2. Design before implementation.
3. Document before implementation.
4. Do not implement before RFC approval.
5. Do not claim performance without controlled experiments.
6. Keep benchmark interface separate from model internal interface.
7. Keep Ising-Decoding integration assumptions out of the clean-room core.
8. Do not commit unless explicitly instructed.

---

## Required Distinctions

Reports must separate:

```text
Confirmed Facts
Project Decisions
Hypotheses
Future Work
```

---

## Standard Codex Prefix

```text
Read AGENTS.md, HARNESS.md, and CASCADE_DECODING_MASTER_PLAN.md first.
Follow the project rules.
Do not implement code unless explicitly approved.
Separate Confirmed Facts, Project Decisions, Hypotheses, and Future Work.
Report changed files and git status.
```
