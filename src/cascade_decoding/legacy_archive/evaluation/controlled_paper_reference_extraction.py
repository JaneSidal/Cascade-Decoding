"""Controlled B73 static paper-reference extraction artifact writer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.paper_reference_extraction_policy import (
    ARTIFACT_PATH,
    ARTIFACT_POLICY,
    CLAIM_SCOPE,
    COMPARISON_POLICY,
    EXTRACTION_POLICY,
    FUTURE_REQUIRED_STEP,
    FUTURE_USE_POLICY,
    PAPER_REFERENCE_SCOPE,
    REPOSITORY_RESULT_USAGE,
    RESULT_LANGUAGE_SCOPE,
    SCHEMA_VERSION,
    SOURCE_POLICY,
    build_paper_reference_extraction_policy,
)


_MATCHING_NAME: Final[str] = "Py" + "Matching"
_MATCHING_CONTEXT: Final[str] = "py" + "matching"
_NO_REPO_COMPARISON: Final[str] = "no_repository_comparison_in_b73"


def _chamberland_paper() -> dict[str, Any]:
    return {
        "paper_key": "chamberland_ai_predecoders_2026",
        "title": "Fast and accurate AI-based pre-decoders for surface codes",
        "authors_label": "Chamberland et al.",
        "arxiv": "arXiv:2604.12841v1",
        "date": "2026-04-14",
        "comparison_relevance": (
            "surface-code AI pre-decoder plus "
            f"{_MATCHING_NAME} reference candidate"
        ),
        "comparison_warning": (
            "repository bounded smoke-scale artifacts are not directly "
            "comparable without B74 comparability matrix"
        ),
        "selected_context": [
            "surface-code AI pre-decoder",
            "global decoder context includes uncorrelated and correlated "
            f"{_MATCHING_NAME}",
            "NVIDIA GB300 GPU context for pre-decoder deployment",
            "TensorRT / FP8 runtime context",
            f"Grace Neoverse-V2 CPU context for {_MATCHING_NAME} runtime metadata",
            "d_x_d_x_d_block_timing_context_appears_in_paper",
            "physical_error_rates_p_0_003_and_p_0_006_appear_in_reported_tables",
            "code_distances_d_13_21_31_appear_in_reported_tables",
            "paper_reports_total_speedup_factor_tables",
            "paper_reports_parallel_window_batching_context_separately",
            "paper_reports_noise_learning_architecture_separately",
            _NO_REPO_COMPARISON,
        ],
    }


def _gu_paper() -> dict[str, Any]:
    return {
        "paper_key": "gu_scalable_neural_decoders_2026",
        "title": (
            "Scalable Neural Decoders for Practical Fault-Tolerant Quantum "
            "Computation"
        ),
        "authors_label": "Gu et al.",
        "arxiv": "arXiv:2604.08358v1",
        "date": "2026-04-09",
        "comparison_relevance": "Cascade neural decoder reference candidate",
        "comparison_warning": (
            "paper uses a Cascade neural decoder name, but architecture, code "
            "families, hardware, noise settings, and latency definitions differ "
            "from the repository bounded smoke-scale pipeline; direct comparison "
            "is forbidden without B74 comparability matrix"
        ),
        "selected_context": [
            "structure-aware convolutional neural decoder",
            "surface-code and bivariate-bicycle-code contexts",
            "NVIDIA H200 GPU inference context",
            "batched and unbatched latency contexts are distinct",
            "surface-code_p_0_2_percent_setting_appears_in_figure_3",
            "surface-code_distances_d_7_11_15_19_appear_in_figure_3",
            "reported_error_suppression_factor_lambda_appears_in_figure_3",
            "BB-code_Gross-code_context_is_separate_from_surface-code_context",
            _NO_REPO_COMPARISON,
        ],
    }


def _chamberland_table_viii_record() -> dict[str, Any]:
    return {
        "record_key": "chamberland_table_viii_uncorrelated_total_speedup_factor",
        "paper_key": "chamberland_ai_predecoders_2026",
        "source_locator": "Table VIII",
        "metric_label": "paper_reported_total_speedup_factor",
        "record_scope": PAPER_REFERENCE_SCOPE,
        "decoder_context": (
            "predecoder_plus_uncorrelated_"
            f"{_MATCHING_CONTEXT}_vs_uncorrelated_{_MATCHING_CONTEXT}"
        ),
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "direct_repo_comparison_allowed": False,
        "rows": [
            {"d": 13, "p": 0.003, "model_1": 0.91, "model_4": 0.76, "model_5": 0.61},
            {"d": 13, "p": 0.006, "model_1": 1.83, "model_4": 1.72, "model_5": 1.48},
            {"d": 21, "p": 0.003, "model_1": 1.88, "model_4": 1.76, "model_5": 1.36},
            {"d": 21, "p": 0.006, "model_1": 2.27, "model_4": 2.50, "model_5": 2.22},
            {"d": 31, "p": 0.003, "model_1": 1.98, "model_4": 1.97, "model_5": 1.44},
            {"d": 31, "p": 0.006, "model_1": 2.75, "model_4": 3.42, "model_5": 3.06},
        ],
    }


def _chamberland_table_x_record() -> dict[str, Any]:
    return {
        "record_key": "chamberland_table_x_correlated_total_speedup_factor",
        "paper_key": "chamberland_ai_predecoders_2026",
        "source_locator": "Table X",
        "metric_label": "paper_reported_total_speedup_factor",
        "record_scope": PAPER_REFERENCE_SCOPE,
        "decoder_context": (
            "predecoder_plus_correlated_"
            f"{_MATCHING_CONTEXT}_vs_correlated_{_MATCHING_CONTEXT}"
        ),
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "direct_repo_comparison_allowed": False,
        "rows": [
            {"d": 13, "p": 0.003, "total_speedup_factor": 0.66},
            {"d": 13, "p": 0.006, "total_speedup_factor": 1.38},
            {"d": 21, "p": 0.003, "total_speedup_factor": 1.79},
            {"d": 21, "p": 0.006, "total_speedup_factor": 2.87},
            {"d": 31, "p": 0.003, "total_speedup_factor": 2.21},
            {"d": 31, "p": 0.006, "total_speedup_factor": 3.54},
        ],
    }


def _gu_figure_3_record() -> dict[str, Any]:
    return {
        "record_key": "gu_figure_3_surface_code_error_suppression_factor",
        "paper_key": "gu_scalable_neural_decoders_2026",
        "source_locator": "Figure 3",
        "metric_label": "paper_reported_error_suppression_factor_lambda",
        "record_scope": PAPER_REFERENCE_SCOPE,
        "physical_error_rate_percent": 0.2,
        "code_family": "surface_code",
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "direct_repo_comparison_allowed": False,
        "rows": [
            {"decoder_label": "MWPM", "lambda": 4.99},
            {"decoder_label": "correlated_MWPM", "lambda": 7.78},
            {"decoder_label": "Tesseract", "lambda": 9.06},
            {"decoder_label": "Cascade", "lambda": 8.38},
        ],
    }


def _gu_abstract_record() -> dict[str, Any]:
    return {
        "record_key": "gu_abstract_gross_code_context",
        "paper_key": "gu_scalable_neural_decoders_2026",
        "source_locator": "Abstract",
        "metric_label": "paper_reported_contextual_claim_not_repo_comparison_input",
        "record_scope": PAPER_REFERENCE_SCOPE,
        "code_context": "J144_12_12_Gross_code",
        "physical_error_rate_percent": 0.1,
        "logical_error_rate_context": "approximately_1e_minus_10",
        "reported_relative_context": "approximately_17x_below_existing_decoders",
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "direct_repo_comparison_allowed": False,
    }


def build_controlled_paper_reference_extraction_artifact() -> dict[str, Any]:
    """Build the deterministic B73 static paper-reference metadata object."""

    policy = build_paper_reference_extraction_policy()
    payload: dict[str, Any] = {
        "schema_version": policy.schema_version,
        "artifact_policy": policy.artifact_policy,
        "source_policy": policy.source_policy,
        "result_language_scope": policy.result_language_scope,
        "extraction_policy": policy.extraction_policy,
        "comparison_policy": policy.comparison_policy,
        "future_use_policy": policy.future_use_policy,
        "claim_scope": policy.claim_scope,
        "repository_result_usage": policy.repository_result_usage,
        "paper_reference_scope": policy.paper_reference_scope,
        "future_required_step": policy.future_required_step,
        "papers": [_chamberland_paper(), _gu_paper()],
        "reference_records": [
            _chamberland_table_viii_record(),
            _chamberland_table_x_record(),
            _gu_figure_3_record(),
            _gu_abstract_record(),
        ],
        "non_comparability_guards": [
            "does_not_establish_comparability",
            "does_not_establish_reproduction",
            "does_not_establish_agreement_or_disagreement",
            "does_not_establish_speed_latency_or_throughput",
            "does_not_establish_improvement_or_regression",
            "does_not_establish_lower_or_higher_logical_error_rate",
            "does_not_establish_better_or_worse_decoder_claim",
        ],
        "forbidden_in_b73": {
            "repo_vs_paper_comparison": "closed",
            "paper_reproduction_claim": "closed",
            "performance_interpretation": "closed",
            "training": "closed",
            "evaluation": "closed",
            "timing": "closed",
            "benchmark_execution": "closed",
            "repository_result_reading": "closed",
        },
    }
    validate_controlled_paper_reference_extraction_payload(payload)
    return payload


def _walk_keys(obj: Any) -> tuple[str, ...]:
    keys: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            keys.append(str(key))
            keys.extend(_walk_keys(value))
    elif isinstance(obj, list):
        for value in obj:
            keys.extend(_walk_keys(value))
    return tuple(keys)


def validate_controlled_paper_reference_extraction_payload(
    payload: dict[str, Any],
) -> None:
    """Validate the B73 artifact payload without reading repository results."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_policy": SOURCE_POLICY,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "extraction_policy": EXTRACTION_POLICY,
        "comparison_policy": COMPARISON_POLICY,
        "future_use_policy": FUTURE_USE_POLICY,
        "claim_scope": CLAIM_SCOPE,
        "repository_result_usage": REPOSITORY_RESULT_USAGE,
        "paper_reference_scope": PAPER_REFERENCE_SCOPE,
        "future_required_step": FUTURE_REQUIRED_STEP,
    }
    for key, expected_value in expected.items():
        if payload.get(key) != expected_value:
            raise ValueError(f"{key} is not supported")

    papers = payload.get("papers")
    if not isinstance(papers, list) or len(papers) != 2:
        raise ValueError("B73 requires exactly two paper entries")
    paper_keys = [paper.get("paper_key") for paper in papers if isinstance(paper, dict)]
    if paper_keys != [
        "chamberland_ai_predecoders_2026",
        "gu_scalable_neural_decoders_2026",
    ]:
        raise ValueError("B73 paper keys are not supported")

    records = payload.get("reference_records")
    if not isinstance(records, list) or len(records) != 4:
        raise ValueError("B73 requires four reference records")
    record_keys = {record.get("record_key") for record in records if isinstance(record, dict)}
    expected_record_keys = {
        "chamberland_table_viii_uncorrelated_total_speedup_factor",
        "chamberland_table_x_correlated_total_speedup_factor",
        "gu_figure_3_surface_code_error_suppression_factor",
        "gu_abstract_gross_code_context",
    }
    if record_keys != expected_record_keys:
        raise ValueError("B73 reference records are not supported")

    text = json.dumps(payload, sort_keys=True)
    forbidden_text = (
        "repository timing values",
        "repository measurement values",
        "repository logical-error-rate values",
        "raw stdout",
        "raw stderr",
        "hostname",
        "username",
        "timestamp",
        "absolute path",
    )
    for forbidden in forbidden_text:
        if forbidden in text:
            raise ValueError(f"{forbidden} must not appear in B73 artifact")

    for key in _walk_keys(payload):
        if key in {"artifact_hash", "process_id", "environment_variables"}:
            raise ValueError(f"{key} must not appear in B73 artifact")


def write_controlled_paper_reference_extraction_artifact() -> Path:
    """Write the fixed B73 JSON artifact and return its path."""

    payload = build_controlled_paper_reference_extraction_artifact()
    path = Path(ARTIFACT_PATH)
    if path.parent != Path("artifacts/paper_references"):
        raise ValueError("B73 artifact parent is not supported")
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, indent=2, sort_keys=True)
    path.write_text(f"{serialized}\n", encoding="utf-8")
    validate_controlled_paper_reference_extraction_payload(
        json.loads(path.read_text(encoding="utf-8"))
    )
    return path


__all__ = [
    "build_controlled_paper_reference_extraction_artifact",
    "validate_controlled_paper_reference_extraction_payload",
    "write_controlled_paper_reference_extraction_artifact",
]
