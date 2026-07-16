# RFC-019: Same-Sample Checkpoint Evaluation

## Status

Approved by user direction on 2026-07-13.

## Scope

This RFC approves reusing one freshly generated evaluation batch when multiple
BB checkpoints are compared in one `--eval-only --eval-checkpoints` invocation.
It does not approve benchmark, paper-comparison, or general performance claims.

## Confirmed Fact

The previous loop advanced one compiled Stim sampler once per checkpoint. As a
result, checkpoints in one command received different shots even when their
reported seed values matched.

## Project Decisions

- One invocation generates exactly one fresh evaluation batch.
- Every listed checkpoint is evaluated on that same in-memory batch.
- All listed checkpoints must have the requested `--rounds` value.
- The recorded evaluation seed is `--seed + 7000` and is checkpoint-independent.
- A later independent confirmation must use a different `--seed` and a fixed
  threshold selected from calibration.

## Claim Boundary

Same-sample evaluation supports a fair diagnostic comparison only. Calibration
results remain selection data and are not an unbiased final LER estimate.
