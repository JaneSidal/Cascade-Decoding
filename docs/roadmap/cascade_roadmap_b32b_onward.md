# Cascade-Decoding Roadmap after Audit-010

## Current Approved State

The current repository state after Audit-010 is documentation-first, smoke-validated, and still bounded away from full training, evaluation, and benchmarking.

Approved milestones:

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

Audit-010
    passed
```

No real training loop, epoch loop, Dataset/DataLoader, benchmark execution, PyMatching comparison, checkpoint policy, or performance claim is approved.

## Approved Data Path Diagram

```mermaid
flowchart TD
    A[Stim generator] --> B[dets_and_obs]
    B --> C[detector_bits / observable_bits]
    C --> D[detector_lattice / gt_obs-compatible labels]
    D --> E[StimSupervisedBatch]
```

The approved path separates sample generation, adapter composition, and later model/training use. The controlled generator produces `dets_and_obs` plus metadata only.

## Import And Dependency Boundary Map

```mermaid
flowchart TD
    Base[base environment] --> BaseChecks[dependency boundary / torch-free import checks]
    Ising[ising environment] --> Runtime[Stim / Torch / Numpy smoke runtime]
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
    Stim/Torch/Numpy smoke runtime

src/cascade_decoding/training/torch_step.py
    controlled one-step primitive

scripts/smoke
    bounded smoke loops only
```

## Remaining Roadmap

```text
B33
    minimal supervised train smoke

Audit-011
    supervised train smoke boundary audit

B34
    training artifact policy

B35
    evaluation interface policy

B36
    PyMatching comparison policy

B37
    benchmark harness skeleton

B38
    benchmark dry-run

B39
    checkpoint format policy

B40
    checkpoint save/load smoke

B41
    reproducibility metadata helper
```

## Per-Stage Table

| Stage | Type | Role | Importance | Integration possibility | Key restrictions |
| --- | --- | --- | --- | --- | --- |
| B33 | Implementation + smoke | Connect controlled generator, `StimSupervisedBatch`, `TorchCascadeSurface`, and `torch_train_step` in a minimal supervised train smoke | High | Should remain standalone; do not merge with benchmark or evaluation work | Smoke-only, no Dataset/DataLoader, no epoch loop, no checkpoint, no benchmark, no LER claim |
| Audit-011 | Audit | Verify B33 stayed within supervised train smoke boundaries | High | Must be separate from B33 | No file changes, no new implementation, no benchmark |
| B34 | Policy | Define allowed training artifacts and forbidden artifact claims | Medium | Keep separate from evaluation and benchmark policies | No checkpoint implementation, no persistence behavior |
| B35 | Policy | Define evaluation interface boundaries | Medium | Keep separate from PyMatching and benchmark policy | No evaluation implementation, no LER improvement claim |
| B36 | Policy | Define PyMatching comparison boundary | Medium | Keep separate from evaluation and benchmark implementation | No comparison execution, no outperformance claim |
| B37 | Implementation skeleton | Add benchmark harness shape/skeleton only | Medium | May combine with B38 only if benchmark remains dry-run/no-claim | No timed result, no performance claim, no comparison claim |
| B38 | Dry-run smoke | Exercise benchmark harness without claims | Medium | May combine with B37 only under dry-run/no-claim boundary | No reported performance result, no runtime claim |
| B39 | Policy | Define checkpoint format policy | Medium | Should precede B40 | No checkpoint save/load implementation |
| B40 | Smoke | Minimal checkpoint save/load smoke after policy | Medium | Should follow B39 | No training resume claim, no production checkpoint workflow |
| B41 | Metadata helper | Add reproducibility metadata helper | Medium | Can follow checkpoint policy/smoke | No benchmark claim, no paper reproduction claim |

Required staging decisions:

```text
B33 is high importance and should not be merged with benchmark/evaluation work.
Audit-011 should be separate.
B34/B35/B36 should remain separate policy stages.
B37/B38 may be combined only if benchmark remains dry-run/no-claim.
B39/B40 should remain separate policy then smoke.
B41 can follow checkpoint policy/smoke.
```

## Still Forbidden

The following remain forbidden until separately approved:

```text
training loop
epoch loop
Dataset/DataLoader
checkpoint save/load before policy
benchmark execution before policy
PyMatching comparison before policy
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

## Recommended Immediate Next Step

Next recommended technical batch: B33 minimal supervised train smoke, followed by Audit-011.
