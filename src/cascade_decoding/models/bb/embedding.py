"""BB detector-history embedding."""

import torch
from torch import nn
from cascade_decoding.codes.bb.geometry import BivariateBicycleCodeGeometry
from cascade_decoding.models.bb.config import CascadeBBDecoderConfig

class BBDetectorHistoryEmbedding(nn.Module):
    """Embed detector-history bits on the BB check torus."""

    def __init__(self, *, geometry: BivariateBicycleCodeGeometry, config: CascadeBBDecoderConfig):
        super().__init__()
        self.geometry = geometry
        self.config = config
        self.bit_embedding = nn.Embedding(2, config.hidden_dim)
        self.check_basis_embedding = nn.Embedding(2, config.hidden_dim)
        self.activation = nn.SiLU() if config.activation == "silu" else nn.ReLU()

    def forward(self, detector_history: torch.Tensor, detector_mask: torch.Tensor) -> torch.Tensor:
        if detector_history.ndim != 5:
            raise ValueError("detector_history must have shape (B,T,2,m,n)")
        if detector_mask.ndim != 4:
            raise ValueError("detector_mask must have shape (T,2,m,n)")
        batch_size, time_slices, basis_count, m_size, n_size = detector_history.shape
        expected_shape = (2, int(self.geometry.m), int(self.geometry.n))
        if (int(basis_count), int(m_size), int(n_size)) != expected_shape:
            raise ValueError("detector_history BB shape does not match geometry")
        if tuple(detector_mask.shape) != (int(time_slices), *expected_shape):
            raise ValueError("detector_mask shape must match detector_history without batch")
        if int(time_slices) > int(self.config.max_time_slices):
            raise ValueError("detector_history has more time slices than max_time_slices")

        bits = detector_history.long().clamp(0, 1)
        hidden = self.bit_embedding(bits)
        basis_ids = torch.arange(2, device=detector_history.device).view(1, 1, 2, 1, 1)
        hidden = hidden + self.check_basis_embedding(basis_ids)
        mask = detector_mask.to(device=detector_history.device, dtype=hidden.dtype)
        hidden = hidden * mask.view(1, int(time_slices), 2, int(self.geometry.m), int(self.geometry.n), 1)
        return self.activation(hidden).view(
            int(batch_size),
            int(time_slices),
            int(2 * self.geometry.num_base_sites),
            int(self.config.hidden_dim),
        )
