# RFC-034: BB Full Training Checkpoint Resume

## Status

Approved by the user's explicit end-to-end execution direction on 2026-07-16.

## Confirmed Facts

- Existing BB diagnostic checkpoints store model weights and metadata only.
- Resume currently reloads model weights but recreates optimizer, scheduler, and
  EMA state and restarts the optimizer-step loop at one.
- This is not an exact long-training continuation.

## Project Decisions

- Permit full training-state fields in the current checkpoint schema.
- Raw training checkpoints store model, optimizer, scheduler, EMA, optimizer
  step, and metric snapshot. EMA-only export checkpoints remain inference
  artifacts and need not duplicate optimizer state.
- Resume requires optimizer state for a training checkpoint, restores scheduler
  and EMA when configured, and continues from `checkpoint_step + 1`.
- A resumed run's `--training-steps` is interpreted as the final target step.
- Resume fails closed on missing or incompatible required state.
- Add a deterministic execution flag for exact reproducibility gates; production
  performance runs may leave it disabled and report numerical tolerances instead.
- Preserve MuP `infshape` parameter metadata when constructing EMA models.

## Validation

- Compare uninterrupted and interrupted/resumed runs using fixed cached input,
  identical seed, and identical final optimizer step.
- Compare model, optimizer, scheduler, EMA, logits, and final loss.

## Future Work

- Persist on-the-fly sampler/buffer RNG state for exact fresh-data continuation.
- Validate multi-rank checkpoint/resume after CUDA becomes available.
