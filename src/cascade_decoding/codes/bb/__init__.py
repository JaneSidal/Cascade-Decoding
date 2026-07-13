"""Bivariate-bicycle code geometry, circuit, and sample helpers."""

from cascade_decoding.codes.bb.geometry import (
    BivariateBicycleCodeGeometry,
    check_css_commutation,
    make_bb144_code_geometry,
    make_bivariate_bicycle_code_geometry,
    row_weights,
)
from cascade_decoding.codes.bb.metadata import (
    BBStimCircuitMetadata,
    make_bb_stim_circuit_metadata,
)
from cascade_decoding.codes.bb.paper_baseline import (
    BBDetectorErrorModelMatrices,
    BBPaperBaselineDecodeResult,
    BBPaperBaselineSetup,
    build_bb_paper_baseline_setup,
    dem_to_decoding_matrices,
    dependency_status,
    make_ldpc_dependency_error,
    run_bp_osd_baseline,
)
from cascade_decoding.codes.bb.schedule import (
    BBTermLayer,
    BBTermLayerSchedule,
    make_bb_term_layer_schedule,
)
from cascade_decoding.codes.bb.dataset import (
    BBTannerGraphBatch,
    bb_tanner_edges,
    make_bb_tanner_graph_batch,
)
from cascade_decoding.codes.bb.logical import (
    BBLogicalSupport,
    BBLogicalSupportSet,
    extract_bb_logical_supports,
)
from cascade_decoding.codes.bb.sample_adapter import (
    BBDetectorSampleBatch,
    detector_coords_from_circuit,
    make_bb_detector_sample_batch,
    split_bb_sample_batch,
)
from cascade_decoding.codes.bb.stim_builder import (
    BBLogicalObservableSpec,
    BBStimCircuitBuildResult,
    BBStimNoiseConfig,
    BBStimSampleBatch,
    bb_logical_supports_to_observable_specs,
    make_bb_memory_circuit,
    sample_bb_dets_and_obs,
)

__all__ = [
    "BBDetectorSampleBatch",
    "BBDetectorErrorModelMatrices",
    "BBLogicalObservableSpec",
    "BBLogicalSupport",
    "BBLogicalSupportSet",
    "BBPaperBaselineDecodeResult",
    "BBPaperBaselineSetup",
    "BBStimCircuitBuildResult",
    "BBStimCircuitMetadata",
    "BBStimNoiseConfig",
    "BBStimSampleBatch",
    "BBTermLayer",
    "BBTermLayerSchedule",
    "BBTannerGraphBatch",
    "BivariateBicycleCodeGeometry",
    "build_bb_paper_baseline_setup",
    "bb_logical_supports_to_observable_specs",
    "bb_tanner_edges",
    "check_css_commutation",
    "dem_to_decoding_matrices",
    "detector_coords_from_circuit",
    "dependency_status",
    "extract_bb_logical_supports",
    "make_ldpc_dependency_error",
    "make_bb144_code_geometry",
    "make_bb_detector_sample_batch",
    "make_bb_memory_circuit",
    "make_bb_stim_circuit_metadata",
    "make_bb_tanner_graph_batch",
    "make_bb_term_layer_schedule",
    "make_bivariate_bicycle_code_geometry",
    "row_weights",
    "run_bp_osd_baseline",
    "sample_bb_dets_and_obs",
    "split_bb_sample_batch",
]
