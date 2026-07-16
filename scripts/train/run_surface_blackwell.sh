#!/usr/bin/env bash
set -euo pipefail

# Surface is currently single-process; GPU 6 is selected from the Blackwell pool 6,7.
PYTHON_ENV="${CASCADE_PYTHON_ENV:-/home/siyeon/miniconda3/envs/ising}"
GPU_LIST="6,7"
MODEL_NAME="surface_d15_r15_h128_l8_blackwell"
DISTANCE=15
ROUNDS=15
HIDDEN_DIM=128
NUM_LAYERS=8
EPOCHS=20
BATCH_SIZE=64
TRAIN_SAMPLES=4096
VALIDATION_SAMPLES=1024
LEARNING_RATE="3e-4"
CHECKPOINT_EPOCHS=(5 10 15 20)

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "${REPO_ROOT}"
export CUDA_VISIBLE_DEVICES="${GPU_LIST}" CASCADE_SURFACE_OUTPUT_ROOT="artifacts/models/surface/${MODEL_NAME}" PYTHONNOUSERSITE=1
exec "${PYTHON_ENV}/bin/python" scripts/run_training_diagnostic.py --distances "${DISTANCE}" --rounds "${ROUNDS}" \
  --hidden-dim "${HIDDEN_DIM}" --num-conv-layers "${NUM_LAYERS}" --epochs "${EPOCHS}" --batch-size "${BATCH_SIZE}" \
  --train-samples "${TRAIN_SAMPLES}" --validation-samples "${VALIDATION_SAMPLES}" --learning-rate "${LEARNING_RATE}" \
  --checkpoint-epochs "${CHECKPOINT_EPOCHS[@]}" --device cuda --output-root "artifacts/models/surface/${MODEL_NAME}" --skip-evaluation
