"""Paper-style BB baseline setup helpers.

This module keeps the BB neural-training diagnostics separate from a
paper-style decoder baseline.  The baseline setup follows the same offline /
online split used by BB reference implementations: build the circuit and
decoding matrices once, then reuse them for sampled decoding runs.
"""

from __future__ import annotations

from dataclasses import dataclass
import importlib.util
import re
from typing import Any

import numpy as np
from scipy import sparse

from cascade_decoding.codes.bb.geometry import BivariateBicycleCodeGeometry
from cascade_decoding.codes.bb.stim_builder import (
    BBLogicalObservableSpec,
    BBStimNoiseConfig,
    make_bb_memory_circuit,
)


_ERROR_RE = re.compile(r"^error\((?P<probability>[^)]+)\)(?P<targets>.*)$")
_DETECTOR_RE = re.compile(r"^D(?P<index>\d+)$")
_OBSERVABLE_RE = re.compile(r"^L(?P<index>\d+)$")


@dataclass(frozen=True)
class BBDetectorErrorModelMatrices:
    """Sparse detector/logical matrices extracted from a Stim DEM.

    ``detector_matrix`` has shape ``(num_detectors, num_fault_mechanisms)``.
    ``logical_matrix`` has shape ``(num_observables, num_fault_mechanisms)``.
    """

    detector_matrix: sparse.csc_matrix
    logical_matrix: sparse.csc_matrix
    error_probabilities: np.ndarray
    num_ignored_lines: int
    max_detector_weight: int
    max_logical_weight: int


@dataclass(frozen=True)
class BBPaperBaselineSetup:
    """Offline setup payload for paper-style BB decoding diagnostics."""

    geometry: BivariateBicycleCodeGeometry
    circuit: Any
    dem_matrices: BBDetectorErrorModelMatrices
    metadata: dict[str, object]


@dataclass(frozen=True)
class BBPaperBaselineDecodeResult:
    """BP-OSD baseline decoding result on sampled detector events."""

    shots: int
    failures: int
    observed_failure_rate: float
    observable_accuracy: float
    metadata: dict[str, object]


def dependency_status() -> dict[str, bool]:
    """Return optional decoder dependency availability."""

    return {
        "stim": importlib.util.find_spec("stim") is not None,
        "numpy": importlib.util.find_spec("numpy") is not None,
        "scipy": importlib.util.find_spec("scipy") is not None,
        "pymatching": importlib.util.find_spec("pymatching") is not None,
        "ldpc": importlib.util.find_spec("ldpc") is not None,
    }


def _parse_error_targets(target_text: str) -> tuple[tuple[int, ...], tuple[int, ...]]:
    detectors: list[int] = []
    observables: list[int] = []
    for token in target_text.split():
        detector_match = _DETECTOR_RE.match(token)
        if detector_match is not None:
            detectors.append(int(detector_match.group("index")))
            continue
        observable_match = _OBSERVABLE_RE.match(token)
        if observable_match is not None:
            observables.append(int(observable_match.group("index")))
            continue
        if token == "^":
            continue
        raise ValueError(f"unsupported detector-error-model target token: {token}")
    return tuple(detectors), tuple(observables)


def dem_to_decoding_matrices(
    dem: Any,
    *,
    num_detectors: int,
    num_observables: int,
) -> BBDetectorErrorModelMatrices:
    """Convert simple Stim DEM error instructions into sparse GF(2) matrices."""

    detector_rows: list[int] = []
    detector_cols: list[int] = []
    logical_rows: list[int] = []
    logical_cols: list[int] = []
    probabilities: list[float] = []
    ignored = 0
    max_detector_weight = 0
    max_logical_weight = 0

    for line in str(dem).splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        match = _ERROR_RE.match(stripped)
        if match is None:
            ignored += 1
            continue
        col = len(probabilities)
        probabilities.append(float(match.group("probability")))
        detectors, observables = _parse_error_targets(match.group("targets"))
        max_detector_weight = max(max_detector_weight, len(detectors))
        max_logical_weight = max(max_logical_weight, len(observables))
        for detector in detectors:
            if not 0 <= detector < num_detectors:
                raise ValueError("DEM detector target out of range")
            detector_rows.append(detector)
            detector_cols.append(col)
        for observable in observables:
            if not 0 <= observable < num_observables:
                raise ValueError("DEM observable target out of range")
            logical_rows.append(observable)
            logical_cols.append(col)

    num_faults = len(probabilities)
    detector_matrix = sparse.coo_matrix(
        (
            np.ones(len(detector_rows), dtype=np.uint8),
            (detector_rows, detector_cols),
        ),
        shape=(num_detectors, num_faults),
        dtype=np.uint8,
    ).tocsc()
    logical_matrix = sparse.coo_matrix(
        (
            np.ones(len(logical_rows), dtype=np.uint8),
            (logical_rows, logical_cols),
        ),
        shape=(num_observables, num_faults),
        dtype=np.uint8,
    ).tocsc()
    return BBDetectorErrorModelMatrices(
        detector_matrix=detector_matrix,
        logical_matrix=logical_matrix,
        error_probabilities=np.asarray(probabilities, dtype=np.float64),
        num_ignored_lines=ignored,
        max_detector_weight=max_detector_weight,
        max_logical_weight=max_logical_weight,
    )


def build_bb_paper_baseline_setup(
    *,
    geometry: BivariateBicycleCodeGeometry,
    rounds: int,
    logical_observables: tuple[BBLogicalObservableSpec, ...],
    noise: BBStimNoiseConfig,
) -> BBPaperBaselineSetup:
    """Build the circuit and DEM decoding matrices for paper-style baseline work."""

    result = make_bb_memory_circuit(
        geometry=geometry,
        rounds=rounds,
        logical_observables=logical_observables,
        noise=noise,
    )
    dem = result.circuit.detector_error_model(decompose_errors=False)
    matrices = dem_to_decoding_matrices(
        dem,
        num_detectors=result.circuit.num_detectors,
        num_observables=result.circuit.num_observables,
    )
    metadata = {
        "schema_version": "bb_paper_baseline_setup_v0",
        "baseline_scope": "paper_style_offline_decoder_setup",
        "decoder_family": "bp_osd_target",
        "decoder_available_now": dependency_status()["ldpc"],
        "code_family": "bivariate_bicycle",
        "label": geometry.label,
        "rounds": int(rounds),
        "num_data_qubits": int(geometry.num_data_qubits),
        "num_detectors": int(result.circuit.num_detectors),
        "num_observables": int(result.circuit.num_observables),
        "num_fault_mechanisms": int(matrices.error_probabilities.shape[0]),
        "detector_matrix_shape": tuple(int(dim) for dim in matrices.detector_matrix.shape),
        "logical_matrix_shape": tuple(int(dim) for dim in matrices.logical_matrix.shape),
        "detector_matrix_nnz": int(matrices.detector_matrix.nnz),
        "logical_matrix_nnz": int(matrices.logical_matrix.nnz),
        "max_detector_error_weight": int(matrices.max_detector_weight),
        "max_logical_error_weight": int(matrices.max_logical_weight),
        "num_ignored_dem_lines": int(matrices.num_ignored_lines),
        "noise_config": {
            "after_clifford_depolarization": float(noise.after_clifford_depolarization),
            "before_round_data_depolarization": float(noise.before_round_data_depolarization),
            "before_measure_flip_probability": float(noise.before_measure_flip_probability),
            "after_reset_flip_probability": float(noise.after_reset_flip_probability),
        },
        "dependency_status": dependency_status(),
        "claim_scope": "diagnostic_setup_only",
        "paper_level_claim": False,
        "benchmark_claim": False,
    }
    return BBPaperBaselineSetup(
        geometry=geometry,
        circuit=result.circuit,
        dem_matrices=matrices,
        metadata=metadata,
    )


def make_ldpc_dependency_error() -> RuntimeError:
    """Return the standard missing-dependency error for BP-OSD runs."""

    return RuntimeError(
        "BP-OSD baseline requires the optional `ldpc` Python package. "
        "The setup artifact can still be built without it."
    )


def _make_bposd_decoder(
    *,
    detector_matrix: sparse.csc_matrix,
    error_channel: np.ndarray,
    max_iter: int,
    bp_method: str,
    schedule: str,
    osd_method: str,
    osd_order: int,
    omp_thread_count: int,
):
    try:
        from ldpc.bposd_decoder import BpOsdDecoder
    except ImportError as exc:
        raise make_ldpc_dependency_error() from exc

    return BpOsdDecoder(
        detector_matrix,
        error_channel=error_channel.astype(np.float64).tolist(),
        max_iter=int(max_iter),
        bp_method=str(bp_method),
        schedule=str(schedule),
        osd_method=str(osd_method),
        osd_order=int(osd_order),
        omp_thread_count=int(omp_thread_count),
    )


def run_bp_osd_baseline(
    setup: BBPaperBaselineSetup,
    *,
    shots: int,
    seed: int,
    max_iter: int = 64,
    bp_method: str = "minimum_sum",
    schedule: str = "parallel",
    osd_method: str = "OSD_CS",
    osd_order: int = 7,
    omp_thread_count: int = 1,
) -> BBPaperBaselineDecodeResult:
    """Decode BB detector samples using BP-OSD over the DEM fault matrix."""

    if shots <= 0:
        raise ValueError("shots must be positive")
    matrices = setup.dem_matrices
    decoder = _make_bposd_decoder(
        detector_matrix=matrices.detector_matrix,
        error_channel=np.clip(matrices.error_probabilities, 1e-12, 0.5 - 1e-12),
        max_iter=max_iter,
        bp_method=bp_method,
        schedule=schedule,
        osd_method=osd_method,
        osd_order=osd_order,
        omp_thread_count=omp_thread_count,
    )
    sampler = setup.circuit.compile_detector_sampler(seed=int(seed))
    samples = np.asarray(sampler.sample(shots=int(shots), append_observables=True), dtype=np.uint8)
    num_detectors = int(setup.metadata["num_detectors"])
    num_observables = int(setup.metadata["num_observables"])
    detector_bits = samples[:, :num_detectors]
    actual_observables = samples[:, num_detectors : num_detectors + num_observables]

    predictions = np.zeros_like(actual_observables, dtype=np.uint8)
    for shot_index, syndrome in enumerate(detector_bits):
        decoded_faults = np.asarray(decoder.decode(syndrome.astype(np.uint8)), dtype=np.uint8) & 1
        predicted = matrices.logical_matrix.dot(decoded_faults) & 1
        predictions[shot_index, :] = np.asarray(predicted, dtype=np.uint8).reshape(-1)

    mismatches = predictions != actual_observables
    failures = int(np.any(mismatches, axis=1).sum())
    total_observables = int(actual_observables.size)
    correct_observables = int((~mismatches).sum())
    metadata = {
        "schema_version": "bb_paper_baseline_decode_v0",
        "decoder_family": "bp_osd",
        "shots": int(shots),
        "seed": int(seed),
        "max_iter": int(max_iter),
        "bp_method": str(bp_method),
        "schedule": str(schedule),
        "osd_method": str(osd_method),
        "osd_order": int(osd_order),
        "omp_thread_count": int(omp_thread_count),
        "num_detectors": num_detectors,
        "num_observables": num_observables,
        "num_fault_mechanisms": int(matrices.error_probabilities.shape[0]),
        "paper_level_claim": False,
        "benchmark_claim": False,
    }
    return BBPaperBaselineDecodeResult(
        shots=int(shots),
        failures=failures,
        observed_failure_rate=float(failures / int(shots)),
        observable_accuracy=float(correct_observables / total_observables),
        metadata=metadata,
    )


__all__ = [
    "BBDetectorErrorModelMatrices",
    "BBPaperBaselineDecodeResult",
    "BBPaperBaselineSetup",
    "build_bb_paper_baseline_setup",
    "dem_to_decoding_matrices",
    "dependency_status",
    "make_ldpc_dependency_error",
    "run_bp_osd_baseline",
]
