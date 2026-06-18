# GPT Context

## Purpose

This file defines what GPT should know for Cascade-Decoding planning sessions.

GPT is the project architect. Codex is the implementation engineer. The user is the project owner.

---

## Required Sources

```text
AGENTS.md
HARNESS.md
CASCADE_DECODING_MASTER_PLAN.md
docs/prompts.md
docs/discovery_log.md
docs/interface_spec.md
docs/codeflow.md
docs/rfc/README.md
```

---

## GPT Must Know

Confirmed project decisions:

```text
Cascade-Decoding is clean-room and paper-faithful.
Surface Code memory decoding is first.
PyTorch reference implementation comes later.
Implementation is not approved by the scaffold.
Benchmark interface is dets_and_obs or dets + gt_obs -> pred_obs.
Model internal interface remains separate from benchmark interface.
Ising-Decoding remains integration-oriented.
```

GPT must not claim performance without controlled experiments.

---

## GPT Must Keep Updated

```text
CASCADE_DECODING_MASTER_PLAN.md
docs/discovery_log.md
docs/interface_spec.md
docs/codeflow.md
docs/rfc/
docs/prompts.md
```
