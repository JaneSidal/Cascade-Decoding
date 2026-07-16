# RFC-020: BB DDP Evaluation Policy

## Status

Approved by user direction on 2026-07-13.

## Scope

This RFC approves bounded single-node, multi-GPU evaluation for the BB
`--eval-only` path in `scripts/run_bb_training_diagnostic.py`. It extends the
execution capability approved for training in RFC-018, while preserving the
same-sample checkpoint comparison contract from RFC-019.

## Confirmed Facts

- A single-GPU 8,192-shot H128/L12 evaluation exhausts the available device
  memory because the current implementation forwards all shots together.
- A single-GPU 4,096-shot evaluation succeeds for the same model.
- Exposing two GPUs through `CUDA_VISIBLE_DEVICES` does not distribute work by
  itself.
- The existing DDP implementation rejects `--eval-only` and is training-only.

## Project Decisions

- `--ddp --eval-only` is launched with `torchrun` and is supported on one node.
- `--ler-samples` keeps its global meaning and must divide evenly by world size.
- Each rank evaluates `--ler-samples / world_size` shots on its local GPU.
- Rank samplers use deterministic, rank-separated seeds derived from the CLI
  `--seed`; their union is one logical global evaluation seed.
- Every checkpoint in one invocation receives the same rank-local batch, so the
  global union is also identical across checkpoints.
- Logits and targets are gathered across ranks before bit and block metrics or
  threshold sweeps are computed.
- Only rank 0 writes metric, log, report, summary, and archive files.
- Distributed evaluation does not wrap the inference model in DDP because no
  gradient synchronization is required.
- Distributed evaluation is diagnostic execution only and does not approve
  speedup, scaling, benchmark, paper-comparison, or general LER claims.

## Execution Contract

```bash
CUDA_VISIBLE_DEVICES=4,5 \
torchrun --standalone --nproc_per_node=2 \
  scripts/run_bb_training_diagnostic.py \
  --ddp \
  --eval-only \
  --eval-checkpoints checkpoint.pt \
  --ler-samples 8192 \
  ...
```

The script derives:

```text
world_size = 2
global_ler_samples = 8192
local_ler_samples = 4096
```

## Failure Policy

The path fails closed when:

- `torchrun` rank variables are absent;
- fewer than two ranks are requested;
- CUDA or NCCL is unavailable;
- `--ler-samples` is not divisible by world size;
- distributed evaluation is combined with cache generation; or
- checkpoint rounds do not match the requested rounds.

## Claim Boundary

The resulting rows are repository-internal diagnostic artifacts. Calibration
data remains selection data. A fixed checkpoint and threshold must be evaluated
on separate fresh seeds before any controlled internal interpretation.
