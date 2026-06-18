# Prompt Templates

## Universal Codex Prefix

```text
Read AGENTS.md, HARNESS.md, and CASCADE_DECODING_MASTER_PLAN.md first.
Follow the project rules.
Do not implement code unless explicitly approved.
Separate Confirmed Facts, Project Decisions, Hypotheses, and Future Work.
Report files changed and git status.
```

## RFC Review Prompt

```text
Current task: RFC review only.
Do not implement code.
Do not create model files.
Do not add tests.
Do not make performance claims.

Review:
- docs/rfc/<RFC>.md

Report:
1. Confirmed Facts
2. Project Decisions
3. Hypotheses
4. Future Work
5. Approval blockers
6. Recommended next step
```

## Documentation Prompt

```text
Current task: documentation only.
Do not implement code.
Do not add tests.
Do not run benchmarks.

Update only the requested documentation files.
Report changed files and git status.
```
