# Cascade-Decoding Roadmap after Audit-013

## Current Approved State

The project remains documentation-first, smoke-validated, and bounded away from full training, benchmark execution, runtime timing, checkpoint save/load, and performance claims.

Audit-013 passed at:

```text
009e186f39ab7b9eb95892f3ad1769d1e425cf19
```

At that point, the approved smoke path included:

```text
controlled Stim generator
-> StimSupervisedBatch
-> model evaluation path
-> PyMatching path
-> two independent LER smoke-only sanity checks
```

`CASCADE_DECODING_MD_SOURCE.zip` remains untracked.

Completed milestones through Audit-013:

```text
B31A
    Stim sample convention discovery:
    dets_and_obs[:, :num_detectors] -> detector_bits
    dets_and_obs[:, num_detectors:] -> observable_bits

B31B
    dets_and_obs split helper:
    split_dets_and_obs
    observable_bits_to_float_labels

B31C-B
    sparse valid-site detector_lattice mapping helper:
    detector_bits_to_detector_lattice
    extract_valid_detector_bits

B31D
    StimSupervisedBatch composition helper:
    dets_and_obs -> detector_lattice + gt_obs-compatible labels

B32A
    controlled Stim generator policy

B32B
    controlled Stim generator skeleton:
    task/distance/rounds/shots/seed/noise params -> dets_and_obs + metadata

B33
    minimal supervised train smoke

Audit-011
    passed

B34
    training artifact policy

B35
    evaluation interface policy

B35B
    tiny evaluation smoke

Audit-012
    passed

B36
    PyMatching comparison policy

B36A
    tiny PyMatching comparison smoke

Audit-013
    passed

B37
    benchmark harness policy
```

Completed smokes are smoke-only. Tiny LER values are sanity checks only. No benchmark has been approved. No runtime timing has been approved. No performance or reproduction claim has been approved.

## Approved Data Path Diagram

```mermaid
flowchart TD
    A[Stim generator] --> B[dets_and_obs]
    B --> C[detector_bits / observable_bits]
    C --> D[detector_lattice / gt_obs-compatible labels]
    D --> E[StimSupervisedBatch]
    E --> F[TorchCascadeSurface logits]
    F --> G[pred_obs via threshold utility]
    G --> H[LER smoke-only sanity]
    C --> I[PyMatching path]
    I --> J[PyMatching LER smoke-only sanity]
```

The approved path separates sample generation, adapter composition, model prediction, metric sanity checks, and baseline sanity checks. It does not approve benchmark execution.

## Import And Dependency Boundary Map

```mermaid
flowchart TD
    Base[base environment] --> BaseChecks[dependency boundary / torch-free import checks]
    Ising[ising environment] --> Runtime[Stim / Torch / Numpy / PyMatching smoke runtime]
    Step[src/cascade_decoding/training/torch_step.py] --> OneStep[controlled one-step primitive]
    Smoke[scripts/smoke] --> Bounded[bounded smoke loops only]

    BaseChecks -. no torch import during base package import .-> Base
    Runtime -. used for optional dependency smoke checks .-> Ising
    OneStep -. not a full training loop .-> Step
    Bounded -. not benchmark execution .-> Smoke
```

Boundary intent:

```text
base
    dependency boundary and torch-free import checks

ising
    Stim/Torch/Numpy/PyMatching smoke runtime

src/cascade_decoding/training/torch_step.py
    controlled one-step primitive

scripts/smoke
    bounded smoke loops only
```

## Remaining Roadmap

```text
B37A
    benchmark harness skeleton

Audit-014
    benchmark skeleton boundary audit

B38
    benchmark dry-run smoke

Audit-015
    benchmark dry-run boundary audit

B39
    checkpoint format policy

B40
    checkpoint save/load smoke

Audit-016
    checkpoint smoke boundary audit

B41
    training loop policy

B42
    bounded training loop skeleton

B43
    statistical evaluation policy

B44
    runtime timing policy

B45
    real benchmark candidate
```

## Stage Skip-Risk Matrix

| Stage | Type | Role | Status | Key restrictions | Risk if skipped |
| --- | --- | --- | --- | --- | --- |
| B33 | Smoke | Minimal supervised train smoke | Done | Smoke-only, no Dataset/DataLoader, no epoch loop, no checkpoint, no benchmark, no LER claim | Supervised path may remain only theoretical; shape/dtype mismatch between `StimSupervisedBatch`, torch tensors, model logits, and loss may appear later during larger work. |
| Audit-011 | Audit | Supervised train smoke boundary audit | Done | No file changes, no new implementation, no benchmark | B33 could silently introduce training-loop, benchmark, thresholding, DecodeResult, or src/docs boundary drift. |
| B34 | Policy | Training artifact policy | Done | No checkpoint implementation, no persistence behavior | Checkpoints, logs, metrics, generated samples, or run directories may be added without git/artifact rules; generated outputs may be accidentally committed. |
| B35 | Policy | Evaluation interface policy | Done | No evaluation implementation, no LER improvement claim | Training, prediction, and evaluation responsibilities may mix; `train_step` could accidentally threshold logits, compute LER, or create `DecodeResult`. |
| B35B | Smoke | Tiny evaluation smoke | Done | Smoke-only, no optimizer/backward, no artifacts, no timing | `logits -> pred_obs -> LER` path may remain unverified until larger evaluation code, making failures harder to isolate. |
| Audit-012 | Audit | Tiny evaluation smoke boundary audit | Done | No file changes, no benchmark, no artifacts | Evaluation smoke could silently include optimizer/backward, artifacts, timing, or performance language. |
| B36 | Policy | PyMatching comparison policy | Done | No comparison execution, no outperformance claim | PyMatching comparison may be treated as benchmark or performance evidence before baseline configuration, noise model, seeds, shots, and uncertainty are defined. |
| B36A | Smoke | Tiny PyMatching comparison smoke | Done | Tiny smoke only, no timing, no better/worse comparison | PyMatching DEM/decode_batch path may fail only when benchmark code is introduced; model-path and baseline-path shape mismatches may be discovered too late. |
| Audit-013 | Audit | Tiny PyMatching comparison smoke boundary audit | Done | No file changes, no timing, no artifacts | Tiny comparison smoke could silently become a better/worse comparison, timing test, artifact writer, or performance claim. |
| B37 | Policy | Benchmark harness policy | Done | No implementation, no timing, no result artifacts | Benchmark/evaluation/smoke boundaries may collapse; runtime/LER numbers may be generated without statistical, artifact, or claim rules. |
| B37A | Skeleton | Benchmark harness skeleton | Planned | Config parsing / bounded dry-run structure only; no timing, result artifacts, large shots, or performance claim | Later benchmark code may become ad-hoc and hard-coded; distance, rounds, shots, seeds, noise, model config, and baseline config may not be reproducible. |
| Audit-014 | Audit | Benchmark skeleton boundary audit | Planned | No file changes unless separately approved | Benchmark skeleton may silently introduce timing, result files, large-shot execution, or performance language. |
| B38 | Smoke | Benchmark dry-run smoke | Planned | Tiny dimensions only; no timing or claim unless separately approved | Harness wiring and config parsing may remain untested until expensive or large benchmark runs. |
| Audit-015 | Audit | Benchmark dry-run boundary audit | Planned | No result claim, no persistent artifacts | Dry-run output may be mistaken for real benchmark results or may start writing result artifacts. |
| B39 | Policy | Checkpoint format policy | Planned | No checkpoint save/load implementation | Checkpoint files may become unreproducible; model state, model config, training config, geometry/task, git commit, torch/stim versions may not be recoverable. |
| B40 | Smoke | Checkpoint save/load smoke | Planned | Policy-first, smoke-only, no committed checkpoint binary | Checkpoint roundtrip failures may only appear after real training; loaded model outputs may not match pre-save behavior. |
| Audit-016 | Audit | Checkpoint smoke boundary audit | Planned | No large binaries, no policy drift | Checkpoint code may accidentally commit large binaries, leave temp artifacts, or violate checkpoint policy. |
| B41 | Policy | Training loop policy | Planned | No real training implementation | Real training may start without max_steps, seed, device, dataset/sample, artifact, checkpoint, logging, and failure-handling rules. |
| B42 | Skeleton | Bounded training loop skeleton | Planned | Bounded only, no broad training run or claim | Project may jump directly from smoke to unbounded real training, making failures expensive and claims ambiguous. |
| B43 | Policy | Statistical evaluation policy | Planned | No benchmark execution | LER numbers may be statistically meaningless; zero-failure cases, numerator/denominator, seed aggregation, and confidence intervals may be mishandled. |
| B44 | Policy | Runtime timing policy | Planned | No timing implementation | Runtime numbers may be unfair or non-reproducible due to missing warmup, synchronization, device metadata, data-transfer inclusion, and cold-start policy. |
| B45 | Candidate | Real benchmark candidate | Planned | Only after policy, artifact, runtime, and statistical gates | After all policies are in place, the project still lacks real evidence; if done too early, it creates invalid claims, noisy artifacts, and irreproducible results. |

## Required Staging Decisions

```text
B37A must not include runtime timing or persistent result artifacts.
Audit-014 should be separate.
B38 should remain dry-run unless timing and result language are separately approved.
Audit-015 should confirm dry-run output is not treated as real benchmark output.
B39/B40 should remain separate policy then smoke.
Audit-016 should verify checkpoint artifacts are temporary and policy-compliant.
B41 should precede any real training loop.
B43 and B44 should precede real benchmark claims.
B45 should occur only after artifact, runtime, statistical, and benchmark policies are implemented and audited.
```

## Still Forbidden

The following remain forbidden until separately approved:

```text
unbounded training loop
epoch loop
Dataset/DataLoader
checkpoint save/load before policy
benchmark execution before policy
runtime timing before policy
persistent result artifacts
result tables or plots
large-shot evaluation
LER improvement claim
runtime claim
paper reproduction claim
```

## Safe Language

Allowed language:

```text
smoke passed
boundary validated
controlled generator
minimal supervised train smoke
tiny evaluation smoke
tiny PyMatching comparison smoke
benchmark harness policy
dry-run structure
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
speedup
runtime improvement
state-of-the-art
production-ready
real training result
paper reproduction
```

## Recommended Immediate Next Step

Next recommended technical batch: B37A benchmark harness skeleton, followed by Audit-014.
