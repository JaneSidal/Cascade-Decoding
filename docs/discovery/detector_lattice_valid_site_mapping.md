# Detector Lattice Valid-Site Mapping Discovery

## 1. Summary

Batch 31C correctly hard-stopped because the proposed row-major dense reshape
assumption was invalid for the current repository contract.

Observed relation:

```text
flat detector_bits length != product(geometry.detector_lattice_shape)
```

Therefore `detector_lattice_shape` is not a dense flat reshape target. It is a
sparse / valid-site detector lattice canvas. Future mapping must place flat
Stim detector bits into valid detector lattice coordinates and leave invalid
cells empty/zero.

This document is discovery only. It does not approve implementation, training,
benchmark execution, or geometry convention changes.

## 2. Observed Mismatch

Inspection target:

```text
distance = 3
rounds = 3
```

For `surface_code:rotated_memory_x` with `MemoryBasis.X_MEMORY`:

```text
circuit.num_detectors = 24
circuit.num_observables = 1
geometry.num_detectors = 24
geometry.num_obs = 1
geometry.detector_lattice_shape = (4, 4, 4)
product(detector_lattice_shape) = 64
```

For `surface_code:rotated_memory_z` with `MemoryBasis.Z_MEMORY`:

```text
circuit.num_detectors = 24
circuit.num_observables = 1
geometry.num_detectors = 24
geometry.num_obs = 1
geometry.detector_lattice_shape = (4, 4, 4)
product(detector_lattice_shape) = 64
```

The detector count agrees between Stim and `SurfaceCodeGeometry`, but it does
not equal the dense lattice cell count. A naive reshape from `(B, 24)` to
`(B, 4, 4, 4)` is invalid.

## 3. Current Geometry Fields

`SurfaceCodeGeometry` is a dataclass with the following relevant fields:

```text
distance
rounds
memory_basis
num_data_qubits
num_check_sites
num_detectors
num_obs
detector_lattice_shape
data_qubit_ids
check_site_ids
data_qubit_coords
check_coords
stim_qubit_id_aliases
stim_detector_coords
detector_lattice_coords
valid_site_mask
spatial_boundary_mask
temporal_boundary_mask
check_type
detector_type
check_to_data_map
check_to_data_relations
logical_supports
metadata
```

Detector-related fields discovered through `dir(geometry)`:

```text
check_coords
data_qubit_coords
detector_lattice_coords
detector_lattice_shape
detector_type
num_detectors
spatial_boundary_mask
stim_detector_coords
temporal_boundary_mask
valid_site_mask
```

For the current `make_rotated_surface_code_geometry(distance=3, rounds=3, ...)`
factory output:

```text
stim_detector_coords = None
detector_lattice_coords = None
valid_site_mask = None
spatial_boundary_mask = None
temporal_boundary_mask = None
detector_type = None
```

So the dataclass has field names for detector coordinate and mask data, but the
current clean-room geometry factory does not populate them.

Current metadata:

```text
code_family = surface_code
layout = rotated
scope = minimal_batch3_geometry_smoke
stim_validated = False
check_to_data_map_source = clean_room_diagonal_offsets
check_to_data_relations = raw_offset_tuples
logical_support_source = clean_room_stim_observable_orientation
```

## 4. Existing Smoke Behavior

Files inspected:

```text
src/cascade_decoding/geometry/surface_code.py
src/cascade_decoding/geometry/types.py
src/cascade_decoding/data/stim_surface_adapter.py
scripts/smoke/stim_surface_smoke.py
scripts/smoke/check_to_data_vs_stim_smoke.py
scripts/smoke/logical_support_vs_stim_smoke.py
```

The geometry factory sets:

```text
num_detectors = rounds * (distance * distance - 1)
detector_lattice_shape = (rounds + 1, distance + 1, distance + 1)
```

The existing `scripts/smoke/stim_surface_smoke.py` does not use dense reshape.
It calls:

```text
map_stim_detector_samples_to_lattice(...)
```

from:

```text
src/cascade_decoding/data/stim_surface_adapter.py
```

That adapter derives detector lattice coordinates from Stim detector
coordinates:

```text
circuit.get_detector_coordinates()
for each detector_index:
    x, y, t = coords[:3]
    lattice_coord = (int(t), int(x / 2), int(y / 2))
```

It then creates a dense canvas with shape:

```text
(rounds + 1, distance + 1, distance + 1)
```

and fills only valid detector sites:

```text
detector_bits[shot, detector_index]
    -> detector_lattice[shot, r_coord, ix_coord, iy_coord]
```

It also constructs:

```text
valid_site_mask[r_coord][ix_coord][iy_coord] = True
```

Existing smoke checks confirm:

```text
true_count(valid_site_mask) == validation.num_detectors
nested_sum(all_zero_sample_lattice) == 0
nested_sum(all_one_sample_lattice) == validation.num_detectors
detector_coordinate_collision_count == 0
normalized_detector_time_slices == tuple(range(distance + 1))
```

This is valid-site mapping behavior, not dense row-major reshape behavior.

## 5. Required Future Mapping Contract

Future `detector_bits -> detector_lattice` mapping should use this contract:

```text
flat detector_bits shape:
    (B, num_detectors)

dense detector_lattice shape:
    (B, *geometry.detector_lattice_shape)
```

Mapping must be explicit:

```text
detector_bits[:, i]
    -> detector_lattice[:, r, x, y]
```

using an approved detector index to lattice coordinate mapping.

Invalid lattice cells should remain:

```text
zero
False
```

depending on the output representation.

Flatten round-trip must not use naive dense reshape. It must extract only valid
sites in detector index order:

```text
detector_lattice[:, valid_site_coords_in_detector_index_order]
    -> detector_bits
```

## 6. Mapping Source Options

An existing mapping source exists in:

```text
src/cascade_decoding/data/stim_surface_adapter.py
```

Specifically:

```text
_detector_lattice_coords(circuit)
map_stim_detector_samples_to_lattice(...)
```

This source is Stim-derived and already used by smoke validation.

The current `SurfaceCodeGeometry` dataclass also has candidate fields:

```text
stim_detector_coords
detector_lattice_coords
valid_site_mask
```

but they are not populated by `make_rotated_surface_code_geometry`.

Therefore future B31C-B has two possible paths:

```text
A. Implement a helper that uses the existing Stim-derived mapping source already
   present in stim_surface_adapter.py.

B. First approve and populate an explicit detector_index_to_lattice_coord or
   detector_lattice_coords contract on SurfaceCodeGeometry.
```

Path B would require separate approval because it changes the geometry contract.

## 7. Ambiguities

Current ambiguity:

```text
SurfaceCodeGeometry exposes detector_lattice_coords and valid_site_mask fields,
but the factory leaves them None.
```

The source of truth for detector index ordering is therefore currently not the
clean-room geometry object itself. It is the Stim circuit detector coordinate
order used by `stim_surface_adapter.py`.

Future implementation must avoid switching to Ising-Decoding `trainX` / `trainY`
conventions or soft-info geometry conventions as the source of truth.

## 8. Explicit Non-Claims

This discovery does not claim or approve:

```text
implementation
training
Dataset/DataLoader
persistent sample generation pipeline
benchmark execution
PyMatching comparison
LER improvement claim
runtime claim
throughput claim
model-quality claim
paper replication claim
```

No model conclusion may be inferred from this mapping discovery.

## 9. Recommended Next Step

Recommended B31C-B path:

```text
Implement detector_bits -> detector_lattice helper only if the mapping source is
explicitly approved.
```

The lowest-risk immediate implementation path is to reuse the existing
Stim-derived mapping logic from `stim_surface_adapter.py` for Stim samples,
while preserving the current geometry convention.

If the project wants the mapping to be geometry-owned instead, first approve an
explicit detector index to lattice coordinate contract, such as:

```text
geometry.detector_lattice_coords
geometry.valid_site_mask
```

populated in detector index order.
