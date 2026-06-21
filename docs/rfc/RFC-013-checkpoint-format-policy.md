# RFC-013: Checkpoint Format Policy

## Status

Draft

## Scope

This RFC defines a future checkpoint format and safety policy for Cascade-Decoding.

This RFC is documentation and policy only.

This RFC does not approve checkpoint save code, checkpoint load code, checkpoint files, training loops, benchmark execution, runtime timing, result artifacts, or performance claims.

## Current Approved State

Confirmed project state:

- No checkpoint format is currently approved for implementation.
- No checkpoint save or load code is currently approved.
- No trained model artifact is approved.
- No persistent checkpoint artifact is approved.
- Existing train, evaluation, and benchmark work remains smoke-only or metadata-only unless a later RFC explicitly approves broader behavior.

Project decision:

- Checkpoint design must be documented before any save or load implementation is added.
- Checkpoint files are generated artifacts and must remain untracked by default.

## Checkpoint Definition

A checkpoint is any serialized model-related artifact that can be used to restore or inspect model state.

This includes, but is not limited to:

- model weights
- optimizer state
- scheduler state
- EMA weights
- training state
- model config
- metadata associated with training or evaluation

Policy boundaries:

- RFC-013 defines format only.
- RFC-013 does not approve `torch.save`.
- RFC-013 does not approve `torch.load`.
- RFC-013 does not approve committing checkpoint files.
- RFC-013 does not approve any persistent checkpoint artifact.

## Proposed Checkpoint Schema

Future checkpoint payloads should use a dictionary-like structure with an explicit schema version.

Required top-level fields:

- `schema_version`
- `checkpoint_kind`
- `created_at_utc`
- `git_commit`
- `package_version_or_project_version`
- `model_class`
- `model_config`
- `model_state_dict`
- `training_config`
- `geometry_config`
- `data_config`
- `task_config`
- `threshold_config`
- `dependency_versions`
- `random_seed_info`
- `notes`

Optional future fields:

- `optimizer_state_dict`
- `scheduler_state_dict`
- `ema_model_state_dict`
- `step`
- `epoch`
- `metric_snapshot`
- `benchmark_metadata`

Implementation approval status:

- `optimizer_state_dict` is not approved until optimizer-state checkpoint policy is approved.
- `scheduler_state_dict` is not approved until scheduler-state checkpoint policy is approved.
- `ema_model_state_dict` is not approved until EMA policy is approved.
- `step` and `epoch` are not approved until a training loop policy approves them.
- `metric_snapshot` is not approved until evaluation artifact policy approves it.
- `benchmark_metadata` is not approved until benchmark artifact policy approves it.

## Required Metadata

Checkpoint metadata must be sufficient to inspect and reproduce the context of the serialized state.

Required metadata should include:

- git commit
- model class name
- model config fields
- memory basis
- task
- distance
- rounds
- detector lattice shape
- number of observables
- noise parameters
- threshold
- training config if training was used
- seed information
- torch version if torch is used
- Stim version if Stim is used
- PyMatching version if PyMatching-related metadata is present
- Python version
- device information if relevant

Metadata must distinguish confirmed fields from future optional fields. Missing required fields must be treated as schema errors by future load logic.

## Format Constraints

Future checkpoint format constraints:

- Use a versioned schema.
- Use plain Python containers where possible.
- Store tensors only in `state_dict`-like fields.
- Avoid storing live objects.
- Avoid storing callables.
- Avoid storing open files.
- Avoid storing model instances.
- Avoid storing environment-specific paths.
- Avoid absolute paths unless explicitly justified.
- Keep checkpoint metadata inspectable without running training.
- Future loading should support a `map_location` policy.
- Future loading should prefer safe loading patterns where available.
- Future load logic must validate `schema_version` before using state fields.

Future load logic must fail closed if the schema is unknown or incompatible unless an explicit migration path has been approved.

## Artifact Policy

Checkpoint files are generated artifacts.

Policy:

- Checkpoint files must not be committed by default.
- Large binary checkpoint files must not be committed.
- Trained checkpoint files must not be committed unless a future RFC explicitly approves a tiny test fixture.
- Temporary checkpoint smoke files must use temporary directories.
- Temporary checkpoint smoke files must leave no repository artifacts.
- `CASCADE_DECODING_MD_SOURCE.zip` may be regenerated after documentation changes, but it must remain untracked unless explicitly approved.

## Security And Robustness Policy

Loading serialized model artifacts can be unsafe if files are untrusted.

Future load code must:

- document trusted-source assumptions
- validate expected fields
- validate schema version
- validate model class compatibility
- validate config compatibility
- fail closed on unknown schema versions unless explicit migration is implemented
- reject missing required fields
- avoid silently ignoring required-field mismatches
- avoid instantiating arbitrary objects from checkpoint contents

Future load code must not treat checkpoint contents as trusted executable objects.

## Boundary With Training

Training loop behavior is not approved by RFC-013.

Policy:

- Checkpoint format policy does not imply training is approved.
- Future training loop policy must define when checkpoints may be produced.
- Future checkpoint save/load smoke may test only a tempfile roundtrip.
- Future checkpoint save/load smoke must not imply real training.
- Future checkpoint save/load smoke must not create a persistent checkpoint artifact in the repository.

## Boundary With Benchmark And Evaluation

Checkpoints are not benchmark results.

Policy:

- Benchmark metadata in checkpoints is not approved yet.
- Evaluation metrics in checkpoints are not approved yet.
- Runtime claims must not be inferred from checkpoint presence.
- LER claims must not be inferred from checkpoint presence.
- Performance claims must not be inferred from checkpoint presence.
- Reproduction claims must not be inferred from checkpoint presence.

## Future Staged Plan

Planned sequence:

- B40: checkpoint save/load smoke, tempfile only, no committed checkpoint artifact, no training loop, no benchmark, no performance claim
- B41: training loop policy
- B42: bounded training loop skeleton
- B43: statistical evaluation policy
- B44: runtime timing policy
- B45: real benchmark candidate only after all relevant policies and audits

No item in this staged plan is approved for implementation by this RFC alone.

## Required Audit Gates

Required gates:

- Audit before checkpoint save/load implementation
- Audit after checkpoint save/load smoke
- Audit before any checkpoint artifact is persisted
- Audit before any checkpoint file is committed
- Audit before optimizer or scheduler state is added
- Audit before benchmark or evaluation metadata is stored in checkpoints
- Audit before trained checkpoint artifacts are produced

## Safe Language Policy

Allowed language:

- checkpoint format policy
- proposed schema
- future checkpoint smoke
- tempfile roundtrip
- no checkpoint artifact committed
- no training claim
- no benchmark claim

Forbidden language without future approval:

- trained model available
- model learned
- LER improved
- model outperformed PyMatching
- benchmark result
- speedup
- runtime improvement
- reproduced paper result
- production-ready checkpoint

The forbidden phrases above are recorded only as policy boundaries. They are not claims about project results.

## Non-Goals

RFC-013 does not approve:

- checkpoint save implementation
- checkpoint load implementation
- `torch.save`
- `torch.load`
- committed checkpoint files
- persistent training artifacts
- real training loops
- benchmark execution
- runtime timing
- PyMatching comparison execution
- metric snapshots in checkpoints
- benchmark metadata in checkpoints
- performance claims
- reproduction claims

