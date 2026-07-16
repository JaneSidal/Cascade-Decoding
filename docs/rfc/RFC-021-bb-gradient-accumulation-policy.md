# RFC-021: BB Gradient Accumulation Policy

## Status

Approved by user direction on 2026-07-14.

## Scope

This RFC approves gradient accumulation for the optimizer-step BB training path
in `scripts/run_bb_training_diagnostic.py`. Its immediate use is to preserve an
effective global batch of 128 while Stage 23 uses only GPUs 4 and 5.

## Confirmed Facts

- In DDP training, `--batch-size` is the global micro-batch before accumulation.
- The existing `--training-steps` value counts optimizer updates.
- Changing four-GPU global batch 128 x 20,000 updates to two-GPU global batch
  64 x 40,000 updates preserves total shots but doubles optimizer updates.
- DDP averages gradients across ranks, while gradient accumulation must average
  gradients across micro-batches before the optimizer update.

## Project Decisions

- Add `--gradient-accumulation-steps`, with default 1.
- Support accumulation only in `--training-steps` mode.
- Define effective global batch as `batch_size * gradient_accumulation_steps`.
- Divide every micro-batch loss by the accumulation count before backward.
- Suppress DDP gradient synchronization for all but the final micro-batch.
- Apply gradient clipping once, after accumulation and before optimizer update.
- Keep `--training-steps` as optimizer-update count.
- Count `samples_seen` using the effective global batch.
- Compute validation-time train diagnostics over the union of accumulated
  micro-batches.
- Record micro-batch and effective-batch values in the artifact.

## Stage-23 Execution Contract

```text
world size:                    2
global micro-batch:           64
local micro-batch per GPU:    32
gradient accumulation steps:   2
effective global batch:      128
optimizer updates:         20000
total fresh train shots:  2560000
```

This matches the intended four-GPU `global batch 128 x 20,000 updates` schedule
in effective batch, optimizer updates, and total train-shot count. It does not
claim bitwise-identical floating-point trajectories.

## Failure Policy

The script fails closed when the accumulation count is non-positive or when an
accumulation count other than one is requested in epoch mode.

## Claim Boundary

Gradient accumulation is an execution and experiment-control capability. It
does not establish throughput equivalence, convergence equivalence, LER
improvement, or a model-capacity claim without controlled results.
