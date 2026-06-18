# RFC-006: Controlled Training Interface

## 1. Status

```text
Status: Draft
Implementation: Not approved
Training loop: Not approved
Dataset/DataLoader: Not approved
Stim sampling pipeline: Not approved
Benchmarks: Not approved
Performance claims: Not allowed
```

## 2. Purpose

RFC-006 defines policy and interface boundaries for future controlled training
support before any training implementation is added under `src/`.

This RFC is documentation only. It does not create a training package, optimizer
utility, train loop, dataset pipeline, checkpoint format, benchmark, or
evaluation protocol.

The purpose is to keep the repository boundary clear after the following
smoke-only validations:

```text
B25:
    single optimizer-step mechanics

B26:
    bounded tiny-overfit mechanics on a fixed synthetic batch
```

These are toy smoke checks. They are not a training pipeline, dataset pipeline,
benchmark, or model-quality result.

## 3. Already Validated

The following capabilities are currently validated by narrow smoke scripts.

Internal model boundary:

```text
TorchCascadeSurface
detector_lattice -> logits
```

Prediction boundary:

```text
torch_logits_to_pred_obs
logits -> pred_obs
```

Adapter boundary:

```text
TorchCascadeFaithfulAdapter
DecodeBatch -> DecodeResult
```

Metric boundary:

```text
logical_error_rate_from_obs
pred_obs + gt_obs -> LER
```

Smoke-only optimization validation:

```text
single optimizer step
bounded fixed-batch loss-decrease check
```

Current source boundary:

```text
src/ has no optimizer utility
src/ has no training loop
src/ has no Dataset or DataLoader integration
src/ has no Stim sampling pipeline
src/ has no benchmark runner
src/ has no checkpoint save/load policy
```

## 4. Not Approved

The following remain not approved:

```text
real training loop
epoch loop
Dataset/DataLoader
Stim sample generation pipeline
benchmark execution
PyMatching comparison
checkpoint save/load
paper replication claim
LER improvement claim
runtime claim
throughput claim
model-quality claim
```

No future implementation may infer approval from the B25 or B26 smoke scripts.

## 5. Future Training Module Boundary

Future training support must be torch-optional.

These imports must remain torch-free:

```python
import cascade_decoding
import cascade_decoding.models
import cascade_decoding.adapters
import cascade_decoding.metrics
```

Any future training module that imports torch must not be imported by package
level `__init__.py` files or ordinary lightweight imports.

Possible future location:

```text
src/cascade_decoding/training/
```

This location is proposed only. RFC-006 does not approve creating it.

## 6. Future Minimal Train-Step Contract

A future controlled train-step function may use this candidate boundary.

Inputs:

```text
model
detector_lattice
gt_obs
optimizer
criterion
```

Output:

```text
finite scalar loss
or
small train-step result dataclass
```

Allowed behavior in one future train-step call:

```text
optimizer.zero_grad()
forward
BCEWithLogitsLoss or explicitly supplied criterion
backward
optimizer.step()
finite loss checks
finite gradient checks
finite parameter checks
```

Required scope:

```text
exactly one train step per function call
no hidden loop
no hidden data generation
no hidden evaluation
```

Forbidden inside `train_step`:

```text
dataset generation
Stim sampling
DataLoader iteration
epoch loop
checkpointing
thresholding
DecodeResult creation
LER metric computation
PyMatching invocation
benchmark timing
runtime or quality claims
```

## 7. Proposed Phased Implementation

The following sequence is proposed only. Each step requires separate GPT review
and user approval.

```text
B27B:
    training config skeleton only

B27C:
    controlled single train_step function

Audit-006:
    train_step boundary audit

B28:
    toy train_step loop smoke only

B29:
    supervised tensor contract

B30:
    deterministic toy train smoke

B31A/B/C:
    Stim sample contract and parsing discovery/implementation

B32/B33:
    controlled Stim generator and minimal supervised train smoke

B35+:
    evaluation and benchmark policy before any benchmark
```

No item in this roadmap is approved by RFC-006 alone.

## 8. Required Audit Gates

Audit is required:

```text
after any optimizer is introduced into src/
before any Dataset/DataLoader support
before any Stim sample generation pipeline
before any checkpoint format
before any benchmark runner
before any PyMatching comparison
before any model-quality or runtime claim
```

Audit reports must state:

```text
files changed
imports added
torch optionality
base import result
optimizer scope
loop scope
data source scope
checkpoint scope
benchmark scope
claim scope
```

## 9. Safe Language Policy

Allowed language:

```text
controlled training interface
train-step mechanics
toy optimization sanity
fixed synthetic batch
smoke-level loss decrease
no benchmark
no performance claim
```

Forbidden implication:

```text
real training has begun
model learning is established
logical error rate is better
benchmark evidence exists
PyMatching comparison success is established
paper replication success is established
```

Reports must describe B25 and B26 as smoke validation only.

## 10. Non-Goals

RFC-006 does not approve:

```text
source training package
optimizer helper
training loop
epoch loop
Dataset/DataLoader
Stim sample generation
supervised dataset format
checkpoint format
evaluation runner
benchmark runner
baseline comparison
paper replication statement
LER improvement statement
runtime comparison
throughput comparison
```

## 11. Acceptance Criteria

RFC-006 is ready for review when it:

```text
documents validated smoke-only capabilities
documents unapproved training and benchmark areas
defines a future train-step boundary
preserves torch-optional import policy
proposes phased implementation without approving it
defines audit gates
avoids unsafe model-quality and runtime claims
```

## 12. Change Report

```text
Files Changed:
    none expected

Files Created:
    docs/rfc/RFC-006-controlled-training-interface.md

Files Deleted:
    none

Decision Changes:
    none approved
    future training boundary documented only

Interface Changes:
    none implemented

Config Changes:
    none

Test Results:
    validation commands should be reported with the committing task

Documentation Changes:
    RFC-006 added as draft policy

Git Status:
    report at task completion

Need GPT Review:
    YES

Recommended Next Step:
    GPT reviews RFC-006, then decides whether to approve B27B training config skeleton.
```
