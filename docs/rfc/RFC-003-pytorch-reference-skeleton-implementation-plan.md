# RFC-003: PyTorch Reference Skeleton Implementation Plan

## Status

```text
Status: Draft
Implementation: Not approved
Benchmarks: Not approved
Performance claims: Not allowed
```

## Purpose

RFC-003 does not implement Cascade-Decoding.

This RFC only plans the first source skeleton that may later be approved. It
translates RFC-001 and RFC-002 into a staged source-tree and smoke-test plan for
a future PyTorch reference skeleton.

No source module, test, benchmark execution, training workflow, model behavior,
or performance claim is approved by this RFC.

---

## 1. Confirmed Inputs

```text
RFC-001 defines the paper-faithful Surface Code internal interface.
RFC-002 defines the benchmark interface.
Initial target is Surface Code memory decoding.
Initial canonical circuits are surface_code:rotated_memory_x and
surface_code:rotated_memory_z.
BB/qLDPC/generalized convolution are future work.
C++/CUDA/Kokkos/native bindings are future work.
```

---

## 2. Proposed Source Tree

Candidate skeleton only:

```text
src/cascade_decoding/
    __init__.py

    geometry/
        __init__.py
        surface_code.py
        types.py

    data/
        __init__.py
        decode_batch.py
        stim_surface_adapter.py

    models/
        __init__.py
        embedding.py
        surface_conv.py
        scatter.py
        pooling.py
        cascade_surface.py

    adapters/
        __init__.py
        decoder_adapter.py
        cascade_faithful_adapter.py
        pymatching_adapter.py

    metrics/
        __init__.py
        logical_error_rate.py
```

This tree is a planning target only. It does not approve creating these files.

---

## 3. Proposed Test Tree

Candidate smoke-test plan only:

```text
tests/
    test_geometry_surface_smoke.py
    test_stim_detector_mapping_smoke.py
    test_decode_batch_schema_smoke.py
    test_cascade_forward_shape_smoke.py
    test_ler_metric_smoke.py
```

No tests are implemented by RFC-003.

---

## 4. Minimal Implementation Milestones

These batches are proposed planning stages. They do not approve implementation.

### Batch 1

```text
package skeleton and imports only
```

### Batch 2

```text
documentation-level dataclass stubs for DecodeBatch / DecodeResult / geometry
types
```

### Batch 3

```text
SurfaceCodeGeometry generator smoke for d=3,5
```

### Batch 4

```text
Stim validation smoke for rotated_memory_x/z
```

### Batch 5

```text
detector_lattice mapping smoke
```

### Batch 6

```text
model component shape stubs:
    embedding
    surface Conv3D backbone placeholder
    check-to-data scatter placeholder
    logical-support pooling placeholder
```

### Batch 7

```text
CascadeSurface forward shape smoke:
    input detector_lattice + geometry
    output logits (B, num_obs)
```

### Batch 8

```text
CascadeFaithfulAdapter planning:
    DecodeBatch -> detector_lattice + geometry -> logits -> DecodeResult
```

---

## 5. Explicit Non-Goals

RFC-003 does not approve:

```text
training loop
benchmark execution
LER claims
performance claims
native backend
BB/qLDPC implementation
Ising-Decoding backport
checkpoint format
model optimization
TensorRT/ONNX export
```

---

## 6. Interface Boundaries

RFC-002 benchmark boundary remains:

```text
DecodeBatch -> DecodeResult
```

RFC-001 model boundary remains:

```text
detector_lattice + geometry -> logits
```

`CascadeFaithfulAdapter` owns conversion between the two boundaries.

`PyMatchingAdapter` does not require Cascade geometry metadata.

---

## 7. Approval Blockers Before Implementation

Implementation remains blocked until these are resolved, approved, or explicitly
deferred in an implementation plan:

```text
parity-to-X/Z convention still unresolved
geometry serialization not decided
relation metadata enum vs offset tuple unresolved
scatter aggregation rule deferred
temporal aggregation rule deferred
validation failure policy unresolved
exact source tree not approved
dependency policy not approved
packaging policy not approved
```

---

## 8. Proposed Approval Path

```text
RFC-003 Draft
-> GPT review
-> user approval
-> commit RFC-003
-> only then consider Batch 1 implementation prompt
```

---

## 9. Recommended First Implementation Batch After Approval

Batch 1 should create package skeleton and no mathematical behavior.

Expected commit message candidate:

```text
docs: add PyTorch skeleton implementation plan
```

This is a recommendation for a future approved implementation prompt, not an
approval to implement.

---

## 10. Change Report

```text
Files Changed:
    none

Files Created:
    docs/rfc/RFC-003-pytorch-reference-skeleton-implementation-plan.md

Files Deleted:
    none

Decision Changes:
    none approved; RFC-003 proposes a staged implementation plan for review

Interface Changes:
    none applied; RFC-001 and RFC-002 remain the governing interface documents

Config Changes:
    none

Test Results:
    not run; documentation-only task

Documentation Changes:
    added RFC-003 draft for PyTorch reference skeleton implementation planning

Git Status:
    to be reported by Codex after file creation

Need GPT Review:
    YES

Recommended Next Step:
    GPT RFC-003 review
```
