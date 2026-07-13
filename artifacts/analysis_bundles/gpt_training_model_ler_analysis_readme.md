# GPT Training/Model/LER Analysis Bundle

This bundle exists to support external GPT/code review analysis of the bounded Cascade-Decoding training and LER diagnostic path before running additional training.

## Current Status

- B174 real bounded retraining succeeded.
- B175 sample/epoch sweep, checkpoint persistence, and selected-checkpoint LER diagnostic succeeded.
- B176 extended bounded training scale diagnostic succeeded.
- B177 loss/LER trend diagnostic succeeded.

## Key Observed Issue

- Validation loss decreases slightly.
- Balanced accuracy remains near 0.5.
- LER remains around 0.48 to 0.55 in bounded diagnostics.
- d5 positive recall collapsed to 1.0 in B177.
- Loss and LER are not reliably aligned across checkpoints.

## Questions For GPT Analysis

- Is the model architecture too weak or misaligned?
- Is the training target/label definition correct?
- Is score/logit interpretation correct?
- Is threshold 0.5 appropriate?
- Is there class imbalance?
- Is BCE loss appropriate?
- Should pos_weight or class-balanced loss be tested?
- Should checkpoint selection use LER instead of validation loss/balanced accuracy?
- Is the current LER-like diagnostic definition aligned with actual logical failure?

## Recommended Next Gates

- threshold/class-balance diagnostic
- label/score interpretation diagnostic
- weighted-loss training diagnostic
- same-sample baseline comparison

This is analysis packaging only. It is not a paper-level LER claim, not a baseline comparison, and not a runtime benchmark.
