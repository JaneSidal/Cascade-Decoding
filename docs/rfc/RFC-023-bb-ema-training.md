# RFC-023: BB EMA Training and Validation

## Status

Approved by user direction on 2026-07-14.

## Scope

This RFC adds opt-in exponential moving average (EMA) weights to the
optimizer-step BB diagnostic path. The optimizer and learning-rate behavior
remain unchanged.

## Project Decisions

- Add `--ema-decay`; zero disables EMA and preserves legacy behavior.
- Update EMA weights after every optimizer update.
- Add `--validate-with-ema`; it requires a positive EMA decay.
- When enabled, use EMA weights for validation metrics and best-checkpoint
  selection.
- Save the raw training weights as the primary checkpoint.
- Save EMA weights as a standard loadable companion checkpoint with an `_ema`
  suffix.
- Keep checkpoint resume model-only. Optimizer, EMA, scheduler, step, and RNG
  state are not restored.
- Support EMA only in optimizer-step training mode.

## Checkpoint Contract

```text
<name>.pt       raw model weights
<name>_ema.pt   EMA model weights for evaluation
```

## Claim Boundary

EMA is a controlled training capability. It does not establish improved LER or
calibration without paired fresh evaluation.
