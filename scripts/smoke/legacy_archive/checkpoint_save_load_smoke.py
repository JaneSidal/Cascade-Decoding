"""Tempfile-only checkpoint save/load smoke."""

import platform
import sys
import tempfile

import torch

from cascade_decoding.checkpoints import (
    CHECKPOINT_SCHEMA_VERSION,
    make_minimal_checkpoint_payload,
    validate_checkpoint_payload,
)
from cascade_decoding.checkpoints.torch_io import (
    load_checkpoint_payload,
    save_checkpoint_payload,
)
from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.models.torch_cascade import (
    TorchCascadeSurface,
    TorchCascadeSurfaceConfig,
)


def _expect_value_error(callback):
    try:
        callback()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def _make_model():
    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    config = TorchCascadeSurfaceConfig(
        hidden_dim=16,
        num_conv_layers=2,
        conv_kernel_size=3,
        temporal_aggregation="last",
    )
    model = TorchCascadeSurface(geometry=geometry, config=config)
    return geometry, config, model


def main() -> None:
    torch.manual_seed(0)
    geometry, config, model = _make_model()

    model_config = {
        "hidden_dim": config.hidden_dim,
        "num_conv_layers": config.num_conv_layers,
        "conv_kernel_size": config.conv_kernel_size,
        "temporal_aggregation": config.temporal_aggregation,
    }
    geometry_config = {
        "distance": geometry.distance,
        "rounds": geometry.rounds,
        "memory_basis": geometry.memory_basis.value,
        "detector_lattice_shape": geometry.detector_lattice_shape,
        "num_obs": geometry.num_obs,
    }
    payload = make_minimal_checkpoint_payload(
        git_commit="smoke",
        model_class="TorchCascadeSurface",
        model_config=model_config,
        model_state_dict=model.state_dict(),
        training_config={"approved_training_loop": False, "smoke_only": True},
        geometry_config=geometry_config,
        data_config={"sample_source": "none", "smoke_only": True},
        task_config={"task": "surface_code:rotated_memory_x"},
        threshold_config={"threshold": 0.5},
        dependency_versions={
            "python": platform.python_version(),
            "torch": str(torch.__version__),
        },
        random_seed_info={"torch_manual_seed": 0},
        notes="",
    )
    validate_checkpoint_payload(payload)

    with tempfile.TemporaryDirectory() as tempdir:
        checkpoint_path = f"{tempdir}/checkpoint.pt"
        save_checkpoint_payload(payload, checkpoint_path)
        assert torch.jit.is_scripting() is False
        from pathlib import Path

        path = Path(checkpoint_path)
        assert path.exists()
        loaded = load_checkpoint_payload(path)
        validate_checkpoint_payload(loaded)

        _, _, second_model = _make_model()
        second_model.load_state_dict(loaded["model_state_dict"], strict=True)
        original_state = model.state_dict()
        loaded_state = second_model.state_dict()
        assert tuple(original_state) == tuple(loaded_state)
        for key in original_state:
            assert torch.equal(original_state[key], loaded_state[key])
    assert not path.exists()

    missing_required = dict(payload)
    del missing_required["model_class"]
    _expect_value_error(lambda: validate_checkpoint_payload(missing_required))

    wrong_schema = dict(payload)
    wrong_schema["schema_version"] = CHECKPOINT_SCHEMA_VERSION + "-wrong"
    _expect_value_error(lambda: validate_checkpoint_payload(wrong_schema))

    unknown_field = dict(payload)
    unknown_field["unknown"] = {}
    _expect_value_error(lambda: validate_checkpoint_payload(unknown_field))

    unapproved_state = dict(payload)
    unapproved_state["optimizer_state_dict"] = {}
    _expect_value_error(lambda: validate_checkpoint_payload(unapproved_state))

    unapproved_benchmark = dict(payload)
    unapproved_benchmark["benchmark_metadata"] = {}
    _expect_value_error(lambda: validate_checkpoint_payload(unapproved_benchmark))

    unsafe_metadata = dict(payload)
    unsafe_metadata["dependency_versions"] = {
        "python": platform.python_version(),
        "torch": torch.__version__,
    }
    _expect_value_error(lambda: validate_checkpoint_payload(unsafe_metadata))

    print("checkpoint save/load smoke ok")


if __name__ == "__main__":
    main()
