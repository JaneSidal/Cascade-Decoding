# RFC-018: BB DDP Training Policy

## Status

Approved by user direction on 2026-07-13.

## Scope

This RFC approves bounded multi-GPU DistributedDataParallel (DDP) support for
the optimizer-step BB training path in `scripts/run_bb_training_diagnostic.py`.
It does not approve multi-node execution, distributed evaluation, epoch-mode
DDP, performance claims, or automatic scaling of optimizer hyperparameters.

## Confirmed Facts

- The existing script places one model on one `torch.device`.
- `CUDA_VISIBLE_DEVICES=0,1,2,3` alone does not distribute model work.
- The current curriculum/bootstrap workflow uses `--training-steps`.
- Checkpoints contain model weights but not optimizer or global-step state.
- Current metrics, logs, reports, and checkpoint files share repository paths.

## Project Decisions

- DDP is opt-in through `--ddp` and launched with `torchrun`.
- DDP is limited to `--training-steps` and requires `--skip-evaluation`.
- `--batch-size`, `--validation-samples`, `--train-samples`, and a nonzero
  `--train-sample-buffer-size` keep their global meanings under DDP.
- Global counts must divide evenly by the DDP world size.
- The four-GPU continuation of a global batch of 256 therefore uses 64 shots
  per rank without changing the command-line `--batch-size 256` value.
- Every rank owns one CUDA device and one model replica.
- On-the-fly samplers and shuffle generators use rank-separated seeds.
- Disk-cache readers use a shared global permutation and disjoint rank slices
  of each global mini-batch.
- Training and validation logits are gathered before diagnostic metrics are
  computed, so recorded counts describe the global batch.
- Scalar losses are averaged across ranks for logging.
- DDP performs gradient averaging; no additional loss scaling is applied.
- Only rank 0 writes checkpoints, metrics, logs, reports, and archive outputs.
- Checkpoints save the unwrapped model state so single-GPU loading remains
  compatible.
- Concurrent independent runs must set distinct `CASCADE_BB_OUTPUT_ROOT`
  values so their current metrics, logs, reports, and checkpoints cannot race.

## Execution Contract

Approved single-node launch shape:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 \
torchrun --standalone --nproc_per_node=4 \
  scripts/run_bb_training_diagnostic.py \
  --ddp \
  --training-steps 20000 \
  --batch-size 256 \
  --validation-samples 4096 \
  --skip-evaluation \
  ...
```

The script derives:

```text
world_size = 4
local_batch_size = 64
local_validation_samples = 1024
global_batch_size = 256
global_validation_samples = 4096
```

## Failure Policy

The DDP path fails closed when:

- required `torchrun` rank variables are absent;
- fewer than two ranks are requested;
- CUDA or NCCL is unavailable for the default GPU backend;
- DDP is combined with epoch training, eval-only, cache generation, or
  post-training evaluation;
- a global sample count is not divisible by world size;
- an existing cache shard cannot provide a complete global mini-batch.

## Claim Boundary

DDP support is an execution capability only. No speedup, scaling efficiency,
throughput, LER improvement, model comparison, or paper reproduction claim is
approved without a controlled measurement protocol.

## Future Work

- Distributed checkpoint evaluation and threshold sweep.
- Multi-node rendezvous configuration.
- Controlled DDP scaling measurements.
- Optional per-rank cache-shard ownership to reduce duplicated disk reads.
