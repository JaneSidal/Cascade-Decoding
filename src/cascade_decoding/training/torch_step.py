"""Controlled optional Torch single-step training primitive."""

from dataclasses import dataclass

import torch


@dataclass(frozen=True)
class TorchTrainStepResult:
    """Detached summary of one controlled Torch training step."""

    loss: float
    grad_norm: float | None = None
    parameters_finite: bool = True
    gradients_finite: bool = True


def _iter_trainable_parameters(model):
    for parameter in model.parameters():
        if parameter.requires_grad:
            yield parameter


def torch_train_step(
    model,
    detector_lattice,
    gt_obs,
    optimizer,
    criterion,
    *,
    check_finite: bool = True,
) -> TorchTrainStepResult:
    """Run exactly one controlled training step and return detached metrics."""

    optimizer.zero_grad()
    logits = model(detector_lattice)
    if logits.shape != gt_obs.shape:
        raise ValueError("logits shape must match gt_obs shape")

    loss = criterion(logits, gt_obs)
    if loss.ndim != 0:
        raise ValueError("loss must be a scalar tensor")
    if check_finite and not torch.isfinite(loss).item():
        raise FloatingPointError("loss must be finite before backward")

    loss.backward()

    gradients_finite = True
    squared_grad_norm = None
    for parameter in _iter_trainable_parameters(model):
        if parameter.grad is None:
            continue
        grad = parameter.grad.detach()
        if check_finite and not torch.isfinite(grad).all().item():
            gradients_finite = False
        grad_norm = torch.linalg.vector_norm(grad.float())
        if squared_grad_norm is None:
            squared_grad_norm = grad_norm.square()
        else:
            squared_grad_norm = squared_grad_norm + grad_norm.square()

    if check_finite and not gradients_finite:
        raise FloatingPointError("gradients must be finite")

    optimizer.step()

    parameters_finite = True
    for parameter in _iter_trainable_parameters(model):
        if not torch.isfinite(parameter.detach()).all().item():
            parameters_finite = False
            break

    if check_finite and not parameters_finite:
        raise FloatingPointError("parameters must be finite after optimizer step")

    if squared_grad_norm is None:
        grad_norm = None
    else:
        grad_norm = float(torch.sqrt(squared_grad_norm).detach().cpu().item())

    return TorchTrainStepResult(
        loss=float(loss.detach().cpu().item()),
        grad_norm=grad_norm,
        parameters_finite=parameters_finite,
        gradients_finite=gradients_finite,
    )


__all__ = ["TorchTrainStepResult", "torch_train_step"]
