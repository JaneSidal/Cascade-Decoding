# RFC-031: BB Self Relation And Native Spacetime Triton

## Status

Approved by explicit user implementation direction on 2026-07-16.

## Confirmed Facts

- The generalized-convolution equation contains an independently learned self
  transformation in addition to neighbor sums.
- An identity residual connection is not an independently learned self
  transformation.
- The old Triton primitive consumed already gathered `(N,E,H)` features, folded
  time into `N`, and used a PyTorch autograd replay for backward.
- The bottleneck path uses sum aggregation after RFC-030. The removed
  full-width compatibility block no longer defines an alternate aggregation path.

## Project Decisions

- Add one learned bottleneck-width `self_weight` per BB paper block and add
  `reduced @ self_weight` to the factorized neighbor update before projection
  back to width H.
- Add a fused spacetime Triton primitive whose input is `(B,T,S,H)`. The kernel
  loads source node, temporal neighbor, relation matrix, and destination from
  compact index tables without materializing `(B,T,E,H)` gathers.
- Implement native Triton gradients for source features and relation weights.
  Edge indices, temporal offsets, and destination count are non-differentiable.
- Accumulate forward outputs and gradients in FP32 and cast at the Python API
  boundary.
- Retain the old spatial scatter API only for its existing isolated smoke and
  compatibility; the bottleneck Triton path must not use it.

## Validation

- PyTorch semantic comparison for the learned self matrix.
- All self, neighbor, and input gradients finite and nonzero in CPU smoke.
- Static compilation when Triton/CUDA is unavailable.
- On CUDA, compare fused Triton forward, input gradient, and weight gradient
  against the PyTorch joint-spacetime reference in FP32 before training use.

## Hypotheses

- The first native kernels prioritize semantic fidelity, not final performance;
  controlled profiling may motivate different tiling or reduced atomics.

## Future Work

- CUDA FP32 and BF16 numerical validation at production widths.
- Fuse or otherwise optimize the learned self transform if profiling supports it.
- Add compile, DDP, stability, checkpoint-resume, and timing validation.
