# RFC-026: BB Accelerated Backbone

## Status

Approved by user direction on 2026-07-15.

## Scope

Add an opt-in paper-style bottleneck backbone, `torch.compile`, and an
experimental Triton factorized-convolution backend for BB spacetime training.

## Project Decisions

- The BB spacetime decoder uses the bottleneck block exclusively. The previous
  full-width block and its checkpoint-selection option are removed.
- Add a bottleneck block with `H -> H/4 -> H` projections, pre-activation
  normalization/SiLU, and a residual scaled by `1/sqrt(2L)`.
- Perform the factorized check-data-check and temporal operations at bottleneck
  width.
- Add an opt-in `torch.compile` mode after model construction and before DDP.
- Add a backend selector: `pytorch` remains the reference and `triton` is an
  optional CUDA-only accelerated path.
- The Triton path must compare forward outputs and input/weight gradients with
  the PyTorch reference before use in training.
- Fail closed when Triton is requested without CUDA or the Triton package.
- Record block style, bottleneck ratio, compile mode, and convolution backend
  in checkpoints and metric artifacts.

## Triton Staging

The first Triton implementation targets the regular relation-weighted
check-data scatter primitive. It may use a PyTorch reference fallback for
backward until a native backward kernel passes gradient comparison. Such a
fallback is functional validation, not a training-speed claim.

## Claim Boundary

Architecture and kernel alignment do not establish paper reproduction or a
speedup. Performance language requires an eager/compiled/Triton benchmark on
the same A100 input shapes after numerical validation.
