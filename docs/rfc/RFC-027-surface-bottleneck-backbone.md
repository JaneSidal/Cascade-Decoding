# RFC-027: Surface Bottleneck Backbone

## Status

Approved by user direction on 2026-07-16.

## Scope

Replace the Surface Code decoder's full-width Conv3D stack with the
paper-style pre-activation bottleneck residual backbone.

## Confirmed Facts

- The current Surface backbone is a stack of full-width `Conv3d(H, H)` and
  ReLU layers.
- Its input and output tensors have shape `(B, H, R, d+1, d+1)`.
- The Cascade paper describes a pre-activation bottleneck residual block whose
  code-specific convolution operates at reduced width.

## Project Decisions

- The Surface backbone is bottleneck-only; do not retain a legacy block-style
  selector or full-width Conv3D/ReLU implementation.
- Add `bottleneck_ratio`, defaulting to 4.
- Require `hidden_dim` to be divisible by `bottleneck_ratio` for the paper
  bottleneck path.
- Implement each paper block as:

```text
BN -> SiLU -> 1x1x1 project H -> H/b
BN -> SiLU -> code-specific Conv3D H/b -> H/b
BN -> SiLU -> 1x1x1 project H/b -> H
scaled residual add with scale 1/sqrt(2L)
```

- Preserve `(B, H, R, d+1, d+1)` across every complete block.
- Do not change embedding, check-to-data scatter, logical-support pooling, or
  observable head behavior in this RFC.

## Required Validation

- For `H=128`, ratio 4 produces bottleneck width 32.
- Non-divisible hidden dimensions fail clearly.
- Every paper block preserves shape.
- Every paper block has finite nonzero gradients on its projection and Conv3D
  parameters in a bounded smoke test.
- Residual scale equals `1/sqrt(2L)`.
- The integrated Surface decoder completes forward and backward with the paper
  bottleneck.

## Claim Boundary

This change aligns the Surface backbone block structure with the paper. It does
not by itself establish a paper reproduction, numerical equivalence,
performance improvement, or full readout alignment. Learned check-to-data
convolution and the paper's two-layer observable head remain separate work.

Existing checkpoints produced by the removed full-width Surface backbone are
not architecture-compatible with this bottleneck-only model.

## Hypotheses

- Operating Conv3D at bottleneck width should reduce parameter count and
  activation memory, but controlled measurement is required.

## Future Work

- Measure bottleneck parameter and activation memory at production shapes.
- Validate production Surface shapes and mixed precision.
- Specify the paper-aligned learned check-to-data convolution.
- Specify the paper-aligned two-layer observable head.
