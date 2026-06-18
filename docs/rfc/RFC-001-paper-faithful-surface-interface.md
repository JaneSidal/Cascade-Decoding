# RFC-001: Paper-Faithful Surface Interface

## Status

Draft.

## Scope

Define the paper-faithful Cascade model interface for Surface Code memory decoding.

No implementation is approved by this RFC.

No performance claims are made.

---

## Project Decisions

The initial model interface should target:

```text
raw detector lattice
embedding
geometry-aware convolution
check-to-data scatter
logical-support pooling
logical observable head
```

The model internal interface is separate from the benchmark interface.

---

## Hypotheses

The exact detector lattice layout, geometry metadata, and logical-support mask shapes remain unresolved.

---

## Future Work

```text
define raw detector lattice shape
define geometry metadata
define valid-site masks
define boundary masks
define logical-support masks
define loss and evaluation contract
```

## Non-Goals

```text
BB Code implementation
qLDPC implementation
generalized convolution implementation
native backend implementation
performance claims
```
