"""Controlled B91P paper-aligned comparison requirements gap analysis."""

from __future__ import annotations

import copy
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Final


LARGER_SCALE_SUMMARY_ARTIFACT_PATH: Final[str] = (
    "artifacts/larger_scale_benchmark/controlled_larger_scale_benchmark_summary.json"
)
PAPER_REFERENCE_ARTIFACT_PATH: Final[str] = (
    "artifacts/paper_references/controlled_paper_reference_extraction.json"
)
COMPARABILITY_ARTIFACT_PATH: Final[str] = "artifacts/comparability/controlled_comparability_matrix.json"
GAP_ANALYSIS_ARTIFACT_PATH: Final[str] = (
    "artifacts/comparability/paper_aligned_comparison_gap_analysis.json"
)
SCHEMA_VERSION: Final[str] = "paper_aligned_comparison_gap_analysis_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b91p_paper_aligned_comparison_requirements_gap_analysis"
SOURCE_LARGER_SCALE_SUMMARY_POLICY: Final[str] = (
    "integrated_b89i_larger_scale_benchmark_summary_report_presentation"
)
SOURCE_LARGER_SCALE_SUMMARY_COMMIT: Final[str] = "8eaca177a022c0ae157c690008ad39532580b077"
ANALYSIS_SCOPE: Final[str] = "paper_aligned_requirements_and_gap_analysis_only"
REPOSITORY_RESULT_SCOPE: Final[str] = "d3_d5_larger_scale_descriptive_no_claim"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
PAPER_ARTIFACT_USAGE: Final[str] = "controlled_metadata_only_no_outcome_values"
PAPER_COMPARISON_SCOPE: Final[str] = "closed"
PAPER_REPRODUCTION_SCOPE: Final[str] = "closed"
TARGETED_BENCHMARK_APPROVAL_SCOPE: Final[str] = "closed_until_b92d"
REPOSITORY_INTERNAL_ONLY: Final[bool] = True
RECOMMENDED_NEXT_TARGETED_BENCHMARK_DESIGN: Final[str] = (
    "candidate_only_requires_b92d_approval"
)
SOURCE_REPOSITORY_RESULT_COVERAGE: Final[dict[str, Any]] = {
    "distances": [3, 5],
    "rounds_policy": "rounds_equal_distance",
    "physical_error_rates": [0.001, 0.003],
    "shots": 1000,
    "seeds": [0, 1],
    "threshold": 0.5,
    "case_summary_record_count": 8,
}
REQUIRED_NEXT_STEPS: Final[tuple[str, str]] = (
    "B92D_targeted_benchmark_approval_gate",
    "Audit-070D_targeted_benchmark_approval_audit",
)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_generalization_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_paper_outcome_value_claim",
)
REQUIRED_GAP_CATEGORIES: Final[tuple[str, ...]] = (
    "distance_coverage_gap",
    "physical_error_rate_alignment_gap",
    "shot_count_gap",
    "seed_coverage_gap",
    "metric_definition_gap",
    "runtime_definition_gap",
    "decoder_architecture_gap",
    "baseline_definition_gap",
    "hardware_environment_gap",
    "paper_outcome_usage_gap",
)
DEFERRED_CANDIDATE_CONDITIONS: Final[tuple[str, ...]] = (
    "d9_or_larger_distance_extension_requires_later_approval",
    "p006_extension_requires_later_approval",
    "shots10000_extension_requires_later_approval",
    "expanded_seed_grid_requires_later_approval",
    "paper_comparison_report_requires_later_approval",
)


@dataclass(frozen=True)
class _RecommendedCase:
    case_id: str
    distance: int
    rounds: int
    physical_error_rate: float
    shots: int
    seed: int
    threshold: float = 0.5
    case_scope: str = "paper_aligned_targeted_repository_internal_candidate"
    approval_status: str = "candidate_only_not_approved_for_execution_in_b91p"

    def as_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "distance": self.distance,
            "rounds": self.rounds,
            "physical_error_rate": self.physical_error_rate,
            "shots": self.shots,
            "seed": self.seed,
            "threshold": self.threshold,
            "case_scope": self.case_scope,
            "approval_status": self.approval_status,
        }


def _require(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValueError(f"{label} is not supported")


def _read_json(path_text: str) -> dict[str, Any]:
    path = Path(path_text)
    if not path.is_file():
        raise FileNotFoundError(path_text)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path_text} must contain one JSON object")
    return value


def _validate_larger_scale_summary(source: dict[str, Any]) -> None:
    required = {
        "schema_version": "integrated_larger_scale_benchmark_summary_v0",
        "artifact_policy": SOURCE_LARGER_SCALE_SUMMARY_POLICY,
        "source_execution_policy": "controlled_b88_larger_scale_benchmark_execution",
        "benchmark_scope": "repository_internal_larger_scale_descriptive_benchmark",
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "paper_reproduction_scope": PAPER_REPRODUCTION_SCOPE,
    }
    for key, expected in required.items():
        _require(source.get(key), expected, f"larger-scale summary {key}")
    _require(source.get("repository_internal_only"), True, "larger-scale summary scope")
    records = source.get("case_summary_records")
    if not isinstance(records, list) or len(records) != 8:
        raise ValueError("larger-scale summary case count is not supported")
    distances = sorted({record.get("distance") for record in records})
    rates = sorted({record.get("physical_error_rate") for record in records})
    seeds = sorted({record.get("seed") for record in records})
    shots = {record.get("shots") for record in records}
    thresholds = {record.get("threshold") for record in records}
    _require(distances, [3, 5], "summary distances")
    _require(rates, [0.001, 0.003], "summary rates")
    _require(seeds, [0, 1], "summary seeds")
    _require(shots, {1000}, "summary shots")
    _require(thresholds, {0.5}, "summary threshold")
    for record in records:
        _require(record.get("rounds"), record.get("distance"), "summary rounds")
        _require(record.get("result_language_scope"), RESULT_LANGUAGE_SCOPE, "summary record scope")


def _validate_paper_reference_metadata(source: dict[str, Any]) -> None:
    required_keys = {
        "schema_version",
        "artifact_policy",
        "paper_reference_scope",
        "result_language_scope",
        "reference_records",
        "non_comparability_guards",
    }
    if not required_keys.issubset(source):
        raise ValueError("paper reference metadata is missing required keys")
    if not isinstance(source.get("papers"), list) or len(source["papers"]) != 2:
        raise ValueError("paper reference metadata must contain two paper records")
    if not isinstance(source.get("reference_records"), list) or not source["reference_records"]:
        raise ValueError("paper reference metadata must contain reference records")
    text = json.dumps(source, sort_keys=True).lower()
    for forbidden in (
        "outperforms",
        "speedup value",
        "runtime ratio",
        "reproduction succeeded",
        "paper outcome value",
    ):
        if forbidden in text:
            raise ValueError(f"unsupported paper reference metadata text: {forbidden}")


def _validate_comparability_metadata(source: dict[str, Any]) -> None:
    required_keys = {
        "schema_version",
        "artifact_policy",
        "comparability_dimensions",
        "matrix_entries",
        "paper_reference_usage",
        "repository_result_usage",
        "reproduction_policy",
        "result_language_scope",
    }
    if not required_keys.issubset(source):
        raise ValueError("comparability metadata is missing required keys")
    if not isinstance(source.get("matrix_entries"), list) or not source["matrix_entries"]:
        raise ValueError("comparability metadata must include matrix entries")
    text = json.dumps(source, sort_keys=True).lower()
    for forbidden in (
        "paper comparison succeeded",
        "paper reproduction succeeded",
        "repository result confirms paper result",
    ):
        if forbidden in text:
            raise ValueError(f"unsupported comparability metadata text: {forbidden}")


def get_paper_aligned_comparison_gap_analysis_policy() -> dict[str, Any]:
    """Return fixed B91P policy metadata without reading artifacts."""

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_larger_scale_summary_policy": SOURCE_LARGER_SCALE_SUMMARY_POLICY,
        "source_larger_scale_summary_commit": SOURCE_LARGER_SCALE_SUMMARY_COMMIT,
        "source_larger_scale_summary_artifact_path": LARGER_SCALE_SUMMARY_ARTIFACT_PATH,
        "source_paper_reference_artifact_path": PAPER_REFERENCE_ARTIFACT_PATH,
        "source_comparability_artifact_path": COMPARABILITY_ARTIFACT_PATH,
        "analysis_scope": ANALYSIS_SCOPE,
        "repository_result_scope": REPOSITORY_RESULT_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": PAPER_ARTIFACT_USAGE,
        "paper_comparison_scope": PAPER_COMPARISON_SCOPE,
        "paper_reproduction_scope": PAPER_REPRODUCTION_SCOPE,
        "targeted_benchmark_approval_scope": TARGETED_BENCHMARK_APPROVAL_SCOPE,
        "repository_internal_only": REPOSITORY_INTERNAL_ONLY,
        "source_repository_result_coverage": copy.deepcopy(SOURCE_REPOSITORY_RESULT_COVERAGE),
        "recommended_next_targeted_benchmark_design": RECOMMENDED_NEXT_TARGETED_BENCHMARK_DESIGN,
        "deferred_candidate_conditions": list(DEFERRED_CANDIDATE_CONDITIONS),
        "required_next_steps": list(REQUIRED_NEXT_STEPS),
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _paper_alignment_candidate_records() -> list[dict[str, Any]]:
    return [
        {
            "candidate_id": "chamberland_surface_code_ai_predecoder_pymatching_context",
            "candidate_role": "primary_predecoder_alignment_context",
            "allowed_use": "condition_and_method_alignment_only_no_outcome_comparison",
            "alignment_notes": [
                "surface-code AI pre-decoder context",
                "PyMatching or global decoder context",
                "paper comparison remains closed",
                "reproduction remains closed",
            ],
        },
        {
            "candidate_id": "gu_surface_code_neural_decoder_scaling_context",
            "candidate_role": "secondary_neural_decoder_scaling_context",
            "allowed_use": "condition_and_method_alignment_only_no_outcome_comparison",
            "alignment_notes": [
                "surface-code neural decoder scaling context",
                "distance-scaling relevance",
                "paper comparison remains closed",
                "reproduction remains closed",
            ],
        },
    ]


def _gap_record(
    gap_category: str,
    current_repository_state: str,
    paper_alignment_need: str,
    required_resolution: str,
) -> dict[str, str]:
    return {
        "gap_id": gap_category,
        "gap_category": gap_category,
        "current_repository_state": current_repository_state,
        "paper_alignment_need": paper_alignment_need,
        "required_resolution": required_resolution,
        "claim_boundary": "descriptive_only_no_claim_closed_until_later_approval",
    }


def _gap_records() -> list[dict[str, str]]:
    return [
        _gap_record(
            "distance_coverage_gap",
            "Current repository larger-scale results cover d=3 and d=5 only. d=7 is not yet measured in the audited larger-scale track.",
            "A d=7 targeted case set is needed before paper-alignment discussion can proceed.",
            "Require B92D approval before any d=7 execution.",
        ),
        _gap_record(
            "physical_error_rate_alignment_gap",
            "Current repository larger-scale results cover p=0.001 and p=0.003. p=0.002 is not yet measured.",
            "p=0.002 is useful as a paper-alignment anchor.",
            "Require B92D approval before adding p=0.002 cases.",
        ),
        _gap_record(
            "shot_count_gap",
            "Current first-stage larger-scale results use shots=1000.",
            "This is descriptive-only and not sufficient for statistical or paper-comparable claims.",
            "Larger shot counts require a later approval gate.",
        ),
        _gap_record(
            "seed_coverage_gap",
            "Current first-stage larger-scale results use seeds 0 and 1.",
            "Expanded seeds require a later approval gate.",
            "Define expanded seed grids only after explicit approval.",
        ),
        _gap_record(
            "metric_definition_gap",
            "Repository records use failure_count, match_count, prediction_disagreement_count, and elapsed_time_ns.",
            "Paper-comparable LER or per-round/per-cycle metrics require a later normalization protocol.",
            "Define metric normalization before any paper-comparison report.",
        ),
        _gap_record(
            "runtime_definition_gap",
            "Repository elapsed_time_ns records are local execution descriptors.",
            "Paper runtime definitions and hardware environments are not yet matched.",
            "Define runtime scope and hardware comparability before runtime discussion.",
        ),
        _gap_record(
            "decoder_architecture_gap",
            "Repository model/checkpoint context is not identical to paper decoder training/architecture contexts.",
            "Architecture and training alignment must be documented before method comparison.",
            "Require a later architecture-alignment review.",
        ),
        _gap_record(
            "baseline_definition_gap",
            "Repository same-sample PyMatching baseline context is not automatically paper-comparable.",
            "Baseline definitions must be aligned before baseline-related paper discussion.",
            "Require a later baseline definition protocol.",
        ),
        _gap_record(
            "hardware_environment_gap",
            "Repository target environment is conda_env_ising.",
            "Paper hardware contexts are not matched.",
            "Require hardware/environment metadata alignment before runtime comparison.",
        ),
        _gap_record(
            "paper_outcome_usage_gap",
            "B91P does not use paper outcome values.",
            "Paper outcome comparison requires a later paper-comparison approval/report protocol.",
            "Keep paper outcome values closed until an explicit paper-comparison gate.",
        ),
    ]


def _recommended_cases() -> list[dict[str, Any]]:
    cases: list[_RecommendedCase] = []
    for rate_token, rate in (("p001", 0.001), ("p002", 0.002), ("p003", 0.003)):
        for seed in (0, 1):
            cases.append(
                _RecommendedCase(
                    case_id=f"paper_aligned_d7_{rate_token}_shots1000_seed{seed}",
                    distance=7,
                    rounds=7,
                    physical_error_rate=rate,
                    shots=1000,
                    seed=seed,
                )
            )
    return [case.as_dict() for case in cases]


def build_paper_aligned_comparison_gap_analysis_artifact() -> dict[str, Any]:
    """Build the fixed B91P gap-analysis artifact."""

    larger_summary = _read_json(LARGER_SCALE_SUMMARY_ARTIFACT_PATH)
    paper_reference = _read_json(PAPER_REFERENCE_ARTIFACT_PATH)
    comparability = _read_json(COMPARABILITY_ARTIFACT_PATH)
    _validate_larger_scale_summary(larger_summary)
    _validate_paper_reference_metadata(paper_reference)
    _validate_comparability_metadata(comparability)
    artifact = get_paper_aligned_comparison_gap_analysis_policy()
    artifact.update(
        {
            "paper_alignment_candidate_records": _paper_alignment_candidate_records(),
            "gap_records": _gap_records(),
            "recommended_next_targeted_benchmark_cases": _recommended_cases(),
        }
    )
    validate_paper_aligned_comparison_gap_analysis_artifact(artifact)
    return artifact


def validate_paper_aligned_comparison_gap_analysis_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B91P gap-analysis artifact."""

    policy = get_paper_aligned_comparison_gap_analysis_policy()
    for key, expected in policy.items():
        _require(artifact.get(key), expected, key)
    candidates = artifact.get("paper_alignment_candidate_records")
    if not isinstance(candidates, list) or len(candidates) != 2:
        raise ValueError("paper alignment candidates are not supported")
    expected_ids = [
        "chamberland_surface_code_ai_predecoder_pymatching_context",
        "gu_surface_code_neural_decoder_scaling_context",
    ]
    _require([record.get("candidate_id") for record in candidates], expected_ids, "candidate IDs")
    for record in candidates:
        _require(record.get("allowed_use"), "condition_and_method_alignment_only_no_outcome_comparison", "allowed use")
        notes = "\n".join(record.get("alignment_notes", []))
        if "paper comparison remains closed" not in notes or "reproduction remains closed" not in notes:
            raise ValueError("candidate notes must keep paper comparison closed")
    gaps = artifact.get("gap_records")
    if not isinstance(gaps, list) or not gaps:
        raise ValueError("gap records are required")
    _require(sorted(record.get("gap_category") for record in gaps), sorted(REQUIRED_GAP_CATEGORIES), "gap categories")
    for record in gaps:
        for key in ("gap_id", "gap_category", "current_repository_state", "paper_alignment_need", "required_resolution", "claim_boundary"):
            if key not in record:
                raise ValueError(f"gap record missing {key}")
        if "claim" not in record["claim_boundary"] and "closed" not in record["claim_boundary"]:
            raise ValueError("gap claim boundary must remain closed")
    cases = artifact.get("recommended_next_targeted_benchmark_cases")
    if not isinstance(cases, list) or len(cases) != 6:
        raise ValueError("recommended candidate cases are not supported")
    expected_case_ids = [
        "paper_aligned_d7_p001_shots1000_seed0",
        "paper_aligned_d7_p001_shots1000_seed1",
        "paper_aligned_d7_p002_shots1000_seed0",
        "paper_aligned_d7_p002_shots1000_seed1",
        "paper_aligned_d7_p003_shots1000_seed0",
        "paper_aligned_d7_p003_shots1000_seed1",
    ]
    _require([case.get("case_id") for case in cases], expected_case_ids, "recommended case IDs")
    for case in cases:
        _require(case.get("distance"), 7, "candidate distance")
        _require(case.get("rounds"), 7, "candidate rounds")
        if case.get("physical_error_rate") not in (0.001, 0.002, 0.003):
            raise ValueError("candidate physical error rate is not supported")
        _require(case.get("shots"), 1000, "candidate shots")
        if case.get("seed") not in (0, 1):
            raise ValueError("candidate seed is not supported")
        _require(case.get("threshold"), 0.5, "candidate threshold")
        _require(case.get("case_scope"), "paper_aligned_targeted_repository_internal_candidate", "candidate scope")
        _require(case.get("approval_status"), "candidate_only_not_approved_for_execution_in_b91p", "candidate approval")
    text = json.dumps(artifact, sort_keys=True).lower()
    for forbidden in (
        "model outperforms baseline",
        "baseline outperforms model",
        "paper comparison succeeded",
        "paper reproduction succeeded",
        "reproduces paper",
        "matches paper",
        "disagrees with paper",
        "repository result is comparable to paper result",
        "repository result confirms paper result",
    ):
        if forbidden in text:
            raise ValueError(f"forbidden B91P text: {forbidden}")


def write_paper_aligned_comparison_gap_analysis_artifact() -> dict[str, str]:
    """Write exactly the approved B91P gap-analysis artifact."""

    artifact = build_paper_aligned_comparison_gap_analysis_artifact()
    output = Path(GAP_ANALYSIS_ARTIFACT_PATH)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    written = json.loads(output.read_text(encoding="utf-8"))
    if not isinstance(written, dict):
        raise ValueError("B91P artifact must contain one JSON object")
    validate_paper_aligned_comparison_gap_analysis_artifact(written)
    return {
        "status": "paper_aligned_comparison_gap_analysis_written",
        "artifact_policy": ARTIFACT_POLICY,
        "artifact_count": "1",
    }


def _main() -> int:
    write_paper_aligned_comparison_gap_analysis_artifact()
    print("paper aligned comparison gap analysis written")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())


__all__ = [
    "build_paper_aligned_comparison_gap_analysis_artifact",
    "get_paper_aligned_comparison_gap_analysis_policy",
    "validate_paper_aligned_comparison_gap_analysis_artifact",
    "write_paper_aligned_comparison_gap_analysis_artifact",
]
