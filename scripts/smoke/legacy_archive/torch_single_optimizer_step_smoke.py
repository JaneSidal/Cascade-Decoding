"""Smoke check for one Torch CascadeSurface optimizer step."""

import torch

from cascade_decoding.geometry import (
    MemoryBasis,
    make_rotated_surface_code_geometry,
)
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


def _run_single_step(
    *,
    distance: int,
    memory_basis: MemoryBasis,
) -> None:
    geometry = make_rotated_surface_code_geometry(
        distance=distance,
        rounds=distance,
        memory_basis=memory_basis,
    )
    model = TorchCascadeSurface(
        geometry=geometry,
        config=TorchCascadeSurfaceConfig(
            hidden_dim=16,
            num_conv_layers=2,
            conv_kernel_size=3,
            temporal_aggregation="last",
        ),
    )
    detector_lattice = torch.zeros((2, *geometry.detector_lattice_shape))
    gt_obs = torch.tensor(
        [[0.0], [1.0]],
        dtype=torch.float32,
    )
    assert tuple(gt_obs.shape) == (2, geometry.num_obs)

    optimizer = torch.optim.SGD(model.parameters(), lr=1e-3)
    before = {
        name: param.detach().clone()
        for name, param in model.named_parameters()
        if param.requires_grad
    }
    assert before

    optimizer.zero_grad()
    logits = model(detector_lattice)
    loss = torch.nn.BCEWithLogitsLoss()(logits, gt_obs)
    assert loss.ndim == 0
    assert torch.isfinite(loss).item()

    loss.backward()

    named_grads = {
        name: param.grad
        for name, param in model.named_parameters()
        if param.requires_grad
    }
    assert any(
        name.startswith("embedding.") and grad is not None
        for name, grad in named_grads.items()
    )
    assert any(
        name.startswith("backbone.") and grad is not None
        for name, grad in named_grads.items()
    )
    assert any(
        name.startswith("head.") and grad is not None
        for name, grad in named_grads.items()
    )
    for name, grad in named_grads.items():
        if grad is not None:
            assert torch.isfinite(grad).all().item(), name

    optimizer.step()

    changed = False
    for name, param in model.named_parameters():
        if not param.requires_grad:
            continue
        assert torch.isfinite(param).all().item(), name
        if not torch.equal(before[name], param.detach()):
            changed = True

    assert changed, "no trainable parameter changed after one optimizer step"


def main() -> int:
    torch.manual_seed(0)
    _run_single_step(distance=3, memory_basis=MemoryBasis.X_MEMORY)
    _run_single_step(distance=3, memory_basis=MemoryBasis.Z_MEMORY)
    print("torch single optimizer step smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
