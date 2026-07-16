"""BB final scatter and logical-support pooling primitives."""

import torch


def scatter_checks_to_data(check_hidden, *, edge_check_index, edge_data_index, relation_index, weights, num_data_qubits):
    batch_size, time_slices, _, hidden_dim = check_hidden.shape
    edge_hidden = check_hidden[:, :, edge_check_index.long(), :]
    data_messages = torch.einsum("bteh,eho->bteo", edge_hidden, weights[relation_index.long()])
    data_hidden = torch.zeros(
        (batch_size, time_slices, num_data_qubits, hidden_dim),
        device=check_hidden.device,
        dtype=data_messages.dtype,
    )
    data_hidden.index_add_(2, edge_data_index.long(), data_messages)
    return data_hidden.mean(dim=1)


def logical_support_mean(data_hidden, *, logical_support_index, num_observables):
    obs_nodes = logical_support_index[0].long()
    support_hidden = data_hidden[:, logical_support_index[1].long(), :]
    pooled = torch.zeros(
        (data_hidden.shape[0], num_observables, data_hidden.shape[-1]),
        device=data_hidden.device,
        dtype=data_hidden.dtype,
    )
    pooled.index_add_(1, obs_nodes, support_hidden)
    counts = torch.bincount(obs_nodes, minlength=num_observables).clamp_min(1)
    return pooled / counts.to(data_hidden.device).view(1, -1, 1)


__all__ = ["logical_support_mean", "scatter_checks_to_data"]
