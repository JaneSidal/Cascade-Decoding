# Cascade-Decoding Master Plan

## Project

Cascade-Decoding clean-room paper-faithful reference repository.

---

## Final Goal

Build a reference Cascade decoder for QEC that starts with Surface Code memory decoding and can later support broader code families.

---

## Current Phase

```text
Documentation scaffold only
```

No implementation is approved.

---

## Primary Interfaces

### Benchmark Interface

Canonical benchmark contract:

```text
dets_and_obs -> pred_obs
```

or:

```text
dets + gt_obs -> pred_obs
```

### Model Internal Interface

Candidate model path:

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

The benchmark interface and model internal interface must remain separate.

---

## Project Decisions

```text
Cascade-Decoding is a clean-room paper-faithful reference repository.
Surface Code memory decoding is first.
PyTorch reference implementation comes before native backends.
Ising-Decoding remains integration-oriented.
Ising-Decoding may later consume Cascade-Decoding through an adapter.
```

---

## Future Work

```text
BB Code support
qLDPC support
generalized convolution
C++ backend
CUDA backend
Kokkos backend
native bindings
TensorRT or other inference acceleration
```

---

## Non-Goals For Scaffold

```text
no model implementation
no tests
no benchmark run
no performance claims
no Ising-Decoding adapter implementation
```
