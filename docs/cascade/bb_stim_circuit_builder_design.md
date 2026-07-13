# BB Stim Circuit Builder Design

## Scope

This document defines the first Stim circuit-builder design for bivariate
bicycle codes in this repository.

The immediate target is not a full BB-code benchmark. The immediate target is a
minimal, inspectable builder boundary:

```text
BivariateBicycleCodeGeometry
-> stabilizer measurement schedule
-> Stim Circuit with DETECTOR annotations
-> optional OBSERVABLE_INCLUDE only when logical supports are explicitly supplied
```

## Confirmed Facts

The current repository has a structural BB geometry foundation:

```text
src/cascade_decoding/geometry/bb_code.py
```

It can construct BB144 algebraic CSS matrices:

```text
H_Z = [A | B]
H_X = [B^T | A^T]
```

The current BB geometry foundation validates:

```text
H_X H_Z^T = 0 mod 2
```

The current geometry metadata explicitly states:

```text
stim_circuit_available = false
logical_operator_derivation = not_implemented
```

Stim does not provide an in-tree BB-code generator through
`stim.Circuit.generated`. Therefore BB memory circuits must be constructed by
repo code.

## Project Decisions

### Builder Location

Use a BB-specific builder module:

```text
src/cascade_decoding/data/stim_bb_builder.py
```

Do not extend the surface-code-only `stim_generator.py` task allowlist with a
fake `bb_code:*` Stim-generated task. BB circuits are custom circuits, not Stim
builtin generated circuits.

### Core Builder API

The builder should expose a small function:

```python
make_bb_memory_circuit(
    *,
    geometry: BivariateBicycleCodeGeometry,
    rounds: int,
    logical_observables: tuple[BBLogicalObservableSpec, ...] = (),
    noise: BBStimNoiseConfig | None = None,
) -> BBStimCircuitBuildResult
```

The result should include:

```text
circuit
geometry
rounds
num_data_qubits
num_x_checks
num_z_checks
num_observables
measurement_index_map
detector_count
schedule_summary
logical_observable_status
```

### Logical Observable Boundary

The builder may create a stabilizer measurement circuit without logical
observables for structural validation, but a LER-ready memory circuit requires
explicit logical observable supports.

If `logical_observables` is empty, the builder must report:

```text
logical_observable_status = unavailable
num_observables = 0
```

If a caller requests LER evaluation or `append_observables=True`, the caller
must require logical observables first. Do not fabricate BB logical operators
inside the circuit builder.

### Qubit Allocation

For a BB code with `num_base_sites = m * n`:

```text
data qubits:
  q_block_a[0:num_base_sites]
  q_block_b[0:num_base_sites]

check ancillas:
  z_check[0:num_z_checks]
  x_check[0:num_x_checks]
```

The first implementation can use one ancilla per check and reuse ancillas each
round.

### Stabilizer Measurement Convention

For each Z check row in `H_Z`:

```text
reset Z ancilla in |0>
CNOT data -> z_ancilla for each supported data qubit
measure z_ancilla in Z basis
```

For each X check row in `H_X`:

```text
reset X ancilla in |+>
CNOT x_ancilla -> data for each supported data qubit
measure x_ancilla in X basis
```

This matches the standard circuit pattern for CSS stabilizer measurement.

### Gate Scheduling

Use deterministic term-layer scheduling before attempting a generic graph
edge-coloring scheduler.

For BB144, each polynomial term maps every check site to one data site. This
gives a natural schedule:

```text
Z-check layers:
  A terms over block A
  B terms over block B

X-check layers:
  B^T terms over block A
  A^T terms over block B
```

Each layer should contain CNOTs with no repeated check ancilla and no repeated
data qubit within that layer. A smoke test should verify this property.

If this term-layer invariant fails for a future BB code, the builder should
raise a clear `ValueError` and future work can add a greedy edge-coloring
scheduler.

### Detector Construction

For repeated memory rounds, each check measurement should produce detector
events by comparing consecutive measurements of the same check:

```text
DETECTOR rec[current_check_measurement] rec[previous_same_check_measurement]
```

Boundary detectors for the first and final round depend on the chosen memory
state and final data-basis measurement. They should not be guessed in v0.

The first implementation should support:

```text
inter-round check-change detectors
```

and should mark boundary detector support as:

```text
boundary_detector_status = not_implemented
```

until the memory experiment and logical observable convention are explicit.

### Coordinates

Use explicit coordinates for later detector-lattice mapping:

```text
data block A: (x, y, 0)
data block B: (x, y, 1)
Z check:      (x, y, 2)
X check:      (x, y, 3)
detector:     (x, y, check_type, round)
```

Stim accepts arbitrary detector-coordinate dimensions. This is preferable to
forcing BB codes into the surface-code `(time, x, y)` lattice shape.

## Proposed Files

Implementation files:

```text
src/cascade_decoding/data/stim_bb_builder.py
```

Optional schema file if the builder grows:

```text
src/cascade_decoding/data/bb_circuit_types.py
```

Smoke tests:

```text
scripts/smoke/bb_stim_schedule_smoke.py
scripts/smoke/bb_stim_circuit_builder_smoke.py
```

## Builder Stages

### Stage 1: Schedule Builder

Input:

```text
BivariateBicycleCodeGeometry
```

Output:

```text
term-layer CNOT schedule
```

Validation:

```text
all H_Z support edges are covered exactly once
all H_X support edges are covered exactly once
no repeated data qubit inside a layer
no repeated check ancilla inside a layer
```

### Stage 2: Stabilizer Circuit Builder

Input:

```text
geometry
rounds
schedule
```

Output:

```text
Stim Circuit
```

Validation:

```text
circuit.num_detectors equals inter-round detector count
circuit compiles detector sampler
zero-noise sampling succeeds
```

Implementation status:

```text
implemented for structural inter-round detectors only
logical observables: optional explicit caller support only
boundary detectors: not_implemented
LER-ready status: false
```

The current builder can append `OBSERVABLE_INCLUDE` only when the caller passes
an explicit observable support. The builder does not derive or validate that the
support is a true BB logical operator. Boundary detectors remain unavailable, so
the result is still not treated as a complete LER-ready BB memory experiment.

Logical support extraction status:

```text
BB144 GF(2) quotient-basis extraction: implemented
Z logical representatives: 12
X logical representatives: 12
OBSERVABLE_INCLUDE wiring from extracted supports: implemented
selected-basis initial/final boundary detectors: implemented
configurable builder noise and dets_and_obs sampling: implemented
BB dets_and_obs split adapter: implemented
minimum-weight logical claim: false
paper-canonical logical-basis claim: false
```

### Stage 3: Logical Observable Integration

Input:

```text
explicit BB logical observable supports
```

Output:

```text
OBSERVABLE_INCLUDE annotations
num_observables > 0
```

Validation:

```text
append_observables sample shape = num_detectors + num_observables
```

This stage should not derive logical operators implicitly.

### Stage 4: Sinter Evaluation Hook

Only after Stage 3:

```text
BB circuit
-> sinter.Task
-> neural decoder wrapper / baseline decoder
-> p-sweep LER evaluation
```

## Non-goals

The first BB Stim builder must not:

```text
claim BB decoding performance
train a BB neural decoder
invent BB logical operators
force BB samples into the existing surface detector lattice
compare against paper BB results
optimize CUDA scheduling
```

## Open Questions

1. Which BB memory logical operators should be used for the first LER-ready
   circuit?
2. Should the first BB circuit measure all 12 logical observables for BB144, or
   a smaller explicitly supplied subset for smoke validation?
3. Should boundary detectors be implemented together with logical observables,
   or as a separate boundary-detector gate?
4. Should the BB neural model consume a graph/check tensor instead of a dense
   surface-like lattice?

## Recommended Next Step

Implement Stage 1 only:

```text
BB144 term-layer schedule builder
```

This creates no Stim circuit yet. It only proves that the BB144 algebraic
checks can be decomposed into deterministic CNOT layers without same-layer
qubit collisions. That is the safest bridge from the current matrix foundation
to a real custom Stim circuit.
