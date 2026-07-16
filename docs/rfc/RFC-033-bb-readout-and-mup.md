# RFC-033: BB Readout And MuP

## Status

Approved by explicit user implementation direction on 2026-07-16.

## Confirmed Facts

- The paper readout uses logical-support average pooling followed by a two-layer
  MLP with hidden width `2H` and one logit per observable.
- The previous BB readout concatenated support mean, attention pooling,
  observable embedding, global check mean, and global data mean, producing a
  `5H -> H -> 1` custom head.
- The paper states that width scaling uses maximal-update parameterization.
- Standard Xavier initialization plus ordinary AdamW is not a MuP contract.

## Project Decisions

- Remove attention pooling, observable embeddings, and global check/data
  features from the BB readout.
- Apply a shared `H -> 2H -> 1` MLP independently to every logical-support mean.
- Use SiLU as a project activation decision; bias remains enabled and dropout
  remains absent because those details are not fixed by the reviewed text.
- Keep mean-over-time before logical-support pooling as an explicit project
  decision pending confirmation of the paper's exact temporal reduction.
- Add optional official `mup` package integration for BB spacetime training:
  `set_base_shapes(target, base, delta)`, `MuReadout`, MuP-aware initialization
  rescaling, and `MuAdamW` parameter groups.
- Require an explicit positive base hidden width. Delta width is `2 * base` and
  must satisfy the same bottleneck divisibility. Base, delta, and target models
  have identical depth, geometry, and non-width configuration.
- MuP is opt-in and fails closed if the optional dependency is unavailable.
- Store MuP enablement, base width, and delta width in checkpoint/run metadata.

## Validation

- Assert head shapes `H -> 2H -> 1` and per-observable output shape.
- Confirm logits depend only on support-pooled representations.
- Verify pooling/head gradients are finite.
- With the optional package installed, verify every parameter has `infshape`,
  MuAdamW produces width-scaled groups, and base-width behavior matches standard
  parameterization.
- A coordinate check across widths is required before claiming MuP correctness
  for training dynamics.

## Hypotheses

- Official package integration supplies the intended scaling mechanics, but
  architecture-specific MuP correctness remains unconfirmed until coordinate
  checks pass.

## Future Work

- Run coordinate checks over at least three widths.
- Tune learning rate at the base width before transferring it.
- Validate MuP with BF16, compile, DDP, resume, and production shapes.
