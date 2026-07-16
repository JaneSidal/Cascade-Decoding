"""BB decoder configuration."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CascadeBBDecoderConfig:
    """Configuration for the BB detector-history decoder."""

    hidden_dim: int = 64
    num_conv_layers: int = 3
    max_time_slices: int = 16
    num_relation_types: int = 6
    activation: str = "silu"
    bottleneck_ratio: int = 4
    convolution_backend: str = "pytorch"
    parameterization: str = "standard"


__all__ = ["CascadeBBDecoderConfig"]
