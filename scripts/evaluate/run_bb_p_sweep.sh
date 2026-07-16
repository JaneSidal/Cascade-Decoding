#!/usr/bin/env bash
set -euo pipefail

# Usage: bash scripts/evaluate/run_bb_p_sweep.sh path/to/checkpoint.pt
PYTHON_ENV="${CASCADE_PYTHON_ENV:-/home/siyeon/miniconda3/envs/ising}"
GPU_LIST="${CUDA_VISIBLE_DEVICES:-0}"
ROUNDS=12
LER_SAMPLES=100000
P_VALUES=(0.0001 0.0002 0.0005 0.001 0.002 0.005)

CHECKPOINT="${1:?checkpoint path is required}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "${REPO_ROOT}"
CHECKPOINT="$(realpath "${CHECKPOINT}")"
MODEL_DIR="$(dirname "$(dirname "${CHECKPOINT}")")"
SWEEP_ROOT="${MODEL_DIR}/evaluation/p_sweep"
export CUDA_VISIBLE_DEVICES="${GPU_LIST}" PYTHONNOUSERSITE=1

for P in "${P_VALUES[@]}"; do
  TAG="p_${P//./_}"
  export CASCADE_BB_OUTPUT_ROOT="${SWEEP_ROOT}/${TAG}"
  "${PYTHON_ENV}/bin/python" scripts/run_bb_training_diagnostic.py --eval-only \
    --eval-checkpoints "${CHECKPOINT}" --rounds "${ROUNDS}" --ler-samples "${LER_SAMPLES}" \
    --physical-error-rate "${P}" --device cuda --model-input spacetime-factorized-conv
done

exec "${PYTHON_ENV}/bin/python" scripts/evaluate/summarize_p_sweep.py --root "${SWEEP_ROOT}" --family bb
