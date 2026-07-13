"""Pure-Python configuration for future optional Torch training."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TorchTrainingConfig:
    """Configuration skeleton for future controlled Torch training steps."""

    loss_name: str = "bce_with_logits"
    optimizer_name: str = "adam"
    learning_rate: float = 1e-3
    max_steps: int = 1
    seed: int = 0
    check_finite: bool = True

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate config values without constructing torch objects."""

        if self.loss_name != "bce_with_logits":
            raise ValueError('loss_name must be "bce_with_logits"')
        if self.optimizer_name not in {"adam", "sgd"}:
            raise ValueError('optimizer_name must be "adam" or "sgd"')
        if self.learning_rate <= 0:
            raise ValueError("learning_rate must be positive")
        if self.max_steps < 1:
            raise ValueError("max_steps must be at least 1")
        if self.seed < 0:
            raise ValueError("seed must be non-negative")


__all__ = ["TorchTrainingConfig"]
