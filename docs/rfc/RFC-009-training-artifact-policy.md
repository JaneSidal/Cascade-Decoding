# RFC-009: Training Artifact Policy

## Status

Draft

## Scope

This RFC defines policy boundaries for future training artifacts, run outputs, checkpoint files, metrics files, and generated experiment outputs.

This document does not approve implementation, checkpoint save/load, persistent training artifacts, benchmark execution, PyMatching comparison, or performance claims.

---

## 1. Current Approved State

The project currently has a smoke-only supervised train path:

```text
controlled Stim generator
-> StimSupervisedBatch
-> torch.float32 tensors inside smoke only
-> TorchCascadeSurface
-> exactly one torch_train_step
```

Approved state:

```text
smoke-only supervised train path exists
no real training pipeline is approved
no checkpoint save/load is approved
no benchmark or PyMatching comparison is approved
no persistent run artifact is approved by this RFC alone
```

Smoke loss values and shape checks are sanity checks only. They are not evaluation metrics, benchmark results, or model-quality claims.

---

## 2. Artifact Categories

### Source-Controlled Docs

Examples:

```text
docs/
RFCs
discovery notes
roadmap markdown
```

These may be committed when explicitly approved by a documentation batch.

### Source-Controlled Code

Examples:

```text
src/
scripts/smoke/
```

These may be committed only when explicitly approved by an implementation or smoke batch.

### Generated Docs Source Zip

File:

```text
CASCADE_DECODING_MD_SOURCE.zip
```

Policy:

```text
regenerated after docs/markdown changes
must remain untracked
must not be staged
must not be committed
```

### Temporary Smoke Artifacts

Temporary smoke artifacts should use temporary directories if needed.

They should not remain in the repository after smoke execution.

### Future Training Artifacts

Examples:

```text
checkpoints
run logs
metrics JSON/JSONL
tensor dumps
sampled data files
model outputs
plots
benchmark outputs
```

These are not approved for creation or persistence by this RFC alone.

---

## 3. Default Policy

Default artifact rules:

```text
future training artifacts are not committed by default
large binary artifacts are not committed
checkpoints are not committed
generated sample datasets are not committed
benchmark output is not committed unless a future RFC explicitly defines a small dry-run artifact
CASCADE_DECODING_MD_SOURCE.zip is regenerated but never staged or committed
```

Any future persistent artifact path must be approved before implementation.

---

## 4. Future Directories To Consider

Future batches may propose directories such as:

```text
runs/
checkpoints/
artifacts/
experiments/results/
metrics/
tmp/
```

RFC-009 does not create these directories.

Future batches must choose and document any persistent artifact path before writing artifacts to it.

---

## 5. Future .gitignore Policy

A future batch may update `.gitignore` only after explicit approval.

Candidate ignore patterns may include:

```text
checkpoints/
runs/
artifacts/
*.pt
*.pth
*.ckpt
*.npy
*.npz
*.jsonl
```

RFC-009 does not modify `.gitignore`.

---

## 6. Checkpoint Policy

Checkpoint format is not approved by RFC-009.

Future checkpoint stages:

```text
B39
    define checkpoint format

B40
    add checkpoint save/load smoke
```

Checkpoint restrictions:

```text
no torch.save before checkpoint policy approval
no checkpoint save/load before checkpoint policy approval
no trained checkpoint committed
```

---

## 7. Metrics And Log Policy

Smoke scripts may print concise pass/fail messages and shape/loss sanity values.

Smoke loss values are not performance metrics.

Persistent metrics files require future approval.

Any future metric artifact must clearly distinguish:

```text
smoke sanity
evaluation metric
benchmark result
```

No future log or metric file should blur these categories.

---

## 8. Benchmark Artifact Policy

Benchmark outputs are not approved by RFC-009.

PyMatching comparison outputs are not approved by RFC-009.

Runtime or LER result artifacts require prior policy approval through the evaluation, comparison, harness, and dry-run stages:

```text
B35
B36
B37
B38
```

No benchmark result language is approved by this RFC.

---

## 9. Reproducibility Metadata

Future artifact-producing batches should include metadata such as:

```text
git commit
seed
distance
rounds
memory_basis/task
noise parameters
model config
training config
torch version if torch is used
stim version if Stim is used
```

This is policy only. RFC-009 does not implement a metadata helper.

---

## 10. Required Audit Gates

Audit gates are required before:

```text
checkpoint save/load
persistent metrics/log files
benchmark artifacts
PyMatching comparison outputs
committing any generated artifact
```

Each gate should confirm that generated files, persistent outputs, and claims stay within the approved policy boundary.

---

## 11. Safe Language

Allowed language:

```text
artifact policy
smoke sanity output
checkpoint format not approved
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

## 12. Non-Goals

This RFC does not approve:

```text
checkpoint implementation
checkpoint save/load
torch.save
model artifact creation
run directory creation
metrics file creation
sample dataset persistence
benchmark output creation
PyMatching comparison output
performance claim
paper reproduction claim
```

---

## 13. Expected Next Step

Use this policy as the artifact boundary before any future batch proposes checkpoint format, persistent metrics, run directories, benchmark outputs, or generated training artifacts.
