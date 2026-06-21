# RFC-015: Statistical Evaluation Policy

## Status

Draft

## Scope

This RFC defines the policy boundary for future statistical evaluation in Cascade-Decoding.

This RFC is documentation and policy only.

This RFC does not approve statistical evaluation execution, large-shot evaluation, repeated-seed aggregation, confidence interval computation, benchmark execution, runtime timing, persistent result artifacts, plots, tables, or performance claims.

## Current Approved State

Confirmed project state:

- Tiny evaluation smoke may compute LER only as smoke-only sanity.
- Tiny PyMatching comparison smoke may compute two independent LER sanity values.
- Bounded training loop may report finite loss, gradient, and parameter sanity only.
- No statistical LER estimate is approved.
- No confidence interval is approved.
- No large-shot evaluation is approved.
- No benchmark result is approved.

Project decision:

- Tiny smoke LER values must not be treated as statistical estimates.
- Bounded training behavior must not be interpreted as evaluation.

## Statistical Evaluation Definition

Statistical evaluation is any workflow that estimates logical error behavior using one or more of:

- shots greater than smoke-only size
- repeated seeds
- numerator/denominator reporting
- confidence intervals or credible intervals
- zero-failure handling
- aggregation across tasks, distances, rounds, noise levels, or models
- tables, plots, or persistent result artifacts
- language suggesting accuracy, LER, improvement, or comparison

Boundary statements:

- Tiny smoke LER is not a statistical estimate.
- Training loss is not LER.
- Bounded training loop is not evaluation.
- PyMatching comparison smoke is not benchmark.

## Required Future Evaluation Dimensions

A future statistical evaluation must explicitly define:

- task
- memory basis
- distance
- rounds
- shots per seed
- seed list
- total shots
- physical noise model
- noise parameters
- model config
- checkpoint or source of model weights if any
- threshold config
- evaluation path
- PyMatching baseline status if applicable
- failure definition
- observable mismatch definition
- denominator definition
- aggregation rule
- uncertainty method
- zero-failure policy
- artifact policy
- allowed result language

Any missing dimension must be treated as a blocker for statistical reporting.

## Logical Error Rate Reporting Policy

Future LER reports must include:

- `num_samples` or shots
- `num_failures`
- `num_observables`
- `logical_error_rate`
- numerator/denominator
- task and memory basis
- distance and rounds
- noise parameters
- seed information
- threshold
- whether model state is random, smoke, bounded-loop, trained, or checkpoint-loaded

Reporting policy:

- `LER = 0` from zero failures must not be reported as exact zero performance.
- Zero-failure cases require upper-bound or interval handling.
- Small-shot LER values must be labeled smoke-only or low-sample sanity.
- Numerator and denominator must be visible whenever LER is reported.

## Confidence And Uncertainty Policy

Future implementation must choose and document one uncertainty method before reporting statistical claims.

Allowed candidate methods:

- binomial confidence interval
- Bayesian credible interval
- Clopper-Pearson interval
- Wilson interval
- bootstrap across seeds
- other explicitly justified method

Uncertainty policy:

- confidence level or credibility level must be specified
- zero-failure handling must be explicit
- intervals must not be omitted from statistical claims
- the chosen method must be documented with the result schema

## Seed Aggregation Policy

Future evaluation must distinguish:

- per-seed result
- aggregated result
- total-shots pooled estimate
- across-seed variability

Seed policy:

- seed list must be recorded
- seed reuse between model and baseline must be documented
- deterministic smoke seed is not enough for statistical evaluation
- aggregation across seeds must state whether samples are pooled or summarized per seed

## Model State Policy

Future statistical evaluation must record model state provenance:

- random initialized
- bounded smoke loop
- loaded checkpoint
- real trained checkpoint, only if future-approved

Interpretation policy:

- Evaluating an untrained or bounded-smoke model must not produce performance claims.
- A checkpoint presence alone is not proof of training quality.
- Model state provenance must be carried with every statistical result.

## Boundary With Benchmark

Statistical evaluation is not automatically benchmark.

Benchmark additionally requires:

- benchmark harness policy compliance
- artifact policy
- runtime policy if timing is included
- result language policy
- environment metadata

Boundary statements:

- No runtime timing is approved by RFC-015.
- No speed claim is approved by RFC-015.
- No benchmark claim is approved by RFC-015.

## Boundary With PyMatching

Future comparison against PyMatching requires RFC-011 policy compliance.

Statistical comparison must define:

- same samples or independent samples
- same noise model
- same task/distance/rounds
- uncorrelated vs correlated baseline
- DEM configuration
- comparison language policy

Boundary statement:

- No better/worse claim is approved by RFC-015 alone.

## Artifact Policy

RFC-015 must not create result artifacts.

Future statistical artifacts require RFC-009-compatible approval.

Persistent outputs may include only after approval:

- metrics JSON/JSONL
- CSV
- tables
- plots
- run metadata

Artifact boundaries:

- Large generated samples must not be committed.
- Checkpoints must not be committed by this RFC.
- `CASCADE_DECODING_MD_SOURCE.zip` may be regenerated after documentation changes, but it must remain untracked unless explicitly approved.

## Safety And Claim Policy

Allowed language:

- statistical evaluation policy
- future LER estimate
- future confidence interval
- zero-failure policy
- no performance claim
- smoke-only LER sanity

Forbidden language without future approval:

- LER improved
- model outperformed PyMatching
- statistically significant improvement
- benchmark result
- speedup
- runtime improvement
- reproduced paper result
- state-of-the-art
- production-ready result
- trained model performance

The forbidden phrases above are recorded only as policy boundaries. They are not claims about project results.

## Future Staged Plan

Planned sequence:

- B43A: statistical result schema skeleton, pure config/result dataclasses only, no execution, no artifacts
- B43B: tiny statistical calculation smoke, may compute interval on synthetic counts only, no Stim/model/PyMatching execution, no performance claim
- B44: runtime timing policy
- B45: real benchmark candidate only after all relevant policies and audits

No item in this staged plan is approved for implementation by this RFC alone.

## Required Audit Gates

Required gates:

- Audit before statistical evaluation implementation
- Audit before large-shot evaluation
- Audit before persistent result artifacts
- Audit before plots/tables
- Audit before PyMatching statistical comparison
- Audit before any confidence interval implementation using real generated samples
- Audit before any performance language

## Non-Goals

RFC-015 does not approve:

- statistical evaluation execution
- large-shot evaluation
- repeated-seed aggregation
- confidence interval computation
- benchmark execution
- runtime timing
- PyMatching comparison execution
- result artifact writing
- plots
- tables
- LER claims
- runtime claims
- performance claims
- reproduction claims

