"""B127PSXPC controlled probe-reference capture for gated integration."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Final


_PROBE_COMMIT: Final[str] = "2694b35f1c35bbba4150b1bdc1e60f8e57aaca2e"
_PROBE_SCRIPT: Final[str] = "scripts/probe/weighted_bce_mlp_head_8case_probe.py"
_PROBE_OBJECT_REF: Final[str] = f"{_PROBE_COMMIT}:{_PROBE_SCRIPT}"
_PRE_INVENTORY: Final[int] = 96
_POST_INVENTORY: Final[int] = 99
_RECORD_COUNT: Final[int] = 8

_B125_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json",
    "artifacts/tables/followup_retry_unavailable_probe_path_comparison_table.csv",
    "artifacts/reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md",
)
_B123_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl",
    "artifacts/per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json",
    "artifacts/tables/followup_retry_after_source_repair_availability_table.csv",
    "artifacts/reports/followup_retry_after_source_repair_report.md",
)
_PROBE_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/performance/weighted_bce_mlp_head_8case_probe_summary.json",
    "artifacts/performance/weighted_bce_mlp_head_8case_probe_metrics.csv",
    "artifacts/performance/weighted_bce_mlp_head_8case_probe_best_by_case.csv",
    "artifacts/performance/weighted_bce_mlp_head_8case_probe_confusion_table.csv",
)
_GENERATED_ARTIFACTS: Final[tuple[str, ...]] = (
    "artifacts/per_sample_diagnostics/probe_reference_capture_for_gated_integration.json",
    "artifacts/tables/probe_reference_capture_for_gated_integration_table.csv",
    "artifacts/reports/probe_reference_capture_for_gated_integration_report.md",
)
_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "reference_component",
    "probe_reference_available",
    "gated_gap_hypothesis",
    "captured_structural_observation",
    "integration_relevance",
    "proposed_next_gate",
    "pipeline_correctness_only",
    "no_claim_boundary",
)
_COMPONENTS: Final[tuple[str, ...]] = (
    "target_label_construction_path",
    "input_feature_construction_path",
    "mlp_head_or_weighted_bce_training_boundary",
    "score_logit_probability_path",
    "threshold_prediction_path",
    "confusion_table_path",
    "artifact_writer_path",
    "branch_lineage_availability_status",
)
_APPROVED_GATES: Final[tuple[str, ...]] = (
    "target_gt_obs_extraction_repair_approval",
    "score_prediction_materialization_repair_approval",
    "branch_reconciliation_or_probe_reference_capture_approval",
    "bounded_mlp_head_training_integration_approval",
    "probe_to_gated_inference_only_integration_repair_approval",
    "further_unavailable_diagnosis_required",
)
_RECOMMENDED_GATES: Final[list[str]] = [
    "branch_reconciliation_or_probe_reference_capture_approval",
    "target_gt_obs_extraction_repair_approval",
    "score_prediction_materialization_repair_approval",
    "bounded_mlp_head_training_integration_approval",
]
_CLOSED_CLAIMS: Final[dict[str, bool]] = {
    "no_repository_performance_claim": True,
    "no_model_vs_baseline_better_worse_claim": True,
    "no_model_accuracy_claim": True,
    "no_checkpoint_performance_claim": True,
    "no_statistical_significance_claim": True,
    "no_paper_comparison_claim": True,
    "no_paper_reproduction_claim": True,
    "no_speedup_latency_throughput_claim": True,
    "no_lower_higher_ler_claim": True,
    "no_threshold_optimization_success_claim": True,
    "no_production_threshold_selection_claim": True,
    "no_raw_tensor_export_claim": True,
    "no_decoder_failure_claim_from_unavailable_state": True,
}
_FORBIDDEN_CLAIM_PHRASES: Final[tuple[str, ...]] = (
    "probe proves performance",
    "probe proves decoder quality",
    "B123 succeeded because probe succeeded",
    "model outperforms baseline",
    "baseline outperforms model",
    "latency advantage",
    "throughput advantage",
    "benchmark superiority",
    "paper comparison succeeded",
    "paper reproduction succeeded",
    "reproduces paper",
    "matches paper",
    "performance improved",
    "performance regressed",
    "threshold optimization succeeded",
    "optimal threshold selected",
    "production threshold selected",
)
_REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "## Scope",
    "## Approval boundary",
    "## B125 diagnosis input",
    "## B123 retry context",
    "## Probe reference context",
    "## Probe reference availability",
    "## Captured probe path summary",
    "## Probe-to-gated integration requirements",
    "## Recommended next gates",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
)


@dataclass(frozen=True)
class ProbeSourceInspection:
    """Structural, source-content-free probe reference inspection."""

    working_tree_script_present: bool
    git_object_available: bool
    inspected_reference_kind: str
    observed_structural_markers: tuple[str, ...]
    absence_reasons: tuple[str, ...]


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for p in (_root() / "artifacts").rglob("*") if p.is_file())


def _read_json(path: str) -> dict:
    return json.loads((_root() / path).read_text(encoding="utf-8"))


def _require_files(paths: tuple[str, ...]) -> None:
    for path in paths:
        if not (_root() / path).is_file():
            raise FileNotFoundError(f"required approved input missing: {path}")


def _assert_generated_absent() -> None:
    for path in _GENERATED_ARTIFACTS:
        if (_root() / path).exists():
            raise FileExistsError(f"B127PSXPC artifact already exists: {path}")


def get_controlled_probe_reference_capture_policy() -> dict:
    return {
        "schema_version": "controlled_probe_reference_capture_for_gated_integration_v0",
        "artifact_policy": "controlled_b127psxpc_probe_reference_capture_for_gated_integration",
        "source_approval_policy": "controlled_b126psxga_probe_reference_capture_approval_gate",
        "selected_next_gate": "branch_reconciliation_or_probe_reference_capture_approval",
        "source_diagnosis_policy": "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
        "source_diagnosis_audit": "Audit-101PSXDI-R1",
        "source_diagnosis_commit": "273d3d710cfa400cfbb7ccf7d8c7382ad330e1aa",
        "source_retry_policy": "controlled_b123psxri_followup_retry_after_source_repair_execution",
        "source_retry_audit": "Audit-100PSXRI",
        "source_retry_export_record_mode": "per_case_unavailable_records_after_followup_source_repair",
        "source_retry_jsonl_record_count": _RECORD_COUNT,
        "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
        "probe_context_commit": _PROBE_COMMIT,
        "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
        "repository_internal_only": True,
        "result_language_scope": "descriptive_only_no_claim",
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
    }


def validate_probe_reference_capture_approval() -> dict:
    from cascade_decoding.evaluation.probe_reference_capture_for_gated_integration_approval import (
        get_probe_reference_capture_for_gated_integration_approval_metadata,
        validate_probe_reference_capture_for_gated_integration_approval_metadata,
    )

    metadata = get_probe_reference_capture_for_gated_integration_approval_metadata()
    validate_probe_reference_capture_for_gated_integration_approval_metadata(metadata)
    policy = get_controlled_probe_reference_capture_policy()
    expected = {
        "approval_policy": policy["source_approval_policy"],
        "future_execution_policy": policy["artifact_policy"],
        "selected_next_gate": policy["selected_next_gate"],
        "source_diagnosis_policy": policy["source_diagnosis_policy"],
        "source_diagnosis_audit": policy["source_diagnosis_audit"],
        "source_diagnosis_commit": policy["source_diagnosis_commit"],
        "source_retry_policy": policy["source_retry_policy"],
        "source_retry_audit": policy["source_retry_audit"],
        "source_retry_export_record_mode": policy["source_retry_export_record_mode"],
        "source_retry_jsonl_record_count": policy["source_retry_jsonl_record_count"],
        "probe_context_policy": policy["probe_context_policy"],
        "probe_context_interpretation": policy["probe_context_interpretation"],
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"B126PSXGA approval mismatch: {key}")
    if metadata.get("future_generated_artifact_paths") != list(_GENERATED_ARTIFACTS):
        raise ValueError("B126PSXGA generated artifact path approval mismatch")
    return metadata


def load_and_validate_b125_diagnosis_artifacts() -> dict:
    _require_files(_B125_ARTIFACTS)
    diagnosis = _read_json(_B125_ARTIFACTS[0])
    policy = get_controlled_probe_reference_capture_policy()
    expected = {
        "artifact_policy": policy["source_diagnosis_policy"],
        "source_retry_policy": policy["source_retry_policy"],
        "source_retry_export_record_mode": policy["source_retry_export_record_mode"],
        "source_retry_jsonl_record_count": policy["source_retry_jsonl_record_count"],
        "probe_context_policy": policy["probe_context_policy"],
        "probe_context_interpretation": policy["probe_context_interpretation"],
        "repository_internal_only": True,
        "result_language_scope": "descriptive_only_no_claim",
        "pipeline_correctness_only": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
    }
    for key, value in expected.items():
        if diagnosis.get(key) != value:
            raise ValueError(f"B125 diagnosis mismatch: {key}")
    analysis = diagnosis.get("b123_unavailable_record_analysis")
    if not isinstance(analysis, list) or len(analysis) != _RECORD_COUNT:
        raise ValueError("B125 unavailable record analysis count mismatch")
    return {"diagnosis": diagnosis}


def load_and_validate_b123_retry_artifacts() -> dict:
    _require_files(_B123_ARTIFACTS)
    records = []
    with (_root() / _B123_ARTIFACTS[0]).open(encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if stripped:
                records.append(json.loads(stripped))
    if len(records) != _RECORD_COUNT:
        raise ValueError("B123 retry JSONL record count mismatch")
    summary = _read_json(_B123_ARTIFACTS[1])
    if summary.get("export_record_mode") != "per_case_unavailable_records_after_followup_source_repair":
        raise ValueError("B123 retry export mode mismatch")
    return {"records": records, "summary": summary}


def inspect_probe_reference_availability() -> dict:
    root = _root()
    probe_artifacts = [path for path in _PROBE_ARTIFACTS if (root / path).is_file()]
    source = capture_probe_source_reference()
    probe_artifact_absence_reason = None
    if not probe_artifacts:
        probe_artifact_absence_reason = "approved_probe_reference_artifacts_absent_on_current_gated_head"
    return {
        "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
        "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
        "probe_script_working_tree_available": source["working_tree_script_present"],
        "probe_git_object_available": source["git_object_available"],
        "probe_non_plot_artifacts_available": bool(probe_artifacts),
        "approved_probe_reference_inputs": probe_artifacts,
        "approved_probe_reference_inputs_absence_reason": probe_artifact_absence_reason,
        "approved_probe_source_inputs": source["approved_probe_source_inputs"],
        "approved_probe_source_inputs_absence_reason": source["approved_probe_source_inputs_absence_reason"],
        "inspected_reference_kind": source["inspected_reference_kind"],
        "observed_structural_markers": source["observed_structural_markers"],
    }


def capture_probe_source_reference() -> dict:
    root = _root()
    working_tree_path = root / _PROBE_SCRIPT
    working_tree_present = working_tree_path.is_file()
    source_text = ""
    inspected_kind = "none_available"
    git_object_available = False
    absence_reasons = []

    if working_tree_present:
        source_text = working_tree_path.read_text(encoding="utf-8")
        inspected_kind = "working_tree_probe_script"
    else:
        absence_reasons.append("probe_script_absent_from_current_gated_head")
        import subprocess

        check = subprocess.run(
            ["git", "cat-file", "-e", _PROBE_OBJECT_REF],
            cwd=root,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        git_object_available = check.returncode == 0
        if git_object_available:
            show = subprocess.run(
                ["git", "show", _PROBE_OBJECT_REF],
                cwd=root,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                check=False,
            )
            if show.returncode != 0:
                raise ValueError("approved probe git object read failed")
            source_text = show.stdout
            inspected_kind = "exact_git_object_probe_script"
        else:
            absence_reasons.append("approved_probe_git_object_unavailable_locally")

    markers = []
    lowered = source_text.lower()
    for marker, needles in (
        ("target_label_construction_path", ("target", "label")),
        ("input_feature_construction_path", ("feature", "input")),
        ("mlp_head_or_weighted_bce_training_boundary", ("weighted", "bce", "train")),
        ("score_logit_probability_path", ("score", "logit", "prob")),
        ("threshold_prediction_path", ("threshold", "pred")),
        ("confusion_table_path", ("confusion",)),
        ("artifact_writer_path", ("artifact", "write", "csv", "json")),
    ):
        if source_text and any(needle in lowered for needle in needles):
            markers.append(marker)
    if source_text:
        markers.append("branch_lineage_availability_status")

    approved_inputs = []
    if working_tree_present:
        approved_inputs.append(_PROBE_SCRIPT)
    elif git_object_available:
        approved_inputs.append(_PROBE_OBJECT_REF)
    absence_reason = None if approved_inputs else "_and_".join(absence_reasons)
    return {
        "working_tree_script_present": working_tree_present,
        "git_object_available": git_object_available,
        "approved_probe_source_inputs": approved_inputs,
        "approved_probe_source_inputs_absence_reason": absence_reason,
        "inspected_reference_kind": inspected_kind,
        "observed_structural_markers": markers,
    }


def build_captured_probe_path_summary() -> dict:
    availability = inspect_probe_reference_availability()
    source_available = bool(availability["approved_probe_source_inputs"])
    marker_set = set(availability["observed_structural_markers"])
    rows = []
    for component in _COMPONENTS:
        marker_seen = component in marker_set
        if source_available and marker_seen:
            observation = "approved_probe_reference_contains_static_structural_marker"
            relevance = "candidate_structure_for_future_gated_integration_planning_only"
        elif source_available:
            observation = "approved_probe_reference_available_but_component_marker_not_confirmed"
            relevance = "requires_followup_static_mapping_before_integration"
        else:
            observation = "probe_reference_source_unavailable_on_current_gated_head"
            relevance = "requires_branch_reconciliation_or_manual_reference_capture"
        gate = _gate_for_component(component, source_available, marker_seen)
        rows.append(
            {
                "reference_component": component,
                "probe_reference_available": source_available,
                "gated_gap_hypothesis": _hypothesis_for_component(component),
                "captured_structural_observation": observation,
                "integration_relevance": relevance,
                "proposed_next_gate": gate,
                "pipeline_correctness_only": True,
                "no_claim_boundary": "structural_reference_only_no_performance_claim",
            }
        )
    return {"components": rows}


def _hypothesis_for_component(component: str) -> str:
    mapping = {
        "target_label_construction_path": "H001 target_gt_obs_extraction",
        "input_feature_construction_path": "H001 target_gt_obs_extraction",
        "mlp_head_or_weighted_bce_training_boundary": "H004 training_vs_inference_boundary",
        "score_logit_probability_path": "H002 model_score_materialization",
        "threshold_prediction_path": "H002 model_score_materialization",
        "confusion_table_path": "H002 model_score_materialization",
        "artifact_writer_path": "H003 branch_or_lineage_reconciliation",
        "branch_lineage_availability_status": "H003 branch_or_lineage_reconciliation",
    }
    return mapping[component]


def _gate_for_component(component: str, source_available: bool, marker_seen: bool) -> str:
    if not source_available:
        return "branch_reconciliation_or_probe_reference_capture_approval"
    if component == "mlp_head_or_weighted_bce_training_boundary":
        return "bounded_mlp_head_training_integration_approval"
    if component in {"score_logit_probability_path", "threshold_prediction_path", "confusion_table_path"}:
        return "score_prediction_materialization_repair_approval"
    if component in {"target_label_construction_path", "input_feature_construction_path"}:
        return "target_gt_obs_extraction_repair_approval"
    if marker_seen:
        return "probe_to_gated_inference_only_integration_repair_approval"
    return "further_unavailable_diagnosis_required"


def build_gated_integration_gap_context() -> dict:
    b125 = load_and_validate_b125_diagnosis_artifacts()["diagnosis"]
    return {
        "b123_retry_mode": "per_case_unavailable_records_after_followup_source_repair",
        "b123_retry_record_count": _RECORD_COUNT,
        "b123_materialized_per_sample_records_available": False,
        "b125_gap_hypotheses": [
            "H001 target_gt_obs_extraction",
            "H002 model_score_materialization",
            "H003 branch_or_lineage_reconciliation",
            "H004 training_vs_inference_boundary",
        ],
        "b125_recommended_next_gates": b125.get("recommended_next_gates", []),
        "unavailable_state_is_not_decoder_failure": True,
        "pipeline_correctness_only": True,
    }


def build_probe_to_gated_integration_requirements() -> dict:
    return {
        "target_label_path_requires": "separate_target_gt_obs_extraction_repair_approval",
        "score_path_requires": "separate_score_prediction_materialization_repair_approval",
        "training_boundary_requires": "separate_bounded_mlp_head_training_integration_approval_if_training_path_is_selected",
        "branch_lineage_requires": "branch_reconciliation_or_manual_reference_capture_before_source_level_integration",
        "no_immediate_execution_without_separate_approval": True,
        "no_probe_results_as_gated_success_evidence": True,
    }


def build_recommended_next_gates() -> list[str]:
    return list(_RECOMMENDED_GATES)


def build_probe_reference_capture_artifact() -> dict:
    validate_probe_reference_capture_approval()
    load_and_validate_b125_diagnosis_artifacts()
    load_and_validate_b123_retry_artifacts()
    policy = get_controlled_probe_reference_capture_policy()
    availability = inspect_probe_reference_availability()
    summary = build_captured_probe_path_summary()
    artifact = {
        **policy,
        "approved_diagnosis_inputs": list(_B125_ARTIFACTS),
        "approved_retry_inputs": list(_B123_ARTIFACTS),
        "approved_probe_reference_inputs": availability["approved_probe_reference_inputs"],
        "approved_probe_reference_inputs_absence_reason": availability["approved_probe_reference_inputs_absence_reason"],
        "approved_probe_source_inputs": availability["approved_probe_source_inputs"],
        "approved_probe_source_inputs_absence_reason": availability["approved_probe_source_inputs_absence_reason"],
        "probe_reference_availability": availability,
        "captured_probe_path_summary": summary,
        "gated_integration_gap_context": build_gated_integration_gap_context(),
        "probe_to_gated_integration_requirements": build_probe_to_gated_integration_requirements(),
        "recommended_next_gates": build_recommended_next_gates(),
        "generated_artifact_paths": list(_GENERATED_ARTIFACTS),
        "closed_claims": dict(_CLOSED_CLAIMS),
    }
    validate_probe_reference_capture_artifact(artifact)
    return artifact


def validate_probe_reference_capture_artifact(artifact: dict) -> None:
    if not isinstance(artifact, dict):
        raise ValueError("artifact must be a dict")
    policy = get_controlled_probe_reference_capture_policy()
    for key, expected in policy.items():
        if artifact.get(key) != expected:
            raise ValueError(f"artifact policy mismatch: {key}")
    if artifact.get("approved_diagnosis_inputs") != list(_B125_ARTIFACTS):
        raise ValueError("approved diagnosis inputs mismatch")
    if artifact.get("approved_retry_inputs") != list(_B123_ARTIFACTS):
        raise ValueError("approved retry inputs mismatch")
    if not artifact.get("approved_probe_reference_inputs") and not artifact.get("approved_probe_reference_inputs_absence_reason"):
        raise ValueError("missing probe reference absence reason")
    if not artifact.get("approved_probe_source_inputs") and not artifact.get("approved_probe_source_inputs_absence_reason"):
        raise ValueError("missing probe source absence reason")
    rows = artifact.get("captured_probe_path_summary", {}).get("components")
    if not isinstance(rows, list) or len(rows) != len(_COMPONENTS):
        raise ValueError("captured probe path summary malformed")
    components = [row.get("reference_component") for row in rows]
    if components != list(_COMPONENTS):
        raise ValueError("captured probe path component order mismatch")
    for row in rows:
        for column in _TABLE_COLUMNS:
            if column not in row:
                raise ValueError(f"captured row missing column: {column}")
        if row["proposed_next_gate"] not in _APPROVED_GATES:
            raise ValueError("unapproved proposed next gate")
        if row["pipeline_correctness_only"] is not True:
            raise ValueError("pipeline correctness boundary mismatch")
    if not artifact.get("recommended_next_gates"):
        raise ValueError("recommended next gates must be non-empty")
    for gate in artifact["recommended_next_gates"]:
        if gate not in _APPROVED_GATES:
            raise ValueError("recommended next gate not approved")
    if artifact.get("generated_artifact_paths") != list(_GENERATED_ARTIFACTS):
        raise ValueError("generated artifact paths mismatch")
    for claim, closed in _CLOSED_CLAIMS.items():
        if artifact.get("closed_claims", {}).get(claim) is not closed:
            raise ValueError(f"closed claim guard mismatch: {claim}")
    _assert_no_forbidden_claim_language(json.dumps(artifact, sort_keys=True))


def build_probe_reference_capture_table(artifact: dict) -> str:
    validate_probe_reference_capture_artifact(artifact)
    lines = [",".join(_TABLE_COLUMNS)]
    for row in artifact["captured_probe_path_summary"]["components"]:
        values = []
        for column in _TABLE_COLUMNS:
            value = row[column]
            if isinstance(value, bool):
                value = "true" if value else "false"
            values.append(str(value))
        lines.append(",".join(values))
    return "\n".join(lines) + "\n"


def validate_probe_reference_capture_table(text: str) -> None:
    rows = list(csv.DictReader(text.splitlines()))
    if not rows:
        raise ValueError("table must have rows")
    if list(rows[0].keys()) != list(_TABLE_COLUMNS):
        raise ValueError("table columns mismatch")
    if [row["reference_component"] for row in rows] != list(_COMPONENTS):
        raise ValueError("table reference components mismatch")
    for row in rows:
        if row["proposed_next_gate"] not in _APPROVED_GATES:
            raise ValueError("table proposed next gate not approved")
        if row["pipeline_correctness_only"] != "true":
            raise ValueError("table pipeline correctness mismatch")
    forbidden_columns = {
        "accuracy",
        "precision",
        "recall",
        "f1",
        "failure_fraction",
        "logical_error_rate",
        "ler",
        "speed",
        "latency",
        "throughput",
        "best_threshold_as_production",
        "model_better_than_baseline",
        "model_worse_than_baseline",
    }
    if forbidden_columns & set(rows[0].keys()):
        raise ValueError("forbidden performance columns present")
    _assert_no_forbidden_claim_language(text)


def build_probe_reference_capture_report(artifact: dict) -> str:
    validate_probe_reference_capture_artifact(artifact)
    availability = artifact["probe_reference_availability"]
    rows = artifact["captured_probe_path_summary"]["components"]
    lines = [
        "# Controlled probe reference capture for gated integration report",
        "",
        "## Scope",
        "Repository-internal descriptive-only/no-claim scope.",
        "This report captures a reference-only probe path for gated integration planning.",
        "No performance, model accuracy, checkpoint performance, lower/higher LER, model-vs-baseline better/worse, statistical significance, speedup, threshold optimization, or production threshold claim is established.",
        "",
        "## Approval boundary",
        "B126PSXGA approval is the controlling input.",
        "B127PSXPC generated only the approved reference-capture artifacts.",
        "No immediate integration repair, training integration, or execution gate is opened by this report.",
        "",
        "## B125 diagnosis input",
        "B125PSXDI diagnosis artifacts are the diagnosis input.",
        "B125 identified target_gt_obs_extraction, model_score_materialization, branch_or_lineage_reconciliation, and training_vs_inference_boundary gaps.",
        "",
        "## B123 retry context",
        "B123 stayed in per-case unavailable mode.",
        "B123 did not produce materialized per-sample records.",
        "Unavailable state is not decoder failure.",
        "",
        "## Probe reference context",
        "Probe context is reference-only and separate from gated pipeline success.",
        "Probe results are not repository performance evidence, model accuracy evidence, checkpoint performance evidence, paper comparison, or production threshold evidence.",
        "",
        "## Probe reference availability",
        f"Working-tree probe script available: {_bool_word(availability['probe_script_working_tree_available'])}.",
        f"Exact probe git object available: {_bool_word(availability['probe_git_object_available'])}.",
        f"Non-plot probe artifacts available: {_bool_word(availability['probe_non_plot_artifacts_available'])}.",
        "Absent probe references are recorded as structural availability constraints, not as model quality evidence.",
        "",
        "## Captured probe path summary",
    ]
    for row in rows:
        lines.extend(
            [
                f"Component: {row['reference_component']}.",
                f"Observation: {row['captured_structural_observation']}.",
                f"Integration relevance: {row['integration_relevance']}.",
                f"Proposed next gate: {row['proposed_next_gate']}.",
            ]
        )
    lines.extend(
        [
            "",
            "## Probe-to-gated integration requirements",
            "Target label path requires a separately approved target_gt_obs_extraction repair gate.",
            "Score and prediction materialization require a separately approved materialization repair gate.",
            "A weighted BCE MLP-head training boundary requires a separately approved bounded training integration gate if that route is selected.",
            "Branch lineage or probe reference capture must be resolved before source-level integration.",
            "",
            "## Recommended next gates",
        ]
    )
    for gate in artifact["recommended_next_gates"]:
        lines.append(f"Recommended gate: {gate}.")
    lines.extend(
        [
            "",
            "## What remains closed",
            "No probe execution was run.",
            "No B123 rerun was run.",
            "No retry/export/materialization was run.",
            "No model inference was run.",
            "No checkpoint was loaded or deserialized.",
            "No Stim/PyMatching/torch execution was run.",
            "No training/retraining was run.",
            "No threshold sweep, calibration, evaluation, timing, or d=7 was run.",
            "No paper comparison was opened.",
            "Next step must be a separately approved integration repair or bounded training integration gate.",
            "",
            "## Required next audit",
            "Audit-103PSXPC is required next audit after B127PSXPC.",
            "",
            "## Closed claims",
        ]
    )
    for claim in _CLOSED_CLAIMS:
        lines.append(f"{claim}: true.")
    report = "\n".join(lines) + "\n"
    validate_probe_reference_capture_report(report)
    return report


def _bool_word(value: bool) -> str:
    return "true" if value else "false"


def validate_probe_reference_capture_report(text: str) -> None:
    if not text.startswith("# Controlled probe reference capture for gated integration report\n"):
        raise ValueError("report title mismatch")
    for section in _REPORT_SECTIONS:
        if section not in text:
            raise ValueError(f"report missing section: {section}")
    required_phrases = (
        "Repository-internal descriptive-only/no-claim scope.",
        "B126PSXGA approval is the controlling input.",
        "B125PSXDI diagnosis artifacts are the diagnosis input.",
        "B123 stayed in per-case unavailable mode.",
        "Probe context is reference-only and separate from gated pipeline success.",
        "No probe execution was run.",
        "No B123 rerun was run.",
        "No retry/export/materialization was run.",
        "No model inference was run.",
        "No checkpoint was loaded or deserialized.",
        "No Stim/PyMatching/torch execution was run.",
        "No training/retraining was run.",
        "No threshold sweep, calibration, evaluation, timing, or d=7 was run.",
        "No paper comparison was opened.",
        "Next step must be a separately approved integration repair or bounded training integration gate.",
        "Audit-103PSXPC is required next audit after B127PSXPC.",
    )
    for phrase in required_phrases:
        if phrase not in text:
            raise ValueError(f"report missing required phrase: {phrase}")
    _assert_no_forbidden_claim_language(text)


def write_probe_reference_capture_artifacts() -> dict:
    if _artifact_count() != _PRE_INVENTORY:
        raise ValueError("B127PSXPC requires pre-generation artifact inventory 96")
    _assert_generated_absent()
    artifact = build_probe_reference_capture_artifact()
    table = build_probe_reference_capture_table(artifact)
    report = build_probe_reference_capture_report(artifact)
    root = _root()
    (root / _GENERATED_ARTIFACTS[0]).write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / _GENERATED_ARTIFACTS[1]).write_text(table, encoding="utf-8")
    (root / _GENERATED_ARTIFACTS[2]).write_text(report, encoding="utf-8")
    validate_probe_reference_capture_generated_files()
    return {"generated_artifact_paths": list(_GENERATED_ARTIFACTS)}


def validate_probe_reference_capture_generated_files() -> None:
    root = _root()
    for path in _GENERATED_ARTIFACTS:
        if not (root / path).is_file():
            raise FileNotFoundError(f"generated artifact missing: {path}")
    artifact = json.loads((root / _GENERATED_ARTIFACTS[0]).read_text(encoding="utf-8"))
    validate_probe_reference_capture_artifact(artifact)
    validate_probe_reference_capture_table((root / _GENERATED_ARTIFACTS[1]).read_text(encoding="utf-8"))
    validate_probe_reference_capture_report((root / _GENERATED_ARTIFACTS[2]).read_text(encoding="utf-8"))
    if _artifact_count() != _POST_INVENTORY:
        raise ValueError("B127PSXPC expected post-generation artifact inventory 99")


def _assert_no_forbidden_claim_language(text: str) -> None:
    lowered = text.lower()
    for phrase in _FORBIDDEN_CLAIM_PHRASES:
        if phrase.lower() in lowered:
            raise ValueError(f"forbidden claim language present: {phrase}")


def main() -> int:
    write_probe_reference_capture_artifacts()
    print("controlled probe reference capture for gated integration written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
