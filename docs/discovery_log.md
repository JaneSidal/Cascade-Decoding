# Discovery Log

## Purpose

Record confirmed facts, hypotheses, and future verification tasks for Cascade-Decoding.

---

## Status Tags

```text
Confirmed
Project Decision
Hypothesis
Future Work
Rejected
```

---

## Discovery 001

Date: 2026-06-18

Status:

```text
Project Decision
```

Observation:

Cascade-Decoding starts as a documentation-only clean-room paper-faithful reference repository.

Decision:

```text
Surface Code memory decoding first.
PyTorch reference implementation later.
No implementation is approved by the scaffold.
```

---

## Discovery 002

Date: 2026-06-18

Status:

```text
Project Decision
```

Observation:

The benchmark interface and model internal interface must remain separate.

Benchmark interface:

```text
dets_and_obs -> pred_obs
or
dets + gt_obs -> pred_obs
```

Candidate model internal path:

```text
raw detector lattice -> embedding -> geometry-aware convolution -> check-to-data scatter -> logical-support pooling -> logical observable head
```
