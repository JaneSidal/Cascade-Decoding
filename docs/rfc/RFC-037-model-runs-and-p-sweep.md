# RFC-037: Model Runs And Physical-Error-Rate Sweep

## Status

Approved by explicit user direction on 2026-07-16.

## Confirmed Facts

- BB training supports CUDA, DDP, BF16, checkpoints, and eval-only execution.
- Surface training is a compact single-process diagnostic and does not yet have a safe DDP contract.
- Existing evaluation outputs use fixed roots and are not a reusable model-directory p-sweep interface.

## Project Decisions

- New runs use `artifacts/models/<family>/<model_name>/` with checkpoints, metrics,
  plots, reports, logs, and evaluation below the same model directory.
- A100 launchers expose GPUs `0,1,2`; Blackwell launchers expose GPUs `6,7`.
- All operator-editable values are grouped at the top of each shell launcher.
- Training and p-sweep evaluation are separate commands.
- P-sweep takes an explicit checkpoint path and writes one row per physical error rate.
- BB launchers use all visible GPUs through DDP. Surface launchers use one selected
  CUDA device until a separately validated Surface DDP implementation is approved;
  they must not launch duplicate independent writers under torchrun.
- Existing artifacts are not moved automatically.

## Validation

- Validate shell syntax and CLI help.
- Run bounded CPU parser/evaluator tests and CUDA smoke tests when hardware is available.
- Record zero-failure confidence bounds rather than plotting zero on a logarithmic axis.

## Hypotheses

- None. P-sweep artifacts remain diagnostic until controlled evaluation requirements are met.

## Future Work

- Add synchronized Surface DDP sampling, metric reduction, and rank-zero persistence.
- Add adaptive sample allocation for low-error-rate p-sweep points.
