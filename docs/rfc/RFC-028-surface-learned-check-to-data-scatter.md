# RFC-028: Surface Learned Check-To-Data Scatter

## Status

Approved by user direction on 2026-07-16.

## Scope

Replace the Surface decoder's fixed, unweighted check-to-data mean scatter
with a learned relation-weighted convolution over the geometry-provided
check-to-data offsets.

## Confirmed Facts

- Surface check hidden has shape `(B, H, R, d+1, d+1)`.
- Surface geometry records aligned `check_to_data_map` and
  `check_to_data_relations` entries.
- The current rotated geometry uses four diagonal relations: `(-1,-1)`,
  `(-1,+1)`, `(+1,-1)`, and `(+1,+1)`.
- The removed scatter copied one check vector to every adjacent data qubit and
  averaged contributions without learned weights.

## Project Decisions

- The Surface decoder uses learned scatter only; do not retain a fixed-mean
  selector.
- Give each of the four diagonal relations an independent `H x H` weight.
- Transform each check-to-data message with the weight selected by its
  geometry relation.
- Sum transformed messages at each destination data qubit, matching standard
  convolution accumulation.
- Preserve time and return shape `(B, R, d^2, H)`.
- Remove the obsolete `check_to_data_aggregation` Surface decoder setting.

## Mathematical Contract

```text
m[c -> q] = h_check[c] W_relation(c,q)
h_data[q] = sum_{c in N(q)} m[c -> q]
```

The weight tensor has shape `(4, H, H)` and is initialized independently per
relation with Xavier uniform initialization.

## Required Validation

- All four geometry relations are present and used.
- Learned output matches a direct PyTorch reference computation.
- Output shape is `(B, R, d^2, H)`.
- Boundary degree-2 and bulk degree-4 destinations are both supported.
- Input and every relation weight receive finite, nonzero gradients.
- The integrated Surface decoder completes forward and backward.

## Claim Boundary

This implements a learned direction-sensitive check-to-data convolution
consistent with the paper's described final scatter. Exact equivalence to an
unreleased or external implementation is not established. This change does
not establish paper reproduction or a performance claim.

## Future Work

- Validate production Surface shapes and mixed precision.
- Benchmark a vectorized or custom-kernel implementation after numerical
  validation.
- Align the observable head with the paper's two-layer MLP.
