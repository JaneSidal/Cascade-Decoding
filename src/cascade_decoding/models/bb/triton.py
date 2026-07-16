"""Optional Triton primitives for BB relation-weighted scatter."""

from __future__ import annotations

import importlib.util

import torch


def triton_available() -> bool:
    return importlib.util.find_spec("triton") is not None


if triton_available():
    import triton
    import triton.language as tl

    @triton.jit
    def _relation_scatter_kernel(
        source_ptr,
        relation_ptr,
        destination_ptr,
        weight_ptr,
        output_ptr,
        source_stride_n: tl.constexpr,
        source_stride_e: tl.constexpr,
        source_stride_h: tl.constexpr,
        weight_stride_r: tl.constexpr,
        weight_stride_i: tl.constexpr,
        weight_stride_o: tl.constexpr,
        output_stride_n: tl.constexpr,
        output_stride_d: tl.constexpr,
        output_stride_h: tl.constexpr,
        EDGE_COUNT: tl.constexpr,
        HIDDEN_DIM: tl.constexpr,
        BLOCK_H: tl.constexpr,
    ):
        n_index = tl.program_id(0)
        edge_index = tl.program_id(1)
        output_offsets = tl.arange(0, BLOCK_H)
        hidden_mask = output_offsets < HIDDEN_DIM
        relation = tl.load(relation_ptr + edge_index)
        destination = tl.load(destination_ptr + edge_index)
        accumulator = tl.zeros((BLOCK_H,), dtype=tl.float32)
        for input_index in range(HIDDEN_DIM):
            source_value = tl.load(
                source_ptr
                + n_index * source_stride_n
                + edge_index * source_stride_e
                + input_index * source_stride_h
            ).to(tl.float32)
            weights = tl.load(
                weight_ptr
                + relation * weight_stride_r
                + input_index * weight_stride_i
                + output_offsets * weight_stride_o,
                mask=hidden_mask,
                other=0.0,
            ).to(tl.float32)
            accumulator += source_value * weights
        output_offsets_ptr = (
            output_ptr
            + n_index * output_stride_n
            + destination * output_stride_d
            + output_offsets * output_stride_h
        )
        tl.atomic_add(output_offsets_ptr, accumulator, mask=hidden_mask)

    @triton.jit
    def _spacetime_relation_scatter_forward_kernel(
        source_ptr, source_index_ptr, relation_ptr, destination_ptr,
        temporal_offset_ptr, weight_ptr, output_ptr,
        source_stride_b: tl.constexpr, source_stride_t: tl.constexpr,
        source_stride_s: tl.constexpr, source_stride_h: tl.constexpr,
        weight_stride_r: tl.constexpr, weight_stride_i: tl.constexpr,
        weight_stride_o: tl.constexpr, output_stride_b: tl.constexpr,
        output_stride_t: tl.constexpr, output_stride_d: tl.constexpr,
        output_stride_h: tl.constexpr, TIME_SLICES: tl.constexpr,
        SPATIAL_RELATIONS: tl.constexpr, HIDDEN_DIM: tl.constexpr,
        BLOCK_H: tl.constexpr,
    ):
        bt = tl.program_id(0)
        edge = tl.program_id(1)
        temporal_slot = tl.program_id(2)
        batch = bt // TIME_SLICES
        output_time = bt % TIME_SLICES
        source_time = output_time + tl.load(temporal_offset_ptr + temporal_slot)
        valid_time = (source_time >= 0) & (source_time < TIME_SLICES)
        source_node = tl.load(source_index_ptr + edge)
        spatial_relation = tl.load(relation_ptr + edge)
        relation = temporal_slot * SPATIAL_RELATIONS + spatial_relation
        destination = tl.load(destination_ptr + edge)
        output_offsets = tl.arange(0, BLOCK_H)
        output_mask = output_offsets < HIDDEN_DIM
        accumulator = tl.zeros((BLOCK_H,), dtype=tl.float32)
        for input_index in range(HIDDEN_DIM):
            source_value = tl.load(
                source_ptr + batch * source_stride_b + source_time * source_stride_t
                + source_node * source_stride_s + input_index * source_stride_h,
                mask=valid_time, other=0.0,
            ).to(tl.float32)
            relation_weight = tl.load(
                weight_ptr + relation * weight_stride_r + input_index * weight_stride_i
                + output_offsets * weight_stride_o,
                mask=output_mask, other=0.0,
            ).to(tl.float32)
            accumulator += source_value * relation_weight
        tl.atomic_add(
            output_ptr + batch * output_stride_b + output_time * output_stride_t
            + destination * output_stride_d + output_offsets * output_stride_h,
            accumulator,
            mask=valid_time & output_mask,
        )

    @triton.jit
    def _spacetime_relation_scatter_backward_kernel(
        source_ptr, source_index_ptr, relation_ptr, destination_ptr,
        temporal_offset_ptr, weight_ptr, grad_output_ptr,
        grad_source_ptr, grad_weight_ptr,
        source_stride_b: tl.constexpr, source_stride_t: tl.constexpr,
        source_stride_s: tl.constexpr, source_stride_h: tl.constexpr,
        weight_stride_r: tl.constexpr, weight_stride_i: tl.constexpr,
        weight_stride_o: tl.constexpr, grad_output_stride_b: tl.constexpr,
        grad_output_stride_t: tl.constexpr, grad_output_stride_d: tl.constexpr,
        grad_output_stride_h: tl.constexpr, grad_source_stride_b: tl.constexpr,
        grad_source_stride_t: tl.constexpr, grad_source_stride_s: tl.constexpr,
        grad_source_stride_h: tl.constexpr, grad_weight_stride_r: tl.constexpr,
        grad_weight_stride_i: tl.constexpr, grad_weight_stride_o: tl.constexpr,
        TIME_SLICES: tl.constexpr, SPATIAL_RELATIONS: tl.constexpr,
        HIDDEN_DIM: tl.constexpr, BLOCK_H: tl.constexpr,
    ):
        bt = tl.program_id(0)
        edge = tl.program_id(1)
        temporal_slot = tl.program_id(2)
        batch = bt // TIME_SLICES
        output_time = bt % TIME_SLICES
        source_time = output_time + tl.load(temporal_offset_ptr + temporal_slot)
        valid_time = (source_time >= 0) & (source_time < TIME_SLICES)
        source_node = tl.load(source_index_ptr + edge)
        spatial_relation = tl.load(relation_ptr + edge)
        relation = temporal_slot * SPATIAL_RELATIONS + spatial_relation
        destination = tl.load(destination_ptr + edge)
        output_offsets = tl.arange(0, BLOCK_H)
        output_mask = output_offsets < HIDDEN_DIM
        grad_output = tl.load(
            grad_output_ptr + batch * grad_output_stride_b
            + output_time * grad_output_stride_t + destination * grad_output_stride_d
            + output_offsets * grad_output_stride_h,
            mask=valid_time & output_mask, other=0.0,
        ).to(tl.float32)
        for input_index in range(HIDDEN_DIM):
            source_value = tl.load(
                source_ptr + batch * source_stride_b + source_time * source_stride_t
                + source_node * source_stride_s + input_index * source_stride_h,
                mask=valid_time, other=0.0,
            ).to(tl.float32)
            relation_weight = tl.load(
                weight_ptr + relation * weight_stride_r + input_index * weight_stride_i
                + output_offsets * weight_stride_o,
                mask=output_mask, other=0.0,
            ).to(tl.float32)
            input_gradient = tl.sum(grad_output * relation_weight, axis=0)
            tl.atomic_add(
                grad_source_ptr + batch * grad_source_stride_b
                + source_time * grad_source_stride_t + source_node * grad_source_stride_s
                + input_index * grad_source_stride_h,
                input_gradient,
                mask=valid_time,
            )
            tl.atomic_add(
                grad_weight_ptr + relation * grad_weight_stride_r
                + input_index * grad_weight_stride_i
                + output_offsets * grad_weight_stride_o,
                source_value * grad_output,
                mask=valid_time & output_mask,
            )


def _reference_relation_scatter(
    source: torch.Tensor,
    relation_index: torch.Tensor,
    destination_index: torch.Tensor,
    weights: torch.Tensor,
    destination_count: int,
) -> torch.Tensor:
    edge_weights = weights[relation_index.long()]
    messages = torch.einsum("neh,eho->neo", source, edge_weights)
    output = torch.zeros(
        (source.shape[0], int(destination_count), weights.shape[-1]),
        device=source.device,
        dtype=messages.dtype,
    )
    output.index_add_(1, destination_index.long(), messages)
    return output


def _reference_spacetime_relation_scatter(
    source: torch.Tensor,
    source_index: torch.Tensor,
    relation_index: torch.Tensor,
    destination_index: torch.Tensor,
    temporal_offsets: torch.Tensor,
    weights: torch.Tensor,
    destination_count: int,
) -> torch.Tensor:
    """PyTorch reference for source[t+offset] relation scatter."""

    output = torch.zeros(
        (source.shape[0], source.shape[1], int(destination_count), weights.shape[-1]),
        device=source.device,
        dtype=source.dtype,
    )
    spatial_relations = int(weights.shape[0]) // int(temporal_offsets.numel())
    for temporal_slot, temporal_offset_tensor in enumerate(temporal_offsets):
        temporal_offset = int(temporal_offset_tensor.item())
        if temporal_offset >= 0:
            output_slice = slice(0, source.shape[1] - temporal_offset)
            source_slice = slice(temporal_offset, source.shape[1])
        else:
            output_slice = slice(-temporal_offset, source.shape[1])
            source_slice = slice(0, source.shape[1] + temporal_offset)
        gathered = source[:, source_slice, source_index.long(), :]
        edge_weights = weights[
            temporal_slot * spatial_relations + relation_index.long()
        ]
        messages = torch.einsum("bteh,eho->bteo", gathered, edge_weights)
        contribution = torch.zeros_like(output[:, output_slice])
        contribution.index_add_(2, destination_index.long(), messages)
        output[:, output_slice] = output[:, output_slice] + contribution
    return output


class _TritonRelationScatter(torch.autograd.Function):
    @staticmethod
    def forward(
        ctx,
        source: torch.Tensor,
        relation_index: torch.Tensor,
        destination_index: torch.Tensor,
        weights: torch.Tensor,
        destination_count: int,
    ) -> torch.Tensor:
        if not triton_available():
            raise RuntimeError("Triton backend requested but triton is not installed")
        if not source.is_cuda:
            raise RuntimeError("Triton relation scatter requires CUDA tensors")
        if source.ndim != 3:
            raise ValueError("source must have shape (N,E,H)")
        source = source.contiguous()
        relation_index = relation_index.contiguous()
        destination_index = destination_index.contiguous()
        weights = weights.contiguous()
        hidden_dim = int(source.shape[-1])
        if hidden_dim != int(weights.shape[-2]) or hidden_dim != int(weights.shape[-1]):
            raise ValueError("Triton relation scatter currently requires square hidden weights")
        output = torch.zeros(
            (source.shape[0], int(destination_count), hidden_dim),
            device=source.device,
            dtype=source.dtype,
        )
        block_h = triton.next_power_of_2(hidden_dim)
        _relation_scatter_kernel[(source.shape[0], source.shape[1])](
            source,
            relation_index,
            destination_index,
            weights,
            output,
            source.stride(0),
            source.stride(1),
            source.stride(2),
            weights.stride(0),
            weights.stride(1),
            weights.stride(2),
            output.stride(0),
            output.stride(1),
            output.stride(2),
            EDGE_COUNT=int(source.shape[1]),
            HIDDEN_DIM=hidden_dim,
            BLOCK_H=block_h,
            num_warps=4,
        )
        ctx.save_for_backward(source, relation_index, destination_index, weights)
        ctx.destination_count = int(destination_count)
        return output

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor):
        source, relation_index, destination_index, weights = ctx.saved_tensors
        with torch.enable_grad():
            source_ref = source.detach().float().requires_grad_(ctx.needs_input_grad[0])
            weights_ref = weights.detach().float().requires_grad_(ctx.needs_input_grad[3])
            output_ref = _reference_relation_scatter(
                source_ref,
                relation_index,
                destination_index,
                weights_ref,
                ctx.destination_count,
            )
            source_grad, weight_grad = torch.autograd.grad(
                output_ref,
                (source_ref, weights_ref),
                grad_output.float(),
                allow_unused=True,
            )
        if source_grad is not None:
            source_grad = source_grad.to(dtype=source.dtype)
        if weight_grad is not None:
            weight_grad = weight_grad.to(dtype=weights.dtype)
        return source_grad, None, None, weight_grad, None


def triton_relation_scatter(
    source: torch.Tensor,
    relation_index: torch.Tensor,
    destination_index: torch.Tensor,
    weights: torch.Tensor,
    destination_count: int,
) -> torch.Tensor:
    """Fuse relation-weighted edge transforms and destination scatter on CUDA."""

    return _TritonRelationScatter.apply(
        source,
        relation_index,
        destination_index,
        weights,
        int(destination_count),
    )


class _TritonSpacetimeRelationScatter(torch.autograd.Function):
    @staticmethod
    def forward(
        ctx,
        source: torch.Tensor,
        source_index: torch.Tensor,
        relation_index: torch.Tensor,
        destination_index: torch.Tensor,
        temporal_offsets: torch.Tensor,
        weights: torch.Tensor,
        destination_count: int,
    ) -> torch.Tensor:
        if not triton_available():
            raise RuntimeError("Triton backend requested but triton is not installed")
        if not source.is_cuda:
            raise RuntimeError("Triton spacetime scatter requires CUDA tensors")
        if source.ndim != 4:
            raise ValueError("source must have shape (B,T,S,H)")
        source = source.contiguous()
        source_index = source_index.contiguous()
        relation_index = relation_index.contiguous()
        destination_index = destination_index.contiguous()
        temporal_offsets = temporal_offsets.contiguous()
        weights = weights.contiguous()
        hidden_dim = int(source.shape[-1])
        temporal_count = int(temporal_offsets.numel())
        if temporal_count <= 0 or int(weights.shape[0]) % temporal_count:
            raise ValueError("weights must contain one spatial bank per temporal offset")
        if tuple(weights.shape[-2:]) != (hidden_dim, hidden_dim):
            raise ValueError("spacetime scatter requires square hidden weights")
        output = torch.zeros(
            (source.shape[0], source.shape[1], int(destination_count), hidden_dim),
            device=source.device,
            dtype=torch.float32,
        )
        block_h = triton.next_power_of_2(hidden_dim)
        _spacetime_relation_scatter_forward_kernel[
            (source.shape[0] * source.shape[1], source_index.numel(), temporal_count)
        ](
            source, source_index, relation_index, destination_index, temporal_offsets,
            weights, output, *source.stride(), *weights.stride(), *output.stride(),
            TIME_SLICES=int(source.shape[1]),
            SPATIAL_RELATIONS=int(weights.shape[0]) // temporal_count,
            HIDDEN_DIM=hidden_dim, BLOCK_H=block_h, num_warps=4,
        )
        ctx.save_for_backward(
            source, source_index, relation_index, destination_index,
            temporal_offsets, weights,
        )
        ctx.destination_count = int(destination_count)
        return output.to(dtype=source.dtype)

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor):
        source, source_index, relation_index, destination_index, temporal_offsets, weights = (
            ctx.saved_tensors
        )
        grad_output = grad_output.contiguous()
        grad_source = torch.zeros_like(source, dtype=torch.float32)
        grad_weight = torch.zeros_like(weights, dtype=torch.float32)
        hidden_dim = int(source.shape[-1])
        temporal_count = int(temporal_offsets.numel())
        block_h = triton.next_power_of_2(hidden_dim)
        _spacetime_relation_scatter_backward_kernel[
            (source.shape[0] * source.shape[1], source_index.numel(), temporal_count)
        ](
            source, source_index, relation_index, destination_index, temporal_offsets,
            weights, grad_output, grad_source, grad_weight,
            *source.stride(), *weights.stride(), *grad_output.stride(),
            *grad_source.stride(), *grad_weight.stride(),
            TIME_SLICES=int(source.shape[1]),
            SPATIAL_RELATIONS=int(weights.shape[0]) // temporal_count,
            HIDDEN_DIM=hidden_dim, BLOCK_H=block_h, num_warps=4,
        )
        return (
            grad_source.to(dtype=source.dtype), None, None, None, None,
            grad_weight.to(dtype=weights.dtype), None,
        )


def triton_spacetime_relation_scatter(
    source: torch.Tensor,
    source_index: torch.Tensor,
    relation_index: torch.Tensor,
    destination_index: torch.Tensor,
    temporal_offsets: torch.Tensor,
    weights: torch.Tensor,
    destination_count: int,
) -> torch.Tensor:
    """Fused temporal load, relation transform, and destination scatter."""

    return _TritonSpacetimeRelationScatter.apply(
        source, source_index, relation_index, destination_index,
        temporal_offsets, weights, int(destination_count),
    )


__all__ = [
    "triton_available",
    "triton_relation_scatter",
    "triton_spacetime_relation_scatter",
]
