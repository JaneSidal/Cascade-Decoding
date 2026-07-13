"""Core observable-decoder training exports."""

__all__ = [
    "ObservableTrainingConfig",
    "binary_observable_metrics",
    "build_observable_decoder",
    "make_supervised_tensors",
    "run_observable_decoder_training",
    "validate_training_metrics_artifact",
]


def __getattr__(name: str):
    if name in __all__:
        from cascade_decoding.training import train_observable_decoder as _core

        return getattr(_core, name)
    raise AttributeError(name)
