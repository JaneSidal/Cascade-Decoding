# RFC-036: Code-Family Model Packages

## Status

Approved by explicit user direction on 2026-07-16.

## Confirmed Facts

- Surface and BB decoders use different tensor layouts, normalization adapters,
  projections, topology-specific convolutions, and forward signatures.
- The current Surface helper modules are stored at the generic `models/` level
  even though they are Surface-specific.
- The current BB decoder and Triton kernel are BB-specific.

## Project Decisions

- Keep independent `CascadeSurfaceDecoder` and `CascadeBBDecoder` implementations.
- Move all active Surface model modules under `models/surface/`.
- Move the BB decoder and Triton implementation under `models/bb/`.
- Preserve the stable top-level exports from `cascade_decoding.models`.
- Do not add compatibility modules at the old internal import paths.
- Do not create a `common/` package until an operation has an identical tensor
  contract and mathematical implementation in both families.
- This change moves modules and imports only; model equations, parameters,
  state-dict keys, and forward tensor contracts remain unchanged.

## Validation

- Compile active source and scripts.
- Run Surface and BB decoder smoke tests.
- Search for old internal module paths.
- Verify stable top-level exports and state-dict construction.

## Hypotheses

- None. No performance or numerical-equivalence claim is introduced.

## Future Work

- Keep the extracted BB relation, embedding, bottleneck, and readout contracts
  synchronized with the decoder-level smoke tests.
- Move genuinely shared logical pooling or observable-head primitives into a
  future `models/common/` package after contract comparison.
