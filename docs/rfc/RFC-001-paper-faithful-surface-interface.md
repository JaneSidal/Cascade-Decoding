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

Contract:

```text
detector_lattice:
    logical shape: (B, R, Sx, Sy)
    PyTorch pre-embedding shape: (B, 1, R, Sx, Sy)
    dtype: bool/uint8-compatible before embedding, float after conversion
    meaning: sparse structured detector-event lattice
```

Clarifications:

```text
This is a model-internal representation.
It is derived from benchmark dets.
It is not the benchmark API.
Missing lattice sites are filled with zero and distinguished by masks.
```

The benchmark layer may provide flat detector bits through RFC-002. A
Cascade-faithful adapter may transform those bits into `detector_lattice` before
calling the model.

---

## 4. Stim Detector Coordinate Mapping

This section records the first concrete discovery result for mapping flat Stim
detector bits into the Cascade paper-faithful internal detector lattice.

Initial generated circuit references:

```text
stim.Circuit.generated("surface_code:rotated_memory_x", ...)
stim.Circuit.generated("surface_code:rotated_memory_z", ...)
```

Scope:

```text
These are the first Surface Code memory decoding references.
The mapping is currently scoped to Stim-generated rotated memory circuits.
Other surface-code variants are future compatibility work.
```

Flat detector source:

```text
DecodeBatch.dets:
    shape: (B, num_dets)
    source: RFC-002 benchmark interface
    meaning: flat detector-event bits ordered by Stim detector index
```

Detector index coordinate mapping:

```text
coords = circuit.get_detector_coordinates()
detector index i maps to coords[i]
```

For the initial generated rotated memory circuits, the observed coordinate schema
is:

```text
coords[i] = [x, y, t]
```

Normalized lattice coordinate candidate:

```text
r  = int(t)
ix = int(x / 2)
iy = int(y / 2)
```

Mapping rule:

```text
detector_lattice[b, r, ix, iy] = dets[b, i]
```

For tested Stim-generated rotated memory circuits:

```text
Sx = d + 1
Sy = d + 1
R = number of distinct detector-coordinate time values
observed: R = rounds + 1
```

Clarifications:

```text
R is not simply assumed equal to circuit rounds.
R means detector coordinate time slices after Stim coordinate mapping.
rounds + 1 is an observed property for the tested generated circuits, not a
universal contract.
No normalized coordinate collisions were observed in the initial discovery
examples.
```

Required coordinate metadata:

```text
stim_detector_coords:
    mapping detector index -> raw Stim coordinate tuple

detector_lattice_coords:
    mapping detector index -> normalized lattice coordinate (r, ix, iy)
```

Detector/check type metadata:

```text
detector_type or check_type:
    required metadata field before implementation
    should encode X/Z or other detector/check class when available
    must not be derived from coordinate parity alone in the stable contract
```

Unresolved source:

```text
authoritative detector type source remains open
coordinate parity may be useful for debugging but is not a stable contract
```

---

## 5. Embedded Hidden State Contract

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

## 6. Geometry Metadata Contract

RFC-001 must eventually specify the geometry metadata required to construct and
process the detector lattice.

Required before implementation:

```text
check_coordinates:
    shape/meaning: mapping from check site id to lattice coordinate

stim_detector_coords:
    shape/meaning: mapping detector index -> raw Stim coordinate tuple

detector_lattice_coords:
    shape/meaning: mapping detector index -> normalized lattice coordinate
    candidate coordinate: (r, ix, iy)

detector_type or check_type:
    candidate shape: detector-index mapping or (R, Sx, Sy)
    dtype: int8 or enum-like
    meaning: X/Z or other detector/check class when available
    note: must not be derived from coordinate parity alone in the stable contract

valid_site_mask:
    shape: (R, Sx, Sy)
    dtype: bool
    meaning: True where a detector coordinate exists in the structured lattice

boundary_mask:
    candidate shape: (R, Sx, Sy)
    dtype: bool or int8
    meaning: spatial or temporal boundary/non-bulk detector sites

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

Three-dimensional masks are required because:

```text
first and last detector time layers may have fewer detectors than interior layers
missing lattice sites are filled with zero but must be masked
```

The minimum implementation-blocking metadata are:

```text
check_coordinates
stim_detector_coords
detector_lattice_coords
detector_type or check_type
valid_site_mask
check_to_data_map
data_qubit_coordinates
logical_supports
```

Boundary handling must be specified before any boundary-sensitive benchmark is
interpreted as a controlled result.

---

## 7. Geometry-Aware Surface Conv3D Contract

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

## 8. Check-To-Data Scatter Contract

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

## 9. Logical-Support Pooling Contract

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

## 10. Logical Observable Head And Label/Loss Contract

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

## 11. Separation From RFC-002 Benchmark Interface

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

## 12. Non-Goals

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
final code serialization format
native backend interface
controlled benchmark protocol
```

This RFC records an initial Stim-generated rotated memory mapping candidate, but
does not define a universal detector mapping for all surface-code variants or
future code families.

---

## 13. Open Questions

```text
canonical handling of both rotated_memory_x and rotated_memory_z
authoritative source for X/Z detector type
whether check_type refers to detector basis, stabilizer basis, memory basis, or
multiple fields
whether boundary time layers need separate metadata
whether geometry should store both raw Stim coords and normalized lattice coords
whether Sx = d + 1 and Sy = d + 1 hold for all intended Surface Code memory
variants
how future non-rotated or BB/qLDPC geometries map to the abstraction
dense versus sparse mask policy
time handling in check-to-data scatter
boundary handling
geometry serialization format
```

Additional discovery should determine whether Surface Code detector coordinates
can be represented faithfully with `Sx = d + 1, Sy = d + 1` for all target memory
experiments.

---

## 14. Acceptance Criteria

RFC-001 Revision 2 is ready for next review when it clearly records:

```text
flat dets to detector_lattice mapping
coordinate normalization rule
R definition
3D valid_site_mask
boundary_mask candidate
raw and normalized coordinate metadata
detector_type/check_type requirement and unresolved source
implementation remains blocked
```

Approval of this RFC would approve the model-internal interface documentation
only. It would not approve implementation, tests, benchmark execution, or
performance claims.

---

## 15. Implementation Blocked Statement

Implementation remains blocked.

Before implementation, the project still needs approval for:

```text
detector-coordinate mapping for the canonical initial circuit scope
authoritative detector_type/check_type source
geometry metadata generation
mask representation
check-to-data scatter behavior
logical-support pooling representation
adapter interaction with RFC-002 DecodeBatch and DecodeResult
```

No source code should be created from this RFC until a later implementation plan
is reviewed and explicitly approved.
