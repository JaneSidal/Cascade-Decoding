# Interface Specification

## Status

Draft.

No implementation is approved.

---

## Confirmed Facts

The repository is initialized as documentation-only.

---

## Project Decisions

### Benchmark Interface

Canonical benchmark interface:

```text
dets_and_obs -> pred_obs
```

or:

```text
dets + gt_obs -> pred_obs
```

Meaning:

```text
dets: detector events
gt_obs: ground-truth logical observable bits
pred_obs: predicted logical observable bits
```

### Model Internal Interface

The model internal interface is separate from the benchmark interface.

Candidate internal path:

```text
raw detector lattice
embedding
geometry-aware convolution
check-to-data scatter
logical-support pooling
logical observable head
```

---

## Hypotheses

The exact detector tensor layout, geometry metadata, mask API, and logical-support pooling contract remain unresolved.

---

## Future Work

```text
geometry contract
mask contract
Surface Code detector layout
loss contract
training data contract
evaluation contract
```
