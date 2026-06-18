"""Smoke check for pure-Python Torch training config skeleton."""

import sys

from cascade_decoding.training import TorchTrainingConfig


def _assert_raises_value_error(func) -> None:
    try:
        func()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def main() -> int:
    assert "torch" not in sys.modules

    config = TorchTrainingConfig()
    assert config.loss_name == "bce_with_logits"
    assert config.optimizer_name == "adam"
    assert config.learning_rate == 1e-3
    assert config.max_steps == 1
    assert config.seed == 0
    assert config.check_finite is True

    adam_config = TorchTrainingConfig(optimizer_name="adam", max_steps=3)
    assert adam_config.optimizer_name == "adam"
    assert adam_config.max_steps == 3

    sgd_config = TorchTrainingConfig(optimizer_name="sgd", learning_rate=1e-2)
    assert sgd_config.optimizer_name == "sgd"
    assert sgd_config.learning_rate == 1e-2

    _assert_raises_value_error(lambda: TorchTrainingConfig(learning_rate=0.0))
    _assert_raises_value_error(lambda: TorchTrainingConfig(max_steps=0))
    _assert_raises_value_error(lambda: TorchTrainingConfig(loss_name="mse"))
    _assert_raises_value_error(lambda: TorchTrainingConfig(optimizer_name="rmsprop"))
    _assert_raises_value_error(lambda: TorchTrainingConfig(seed=-1))

    assert "torch" not in sys.modules
    print("torch training config smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
