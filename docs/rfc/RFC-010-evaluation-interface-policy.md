# RFC-010: Evaluation Interface Policy

## Status

Draft

## Scope

This RFC defines the evaluation interface boundary before any evaluation helper, evaluation smoke, or benchmark harness is implemented.

This document does not approve implementation, benchmark execution, PyMatching comparison, checkpoint save/load, persistent metrics files, or performance claims.

---

## 1. Current Approved State

Approved component boundaries:

```text
model:
    detector_lattice -> logits

prediction:
    logits -> pred_obs

metric:
    pred_obs + gt_obs -> LER

training:
    logits + gt_obs -> loss
    one controlled torch_train_step primitive
```

Current state:

```text
TorchCascadeSurface produces raw logits from detector_lattice.
Threshold utility converts logits to pred_obs.
Logical error rate metric consumes pred_obs and gt_obs.
Minimal supervised train smoke exists, but it is not evaluation.
No evaluation harness is approved by RFC-010 alone.
No benchmark or PyMatching comparison is approved.
```

---

## 2. Core Separation

Training path:

```text
detector_lattice + gt_obs
-> logits
-> BCEWithLogitsLoss
-> train_step
```

Prediction path:

```text
detector_lattice
-> logits
-> threshold
-> pred_obs
```

Evaluation path:

```text
pred_obs + gt_obs
-> logical error rate
```

Required boundaries:

```text
train_step must not threshold logits
train_step must not create DecodeResult
train_step must not compute LER
evaluation must not call optimizer.step
evaluation must not call backward
evaluation must not update model parameters
```

---

## 3. Evaluation Input Contract

Future evaluation helpers may consume:

```text
detector_lattice
gt_obs
model
threshold value or threshold config
```

RFC-010 does not approve implementing these helpers.

Expected meanings:

```text
detector_lattice
    model input

logits
    raw model output

pred_obs
    boolean predicted observable flips

gt_obs
    ground-truth observable flip labels

LER
    mean sample failure where any observable differs
```

---

## 4. Evaluation Output Contract

Future evaluation may produce a small result object containing:

```text
num_samples
num_observables
num_failures
logical_error_rate
threshold
optional metadata
```

Persistent metrics files require separate artifact approval.

RFC-010 does not approve metrics JSON/JSONL files, plots, result tables, or benchmark artifacts.

---

## 5. LER Computation Policy

The LER utility is already a pure metric helper.

Computing LER in a future evaluation smoke is not the same as claiming model performance.

Future evaluation smoke must use tiny samples and must be labeled as smoke-only.

No claim of improvement, benchmark result, or paper reproduction is allowed.

LER values produced in a smoke context are sanity outputs unless a separately approved evaluation or benchmark protocol says otherwise.

---

## 6. Benchmark Separation

Evaluation is not benchmark.

Benchmark requires future policy before:

```text
large shots
repeated seeds
distance scaling
runtime timing
PyMatching comparison
confidence intervals
result tables/plots
```

Required future boundaries:

```text
B36
    define PyMatching comparison policy before any baseline comparison

B37/B38
    define and dry-run benchmark harness before benchmark execution
```

---

## 7. Artifact Separation

Evaluation smoke may print concise values.

Persistent evaluation metrics require artifact policy approval.

RFC-009 governs artifacts.

RFC-010 does not approve:

```text
metrics JSON/JSONL
plots
result tables
benchmark outputs
checkpoint artifacts
```

---

## 8. Required Audit Gates

Audit gates are required:

```text
after any evaluation helper implementation
before any PyMatching comparison
before any benchmark harness
before persistent evaluation artifacts
before checkpoint save/load
```

Each audit should confirm that evaluation, benchmark, artifact, and training boundaries remain separate.

---

## 9. Suggested Future Phases

Suggested follow-up:

```text
B35A or B35 implementation follow-up:
    tiny evaluation helper / smoke only
    logits -> pred_obs -> LER on a tiny fixed or generated sample
    no benchmark
    no PyMatching
    no performance claim

B36:
    PyMatching comparison policy

B37:
    benchmark harness skeleton

B38:
    benchmark dry-run
```

These phases require explicit approval before implementation.

---

## 10. Safe Language

Allowed language:

```text
evaluation interface policy
prediction/evaluation boundary
tiny evaluation smoke
metric computation smoke
no benchmark
no performance claim
```

Forbidden language:

```text
training started
model learned
LER improved
benchmark result
PyMatching outperformed
paper reproduction
```

---

## 11. Non-Goals

This RFC does not approve:

```text
evaluation helper implementation
evaluation harness
benchmark implementation
PyMatching comparison
checkpoint save/load
persistent metrics files
training loop
Dataset/DataLoader
runtime claim
performance claim
paper reproduction claim
```

---

## 12. Expected Next Step

Review this policy before approving any evaluation helper or tiny evaluation smoke.

The next evaluation implementation batch, if approved later, should remain smoke-only and should not be combined with benchmark or PyMatching comparison work.
