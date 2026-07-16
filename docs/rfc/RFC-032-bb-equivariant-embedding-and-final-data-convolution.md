# RFC-032: BB Equivariant Embedding And Final Data Convolution

## Status

Approved by explicit user implementation direction on 2026-07-16.

## Confirmed Facts

- The paper describes a lightweight syndrome-to-H embedding and emphasizes
  translation-equivariant BB processing.
- A learned absolute torus-site embedding is not translation equivariant in
  general.
- The previous BB embedding added absolute site and absolute time embeddings.
- The paper applies a final learned geometry-aware convolution from check sites
  to data qubits after the backbone.
- The previous readout used one edge-independent `Linear(H,H)` followed by
  degree mean aggregation.

## Project Decisions

- Embed detector bits with a shared two-entry bit embedding and retain a shared
  X/Z check-basis embedding. Remove absolute site and time embeddings.
- Keep detector masking after embedding.
- Replace the readout Linear with twelve typed spatial relation matrices of
  shape `(12,H,H)` and sum incoming check contributions at each data qubit.
- Define final relation id by X/Z check source, A/B data destination, and the
  three term indices: `(check_basis * 2 + data_branch) * 3 + term_index`.
  This final-scatter schema is separate from the backbone hop's six spatial
  relation families; the paper evidence reviewed here does not fix the final
  scatter's weight-sharing count.
- Keep `mean_over_time` after the final spatial scatter as a project readout
  policy until the paper's exact final temporal reduction is confirmed.
- Do not add degree normalization to the final learned convolution.

## Validation

- Verify embedding spatial translation equivariance on the BB torus.
- Verify time-shift equivariance away from mask/boundary changes.
- Compare final Check-to-Data output with a manual relation-weighted sum.
- Verify all twelve final relation matrices receive finite nonzero gradients.
- Re-run BB decoder and bottleneck smoke tests.

## Hypotheses

- Removing absolute time embeddings may change optimization behavior even
  though it removes an unsupported positional signal.

## Future Work

- Confirm the final temporal reduction and whether the final scatter itself
  uses temporal offsets against author code if released.
- Add an optimized Triton final-scatter path only after semantic validation.
- Repeat checkpoint, production-shape, BF16, compile, DDP, and timing tests.
