# RFC-016: Runtime Timing Policy

## Status

Draft

## Scope

This RFC defines the policy boundary for future runtime timing in Cascade-Decoding.

This RFC is documentation and policy only.

This RFC does not approve runtime timing implementation, timing execution,
benchmark execution, large-shot evaluation, persistent runtime artifacts, timing
tables, plots, speed claims, performance claims, or reproduction claims.

## Current Approved State

Confirmed project state:

- No runtime timing is approved.
- No benchmark timing is approved.
- No speedup claim is approved.
- No runtime artifact is approved.
- Existing benchmark code is config and dry-run metadata only.
- Existing interval code uses synthetic counts only and does not time anything.
- Existing tiny supervised train, evaluation, and PyMatching comparison smokes are smoke-only.
- Existing checkpoint save/load smoke uses temporary files only and is not a runtime measurement.

Project decision:

- Smoke pass/fail is not timing.
- Synthetic interval calculation is not timing.
- Benchmark skeleton and dry-run metadata are not timing.

## Runtime Timing Definition

Runtime timing is any workflow that measures or reports:

- model inference time
- PyMatching decode time
- Stim sample generation time
- tensor conversion time
- checkpoint save/load time
- training step time
- end-to-end pipeline time
- CPU wall-clock time
- GPU kernel time
- data transfer time
- compile or cold-start time
- throughput
- latency
- speedup

Boundary statements:

- Dry-run is not timing.
- Smoke pass/fail is not timing.
- Synthetic interval calculation is not timing.
- Benchmark skeleton is not timing.
- Runtime timing must be approved before any timer call, timing field, timing artifact, or timing result is added.

## Required Future Timing Dimensions

Any future timing implementation must explicitly define:

- timed component
- task
- memory basis
- distance
- rounds
- shots
- batch size
- seed policy
- device type
- device name
- CPU/GPU distinction
- dtype or precision
- thread settings if CPU is involved
- warmup count
- measured repetition count
- synchronization policy
- data transfer inclusion or exclusion
- compile/cold-start inclusion or exclusion
- model initialization inclusion or exclusion
- sample generation inclusion or exclusion
- PyMatching DEM construction inclusion or exclusion
- result aggregation rule
- units
- artifact policy
- allowed language

Any missing dimension is a blocker for timing reports.

## CPU Timing Policy

Future CPU timing must specify:

- timer source
- whether wall-clock or process time is used
- thread count and environment variables if applicable
- warmup count
- repetition count
- whether object construction is included
- whether I/O is included
- whether samples are pre-generated or generated inside the timing region

CPU timing must not be mixed with GPU timing unless the result labels make the
hardware and included components explicit.

## GPU Timing Policy

Future GPU timing must specify:

- device name and device index
- dtype or precision
- batch size
- warmup policy
- synchronization before and after timing
- whether CUDA events or host timer is used
- whether host-to-device and device-to-host transfer are included
- whether model compilation, graph capture, or first-call overhead is included
- whether random data generation is included
- whether memory allocation is included
- whether mixed precision or autocast is used

GPU timing must not be interpreted without synchronization and component labels.

## Component Separation Policy

Future timing must separate, where applicable:

- Stim sample generation
- adapter conversion
- tensor conversion
- model forward
- thresholding
- metric computation
- PyMatching DEM construction
- PyMatching matching construction
- PyMatching decode
- checkpoint save/load
- training step
- end-to-end total

Policy:

- End-to-end timing must declare all included components.
- Component timing must not be mixed with end-to-end timing without labels.
- A component result and an end-to-end result are different measurements.

## Statistical Reporting Policy For Timing

Future timing reports must include:

- number of warmup runs
- number of measured runs
- mean
- median
- min/max or percentile range
- standard deviation or robust spread if applicable
- failure or timeout policy
- environment metadata

Reporting policy:

- A single timing value is not enough for a timing claim.
- Timing smoke values are not speed claims.
- Timing metadata without measured repetitions is not a runtime result.

## Artifact Policy

RFC-016 must not create runtime artifacts.

Future runtime artifacts require RFC-009-compatible approval.

Persistent outputs may include only after approval:

- metrics JSON/JSONL
- CSV
- tables
- plots
- run metadata

Artifact boundaries:

- Runtime outputs must not be committed by default.
- Generated timing data must not be committed unless a future artifact policy explicitly allows it.
- `CASCADE_DECODING_MD_SOURCE.zip` may be regenerated after documentation changes, but it must remain untracked unless explicitly approved.

## Boundary With Benchmark

Runtime timing is not automatically benchmark.

Benchmark requires:

- benchmark harness policy compliance
- statistical evaluation policy compliance if LER is included
- artifact policy compliance
- result language policy

Boundary statements:

- No benchmark result is approved by RFC-016 alone.
- No speedup claim is approved by RFC-016 alone.
- A benchmark dry-run is metadata validation, not a benchmark result.

## Boundary With PyMatching And Model Comparison

Future runtime comparison must define:

- same task, distance, rounds, and shots
- same input samples or input policy
- model path components included
- PyMatching components included
- DEM construction inclusion or exclusion
- CPU/GPU hardware differences
- whether comparison is latency, throughput, or end-to-end
- allowed language

Comparison policy:

- Comparing a GPU model path with CPU PyMatching requires explicit hardware labeling.
- No better, faster, slower, or speedup claim is approved by this RFC alone.
- No PyMatching runtime comparison is approved until timing, benchmark, artifact, and result-language policies are all satisfied.

## Safety And Claim Policy

Allowed language:

- runtime timing policy
- future timing harness
- future timing dry-run
- no timing implementation
- no speed claim

Forbidden language without future approval:

- speedup
- faster than PyMatching
- runtime improvement
- benchmark result
- real-time capable
- production-ready timing
- reproduced paper runtime
- state-of-the-art runtime
- lower latency claim
- throughput claim

The forbidden phrases above are recorded only as policy boundaries. They are not
claims about project results.

## Future Staged Plan

Planned sequence:

- B44A: runtime timing schema skeleton, pure config/result dataclasses only, no timing calls, no artifacts, no speed claim
- B44B: timing dry-run smoke, metadata only, no timer calls, no runtime result
- B45: real benchmark candidate only after statistical, artifact, benchmark, and timing policies are all satisfied and audited

No item in this staged plan is approved for implementation by this RFC alone.

## Required Audit Gates

Required gates:

- Audit before any timing implementation
- Audit after timing schema skeleton
- Audit before CUDA timing
- Audit before CPU wall-clock timing
- Audit before persistent timing artifacts
- Audit before timing plots/tables
- Audit before any speedup or runtime language
- Audit before real benchmark candidate

## Non-Goals

RFC-016 does not approve:

- runtime timing implementation
- runtime timing execution
- benchmark timing
- benchmark execution
- large-shot evaluation
- PyMatching comparison execution
- checkpoint artifact creation
- persistent runtime artifacts
- runtime tables
- runtime plots
- speed claims
- latency claims
- throughput claims
- performance claims
- reproduction claims
