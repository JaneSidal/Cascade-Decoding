"""Core TorchCascade model exports."""

__all__ = [
    "TorchCascadeSurface",
    "TorchCascadeSurfaceConfig",
]


def __getattr__(name: str):
    if name in __all__:
        from cascade_decoding.models.torch_cascade import (
            TorchCascadeSurface,
            TorchCascadeSurfaceConfig,
        )

        return {
            "TorchCascadeSurface": TorchCascadeSurface,
            "TorchCascadeSurfaceConfig": TorchCascadeSurfaceConfig,
        }[name]
    raise AttributeError(name)
