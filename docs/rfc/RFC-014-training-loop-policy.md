# RFC-014: Training Loop Policy

## Status

Draft

## Scope

This RFC defines the policy boundary for future training loop work in Cascade-Decoding.

This RFC is documentation and policy only.

This RFC does not approve a real training loop, Dataset/DataLoader usage, benchmark execution, checkpoint artifact creation, optimizer or scheduler checkpoint state, persistent artifacts, or performance claims.

## Current Approved State

Confirmed project state:

- A one-step train primitive exists.
- A tiny train smoke exists.
- A tiny supervised train smoke exists.
- No real training loop is approved.
- No Dataset/DataLoader path is approved.
- No persistent training artifact is approved.
- No trained checkpoint is approved.
- No training performance claim is approved.

Project decision:

- Future training loop implementation must remain bounded until a later approved stage opens broader behavior.
- Existing smoke paths are sanity checks, not training runs.

## Training Loop Definition

A training loop is any workflow that repeatedly performs one or more of the following as part of model update work:

- sample generation or sample loading
- tensor conversion
- model forward
- loss computation
- backward
- optimizer step
- logging
- checkpointing
- evaluation during training
- artifact writing

Boundary statements:

- A tiny one-step smoke is not a real training loop.
- A tiny overfit smoke is not a real training run.
- A supervised train smoke is not a real training run.
- A finite loss sanity check is not model-quality evidence.

## Required Future Training Loop Dimensions

A future bounded training loop must explicitly define:

- task
- memory basis
- distance
- rounds
- shots per step
- max_steps
- seed
- noise model
- noise parameters
- model config
- loss config
- optimizer config
- device policy
- dtype policy
- gradient finite check
- parameter finite check
- checkpoint policy
- logging policy
- artifact policy
- evaluation policy
- allowed result language

The loop must have an explicit bound on `max_steps`. Unbounded loops are not allowed.

## Boundaries With Existing Components

Allowed future training input/output boundary:

- Training may use `logits + gt_obs -> loss`.

Not approved by RFC-014:

- Training must not threshold logits.
- Training must not create `DecodeResult`.
- Training must not compute LER unless a future evaluation-during-training policy approves it.
- Training must not call PyMatching.
- Training must not run the benchmark harness.
- Training must not write persistent metrics without artifact approval.
- Training must not save checkpoint files unless checkpoint policy and save/load implementation stages approve the specific behavior.

## Dataset And Sample Policy

Dataset policy:

- Dataset/DataLoader is not approved by RFC-014.
- A future bounded loop may initially use the controlled Stim generator directly with tiny dimensions.
- Any persistent generated dataset requires separate artifact policy approval.
- Any large sample generation requires benchmark or statistical policy approval.
- Sample source must be recorded as generated, loaded, or fixture-based.

## Device And Dependency Policy

Dependency policy:

- Base imports must remain torch-free.
- Training implementation may import torch only in controlled training modules or scripts.
- Optional dependency execution belongs in the ising or equivalent torch-capable environment.

Device policy:

- Device selection must be explicit.
- CPU/GPU behavior must be deterministic enough for smoke validation.
- CUDA timing remains forbidden until a runtime timing policy approves it.

## Checkpoint And Artifact Policy

Checkpoint boundary:

- B40 checkpoint save/load smoke used tempfile only.
- RFC-014 does not approve persistent checkpoint creation.
- Future training loop code may not leave checkpoint files in the repository.
- Optimizer, scheduler, and EMA checkpoint fields remain unapproved unless a future stage opens them.

Artifact boundary:

- Logs require artifact approval.
- Metrics JSON/JSONL require artifact approval.
- CSV files require artifact approval.
- Plots require artifact approval.
- Generated samples require artifact approval.
- Run directories require artifact approval.
- `CASCADE_DECODING_MD_SOURCE.zip` may be regenerated after documentation changes, but it must remain untracked unless explicitly approved.

## Logging Policy

Future bounded-loop logging policy:

- A bounded loop may print concise smoke status only.
- Loss values printed by bounded smoke are sanity values, not performance evidence.
- Persistent logs are not approved.

Any future metric output must distinguish:

- smoke sanity
- training diagnostic
- evaluation metric
- benchmark result

## Safety And Failure Policy

Future training loop work must fail closed on:

- non-finite loss
- non-finite gradients
- non-finite parameters
- shape mismatch
- missing `gt_obs`
- unexpected observable count
- unsupported task
- unsupported memory basis
- accidental artifact path inside the repository
- unbounded `max_steps`

## Statistical And Performance Boundary

Training-loop interpretation policy:

- Training loss decrease is not LER improvement.
- Tiny overfit is not model quality.
- A checkpoint is not a trained model claim.
- Evaluation and benchmark claims require later statistical and runtime policies.
- No comparison against PyMatching may be interpreted as performance without future benchmark approval.

## Future Staged Plan

Planned sequence:

- B42: bounded training loop skeleton, tiny `max_steps` only, no Dataset/DataLoader, no persistent artifacts, no checkpoint file left in the repository, no evaluation metric, no benchmark, no performance claim
- Audit after B42
- B43: statistical evaluation policy
- B44: runtime timing policy
- B45: real benchmark candidate only after all relevant policies and audits

No item in this staged plan is approved for implementation by this RFC alone.

## Required Audit Gates

Required gates:

- Audit before bounded training loop implementation
- Audit after bounded training loop skeleton
- Audit before Dataset/DataLoader
- Audit before persistent logs
- Audit before training checkpoint files
- Audit before optimizer or scheduler checkpoint state
- Audit before evaluation during training
- Audit before benchmark execution
- Audit before any training or performance language

## Safe Language Policy

Allowed language:

- training loop policy
- future bounded training loop
- tiny `max_steps` smoke
- finite loss/gradient/parameter sanity
- no performance claim
- no trained checkpoint artifact

Forbidden language without future approval:

- training completed
- trained model available
- model learned
- LER improved
- model outperformed PyMatching
- benchmark result
- speedup
- runtime improvement
- reproduced paper result
- production-ready training

The forbidden phrases above are recorded only as policy boundaries. They are not claims about project results.

## Non-Goals

RFC-014 does not approve:

- real training loop implementation
- Dataset/DataLoader implementation
- persistent training artifacts
- persistent checkpoint artifacts
- optimizer checkpoint state
- scheduler checkpoint state
- benchmark execution
- runtime timing
- large-shot evaluation
- PyMatching comparison execution
- plots
- metrics or result artifact writing
- LER claims
- runtime claims
- performance claims
- reproduction claims

