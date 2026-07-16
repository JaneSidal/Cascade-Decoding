#!/usr/bin/env bash
set -euo pipefail

# ===== Edit parameters below =====
PYTHON_ENV="${CASCADE_PYTHON_ENV:-/home/siyeon/miniconda3/envs/ising}"
GPU_LIST="0,1,2"
NPROC_PER_NODE=3
MODEL_NAME="bb_r12_h128_l12_p001_a100"
ROUNDS=12
HIDDEN_DIM=128
NUM_LAYERS=12
BOTTLENECK_RATIO=4
TRAINING_STEPS=20000
GLOBAL_BATCH_SIZE=384
GRAD_ACCUM_STEPS=2
LEARNING_RATE="3e-5"
WEIGHT_DECAY="0.003"
PHYSICAL_ERROR_RATE="0.001"
MIXED_PRECISION="bf16"
CHECKPOINT_STEPS=(5000 10000 15000 20000)
# ===== Do not edit below unless changing the launcher =====

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUTPUT_ROOT="artifacts/models/bb/${MODEL_NAME}"
cd "${REPO_ROOT}"
export CUDA_VISIBLE_DEVICES="${GPU_LIST}" CASCADE_BB_OUTPUT_ROOT="${OUTPUT_ROOT}" PYTHONNOUSERSITE=1 OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"
exec "${PYTHON_ENV}/bin/torchrun" --standalone --nproc-per-node="${NPROC_PER_NODE}" scripts/run_bb_training_diagnostic.py \
  --ddp --model-input spacetime-factorized-conv --rounds "${ROUNDS}" --hidden-dim "${HIDDEN_DIM}" \
  --num-message-passing-layers "${NUM_LAYERS}" --bb-bottleneck-ratio "${BOTTLENECK_RATIO}" \
  --bb-convolution-backend triton --compile-model --compile-mode default \
  --training-steps "${TRAINING_STEPS}" --train-samples "${GLOBAL_BATCH_SIZE}" --batch-size "${GLOBAL_BATCH_SIZE}" \
  --gradient-accumulation-steps "${GRAD_ACCUM_STEPS}" --learning-rate "${LEARNING_RATE}" --weight-decay "${WEIGHT_DECAY}" \
  --mixed-precision "${MIXED_PRECISION}" --physical-error-rate "${PHYSICAL_ERROR_RATE}" \
  --validation-samples "${GLOBAL_BATCH_SIZE}" --validation-steps 100 --checkpoint-steps "${CHECKPOINT_STEPS[@]}" \
  --save-best-checkpoint --best-checkpoint-metric validation_loss --skip-evaluation --device cuda --run-tag "${MODEL_NAME}"
