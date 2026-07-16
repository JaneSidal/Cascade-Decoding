"""Core Cascade surface decoder exports."""

__all__ = [
    "CascadeBBDecoder",
    "CascadeBBDecoderConfig",
    "CascadeSurfaceDecoder",
    "CascadeSurfaceDecoderConfig",
    "Readout",
    "ReadoutConfig",
    "bb_factorized_relation_schema",
    "make_bb_factorized_relation_metadata",
]

_COMPAT_ALIASES = {
    "TorchCascadeSurface": "CascadeSurfaceDecoder",
    "TorchCascadeSurfaceConfig": "CascadeSurfaceDecoderConfig",
}


def __getattr__(name: str):
    export_name = _COMPAT_ALIASES.get(name, name)
    if export_name in __all__:
        from cascade_decoding.models.bb.cascade_bb_decoder import (
            CascadeBBDecoder,
            CascadeBBDecoderConfig,
            bb_factorized_relation_schema,
            make_bb_factorized_relation_metadata,
        )
        from cascade_decoding.models.surface.cascade_surface_decoder import (
            CascadeSurfaceDecoder,
            CascadeSurfaceDecoderConfig,
        )
        from cascade_decoding.models.surface.readout import Readout, ReadoutConfig

        return {
            "CascadeBBDecoder": CascadeBBDecoder,
            "CascadeBBDecoderConfig": CascadeBBDecoderConfig,
            "CascadeSurfaceDecoder": CascadeSurfaceDecoder,
            "CascadeSurfaceDecoderConfig": CascadeSurfaceDecoderConfig,
            "Readout": Readout,
            "ReadoutConfig": ReadoutConfig,
            "bb_factorized_relation_schema": bb_factorized_relation_schema,
            "make_bb_factorized_relation_metadata": make_bb_factorized_relation_metadata,
        }[export_name]
    raise AttributeError(name)
