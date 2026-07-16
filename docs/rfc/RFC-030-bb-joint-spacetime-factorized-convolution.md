# RFC-030: BB Joint Spacetime Factorized Convolution

## Status

Approved by explicit user implementation direction on 2026-07-16.

## Scope

Replace the bottleneck BB block's separable spatial factorization plus
shared temporal `Conv1d` with the paper-described joint spacetime bipartite
factorization.

## Confirmed Facts

- The paper describes a direct BB check-to-check kernel with 22 spatial
  neighbors across 3 temporal offsets, for 66 relations.
- The factorized kernel uses check-to-data followed by data-to-check.
- Each factorized hop has 6 spatial neighbors across 2 temporal offsets, for
  12 learned relations per hop.
- The six spatial relation families are the three A terms followed by the
  three B terms. X/Z check basis and A/B data branch determine where those
  shared spatial relations are used; independently parameterizing every
  basis/branch combination would no longer be a six-spatial-relation kernel.
- The previous bottleneck implementation used six spatial weights per
  hop followed by a shared three-tap temporal `Conv1d`. That operation cannot
  express relation-dependent temporal weights.

## Project Decisions

- Store 12 weights per hop with flattened relation id
  `temporal_slot * 6 + spatial_relation_id`.
- Use source-time convention `source[t + temporal_offset]` with zero padding.
- Use check-to-data offsets `(0, +1)` and data-to-check offsets `(-1, 0)`.
  Their composition gives the centered direct temporal support
  `(-1, 0, +1)`, matching the previous three-tap receptive field.
- Remove the separate temporal `Conv1d` from the bottleneck block.
- Use sum aggregation, matching convolution semantics. Do not divide each hop
  by Tanner-graph degree.
- Keep X/Z basis, A/B data branch, hop direction, spatial term, and temporal
  offset explicit in public relation metadata. X/Z and A/B remain usage
  metadata rather than additional learned relation axes.
- Use the joint spacetime bottleneck block as the only BB spacetime backbone.
  Do not retain a separable full-width compatibility block or block-style selector.

## Hypotheses

- Swapping the two temporal offset pairs between the hops preserves the same
  composite temporal receptive field but need not produce identical learned
  dynamics.
- A future fused Triton spacetime kernel may reduce launch and intermediate
  overhead. No speed claim follows from this semantic correction.

## Validation

- Assert 12 learned relation matrices per hop.
- Compare the joint operation with a direct manual PyTorch reference.
- Verify boundary zero padding, output shape, finite forward values, and finite
  gradients for input and all 24 per-layer relation matrices.
- Re-run the existing bottleneck CPU smoke.
- When CUDA is available, compare PyTorch and Triton bottleneck forward
  and backward results.

## Future Work

- Confirm the temporal offset orientation against author code if it becomes
  public; retain this RFC's centered convention until then.
- Fuse temporal gathering and relation scatter in a native Triton kernel.
- Repeat FP32/BF16 production-shape, compile, DDP, stability, resume, and
  controlled timing validation.
