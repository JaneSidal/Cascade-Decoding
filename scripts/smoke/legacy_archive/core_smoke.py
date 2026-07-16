"""Core L1 smoke checks for Cascade-Decoding.

This script consolidates non-Stim smoke checks from Batches 1, 2, 3, 6, 7,
and 8. It intentionally uses only the Python standard library plus the local
package under ``PYTHONPATH=src``.
"""

import sys
from pathlib import Path


def _assert_repo_context() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    expected = repo_root / "src" / "cascade_decoding"
    assert expected.exists(), f"expected package path missing: {expected}"


def _check_imports() -> None:
    import cascade_decoding
    import cascade_decoding.adapters
    import cascade_decoding.adapters.cascade_faithful_adapter
    import cascade_decoding.adapters.decoder_adapter
    import cascade_decoding.adapters.pymatching_adapter
    import cascade_decoding.data
    import cascade_decoding.data.decode_batch
    import cascade_decoding.data.stim_surface_adapter
    import cascade_decoding.geometry
    import cascade_decoding.geometry.surface_code
    import cascade_decoding.geometry.types
    import cascade_decoding.metrics
    import cascade_decoding.metrics.logical_error_rate
    import cascade_decoding.models
    import cascade_decoding.models.cascade_surface
    import cascade_decoding.models.surface.embedding
    import cascade_decoding.models.surface.pooling
    import cascade_decoding.models.surface.scatter
    import cascade_decoding.models.surface.bottleneck

    assert cascade_decoding is not None


def _check_schema() -> None:
    from cascade_decoding.data.decode_batch import DecodeBatch, DecodeResult

    batch = DecodeBatch(dets=((0, 1), (1, 0)), gt_obs=((0,), (1,)), num_obs=1)
    result = DecodeResult(pred_obs=((0,), (1,)))

    assert batch.num_obs == 1
    assert batch.dets == ((0, 1), (1, 0))
    assert result.pred_obs == ((0,), (1,))


def _check_geometry_factory() -> None:
    from cascade_decoding.geometry.surface_code import make_rotated_surface_code_geometry
    from cascade_decoding.geometry.types import MemoryBasis

    for distance in (3, 5):
        geometry = make_rotated_surface_code_geometry(
            distance=distance,
            rounds=distance,
            memory_basis=MemoryBasis.X_MEMORY,
        )
        assert geometry.num_data_qubits == distance * distance
        assert geometry.num_check_sites == distance * distance - 1
        assert geometry.num_detectors == distance * (distance * distance - 1)
        assert geometry.num_obs == 1
        assert geometry.detector_lattice_shape == (
            distance + 1,
            distance + 1,
            distance + 1,
        )
        assert geometry.metadata is not None
        assert geometry.metadata["stim_validated"] is False


def _check_model_shape_helpers() -> None:
    from cascade_decoding.models.cascade_surface import (
        CascadeSurfaceShapeConfig,
        cascade_surface_logits_shape,
    )
    from cascade_decoding.models.surface.embedding import (
        DetectorEmbeddingShapeConfig,
        detector_embedding_output_shape,
    )
    from cascade_decoding.models.surface.pooling import (
        LogicalSupportPoolingShapeConfig,
        logical_support_pooling_output_shape,
    )
    from cascade_decoding.models.surface.scatter import (
        CheckToDataScatterShapeConfig,
        check_to_data_scatter_output_shape,
    )
    from cascade_decoding.models.surface.bottleneck import (
        SurfaceConvShapeConfig,
        surface_conv_output_shape,
    )

    detector_lattice_shape = (2, 4, 4, 4)
    hidden_shape = detector_embedding_output_shape(
        detector_lattice_shape=detector_lattice_shape,
        config=DetectorEmbeddingShapeConfig(hidden_dim=8),
    )
    assert hidden_shape == (2, 8, 4, 4, 4)
    assert surface_conv_output_shape(
        hidden_shape=hidden_shape,
        config=SurfaceConvShapeConfig(hidden_dim=8, num_layers=2),
    ) == hidden_shape
    assert check_to_data_scatter_output_shape(
        check_hidden_shape=hidden_shape,
        num_data_qubits=9,
        config=CheckToDataScatterShapeConfig(),
    ) == (2, 4, 9, 8)
    assert logical_support_pooling_output_shape(
        data_hidden_shape=(2, 4, 9, 8),
        num_obs=1,
        config=LogicalSupportPoolingShapeConfig(),
    ) == (2, 1, 8)
    assert cascade_surface_logits_shape(
        detector_lattice_shape=detector_lattice_shape,
        config=CascadeSurfaceShapeConfig(hidden_dim=8, num_obs=1, num_layers=2),
    ) == (2, 1)


def _check_cascade_surface_shape_trace() -> None:
    from cascade_decoding.geometry.surface_code import make_rotated_surface_code_geometry
    from cascade_decoding.geometry.types import MemoryBasis
    from cascade_decoding.models.cascade_surface import (
        CascadeSurfaceShapeConfig,
        cascade_surface_shape_trace,
    )

    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    trace = cascade_surface_shape_trace(
        detector_lattice_shape=(2, *geometry.detector_lattice_shape),
        geometry=geometry,
        config=CascadeSurfaceShapeConfig(
            hidden_dim=8,
            num_obs=geometry.num_obs,
            num_layers=2,
        ),
    )
    assert trace.data_hidden_shape == (2, 4, 9, 8)
    assert trace.logits_shape == (2, 1)


def _check_adapter_shape_trace() -> None:
    from cascade_decoding.adapters.cascade_faithful_adapter import (
        CascadeFaithfulAdapterShapeConfig,
        cascade_faithful_adapter_shape_trace,
    )
    from cascade_decoding.data.decode_batch import DecodeBatch
    from cascade_decoding.geometry.surface_code import make_rotated_surface_code_geometry
    from cascade_decoding.geometry.types import MemoryBasis

    geometry = make_rotated_surface_code_geometry(
        distance=3,
        rounds=3,
        memory_basis=MemoryBasis.X_MEMORY,
    )
    batch = DecodeBatch(
        dets=tuple(tuple(0 for _ in range(geometry.num_detectors)) for _ in range(2)),
        gt_obs=((0,), (1,)),
        num_obs=geometry.num_obs,
    )
    trace = cascade_faithful_adapter_shape_trace(
        batch=batch,
        geometry=geometry,
        config=CascadeFaithfulAdapterShapeConfig(hidden_dim=8, num_layers=2),
    )
    assert trace.batch_dets_shape == (2, geometry.num_detectors)
    assert trace.batch_gt_obs_shape == (2, geometry.num_obs)
    assert trace.expected_pred_obs_shape == (2, geometry.num_obs)


def main() -> int:
    _assert_repo_context()
    _check_imports()
    _check_schema()
    _check_geometry_factory()
    _check_model_shape_helpers()
    _check_cascade_surface_shape_trace()
    _check_adapter_shape_trace()
    print("core smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
