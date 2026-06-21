# RFC-011: PyMatching Comparison Policy

## Status

Draft

## Scope

This RFC defines the policy boundary for future PyMatching comparison work.

This document does not approve PyMatching implementation, comparison execution, benchmark execution, persistent comparison artifacts, or performance claims.

---

## 1. Current Approved State

Current approved state:

```text
tiny evaluation smoke may compute LER as a smoke-only sanity check
no PyMatching comparison has been approved
no benchmark harness has been approved
no persistent metric artifacts are approved
no runtime/LER improvement claims are approved
```

Current evaluation path:

```text
controlled Stim generator
-> StimSupervisedBatch
-> torch inference under no_grad
-> logits
-> pred_obs via threshold utility
-> LER via pure metric
```

This path is smoke-only and does not establish model quality, runtime, or baseline comparison claims.

---

## 2. PyMatching Comparison Intent

A future PyMatching comparison may compare:

```text
model prediction/evaluation path
PyMatching baseline path
```

This requires explicit implementation approval.

PyMatching comparison is not the same as benchmark unless a benchmark protocol is also approved.

Tiny comparison smoke may be useful for interface validation, but it must not be described as a benchmark or as evidence of model performance.

---

## 3. Required Comparison Dimensions

Before any comparison implementation, the project must specify:

```text
code family / task:
    surface_code:rotated_memory_x
    surface_code:rotated_memory_z

distance
rounds
shots
seed or seed list
noise model and noise parameters
memory basis
threshold config for model predictions
definition of failure / logical observable mismatch
confidence interval or uncertainty policy
whether results are smoke-only, evaluation-only, or benchmark
```

Without these dimensions, comparison output is ambiguous and must not be interpreted as scientific evidence.

---

## 4. Baseline Separation

The following baseline modes must be distinguished:

```text
uncorrelated PyMatching
correlated PyMatching
```

Required baseline metadata:

```text
PyMatching configuration
detector error model generation policy
whether detector error model decomposition is used
whether correlated matching is enabled
noise assumptions used to create the baseline
```

Detector error model generation policy must be specified before implementation.

Correlated matching or detector error model decomposition requires separate approval if it is not already covered by an approved batch.

---

## 5. Evaluation vs Benchmark

Evaluation:

```text
may compute LER on tiny samples
no runtime claim
no baseline claim
no improvement claim
```

Benchmark:

```text
requires benchmark policy/harness
requires runtime protocol
requires sample size policy
requires reproducibility metadata
requires artifact policy
requires explicit no-claim or claim language control
```

Evaluation smoke can check that interfaces connect. Benchmark work requires additional approval.

---

## 6. Result Language Policy

Allowed language:

```text
PyMatching comparison policy
future baseline comparison
tiny comparison smoke
sanity check
no benchmark
no performance claim
```

Forbidden without future approval:

```text
LER improved
outperformed PyMatching
benchmark result
speedup
reproduced paper result
runtime improvement
model is better than baseline
```

---

## 7. Artifact Policy

RFC-011 does not approve:

```text
result JSON
result CSV
plots
large sample outputs
persistent comparison artifacts
benchmark artifacts
```

Persistent comparison artifacts require RFC-009-compatible artifact approval.

Large sample outputs must not be committed.

`CASCADE_DECODING_MD_SOURCE.zip` remains regenerated after docs changes but untracked.

---

## 8. Future Staged Plan

Possible future stages:

```text
B36A or later:
    tiny PyMatching comparison smoke, if approved
    very small shots only
    no benchmark
    no performance claim

B37:
    benchmark harness skeleton

B38:
    benchmark dry-run

Later:
    real comparison only after benchmark/artifact/reproducibility policies
```

These stages require explicit approval before implementation.

---

## 9. Required Audit Gates

Audit gates are required:

```text
after any PyMatching comparison smoke
before any benchmark harness
before any runtime timing
before any persistent comparison artifact
before any performance language
```

Each audit should confirm that comparison, evaluation, benchmark, artifact, and result-language boundaries remain separate.

---

## 10. Non-Goals

This RFC does not approve:

```text
PyMatching implementation
PyMatching comparison execution
benchmark implementation
runtime timing
large-shot evaluation
persistent metric artifacts
LER improvement claim
runtime claim
performance claim
paper reproduction claim
```

---

## 11. Expected Next Step

Review this policy before approving any PyMatching comparison smoke or baseline adapter behavior.

Any future comparison implementation should start as tiny smoke-only interface validation and must not be combined with benchmark or performance-claim work.
