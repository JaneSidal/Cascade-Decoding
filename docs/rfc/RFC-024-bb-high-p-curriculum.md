# RFC-024: BB High-p Curriculum

## Status

Approved by user direction on 2026-07-14.

## Scope

This RFC defines a staged physical-error-rate curriculum for BB training. It
does not prescribe a scheduler, stateful resume, or an effective-batch target.

## Project Decisions

- Promote a model only after threshold calibration and fresh evaluation at the
  current physical error rate.
- Use the following staged sequence:

```text
0.10% -> 0.15% -> 0.25% -> 0.40% -> 0.55%
```

- Treat every change in physical error rate as model-only transfer learning.
- Start each new stage with a fresh optimizer and the configured constant
  learning rate.
- Record calibration and independent fresh evaluation before the next
  promotion.
- Do not infer a benefit from training loss alone; compare pooled block LER and
  logical error per logical qubit per cycle.

## Promotion Gate

```text
clear fresh-evaluation improvement: promote to the next p
still improving at current p:       add training shots at the same p
plateau below target:               review loss or model capacity
fresh LER regression:               reject the branch
```

## Claim Boundary

This RFC defines experiment controls only. The curriculum does not establish
improved LER until each stage passes independent evaluation.
