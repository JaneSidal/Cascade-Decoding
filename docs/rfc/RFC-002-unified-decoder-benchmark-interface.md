# RFC-002: Unified Decoder Benchmark Interface

## Status

```text
Status: Draft
Implementation: Blocked
Benchmarks: Not approved
Performance claims: Not allowed
```

## Scope

This RFC defines the repository-wide benchmark interface that all decoders must
satisfy independently from each decoder's internal model interface.

This RFC is documentation-only.

No implementation, source module, test, benchmark run, native backend, or
performance claim is approved by this RFC.

---

## 1. Confirmed Facts

```text
Cascade-Decoding is documentation-only.
No implementation is approved.
The project targets Surface Code memory decoding first.
The benchmark interface and model internal interface are separate.
The benchmark canonical input is dets_and_obs or dets + gt_obs.
Decoder outputs must normalize to pred_obs.
Runtime/throughput/confidence are not controlled benchmark claims yet.
```

---

## 2. Project Decision

The canonical benchmark interface is:

```text
dets_and_obs -> pred_obs
```

or equivalently:

```text
dets + gt_obs -> pred_obs
```

The Cascade model internal interface must remain separate from this benchmark
interface.

The benchmark interface is the comparison boundary shared by all decoder
adapters. A decoder may use any internal representation, but benchmark results
must be expressed through the common input/output schemas in this RFC.

---

## 3. DecodeBatch Schema

`DecodeBatch` is a documentation-level schema. It is not a code API and does not
authorize implementation.

Required fields:

```text
dets:
    shape: (B, num_dets)
    dtype: bool or uint8-compatible
    meaning: detector-event bits for each shot

gt_obs:
    shape: (B, num_obs)
    dtype: bool or uint8-compatible
    meaning: ground-truth logical observable bits

num_obs:
    type: int
    meaning: number of logical observables

metadata:
    optional dict
    suggested fields:
        code_family
        distance
        rounds
        noise_model
        physical_error_rate
        seed
        circuit_id
        dem_id

sample_ids:
    optional array/list
    meaning: stable per-shot identifiers for debugging/reproducibility
```

Optional fields:

```text
dem:
    detector error model or reference to DEM source

geometry:
    optional geometry metadata for adapters that need it
```

The `dets_and_obs` form is interpreted as a source representation that can be
split into:

```text
dets
    detector-event bits

gt_obs
    final num_obs columns or equivalent logical observable labels
```

The exact parsing rule for a concrete dataset remains a dataset-specific adapter
responsibility unless a later RFC defines a repository-wide file format.

---

## 4. DecodeResult Schema

`DecodeResult` is a documentation-level schema. It is not a code API and does
not authorize implementation.

Required fields:

```text
pred_obs:
    shape: (B, num_obs)
    dtype: bool or uint8-compatible
    meaning: decoder-predicted logical observable bits
```

Optional fields:

```text
logits:
    shape: (B, num_obs)
    dtype: float
    meaning: raw model logits if available

confidence:
    shape: (B, num_obs) or (B,)
    dtype: float
    meaning: optional confidence score, not required for LER

metadata:
    optional dict
    meaning: decoder-specific diagnostics
```

All decoder outputs must normalize to `pred_obs` before benchmark metrics are
computed.

---

## 5. DecoderAdapter Protocol

Every adapter must conceptually implement:

```text
prepare(context)
decode(batch) -> DecodeResult
```

This is a conceptual protocol only. No code interface, abstract base class,
source module, or implementation is approved by this RFC.

Expected meaning:

```text
prepare(context):
    optional setup step for decoder-specific resources, such as DEMs, matching
    graphs, geometry metadata, model checkpoints, or static transforms

decode(batch):
    consumes a DecodeBatch-compatible object and returns a DecodeResult-compatible
    object
```

---

## 6. Adapter Boundaries

### PyMatchingAdapter

```text
input: dets + DEM/matching graph
output: pred_obs
```

The adapter may build or receive a matching graph during `prepare(context)`.
Benchmark metrics are computed only from normalized `pred_obs` and `gt_obs`.

### BPOSDAdapter

```text
input: dets or syndrome plus parity-check/DEM-derived structure
output: pred_obs
```

The adapter may require parity-check or DEM-derived structures. Those structures
belong in `prepare(context)`, `metadata`, `dem`, or future adapter-specific
configuration.

### IsingDecodingAdapter

```text
input: DecodeBatch
internal conversion: dets -> Ising/legacy trainX or Ising workflow input
output: pred_obs
```

Note:

```text
Ising-Decoding remains external/integration-oriented.
```

This adapter must not make the Ising/legacy `trainX` representation the
repository-wide benchmark interface.

### CascadeFaithfulAdapter

```text
input: DecodeBatch
internal conversion: dets -> paper-faithful detector lattice + geometry
output: logits -> pred_obs
```

The paper-faithful Cascade model may consume a transformed internal detector
lattice, but the benchmark boundary remains `DecodeBatch -> DecodeResult`.

---

## 7. LER Metric Contract

Primary benchmark metric:

```text
error_per_shot = any(pred_obs XOR gt_obs over observable dimension)
LER = mean(error_per_shot)
```

Required shape compatibility:

```text
pred_obs.shape == gt_obs.shape == (B, num_obs)
```

Required interpretation:

```text
A shot is counted as a logical error if any predicted logical observable bit
differs from the corresponding ground-truth logical observable bit.
```

More detailed metrics are future benchmark protocol topics unless separately
approved:

```text
per-observable LER
confidence calibration
runtime
throughput
memory
latency
```

Runtime, throughput, and memory must not be treated as controlled benchmark
claims until a controlled benchmark protocol is approved.

---

## 8. Separation Rule

The benchmark interface must not expose or require Cascade's internal detector
lattice representation.

The Cascade paper-faithful model may consume a transformed detector lattice
internally, but all benchmark comparisons operate through:

```text
DecodeBatch
DecodeResult
```

This separation allows different decoder families to share a benchmark boundary
without forcing PyMatching, BPOSD, Ising-Decoding, and Cascade-faithful models to
share the same internal representation.

---

## 9. Non-Goals

This RFC does not approve:

```text
model implementation
benchmark execution
performance claims
native backend
C++/CUDA/Kokkos binding
BB/qLDPC implementation
Ising-Decoding backport
```

This RFC also does not define:

```text
repository-wide dataset file format
final runtime/throughput benchmark protocol
confidence calibration benchmark protocol
Cascade paper-faithful internal tensor layout
```

---

## 10. Acceptance Criteria

RFC-002 Revision 1 is ready for approval review when it clearly specifies:

```text
DecodeBatch schema
DecodeResult schema
DecoderAdapter protocol
adapter boundaries
LER metric contract
separation between benchmark interface and model internal interface
future-work status for runtime/confidence/native backend
```

Approval of this RFC would approve the benchmark-interface documentation only.
It would not approve implementation.

---

## 11. Future Work

Future RFCs or revisions should define:

```text
concrete dataset format
batch serialization format
adapter configuration schema
controlled runtime/throughput protocol
confidence and calibration metrics
native backend benchmark policy
```
