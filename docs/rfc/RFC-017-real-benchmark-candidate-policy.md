# RFC-017: Real Benchmark Candidate Policy

## Status

Draft

## Scope

This RFC defines the final policy gate for a future real benchmark candidate in
Cascade-Decoding.

This RFC is documentation and policy only.

This RFC does not approve benchmark implementation, benchmark execution, runtime
timing, large-shot evaluation, persistent result artifacts, plots, tables,
model-vs-PyMatching comparison execution, speed claims, LER improvement claims,
performance claims, or paper reproduction claims.

## Current Approved State

Confirmed project state:

- Evaluation smokes are tiny sanity checks only.
- PyMatching comparison smoke is tiny sanity only.
- Benchmark package has config, dry-run, and timing schema only.
- Statistical interval code uses synthetic counts only.
- Bounded training loop is max_steps=2 smoke only.
- Checkpoint save/load uses tempfile only.
- No real benchmark has been approved.
- No runtime measurement has been approved.
- No persistent result artifact has been approved.
- No performance claim has been approved.

Project decision:

- Tiny smoke results must not be promoted to benchmark results.
- Dry-run metadata must not be interpreted as benchmark execution.
- Runtime timing schema must not be interpreted as runtime measurement.

## Real Benchmark Candidate Definition

A real benchmark candidate is any workflow that combines one or more of:

- generated or loaded evaluation samples beyond smoke size
- repeated seeds
- multiple distances
- multiple rounds
- multiple physical noise rates
- model evaluation path
- PyMatching baseline path
- statistical LER estimate
- confidence or credible interval
- runtime timing
- result aggregation
- persistent metrics
- plots or tables
- language comparing accuracy, runtime, throughput, latency, speed, or quality

Boundary statements:

- A real benchmark candidate is not approved by RFC-017 alone.
- RFC-017 only defines prerequisites and gates.
- Implementation must come in a later explicitly approved batch.

## Required Prerequisite Policies And Components

Before a real benchmark candidate can be implemented, the following must exist
and pass audit:

- artifact policy
- evaluation interface policy
- PyMatching comparison policy
- benchmark harness policy
- checkpoint format policy
- training loop policy
- statistical evaluation policy
- runtime timing policy
- benchmark config/dry-run skeleton
- statistical result schema
- interval helper
- runtime timing schema
- bounded loop audit if trained or bounded-smoke model state is used

Any missing prerequisite is a blocker for a real benchmark candidate.

## Required Benchmark Plan Fields

A future real benchmark candidate must explicitly define:

- benchmark_id
- git commit
- task list
- memory basis list
- distance list
- rounds list
- shots per seed
- seed list
- total shots
- physical noise model
- noise parameter grid
- model source
- model checkpoint path, if any
- model config
- threshold config
- PyMatching baseline status
- uncorrelated/correlated baseline selection
- detector error model configuration
- statistical interval method
- zero-failure policy
- runtime timing inclusion
- artifact output paths
- environment metadata
- allowed result language

Any missing field must be treated as a blocker for benchmark execution.

## Minimum Safety Limits For First Candidate

The first real benchmark candidate must remain bounded:

- small distance list only
- small seed list only
- explicit shot cap
- no unbounded loops
- no automatic sweeps beyond config
- no persistent checkpoint creation
- no plots unless separately approved
- no speedup or performance claim
- no paper reproduction claim

This RFC intentionally does not set exact numeric limits. A future batch must
define strict caps before any candidate execution.

## Statistical Requirements

A future real benchmark candidate must include:

- numerator and denominator
- num_failures
- num_samples
- interval method
- interval level
- zero-failure handling
- per-seed results or aggregation policy
- distinction between smoke sanity and statistical estimate
- model state provenance

Statistical reporting policy:

- `LER=0` from zero failures is not exact zero performance.
- Confidence or credible interval must accompany statistical claims.
- Statistical estimate does not automatically imply benchmark claim.
- Numerator and denominator must be visible whenever LER is reported.

## Runtime Requirements

A future real benchmark candidate must declare:

- whether timing is included
- timed components
- device type and name
- dtype/precision
- warmup count
- measured repetition count
- synchronization policy
- data transfer inclusion
- sample generation inclusion
- model initialization inclusion
- DEM construction inclusion
- CPU/GPU comparison labeling
- units and aggregation method

Boundary statements:

- No runtime timing is approved by RFC-017 alone.
- No speedup claim is approved by RFC-017 alone.
- Timing metadata is not a runtime result.

## Artifact Requirements

A future real benchmark candidate must define:

- whether artifacts are disabled or enabled
- artifact root path
- file formats
- metadata schema
- retention policy
- git policy
- cleanup policy
- whether artifacts are allowed to be committed

Artifact policy:

- Generated samples, checkpoints, plots, and large result files must not be committed by default.
- Runtime outputs and result artifacts require explicit future approval.
- `CASCADE_DECODING_MD_SOURCE.zip` may be regenerated after documentation changes, but it must remain untracked unless explicitly approved.

## Model Provenance Requirements

A future benchmark candidate must label model state as one of:

- random_initialized
- bounded_smoke_loop
- checkpoint_loaded
- future approved trained checkpoint

Model provenance policy:

- Random or bounded-smoke model results cannot be described as trained performance.
- Checkpoint presence alone is not proof of training quality.
- Trained checkpoint use requires future approval.

## PyMatching Comparison Requirements

Future comparison must define:

- same samples or independent samples
- baseline type: uncorrelated, or correlated if approved
- DEM construction
- whether matching construction is included in timing
- whether decode only is timed
- whether model and PyMatching run on different hardware
- comparison language policy

Boundary statement:

- No better/worse model-vs-PyMatching claim is approved by RFC-017 alone.

## Result Language Policy

Allowed language:

- real benchmark candidate policy
- future bounded benchmark candidate
- prerequisite gate
- no benchmark execution
- no performance claim
- no timing implementation

Forbidden language without future approval:

- benchmark result
- LER improved
- model outperformed PyMatching
- statistically significant improvement
- speedup
- faster than PyMatching
- runtime improvement
- lower latency
- throughput claim
- real-time capable
- state-of-the-art
- production-ready
- reproduced paper result
- trained model performance

The forbidden phrases above are recorded only as policy boundaries. They are not
claims about project results.

## Future Staged Plan

Planned sequence:

- B45A: real benchmark candidate config schema, pure schema only, no execution, no timing, no artifacts, no claim
- B45B: real benchmark candidate dry-run, metadata only, validates caps and gates, no execution
- B45C: optional tiny execution candidate only if separately approved, must remain bounded, no timing or claim unless separately approved
- Later: real benchmark execution only after explicit approval and audit

No item in this staged plan is approved for implementation by this RFC alone.

## Required Audit Gates

Required gates:

- Audit before real benchmark candidate config schema
- Audit before benchmark candidate dry-run
- Audit before any benchmark execution
- Audit before large-shot evaluation
- Audit before runtime timing
- Audit before result artifacts
- Audit before plots/tables
- Audit before PyMatching performance comparison
- Audit before any speedup/LER/performance language
- Audit before paper reproduction language

## Non-Goals

RFC-017 does not approve:

- benchmark implementation
- benchmark execution
- runtime timing
- large-shot evaluation
- PyMatching comparison execution
- checkpoint artifact creation
- persistent result artifacts
- plot generation
- table generation
- speed claims
- LER improvement claims
- model-vs-PyMatching performance claims
- paper reproduction claims
