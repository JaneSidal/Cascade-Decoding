# Cascade-Decoding

Clean-room paper-faithful Cascade reference repository for quantum error correction decoding.

Initial target:

```text
Surface Code memory decoding
PyTorch reference implementation
```

This repository is documentation-only at initialization time. It does not approve or contain model implementation, tests, benchmark results, or performance claims.

## Project Direction

The core project goal is to define a paper-faithful Cascade decoder interface before implementation.

The benchmark-facing interface is intentionally separate from the Cascade model internal interface.

Benchmark canonical interface:

```text
dets_and_obs -> pred_obs
```

or:

```text
dets + gt_obs -> pred_obs
```

Candidate Cascade model internal path:

```text
raw detector lattice
↓
embedding
↓
geometry-aware convolution
↓
check-to-data scatter
↓
logical-support pooling
↓
logical observable head
```

## Relationship To Ising-Decoding

`Ising-Decoding` remains the integration-oriented repository.

This repository may later be consumed by Ising-Decoding through an adapter or backport. That adapter is future work and is not approved by this initialization.

## Future Work

```text
BB Code support
qLDPC support
generalized convolution
C++ backend
CUDA backend
Kokkos backend
native bindings
```

No performance claims are made here.
