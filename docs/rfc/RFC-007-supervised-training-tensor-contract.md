# RFC-007: Supervised Training Tensor Contract

## 1. Status

```text
Status: Draft
Implementation: Not approved
Stim parser: Not approved
Dataset/DataLoader: Not approved
Training loop: Not approved
Benchmarks: Not approved
Performance claims: Not allowed
```

## 2. Purpose

RFC-007 defines the supervised tensor contract that future controlled training
and Stim parsing batches must follow.

This RFC is documentation only. It does not implement parsing, data generation,
training loops, benchmark execution, checkpointing, or evaluation workflows.

The purpose is to separate the model-internal supervised training tensors from
prediction, evaluation, and benchmark interfaces.

## 3. Current Validated Path

The current validated model boundary is:

```text
TorchCascadeSurface
detector_lattice -> logits
```

The current controlled train-step boundary is:

```text
model + detector_lattice + gt_obs + optimizer + criterion
    -> scalar loss/update result
```

The current smoke-only repeated-step validation is:

```text
fixed synthetic detector_lattice + fixed gt_obs
    -> repeated calls to controlled torch_train_step
    -> fixed-batch BCEWithLogitsLoss decreases
```

These validations are narrow smoke checks. They are not a real training
pipeline, dataset pipeline, benchmark, model-quality result, or evaluation
result.

## 4. Detector Lattice Contract

`detector_lattice` is the model-internal detector event lattice formatted
according to `SurfaceCodeGeometry`.

Expected batch shape:

```text
(B, *geometry.detector_lattice_shape)
```

Current effective meaning:

```text
geometry.detector_lattice_shape defines all non-batch dimensions
```

Torch dtype:

```text
floating tensor
```

Value policy:

```text
smoke inputs may use 0.0 / 1.0 values
future parsed detector bits should be converted to floating tensor values
before TorchCascadeSurface input
```

Ownership:

```text
geometry and mapping code define detector lattice layout
TorchCascadeSurface consumes the declared layout
model code must not invent geometry conventions
```

The detector lattice is not the repository-wide benchmark input. It is derived
from future benchmark or parser inputs through an approved mapping step.

## 5. gt_obs Contract

`gt_obs` is the supervised ground-truth observable flip label tensor.

Expected batch shape:

```text
(B, geometry.num_obs)
```

Equivalent terminology in prompts or future docs may refer to
`geometry.num_observables`, but the current source field is `geometry.num_obs`.
Any source implementation must use the actual geometry API available at that
revision.

Torch dtype:

```text
floating tensor
```

Value policy:

```text
0.0 or 1.0 observable flip labels
```

Relation to future Stim `dets_and_obs`:

```text
future parsing is expected to map observable bits into gt_obs
RFC-007 does not implement that parser
```

Important boundary:

```text
gt_obs is a supervised label
gt_obs is not pred_obs
gt_obs is not DecodeResult
```

## 6. Logits Contract

`logits` are produced by:

```text
TorchCascadeSurface(detector_lattice)
```

Expected shape:

```text
(B, geometry.num_obs)
```

Torch dtype:

```text
floating tensor
```

Semantics:

```text
raw logits
not probabilities
not thresholded predictions
```

`train_step` must not perform thresholding and must not create `DecodeResult`.

## 7. Loss Contract

The default intended supervised criterion is:

```text
BCEWithLogitsLoss
```

Inputs:

```text
logits
gt_obs
```

Required shape relation:

```text
logits.shape == gt_obs.shape
```

Expected output:

```text
scalar loss
```

A controlled train-step primitive may validate:

```text
shape equality
scalar loss
finite loss before backward
finite gradients after backward
finite parameters after optimizer step
```

A loss value observed in smoke validation is not a benchmark metric, evaluation
metric, model-quality claim, or performance claim.

## 8. Prediction And Evaluation Separation

Training, prediction, and evaluation have separate tensor boundaries.

Training:

```text
logits + gt_obs -> loss
```

Prediction:

```text
logits -> pred_obs
```

Evaluation:

```text
pred_obs + gt_obs -> LER
```

These boundaries must remain separate.

A controlled train-step function must not call thresholding utilities and must
not call LER metric utilities.

`pred_obs` belongs to prediction or adapter/evaluation boundaries. It is not a
supervised label and must not be substituted for `gt_obs` in training code.

## 9. Still Not Approved

The following remain not approved:

```text
real training loop
epoch loop
Dataset/DataLoader
Stim sample generation pipeline
dets_and_obs parser implementation
benchmark execution
PyMatching comparison
checkpoint save/load
paper replication claim
LER improvement claim
runtime claim
throughput claim
model-quality claim
```

No future batch may infer approval for these items from RFC-007 or from any
smoke-only loss decrease.

## 10. Future Phased Batches

The proposed future sequence is:

```text
B30:
    deterministic toy train smoke or toy CLI, still no Stim

B31A:
    Stim sample convention discovery

B31B:
    dets_and_obs parsing contract implementation

B31C:
    Stim batch to detector_lattice smoke

B32+:
    controlled Stim generator only after discovery

B35+:
    evaluation and benchmark policy before any benchmark
```

Each phase requires separate GPT review and user approval before implementation.

## 11. Audit Expectations

Future audits should verify:

```text
base imports remain torch-free
training namespace imports remain torch-free unless explicitly changed by an approved RFC
geometry remains the source of tensor layout truth
training, prediction, evaluation, and benchmark boundaries remain separate
no source-of-truth switch to Ising trainX convention occurs
Stim conventions are discovered directly before implementation
```

Required lightweight import expectation:

```python
import cascade_decoding
import cascade_decoding.models
import cascade_decoding.adapters
import cascade_decoding.metrics
```

These imports must not import torch.

## 12. Non-Goals

RFC-007 does not approve:

```text
source implementation changes
training workflow implementation
Stim parsing implementation
Dataset or DataLoader integration
CLI training command
checkpoint format
benchmark protocol
baseline comparison
runtime measurement
quality conclusion
```

## 13. Expected Next Step

The expected next step is GPT review of RFC-007.

After review, GPT may decide whether to approve a later bounded toy training
smoke or a Stim sample convention discovery task. No implementation follows from
this RFC without separate approval.
