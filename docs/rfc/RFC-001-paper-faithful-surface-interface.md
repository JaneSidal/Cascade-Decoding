# RFC-001: Paper-Faithful Surface Interface

## Status

```text
Status: Draft
Implementation: Blocked
Benchmarks: Not approved
Performance claims: Not allowed
```

## Scope

This RFC defines the paper-faithful Cascade model internal interface for Surface
Code memory decoding.

RFC-002 defines the external benchmark interface:

```text
dets_and_obs or dets + gt_obs -> pred_obs
```

RFC-001 defines the Cascade model internal interface:

```text
detector lattice + geometry -> logical logits
```

The benchmark interface must not require the Cascade internal detector lattice
layout.

No implementation, source module, test, benchmark execution, or performance
claim is approved by this RFC.

---

## 1. Confirmed Facts

```text
Cascade-Decoding is documentation-only.
No implementation is approved.
First target is Surface Code memory decoding.
PyTorch reference implementation is future work.
The benchmark interface is defined separately in RFC-002.
The Cascade model internal interface remains separate from the benchmark interface.
BB/qLDPC/generalized convolution are future work.
Native backend work is future work.
```

---

## 2. Project Decision

The initial paper-faithful Cascade model internal path should target:

```text
raw detector lattice
-> detector embedding
-> geometry-aware Surface Conv3D backbone
-> check-to-data scatter
-> logical-support pooling
-> logical observable head
-> logits
```

This path is model-internal. External benchmark comparisons must continue to use
RFC-002 `DecodeBatch` and `DecodeResult` semantics.

---

## 3. Raw Detector Lattice Contract

`detector_lattice` is a documentation-level model-internal representation. It is
not the benchmark API and does not authorize implementation.

Candidate contract:

```text
detector_lattice:
    candidate logical shape: (B, R, Sx, Sy)
    candidate PyTorch input shape before embedding: (B, 1, R, Sx, Sy)
    surface-code candidate: Sx = d + 1, Sy = d + 1
    dtype: bool, uint8-compatible, or float after conversion
    meaning: binary detection events placed on structured syndrome/check lattice
```

Clarifications:

```text
This is a model-internal representation.
It is derived from benchmark dets.
It is not the benchmark API.
Exact Stim detector-coordinate mapping remains a discovery item.
```

The benchmark layer may provide flat detector bits through RFC-002. A
Cascade-faithful adapter may transform those bits into `detector_lattice` before
calling the model.

---

## 4. Embedded Hidden State Contract

The embedded hidden state is the first learned representation after detector
lattice construction.

Candidate logical shape:

```text
(B, R, Sx, Sy, H)
```

Candidate PyTorch channel-first shape:

```text
(B, H, R, Sx, Sy)
```

Meaning:

```text
H:
    hidden dimension

embedding:
    binary detector value -> learned H-dimensional representation
    or equivalent learned projection
```

The exact module implementation is future work. This RFC records only the
model-internal contract that a later implementation should satisfy.

---

## 5. Geometry Metadata Contract

RFC-001 must eventually specify the geometry metadata required to construct and
process the detector lattice.

Required before implementation:

```text
check_coordinates:
    shape/meaning: mapping from check site id to lattice coordinate

check_type:
    candidate shape: (Sx, Sy)
    dtype: int8 or enum-like
    meaning: invalid / X-check / Z-check / boundary-special if needed

valid_site_mask:
    shape: (Sx, Sy)
    dtype: bool
    meaning: valid detector/check sites

boundary_mask:
    shape: (Sx, Sy)
    dtype: bool or int8
    meaning: boundary or non-bulk sites

data_qubit_coordinates:
    mapping from data-qubit id to data-qubit lattice coordinate

check_to_data_map:
    mapping from check lattice sites to adjacent data qubits

logical_supports:
    per-observable support metadata
    source: code logical operators or generated geometry
    representation: sparse index list first, optional dense mask later
```

Optional or deferrable fields:

```text
dense logical-support masks:
    optional convenience representation after sparse support lists are defined

boundary-special check classes:
    optional unless needed to preserve Surface Code boundary semantics

serialized geometry format:
    future repository-format topic
```

The minimum implementation-blocking metadata are:

```text
check_coordinates
check_type
valid_site_mask
check_to_data_map
data_qubit_coordinates
logical_supports
```

Boundary handling must be specified before any boundary-sensitive benchmark is
interpreted as a controlled result.

---

## 6. Geometry-Aware Surface Conv3D Contract

First implementation target:

```text
standard 3D convolution over Surface Code spacetime lattice
```

Expected properties:

```text
preserve locality
encode anisotropy through learned direction-specific convolution weights
expect translation equivariance in the bulk
use masks or metadata for boundaries
```

Depth and receptive-field policy remain design parameters. They are not
performance claims.

Open design parameters:

```text
number of Conv3D blocks
kernel sizes
time/spatial anisotropy
padding policy
boundary mask use
activation and normalization choices
```

---

## 7. Check-To-Data Scatter Contract

The check-to-data scatter converts hidden states from check/syndrome coordinates
to a data-qubit indexed representation.

Source:

```text
check/syndrome lattice hidden state
```

Target:

```text
data-qubit indexed hidden representation
```

Candidate target shape:

```text
logical: (B, R, num_data_qubits, H)
or pooled over time if explicitly justified later
```

Required mapping:

```text
check_to_data_map or equivalent geometry object
```

Unresolved questions:

```text
whether time is retained through scatter
whether scatter aggregates over adjacent checks before pooling
how boundary checks contribute
whether final convolution performs scatter directly or through an explicit mapping object
```

No scatter implementation is approved by this RFC.

---

## 8. Logical-Support Pooling Contract

Input:

```text
data-qubit hidden representation
```

Logical supports:

```text
one support per logical observable
```

Candidate output shape:

```text
(B, num_obs, H)
```

Pooling rule:

```text
average pooling over data qubits in each logical observable support
```

Representation policy:

```text
sparse data-qubit index list is canonical for the first RFC version
dense masks are optional convenience
```

The coordinate space for logical supports is data-qubit indexed space unless a
later RFC explicitly changes it.

---

## 9. Logical Observable Head And Label/Loss Contract

Model output:

```text
logits:
    shape: (B, num_obs)
    dtype: float
```

Labels:

```text
gt_obs:
    shape: (B, num_obs)
    source: benchmark DecodeBatch from RFC-002
```

Training loss:

```text
BCEWithLogitsLoss
```

Prediction rule:

```text
pred_obs = logits > 0
```

Clarifications:

```text
pred_obs belongs to DecodeResult in RFC-002.
logits may be returned optionally by CascadeFaithfulAdapter.
```

This RFC does not approve a training loop or loss implementation.

---

## 10. Separation From RFC-002 Benchmark Interface

RFC-002 owns the external decoder benchmark boundary:

```text
DecodeBatch -> DecodeResult
```

RFC-001 owns the Cascade paper-faithful model-internal boundary:

```text
detector_lattice + geometry -> logits
```

The benchmark interface must not expose or require the Cascade internal detector
lattice layout.

A future `CascadeFaithfulAdapter` may translate RFC-002 `DecodeBatch` fields into
RFC-001 internal tensors, then translate `logits` into RFC-002 `pred_obs`.

---

## 11. Non-Goals

This RFC does not approve:

```text
implementation
source modules
tests
benchmark execution
performance claims
BB/qLDPC/generalized convolution
native backend
Ising backport
```

This RFC also does not define:

```text
exact Stim detector coordinate mapping
final code serialization format
native backend interface
controlled benchmark protocol
```

---

## 12. Open Questions

```text
exact Stim detector coordinate mapping
exact definition of R
whether X/Z detectors are metadata-labeled sites or separate channels
dense versus sparse mask policy
time handling in check-to-data scatter
boundary handling
geometry serialization format
```

Additional discovery should determine whether Surface Code detector coordinates
can be represented faithfully with `Sx = d + 1, Sy = d + 1` for all target memory
experiments.

---

## 13. Acceptance Criteria

RFC-001 Revision 1 is ready for approval review when it specifies:

```text
raw detector lattice candidate contract
hidden state contract
geometry metadata fields
Surface Conv3D contract
check-to-data scatter contract
logical-support pooling contract
logits/loss/prediction contract
open questions and blocked implementation statement
```

Approval of this RFC would approve the model-internal interface documentation
only. It would not approve implementation.

---

## 14. Implementation Blocked Statement

Implementation remains blocked.

Before implementation, the project still needs approval for:

```text
exact detector-coordinate mapping
geometry metadata generation
mask representation
check-to-data scatter behavior
logical-support pooling representation
adapter interaction with RFC-002 DecodeBatch and DecodeResult
```

No source code should be created from this RFC until a later implementation plan
is reviewed and explicitly approved.
