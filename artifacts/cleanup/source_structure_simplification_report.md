# Source Structure Simplification Report

## Scope
B180 prunes the active source tree around the compact train/evaluate/paper-axis diagnostic path.
Non-core gate, approval, retry, benchmark, legacy smoke, and report modules are preserved under legacy archives instead of being deleted.

## Core Closure
17 source files are in the recomputed active import closure.

## Kept Core Files
- `src/cascade_decoding/__init__.py`
- `src/cascade_decoding/adapters/__init__.py`
- `src/cascade_decoding/adapters/stim_batch.py`
- `src/cascade_decoding/adapters/stim_lattice.py`
- `src/cascade_decoding/adapters/stim_supervised.py`
- `src/cascade_decoding/checkpoints/__init__.py`
- `src/cascade_decoding/checkpoints/schema.py`
- `src/cascade_decoding/checkpoints/torch_io.py`
- `src/cascade_decoding/data/__init__.py`
- `src/cascade_decoding/data/stim_generator.py`
- `src/cascade_decoding/data/stim_surface_adapter.py`
- `src/cascade_decoding/evaluation/__init__.py`
- `src/cascade_decoding/evaluation/evaluate_observable_decoder.py`
- `src/cascade_decoding/evaluation/intervals.py`
- `src/cascade_decoding/evaluation/paper_axis_diagnostics.py`
- `src/cascade_decoding/evaluation/plot_training_diagnostics.py`
- `src/cascade_decoding/evaluation/statistical_result.py`
- `src/cascade_decoding/geometry/__init__.py`
- `src/cascade_decoding/geometry/surface_code.py`
- `src/cascade_decoding/geometry/types.py`
- `src/cascade_decoding/models/__init__.py`
- `src/cascade_decoding/models/torch_cascade.py`
- `src/cascade_decoding/models/torch_embedding.py`
- `src/cascade_decoding/models/torch_head.py`
- `src/cascade_decoding/models/torch_pooling.py`
- `src/cascade_decoding/models/torch_scatter.py`
- `src/cascade_decoding/models/torch_surface_conv.py`
- `src/cascade_decoding/training/__init__.py`
- `src/cascade_decoding/training/train_observable_decoder.py`
- `scripts/run_training_diagnostic.py`
- `scripts/run_paper_axis_diagnostic.py`
- `scripts/smoke/core_training_pipeline_smoke.py`
- `scripts/smoke/paper_axis_pipeline_smoke.py`

## Legacy Movement
324 tracked Python files were moved to legacy archive paths.

## Deleted Files
No tracked source or script files were deleted by this cleanup.

## Validation
- `core_training_pipeline_smoke.py`: PASS
- `paper_axis_pipeline_smoke.py`: PASS
- static core import check: PASS

## Claim Boundary
No paper-level claim, benchmark claim, baseline comparison claim, or general LER claim is made.
