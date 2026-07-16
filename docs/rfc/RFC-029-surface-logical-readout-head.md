# RFC-029: Surface Logical Readout Head

## Status

Approved by user direction on 2026-07-16.

## Scope

Keep the existing per-observable logical-support average pooling and replace
the Surface decoder's single linear logit projection with the paper-described
two-layer MLP of hidden width `2H`.

## Confirmed Facts

- Data hidden enters pooling with shape `(B, R, D, H)`.
- Average pooling over each logical observable support returns
  `(B, R, O, H)`.
- The current Surface memory geometry has `O=1`.
- The removed head used one `Linear(H, 1)` after selecting the last time slice
  or averaging time.
- The paper describes a two-layer MLP with hidden dimension `2H` after logical
  support pooling.
- The paper description establishes one logit per logical observable.
- The available readout description does not specify the MLP activation, bias
  policy, or dropout policy.

## Project Decisions

- Keep logical-support average pooling unchanged.
- Use `Linear(H, 2H) -> SiLU -> Linear(2H, 1)` independently at every
  observable.
- Use SiLU as a project decision; do not present it as a confirmed paper fact
  for the readout MLP.
- Keep PyTorch's default linear bias and do not use dropout.
- Return logits with shape `(B, O)`; probability conversion remains external
  via sigmoid.
- Preserve the existing `last` and `mean` temporal aggregation contract because
  the available paper text does not specify the exact time-axis reduction.

## Required Validation

- Pooling equals a direct support-index mean reference.
- Both temporal aggregation modes return `(B, O)`.
- Head output equals a direct application of the two-layer MLP after the
  selected temporal reduction.
- Pooled input and both linear layers receive finite, nonzero gradients.
- The integrated Surface decoder completes forward and backward.

## Claim Boundary

This aligns the observable prediction MLP depth and `2H` width with the paper's
description. Activation, bias, dropout, temporal aggregation, and any
unpublished implementation details remain project decisions or open questions.
It does not establish paper reproduction or a performance claim.

Existing checkpoints containing the removed single-layer `head.proj` parameters
are not architecture-compatible with the two-layer `head.mlp` parameters.

## Future Work

- Confirm the paper's time-axis reduction from an authoritative implementation
  or additional method specification.
- Validate production shapes and mixed precision.
