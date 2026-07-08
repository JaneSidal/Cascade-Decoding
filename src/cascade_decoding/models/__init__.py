"""Core Cascade surface decoder exports."""

__all__ = [
    "CascadeSurfaceDecoder",
    "CascadeSurfaceDecoderConfig",
]

_COMPAT_ALIASES = {
    "TorchCascadeSurface": "CascadeSurfaceDecoder",
    "TorchCascadeSurfaceConfig": "CascadeSurfaceDecoderConfig",
}


def __getattr__(name: str):
    export_name = _COMPAT_ALIASES.get(name, name)
    if export_name in __all__:
        from cascade_decoding.models.cascade_surface_decoder import (
            CascadeSurfaceDecoder,
            CascadeSurfaceDecoderConfig,
        )

        return {
            "CascadeSurfaceDecoder": CascadeSurfaceDecoder,
            "CascadeSurfaceDecoderConfig": CascadeSurfaceDecoderConfig,
        }[export_name]
    raise AttributeError(name)
