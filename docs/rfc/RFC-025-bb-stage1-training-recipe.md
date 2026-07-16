# RFC-025: BB Stage-1 Training Recipe

## Status

Approved by user direction on 2026-07-15.

## Scope

This RFC adds an opt-in paper-aligned BB training profile while retaining the
existing AdamW optimizer. Muon/Lion is explicitly deferred to a later stage.

## Paper-Aligned Profile

```text
code:                         BB144
rounds:                       12
model input:                  spacetime-factorized-conv
loss:                         BCE
target physical error rate:   0.0055
curriculum:                   low-p hold, linear anneal, target-p training
curriculum hold + anneal:      at most 2% of total optimizer steps
weight decay:                 0.003
EMA decay:                    0.9998
validation weights:           EMA
mixed precision:              bfloat16
gradient clipping:            enabled
learning-rate schedule:       linear warmup then cosine decay
```

The paper-scale target is 80,000 optimizer steps with 1,000 warmup steps and a
50,000-step cosine decay to one tenth of peak learning rate. The current
AdamW learning rate remains an experiment parameter because the paper's Muon
and Lion learning rates are not transferable to AdamW.

## Project Decisions

- Add opt-in bfloat16 autocast to optimizer-step training and validation.
- Add opt-in linear-warmup/cosine learning-rate scheduling.
- Record the active learning rate and precision/scheduler configuration in
  metric and checkpoint artifacts.
- Fail closed when the curriculum hold plus anneal exceeds 2% under the
  stage-1 profile.
- Preserve legacy constant-learning-rate, FP32, non-EMA behavior by default.
- Do not claim paper reproduction from configuration alignment alone.

## Relationship To RFC-024

RFC-024 remains the policy for the existing gated multi-stage transfer
experiments. RFC-025 defines a separate paper-aligned run in which the low-p
bootstrap and anneal are brief and the majority of training occurs at
`p=0.0055`.

## Claim Boundary

This profile aligns selected training controls only. It does not align the
optimizer, model scale, training compute, circuit/noise implementation, or
evaluation protocol sufficiently to establish paper reproduction.
