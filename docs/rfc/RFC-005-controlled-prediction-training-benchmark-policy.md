# RFC-005: Controlled Prediction, Training, And Benchmark Policy

## 1. Status

```text
Status: Draft
Implementation: Not approved
Training: Not approved
Benchmarks: Not approved
Performance claims: Not allowed
```

## 2. Purpose

RFC-005 defines the policy and staged approval path for the project transition
after integrated forward and loss/backward smoke validation.

This RFC does not implement or approve:

```text
thresholding
DecodeResult production
optimizer behavior
training loop
benchmark execution
LER claim
performance claim
```

The purpose is to prevent the next risky areas from being introduced as hidden
behavior inside model modules or smoke scripts.

## 3. Current Approved Capability

Current confirmed capability after Audit-002:

```text
TorchCascadeSurface maps detector_lattice + geometry to logits.
Input shape:  (B, R, Sx, Sy)
Output shape: (B, num_obs)
BCEWithLogitsLoss smoke exists.
loss.backward smoke exists.
Gradients exist for embedding, Conv3D backbone, and observable head.
Base imports remain torch-free.
Optional torch modules remain isolated.
```

Current explicit absences:

```text
no optimizer
no parameter update
no training loop
no DecodeResult creation
no thresholding
no prediction policy
no benchmark
no LER or performance claim
```

## 4. Interface Boundaries

RFC-001 owns the internal model boundary:

```text
detector_lattice + geometry -> logits
```

RFC-002 owns the benchmark boundary:

```text
DecodeBatch -> DecodeResult
```

The current PyTorch implementation satisfies only the internal model boundary.

Current boundary policy:

```text
TorchCascadeSurface.forward returns logits only.
DecodeResult is not implemented by TorchCascadeSurface.
Thresholding is not implemented by TorchCascadeSurface.
Prediction policy is not implemented by TorchCascadeSurface.
Benchmark adapters are not implemented by TorchCascadeSurface.
```

## 5. Logits And Labels

Definitions:

```text
logits:
    raw unthresholded real-valued model outputs
    shape: (B, num_obs)

gt_obs:
    ground-truth observable bits
    shape: (B, num_obs)

pred_obs:
    predicted observable bits
    shape: (B, num_obs)
```

`BCEWithLogitsLoss` consumes:

```text
logits
gt_obs
```

Logits are not predictions.

`pred_obs` requires an approved threshold policy.

## 6. Proposed Threshold Policy

Future candidate:

```text
pred_obs = logits > 0
```

Policy:

```text
This is proposed only.
This RFC does not implement thresholding.
Thresholding must be introduced in a separate approved batch.
Thresholding must not be hidden inside TorchCascadeSurface.
TorchCascadeSurface.forward should continue returning logits only.
```

Open thresholding details:

```text
output dtype for pred_obs
whether pred_obs uses bool or integer bits
whether thresholding is a utility, adapter method, or DecodeResult helper
how optional logits are preserved for diagnostics
```

## 7. DecodeResult Policy

`DecodeResult` belongs at the benchmark and adapter boundary.

`TorchCascadeSurface` must not create `DecodeResult`.

Future adapter candidate:

```text
DecodeBatch
    -> detector_lattice + geometry
    -> logits
    -> pred_obs
    -> DecodeResult
```

Policy:

```text
DecodeResult production requires separate approval.
Adapter behavior requires separate approval.
TorchCascadeSurface remains an internal model component.
Benchmark output normalization remains owned by RFC-002.
```

## 8. Training Policy

Training must proceed through explicit stages.

### T0: Loss/Backward Smoke

```text
Status: completed
Scope: smoke validation only
Allowed: BCEWithLogitsLoss and loss.backward
Not allowed: optimizer, update, training loop, performance claim
```

### T1: Single Optimizer-Step Smoke

```text
Status: future approval required
Scope: one optimizer step on toy tensors
Allowed only after: explicit GPT review and user approval
Not allowed: training loop, dataset pipeline, benchmark, performance claim
```

### T2: Tiny Overfit Sanity

```text
Status: future approval required
Scope: toy batch only
Allowed signal: loss decrease as sanity check
Not allowed: LER claim, benchmark claim, paper reproduction claim
```

### T3: Stim-Generated Training Pipeline

```text
Status: future approval required
Scope: generated training data path
Requires: dataset generation policy
Requires: seed policy
Requires: artifact policy
Not allowed: uncontrolled benchmark
```

## 9. Benchmark Policy

Benchmark work cannot begin until the following are defined:

```text
circuit family
distance values
rounds policy
noise model
physical error rates
sample count
random seed policy
baseline decoder
metric definition
confidence interval or uncertainty policy
hardware/software environment
result artifact format
```

Benchmark commands must record:

```text
commit hash
Python version
dependency versions
hardware
device
dataset generation command
decoder configuration
sample count
random seeds
output artifact path
```

No smoke script is a benchmark.

## 10. LER Policy

Conceptual LER definition from RFC-002:

```text
sample_failure = any(pred_obs XOR gt_obs across observable dimension)
LER = mean(sample_failure)
```

Policy:

```text
LER computation requires pred_obs and gt_obs.
LER claim is not allowed from smoke tests.
LER claim requires controlled benchmark protocol.
No comparison to PyMatching is allowed without RFC-approved benchmark policy.
No comparison to paper results is allowed without RFC-approved benchmark policy.
```

LER reporting must include uncertainty policy before it can be used for claims.

## 11. Proposed Next Implementation Path

The following sequence is proposed only. RFC-005 does not approve these batches.

```text
B22:
    logits -> pred_obs threshold utility smoke

B23:
    DecodeResult adapter skeleton smoke

B24:
    single optimizer-step smoke

B25:
    tiny overfit sanity

RFC-006 or RFC-005 revision:
    full benchmark protocol
```

Each step requires separate GPT review and user approval.

## 12. Explicit Non-Goals

RFC-005 does not approve:

```text
optimizer implementation
parameter update
training loop
dataset pipeline
DecodeResult implementation
thresholding implementation
prediction policy implementation
benchmark execution
LER claim
PyMatching comparison
paper reproduction claim
performance claim
runtime claim
throughput claim
checkpoint format
export format
```

## 13. Approval Blockers Before Benchmark

Benchmark approval is blocked until:

```text
threshold policy is implemented and validated
DecodeResult adapter is implemented and validated
benchmark circuit policy is fixed
noise policy is fixed
sample policy is fixed
baseline decoder policy is fixed
result artifact schema is fixed
seed policy is fixed
confidence interval or uncertainty policy is fixed
hardware/software reporting policy is fixed
benchmark approval exists
```

## 14. Change Report

```text
Files Changed:
    docs/rfc/README.md if updated

Files Created:
    docs/rfc/RFC-005-controlled-prediction-training-benchmark-policy.md

Files Deleted:
    none

Decision Changes:
    none approved
    RFC-005 proposes staged policy only

Interface Changes:
    none implemented
    threshold and DecodeResult boundaries documented as future approval items

Config Changes:
    none

Test Results:
    validation commands should be reported with the committing task

Documentation Changes:
    RFC-005 added as draft policy

Git Status:
    report at task completion

Need GPT Review:
    YES

Recommended Next Step:
    GPT reviews RFC-005, then decides whether to approve B22 threshold utility smoke.
```
