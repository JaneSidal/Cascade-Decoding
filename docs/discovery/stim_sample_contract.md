# Stim Sample Contract Discovery

## 1. Scope

```text
Task: Batch 31A
Discovery type: one-off local Stim inspection
Implementation: Not approved
Persistent sample pipeline: Not approved
Training: Not approved
Benchmarks: Not approved
Performance claims: Not allowed
```

This document records the Stim sample convention observed directly from
Stim-generated rotated surface-code memory circuits.

Inspected circuits:

```text
surface_code:rotated_memory_x
surface_code:rotated_memory_z
distance = 3
rounds = 3
Stim version = 1.16.0
```

This discovery uses Stim generated circuits as the source of truth. It does not
use Ising-Decoding `trainX` / `trainY` conventions or soft-info repository
geometry conventions as the source of truth.

## 2. One-Off Commands Used

The inspection used one-off local Python commands through the existing `ising`
environment. No persistent script was added.

The commands inspected:

```text
stim.Circuit.generated(...)
circuit.num_detectors
circuit.num_observables
circuit.compile_detector_sampler(seed=...)
sampler.sample(shots=..., append_observables=False)
sampler.sample(shots=..., append_observables=True)
QUBIT_COORDS lines
DETECTOR lines
OBSERVABLE_INCLUDE lines
```

## 3. Confirmed Sample Shape Convention

For both inspected tasks:

```text
num_detectors = 24
num_observables = 1
```

With `shots = 4`:

```text
append_observables=False
    returns shape (4, 24)

append_observables=True
    returns shape (4, 25)
```

The combined sample tensor convention is:

```text
dets_and_obs[:, :num_detectors]
    detector bits

dets_and_obs[:, num_detectors:]
    observable bits
```

When `num_observables > 0`, the observable slice is equivalently:

```text
dets_and_obs[:, -num_observables:]
```

Observed dtypes:

```text
detector samples dtype = bool
observable samples dtype = bool
```

Observed observable values:

```text
low-noise 4-shot inspection:
    [False]

higher-noise 64-shot sanity inspection:
    [False, True]
```

Therefore future parser code should treat observable samples as boolean bits and
convert them into floating supervised labels before Torch loss computation.

## 4. RNG Stream Note

A direct comparison between:

```text
sampler.sample(..., append_observables=False)
sampler.sample(..., append_observables=True)
```

from the same sampler object in sequence does not necessarily produce identical
detector samples because the sampler random stream advances between calls.

Using two separately compiled detector samplers with the same seed confirmed the
prefix convention:

```text
same_seed_separate_sampler_det_match = True
```

for both `rotated_memory_x` and `rotated_memory_z`.

This confirms the split convention without treating sequential sample calls as
identical draws.

## 5. Circuit Metadata Observed

First `QUBIT_COORDS` lines were identical across the two inspected tasks at
`distance = 3`, `rounds = 3`:

```text
QUBIT_COORDS(1, 1) 1
QUBIT_COORDS(2, 0) 2
QUBIT_COORDS(3, 1) 3
QUBIT_COORDS(5, 1) 5
QUBIT_COORDS(1, 3) 8
QUBIT_COORDS(2, 2) 9
QUBIT_COORDS(3, 3) 10
QUBIT_COORDS(4, 2) 11
```

First `DETECTOR` lines differ by memory task.

For `surface_code:rotated_memory_x`:

```text
DETECTOR(2, 0, 0) rec[-8]
DETECTOR(2, 4, 0) rec[-3]
DETECTOR(4, 2, 0) rec[-6]
DETECTOR(4, 6, 0) rec[-1]
DETECTOR(2, 0, 1) rec[-8] rec[-9] rec[-17]
DETECTOR(2, 4, 1) rec[-2] rec[-3] rec[-5] rec[-6] rec[-12]
DETECTOR(4, 2, 1) rec[-4] rec[-5] rec[-7] rec[-8] rec[-15]
DETECTOR(4, 6, 1) rec[-1] rec[-2] rec[-10]
```

For `surface_code:rotated_memory_z`:

```text
DETECTOR(0, 4, 0) rec[-4]
DETECTOR(2, 2, 0) rec[-7]
DETECTOR(4, 4, 0) rec[-2]
DETECTOR(6, 2, 0) rec[-5]
DETECTOR(0, 4, 1) rec[-3] rec[-6] rec[-13]
DETECTOR(2, 2, 1) rec[-5] rec[-6] rec[-8] rec[-9] rec[-16]
DETECTOR(4, 4, 1) rec[-1] rec[-2] rec[-4] rec[-5] rec[-11]
DETECTOR(6, 2, 1) rec[-4] rec[-7] rec[-14]
```

Observed `OBSERVABLE_INCLUDE` lines:

```text
surface_code:rotated_memory_x:
    OBSERVABLE_INCLUDE(0) rec[-3] rec[-6] rec[-9]

surface_code:rotated_memory_z:
    OBSERVABLE_INCLUDE(0) rec[-7] rec[-8] rec[-9]
```

These lines are metadata for logical observable construction. They do not change
the sample tensor split rule.

## 6. Future gt_obs Contract

Future parser batches should derive `gt_obs` from observable bits:

```text
obs_bits = dets_and_obs[:, num_detectors:]
```

or, when `num_observables > 0`:

```text
obs_bits = dets_and_obs[:, -num_observables:]
```

Then parser code should convert `obs_bits` into a floating tensor label with
shape:

```text
(B, geometry.num_obs)
```

Prompts and future docs may use the alias `geometry.num_observables`; current
source uses `geometry.num_obs`.

`gt_obs` remains a supervised label tensor. It is not `pred_obs` and it is not a
`DecodeResult`.

## 7. Relationship To RFC-007

RFC-007 defines the supervised tensor contract:

```text
detector_lattice -> logits
logits + gt_obs -> scalar loss
```

This discovery supplies the future source convention for parser inputs:

```text
Stim detector bits
    future source for detector_lattice mapping

Stim observable bits
    future source for gt_obs labels
```

`logits` remain raw model outputs with shape:

```text
(B, geometry.num_obs)
```

The controlled train-step primitive must not parse Stim directly.

## 8. Relationship To Future B31B / B31C

Future phased work may use this discovery as follows:

```text
B31B:
    may implement a dets_and_obs split helper

B31C:
    may implement a detector bits -> detector_lattice mapping smoke
```

This document does not approve a persistent sample-generation pipeline,
Dataset/DataLoader integration, training workflow, or benchmark execution.

## 9. Explicit Non-Claims

This discovery does not claim or approve:

```text
training
Dataset/DataLoader
benchmark execution
PyMatching comparison
LER improvement claim
runtime claim
throughput claim
model-quality claim
paper replication claim
```

No model conclusion may be inferred from sample shape discovery.

## 10. Open Questions And Next Checks

Remaining checks before future implementation:

```text
detector ordering to detector_lattice mapping must be validated separately
round ordering must be validated separately if not fully resolved elsewhere
basis-specific logical interpretation must remain tied to MemoryBasis and SurfaceCodeGeometry
parser behavior for circuits with more than one observable should be checked separately
```

Future implementation must continue to use Stim-generated circuits directly for
Stim convention discovery.
