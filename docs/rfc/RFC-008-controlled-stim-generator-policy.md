# RFC-008: Controlled Stim Generator Policy

## Status

Draft

## Scope

This RFC defines the policy boundary for a future controlled Stim sample generator.

This document does not approve implementation, training, evaluation, benchmarking, checkpointing, PyMatching comparison, or performance claims.

---

## 1. Current Approved State

Existing helpers may consume already-produced `dets_and_obs` samples.

The current approved path is:

```text
dets_and_obs
-> detector_bits / observable_bits
-> detector_lattice + gt_obs-compatible labels
```

Approved helper responsibilities currently include:

```text
split_dets_and_obs
observable_bits_to_float_labels
detector_bits_to_detector_lattice
extract_valid_detector_bits
dets_and_obs_to_supervised_batch
StimSupervisedBatch
```

No persistent Stim sample generator has been approved.

No training pipeline has been approved.

Audit-009 confirmed that the supervised composition helper does not introduce Stim sample generation, torch conversion, model execution, training, evaluation, benchmark execution, PyMatching comparison, or performance claims.

---

## 2. Controlled Stim Generator Intent

A future controlled Stim generator may create small deterministic samples for smoke-level validation.

Allowed future targets:

```text
surface_code:rotated_memory_x
surface_code:rotated_memory_z
```

Allowed future inputs:

```text
distance
rounds
shots
seed
memory_basis or task
noise parameters
```

Allowed future outputs:

```text
dets_and_obs
num_detectors
num_observables
optional metadata needed for downstream helper validation
```

The generator should only produce sample data and metadata. It should not directly train, evaluate, or compare a model.

---

## 3. Future Generator Restrictions

A controlled Stim generator must not introduce:

```text
Dataset/DataLoader
epoch loop
training loop
torch tensor conversion
model forward
loss/backward/optimizer.step
checkpoint save/load
benchmark timing
PyMatching comparison
LER computation
performance claim
reproduction claim
```

The generator must remain separate from model execution and training logic.

---

## 4. Boundary Between Generator And Adapters

Generator responsibility:

```text
produce dets_and_obs plus metadata
```

Adapter responsibility:

```text
dets_and_obs -> StimSupervisedBatch
```

Model and training responsibility:

```text
consume detector_lattice and gt_obs only after separate approval
```

The generator must not merge sampling, mapping, and training into one pipeline.

---

## 5. Suggested Future B32B Skeleton

A future B32B may add a small controlled generator helper with a smoke check.

Suggested constraints:

```text
distance = 3
rounds = 3
small shots
fixed seed
shape and metadata validation only
```

B32B should not call a model, call `train_step`, compute LER, benchmark, compare against PyMatching, or save checkpoints.

---

## 6. Suggested Future B33

A future B33 may add a minimal supervised train smoke that connects:

```text
controlled generator
-> StimSupervisedBatch
-> TorchCascadeSurface
-> torch_train_step
```

B33 would remain smoke-only.

B33 should not introduce:

```text
Dataset/DataLoader
benchmark execution
LER claim
PyMatching comparison
checkpoint policy
production training recipe
```

---

## 7. Audit Gates

After B32B, run an audit to confirm that sample generation remains a controlled smoke helper and has not become a dataset or training pipeline.

After B33, run an audit to confirm that supervised train smoke has not become real training.

Separate policy approval is required before adding:

```text
evaluation workflow
PyMatching comparison
checkpointing
benchmark protocol
runtime claims
performance claims
paper reproduction claims
```

---

## 8. Safe Language

Allowed language:

```text
controlled Stim generator policy
deterministic smoke samples
sample-shape validation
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

## 9. Non-Goals

This RFC does not approve:

```text
implementation of B32B
persistent sample generation pipeline
training loop
evaluation workflow
benchmark execution
checkpoint save/load
PyMatching comparison
performance claim
paper reproduction claim
```

---

## 10. Expected Next Step

Review this RFC before approving any controlled Stim generator implementation batch.

If approved, the next implementation batch should remain limited to a small deterministic smoke-level generator helper and shape/metadata validation.
