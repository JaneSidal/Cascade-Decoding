# RFC-012: Benchmark Harness Policy

## Status

Draft

## Scope

This RFC defines the policy boundary for a future benchmark harness.

This document does not approve benchmark implementation, runtime timing, result artifacts, large-shot evaluation, checkpoint save/load, or performance claims.

---

## 1. Current Approved State

Current approved state:

```text
tiny evaluation smoke may compute LER as smoke-only sanity
tiny PyMatching comparison smoke may compute two independent LER sanity values on tiny samples
no benchmark harness is approved
no runtime timing is approved
no persistent metrics/results are approved
no performance claims are approved
```

Current smoke checks validate interfaces only. They do not characterize decoder quality, runtime, scaling, or relative behavior.

---

## 2. Benchmark Definition

A benchmark is any workflow that intends to characterize model or baseline behavior across:

```text
multiple distances
multiple rounds
multiple physical error rates
repeated seeds
large shot counts
runtime measurements
result aggregation
comparison tables
plots
saved metrics
claims about speed, accuracy, LER, or relative performance
```

Boundary statements:

```text
tiny smoke is not benchmark
evaluation is not benchmark
PyMatching comparison smoke is not benchmark
```

A future benchmark harness must be approved separately from smoke validation.

---

## 3. Required Benchmark Dimensions

A future benchmark harness must explicitly define:

```text
code family / task
memory basis
distance list
rounds list
shots per point
seed list
noise model
noise parameters
model config
threshold config
PyMatching configuration
detector error model configuration
correlated vs uncorrelated baseline status
failure definition
logical error rate definition
uncertainty / confidence interval policy
runtime measurement policy
artifact output policy
allowed result language
```

Without these dimensions, benchmark output is underspecified and must not be used for claims.

---

## 4. Runtime Timing Policy

Runtime timing is not approved by RFC-012 alone.

Future runtime timing requires:

```text
warmup policy
number of repetitions
device metadata
CPU/GPU distinction
synchronization policy for torch/GPU
whether data transfer is included
whether compile/cold-start overhead is included
separation of model inference time, PyMatching time, and end-to-end time
```

Timing must not be added implicitly to evaluation, comparison, or smoke scripts.

---

## 5. LER And Statistical Policy

Future LER benchmark work requires:

```text
minimum shots policy
seed aggregation policy
confidence interval or credible interval definition
zero-failure handling policy
reporting of numerator/denominator
explicit distinction between smoke sanity and statistical estimate
```

Tiny smoke LER values are sanity checks only.

Statistical estimates require an approved protocol and audit.

---

## 6. Artifact Policy

RFC-012 does not create result artifacts.

Future benchmark artifacts require separate approval compatible with RFC-009.

Persistent outputs may include only after approval:

```text
metrics JSON/JSONL
CSV
plots
run metadata
```

Large binary artifacts, generated samples, and checkpoints must not be committed.

`CASCADE_DECODING_MD_SOURCE.zip` remains regenerated after docs changes but untracked.

---

## 7. Safety And Claim Policy

Allowed language:

```text
benchmark harness policy
future benchmark harness
dry-run benchmark
smoke-only sanity
no performance claim
```

Forbidden without future approval:

```text
LER improved
model outperformed PyMatching
speedup
runtime improvement
reproduced paper result
state-of-the-art
production-ready
real training result
```

---

## 8. Future Staged Plan

Possible future stages:

```text
B37A:
    benchmark harness skeleton implementation
    config parsing / bounded dry-run structure only
    no timing
    no result artifacts
    no large shots
    no performance claim

B38:
    benchmark dry-run smoke
    tiny dimensions only
    no timing or claim unless separately approved

B39:
    checkpoint format policy

B40:
    checkpoint save/load smoke

Later:
    real benchmark only after artifact, runtime, and statistical policies are implemented and audited
```

Each stage requires explicit approval before implementation.

---

## 9. Required Audit Gates

Audit gates are required:

```text
after benchmark harness skeleton
before runtime timing
before persistent result artifacts
before large-shot evaluation
before any result table or plot
before any performance language
before checkpoint save/load
```

Each audit should confirm that benchmark, runtime, artifact, evaluation, comparison, and claim boundaries remain separate.

---

## 10. Non-Goals

This RFC does not approve:

```text
benchmark harness implementation
runtime timing implementation
large-shot evaluation
repeated seed sweep
persistent metric artifacts
result tables
plots
checkpoint save/load
performance claim
paper reproduction claim
```

---

## 11. Expected Next Step

Review this policy before approving any benchmark harness skeleton.

The next benchmark-related implementation batch, if approved, should remain bounded to structure/config parsing or dry-run flow and must avoid timing, result artifacts, large-shot sweeps, and claim language.
