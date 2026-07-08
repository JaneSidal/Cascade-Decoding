"""B125PSXDI controlled follow-up retry unavailable diagnosis with probe path comparison."""

from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path
from typing import Final

# ── paths ──────────────────────────────────────────────────────────────────────

def _root() -> Path:
    return Path(__file__).resolve().parents[3]

def _artifacts() -> Path:
    return _root() / "artifacts"

_PRE_INVENTORY: Final[int] = 93
_POST_INVENTORY: Final[int] = 96
_EXPECTED_RECORD_COUNT: Final[int] = 8

_B123_JSONL = "per_sample_diagnostics/controlled_followup_retry_after_source_repair_records.jsonl"
_B123_SUMMARY = "per_sample_diagnostics/controlled_followup_retry_after_source_repair_summary.json"
_B123_TABLE = "tables/followup_retry_after_source_repair_availability_table.csv"
_B123_REPORT = "reports/followup_retry_after_source_repair_report.md"
_B121_DIAG = "per_sample_diagnostics/controlled_followup_source_repair_after_unavailable_diagnosis.json"
_B121_REPORT = "reports/followup_source_repair_after_unavailable_diagnosis_report.md"
_B119_DIAG = "per_sample_diagnostics/controlled_post_repair_per_sample_export_unavailable_diagnosis.json"
_B119_TABLE = "tables/post_repair_per_sample_export_unavailable_reason_table.csv"
_B119_REPORT = "reports/post_repair_per_sample_export_unavailable_diagnosis_report.md"
_B125_DIAG = "per_sample_diagnostics/controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison.json"
_B125_TABLE = "tables/followup_retry_unavailable_probe_path_comparison_table.csv"
_B125_REPORT = "reports/followup_retry_unavailable_diagnosis_with_probe_path_comparison_report.md"
_PROBE_SUMMARY = "performance/weighted_bce_mlp_head_8case_probe_summary.json"
_PROBE_METRICS = "performance/weighted_bce_mlp_head_8case_probe_metrics.csv"
_PROBE_BEST = "performance/weighted_bce_mlp_head_8case_probe_best_by_case.csv"
_PROBE_CONFUSION = "performance/weighted_bce_mlp_head_8case_probe_confusion_table.csv"
_MAIN_CHECKPOINT = "checkpoints/checkpoint_bounded_controlled_training.pt"
_DEBUG_CHECKPOINT = "checkpoints/checkpoint_bounded_retraining_debug.pt"
_PROBE_SCRIPT = "scripts/probe/weighted_bce_mlp_head_8case_probe.py"

_TABLE_COLUMNS: Final[tuple[str, ...]] = (
    "case_id", "b123_export_record_mode",
    "b123_target_available", "b123_model_score_available",
    "b123_prediction_available", "b123_baseline_context_available",
    "b123_unavailable_reason_count",
    "probe_reference_available",
    "probe_target_path_observed", "probe_score_path_observed",
    "probe_prediction_path_observed", "probe_training_included",
    "gated_training_allowed", "likely_blocking_stage",
    "proposed_next_gate", "pipeline_correctness_only", "weak_checkpoint_context",
)

_REASON_TO_STAGE: Final[dict] = {
    "target_gt_obs_materialization_not_safely_completed_after_followup_repair": "target_gt_obs_extraction",
    "model_score_materialization_not_safely_completed_after_followup_repair": "model_score_materialization",
    "prediction_materialization_not_safely_completed_after_followup_repair": "prediction_materialization",
    "same_sample_baseline_context_not_safely_completed_after_followup_repair": "same_sample_alignment",
}

_REASON_TO_CATEGORY: Final[dict] = {
    "target_gt_obs_materialization_not_safely_completed_after_followup_repair": "target_gt_obs_extraction_not_safely_completed",
    "model_score_materialization_not_safely_completed_after_followup_repair": "model_score_materialization_not_safely_completed",
    "prediction_materialization_not_safely_completed_after_followup_repair": "prediction_materialization_not_safely_completed",
    "same_sample_baseline_context_not_safely_completed_after_followup_repair": "same_sample_alignment_not_safely_completed",
}

_STAGE_PRIORITY: Final[tuple[str, ...]] = (
    "target_gt_obs_extraction", "checkpoint_model_binding", "runtime_adapter_binding",
    "model_score_materialization", "prediction_materialization", "same_sample_alignment",
    "record_writer_schema", "training_vs_inference_boundary",
    "branch_or_lineage_reconciliation", "probe_reference_availability",
    "unknown_requires_further_diagnosis",
)

_ALLOWED_GATES: Final[frozenset] = frozenset({
    "probe_to_gated_inference_only_integration_repair_approval",
    "bounded_mlp_head_training_integration_approval",
    "checkpoint_model_binding_repair_approval",
    "target_gt_obs_extraction_repair_approval",
    "score_prediction_materialization_repair_approval",
    "branch_reconciliation_or_probe_reference_capture_approval",
    "further_unavailable_diagnosis_required",
})

# ── inventory guards ───────────────────────────────────────────────────────────

def _artifact_count() -> int:
    return sum(1 for p in _artifacts().rglob("*") if p.is_file())

def _assert_pre_inventory() -> None:
    count = _artifact_count()
    if count != _PRE_INVENTORY:
        raise ValueError(f"B125PSXDI requires pre-inventory {_PRE_INVENTORY}, found {count}")

def _assert_b125_absent() -> None:
    art = _artifacts()
    for ps in (_B125_DIAG, _B125_TABLE, _B125_REPORT):
        if (art / ps).exists():
            raise FileExistsError(f"B125PSXDI artifact must not exist before generation: {ps}")

def _assert_post_inventory() -> None:
    count = _artifact_count()
    if count != _POST_INVENTORY:
        raise ValueError(f"B125PSXDI expected post-inventory {_POST_INVENTORY}, found {count}")

# ── policy ─────────────────────────────────────────────────────────────────────

def get_controlled_followup_retry_unavailable_diagnosis_policy() -> dict:
    return {
        "task_id": "B125PSXDI",
        "artifact_policy": "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison",
        "source_approval_policy": "controlled_b124psxrd_followup_retry_unavailable_diagnosis_approval_gate",
        "source_retry_policy": "controlled_b123psxri_followup_retry_after_source_repair_execution",
        "source_retry_commit": "67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3",
        "source_retry_audit": "Audit-100PSXRI",
        "source_retry_export_record_mode": "per_case_unavailable_records_after_followup_source_repair",
        "source_retry_jsonl_record_count": _EXPECTED_RECORD_COUNT,
        "source_repair_policy": "controlled_b121psxri_followup_source_repair_implementation",
        "source_repair_audit": "Audit-098PSXRI",
        "source_diagnosis_policy": "controlled_b119psxdi_post_repair_unavailable_diagnosis_execution",
        "source_diagnosis_audit": "Audit-096PSXDI-R2",
        "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
        "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
        "result_language_scope": "descriptive_only_no_claim",
        "repository_internal_only": True,
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
    }

# ── approval validation ────────────────────────────────────────────────────────

def validate_followup_retry_unavailable_diagnosis_approval() -> dict:
    from cascade_decoding.evaluation.followup_retry_unavailable_diagnosis_approval import (
        get_followup_retry_unavailable_diagnosis_approval_metadata,
        validate_followup_retry_unavailable_diagnosis_approval_metadata,
    )
    metadata = get_followup_retry_unavailable_diagnosis_approval_metadata()
    validate_followup_retry_unavailable_diagnosis_approval_metadata(metadata)
    policy = get_controlled_followup_retry_unavailable_diagnosis_policy()
    _required = {
        "approval_policy": "controlled_b124psxrd_followup_retry_unavailable_diagnosis_approval_gate",
        "future_execution_policy": policy["artifact_policy"],
        "source_retry_policy": policy["source_retry_policy"],
        "source_retry_commit": policy["source_retry_commit"],
        "source_retry_audit": policy["source_retry_audit"],
        "source_retry_export_record_mode": policy["source_retry_export_record_mode"],
        "source_retry_jsonl_record_count": policy["source_retry_jsonl_record_count"],
        "source_repair_policy": policy["source_repair_policy"],
        "source_repair_audit": policy["source_repair_audit"],
        "source_diagnosis_policy": policy["source_diagnosis_policy"],
        "source_diagnosis_audit": policy["source_diagnosis_audit"],
        "probe_context_policy": policy["probe_context_policy"],
        "probe_context_interpretation": policy["probe_context_interpretation"],
    }
    for field, expected in _required.items():
        if metadata.get(field) != expected:
            raise ValueError(f"B124 approval metadata mismatch: {field}")
    return metadata

# ── artifact loading ───────────────────────────────────────────────────────────

def load_and_validate_b123_retry_artifacts() -> dict:
    art = _artifacts()
    for ps in (_B123_JSONL, _B123_SUMMARY, _B123_TABLE, _B123_REPORT):
        if not (art / ps).is_file():
            raise FileNotFoundError(f"B123 artifact missing: {ps}")
    records = []
    with (art / _B123_JSONL).open(encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s:
                records.append(json.loads(s))
    if len(records) != _EXPECTED_RECORD_COUNT:
        raise ValueError(f"B123 JSONL must have {_EXPECTED_RECORD_COUNT} records, found {len(records)}")
    summary = json.loads((art / _B123_SUMMARY).read_text(encoding="utf-8"))
    if summary.get("export_record_mode") != "per_case_unavailable_records_after_followup_source_repair":
        raise ValueError("B123 summary export_record_mode mismatch")
    return {"records": records, "summary": summary}

def load_and_validate_b121_repair_artifacts() -> dict:
    art = _artifacts()
    for ps in (_B121_DIAG, _B121_REPORT):
        if not (art / ps).is_file():
            raise FileNotFoundError(f"B121 artifact missing: {ps}")
    return {"diagnosis": json.loads((art / _B121_DIAG).read_text(encoding="utf-8"))}

def load_and_validate_b119_diagnosis_artifacts() -> dict:
    art = _artifacts()
    for ps in (_B119_DIAG, _B119_TABLE, _B119_REPORT):
        if not (art / ps).is_file():
            raise FileNotFoundError(f"B119 artifact missing: {ps}")
    return {"diagnosis": json.loads((art / _B119_DIAG).read_text(encoding="utf-8"))}

# ── probe reference ────────────────────────────────────────────────────────────

def inspect_probe_reference_availability() -> dict:
    art = _artifacts()
    root = _root()
    probe_artifact_paths = [_PROBE_SUMMARY, _PROBE_METRICS, _PROBE_BEST, _PROBE_CONFUSION]
    artifacts_present = [p for p in probe_artifact_paths if (art / p).is_file()]
    probe_script_present = (root / _PROBE_SCRIPT).is_file()
    main_checkpoint_present = (art / _MAIN_CHECKPOINT).is_file()
    debug_checkpoint_present = (art / _DEBUG_CHECKPOINT).is_file()
    probe_reference_available = bool(artifacts_present) and probe_script_present
    parts = []
    if not probe_script_present:
        parts.append("probe_script_absent_from_gated_head_exists_on_diverged_branch_2694b35_only")
    if not artifacts_present:
        parts.append("probe_artifacts_absent_from_working_tree_generated_on_diverged_branch_only")
    absence_reason = "_and_".join(parts) if parts else None
    return {
        "probe_script_present": probe_script_present,
        "probe_artifacts_present": artifacts_present,
        "probe_reference_available": probe_reference_available,
        "probe_absence_reason": absence_reason,
        "main_checkpoint_present": main_checkpoint_present,
        "debug_checkpoint_present": debug_checkpoint_present,
    }

# ── build functions ────────────────────────────────────────────────────────────

def build_probe_success_path_summary() -> dict:
    info = inspect_probe_reference_availability()
    return {
        "probe_context_policy": "weighted_bce_mlp_head_8case_probe_reference_only",
        "probe_context_interpretation": "separate_probe_track_reference_only_not_gated_pipeline_success",
        "probe_commit_short": "2694b35",
        "probe_commit_subject": "chore: add weighted BCE MLP head 8-case robustness probe",
        "probe_script_on_gated_head": info["probe_script_present"],
        "probe_artifacts_on_working_tree": bool(info["probe_artifacts_present"]),
        "probe_reference_available": info["probe_reference_available"],
        "probe_absence_reason": info["probe_absence_reason"],
        "probe_approach": "case_local_weighted_bce_mlp_head_training_with_syndrome_feature_extraction",
        "probe_target_label_approach": "constructed_via_case_local_mlp_head_training_not_via_b123_gt_obs_extraction",
        "probe_score_approach": "mlp_head_forward_pass_with_binary_cross_entropy_loss",
        "probe_prediction_approach": "threshold_based_classification_from_mlp_head_score",
        "probe_training_required": True,
        "gated_pipeline_training_allowed": False,
        "gated_pipeline_mode": "inference_only_against_approved_bounded_checkpoint",
        "structural_comparison_scope": "source_and_approval_path_structure_only_no_performance_claim",
    }

def build_b123_unavailable_record_analysis() -> list:
    b123 = load_and_validate_b123_retry_artifacts()
    info = inspect_probe_reference_availability()
    result = []
    for rec in b123["records"]:
        reasons = rec.get("unavailable_field_reasons", [])
        reason_codes = [r["reason_code"] for r in reasons if isinstance(r, dict) and "reason_code" in r]
        categories = list(dict.fromkeys(
            _REASON_TO_CATEGORY.get(rc, "unknown_reason_category") for rc in reason_codes
        ))
        stages_hit = [s for s in _STAGE_PRIORITY if any(_REASON_TO_STAGE.get(rc) == s for rc in reason_codes)]
        likely_stage = stages_hit[0] if stages_hit else "unknown_requires_further_diagnosis"
        probe_relevance = (
            "probe_reference_absent_from_gated_head_structural_comparison_limited_to_approval_metadata"
            if not info["probe_reference_available"]
            else "probe_reference_available_structural_path_comparison_performed"
        )
        result.append({
            "case_id": rec["case_id"],
            "export_record_mode": rec["export_record_mode"],
            "attempted_after_followup_source_repair": rec["attempted_after_followup_source_repair"],
            "model_score_available": rec["model_score_available"],
            "target_available": rec["target_available"],
            "prediction_available": rec["prediction_available"],
            "baseline_context_available": rec["baseline_context_available"],
            "unavailable_field_reasons": rec["unavailable_field_reasons"],
            "unavailable_reason_categories": categories,
            "likely_blocking_stage": likely_stage,
            "probe_path_comparison_relevance": probe_relevance,
            "next_debug_recommendation": rec.get("next_debug_recommendation", "further_diagnosis_required"),
            "claim_boundary": "structural_diagnosis_only_unavailable_state_is_not_decoder_failure_no_performance_claim",
        })
    return result

def build_probe_to_gated_path_comparison() -> dict:
    info = inspect_probe_reference_availability()
    return {
        "comparison_scope": "structural_source_and_path_only_no_performance_claim",
        "probe_reference_available": info["probe_reference_available"],
        "probe_absence_reason": info["probe_absence_reason"],
        "target_label_path": {
            "probe_approach": "case_local_mlp_head_training_constructs_labels_not_gt_obs_extraction",
            "b123_approach": "fixed_seed_same_sample_gt_obs_extraction_via_gated_runtime_not_safely_completed",
            "structural_gap": "probe_bypasses_gt_obs_extraction_b123_requires_safe_gt_obs_extraction_approval",
            "integration_interpretation": "direct_reuse_not_possible_without_target_gt_obs_extraction_repair_approval",
        },
        "score_path": {
            "probe_approach": "case_local_mlp_head_forward_pass_after_training",
            "b123_approach": "approved_followup_model_score_materializer_not_safely_available",
            "structural_gap": "probe_requires_training_b123_is_inference_only_materializer_not_safely_available",
            "integration_interpretation": "bounded_checkpoint_present_but_materializer_not_safely_completed_score_prediction_repair_approval_required",
        },
        "prediction_path": {
            "probe_approach": "threshold_classification_from_trained_mlp_head_score",
            "b123_approach": "prediction_blocked_downstream_of_target_and_score_unavailability",
            "structural_gap": "resolving_target_and_score_paths_required_before_prediction_evaluation",
            "integration_interpretation": "prediction_path_unblocked_only_after_upstream_repair_approvals",
        },
        "training_vs_inference": {
            "probe_used_training": True,
            "b123_gated_training_allowed": False,
            "gap": "probe_case_local_mlp_head_training_not_available_in_gated_inference_only_pipeline",
            "integration_path": "bounded_mlp_head_training_integration_approval_required",
        },
        "branch_lineage": {
            "probe_commit": "2694b35",
            "probe_on_gated_head": info["probe_script_present"],
            "gap": "probe_script_and_artifacts_on_diverged_branch_not_present_on_gated_head",
            "integration_path": "branch_reconciliation_or_probe_reference_capture_approval_required",
        },
        "same_sample_alignment": {
            "b123_constraint": "fixed_seed_same_sample_alignment_required_for_baseline_context",
            "probe_constraint": "case_local_alignment_via_training_set_construction_structurally_different",
            "gap": "alignment_protocols_differ_direct_mapping_requires_approval",
        },
        "claim_boundary": "structural_path_comparison_only_no_performance_claim_no_model_accuracy_claim_no_decoder_failure_claim",
    }

def build_integration_gap_hypotheses() -> list:
    return [
        {
            "hypothesis_id": "H001",
            "affected_stage": "target_gt_obs_extraction",
            "b123_evidence": "all_8_cases_failed_fixed_seed_same_sample_target_gt_obs_materialization_after_followup_source_repair",
            "probe_reference_evidence": "probe_on_diverged_branch_constructed_labels_via_case_local_mlp_head_training_bypassing_gt_obs_extraction",
            "integration_interpretation": "b123_gated_target_path_requires_safe_runtime_fixed_seed_generation_not_resolved_by_source_repair_probe_label_construction_incompatible_without_separate_approval",
            "proposed_next_gate": "target_gt_obs_extraction_repair_approval",
            "non_goals": [
                "do_not_rerun_b123",
                "do_not_reuse_probe_labels_directly_as_gt_obs",
                "do_not_claim_probe_accuracy_as_gated_accuracy",
                "do_not_select_thresholds",
            ],
            "claim_boundary": "structural_hypothesis_only_no_performance_claim_no_decoder_failure_claim",
        },
        {
            "hypothesis_id": "H002",
            "affected_stage": "model_score_materialization",
            "b123_evidence": "all_8_cases_failed_approved_followup_model_score_materializer_not_safely_available_despite_bounded_checkpoint_present",
            "probe_reference_evidence": "probe_on_diverged_branch_used_case_local_mlp_head_training_training_not_approved_in_gated_pipeline",
            "integration_interpretation": "bounded_checkpoint_present_but_approved_materializer_binding_not_safely_completed_probe_training_approach_requires_bounded_mlp_head_training_integration_approval",
            "proposed_next_gate": "score_prediction_materialization_repair_approval",
            "non_goals": [
                "do_not_load_checkpoint",
                "do_not_run_inference",
                "do_not_use_probe_scores_as_gated_outputs",
                "do_not_run_probe",
            ],
            "claim_boundary": "structural_hypothesis_only_no_performance_claim_no_model_accuracy_claim",
        },
        {
            "hypothesis_id": "H003",
            "affected_stage": "branch_or_lineage_reconciliation",
            "b123_evidence": "probe_script_and_artifacts_absent_from_current_gated_head_probe_only_on_diverged_branch_2694b35",
            "probe_reference_evidence": "probe_script_absent_probe_performance_artifacts_absent_from_working_tree",
            "integration_interpretation": "probe_exists_only_on_diverged_branch_direct_reuse_not_possible_without_branch_reconciliation_approval_probe_serves_as_read_only_reference_via_approval_metadata_only",
            "proposed_next_gate": "branch_reconciliation_or_probe_reference_capture_approval",
            "non_goals": [
                "do_not_cherry_pick_probe_without_approval",
                "do_not_merge_diverged_branch_without_approval",
                "do_not_run_probe_from_gated_head",
            ],
            "claim_boundary": "structural_path_comparison_only_no_performance_claim",
        },
        {
            "hypothesis_id": "H004",
            "affected_stage": "training_vs_inference_boundary",
            "b123_evidence": "gated_pipeline_is_inference_only_training_not_approved_model_score_materializer_not_safely_available_suggesting_materializer_binding_gap",
            "probe_reference_evidence": "probe_on_diverged_branch_used_case_local_mlp_head_training_per_case_training_incompatible_with_gated_inference_only_path",
            "integration_interpretation": "if_probe_like_mlp_head_training_integrated_bounded_mlp_head_training_integration_approval_gate_required_no_training_without_explicit_approval",
            "proposed_next_gate": "bounded_mlp_head_training_integration_approval",
            "non_goals": [
                "do_not_train",
                "do_not_retrain",
                "do_not_run_probe_training",
                "do_not_select_training_hyperparameters",
            ],
            "claim_boundary": "approval_gate_identification_only_no_performance_claim_no_training_outcome_claim",
        },
    ]

def build_recommended_next_gates() -> list:
    return [
        "target_gt_obs_extraction_repair_approval",
        "score_prediction_materialization_repair_approval",
        "branch_reconciliation_or_probe_reference_capture_approval",
        "bounded_mlp_head_training_integration_approval",
    ]

# ── artifact construction ──────────────────────────────────────────────────────

def build_controlled_followup_retry_unavailable_diagnosis_artifact() -> dict:
    policy = get_controlled_followup_retry_unavailable_diagnosis_policy()
    approval_meta = validate_followup_retry_unavailable_diagnosis_approval()
    load_and_validate_b121_repair_artifacts()
    load_and_validate_b119_diagnosis_artifacts()
    info = inspect_probe_reference_availability()
    record_analysis = build_b123_unavailable_record_analysis()
    probe_summary = build_probe_success_path_summary()
    path_comparison = build_probe_to_gated_path_comparison()
    gap_hypotheses = build_integration_gap_hypotheses()
    next_gates = build_recommended_next_gates()
    b123 = load_and_validate_b123_retry_artifacts()

    approved_probe_reference_inputs: list = []
    approved_probe_source_inputs: list = []

    return {
        "schema_version": "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison_v0",
        "artifact_policy": policy["artifact_policy"],
        "approval_policy": "controlled_b124psxrd_followup_retry_unavailable_diagnosis_approval_gate",
        "future_execution_policy": policy["artifact_policy"],
        "source_approval_policy": policy["source_approval_policy"],
        "source_retry_policy": policy["source_retry_policy"],
        "source_retry_commit": policy["source_retry_commit"],
        "source_retry_audit": policy["source_retry_audit"],
        "source_retry_export_record_mode": policy["source_retry_export_record_mode"],
        "source_retry_jsonl_record_count": policy["source_retry_jsonl_record_count"],
        "source_repair_policy": policy["source_repair_policy"],
        "source_repair_audit": policy["source_repair_audit"],
        "source_diagnosis_policy": policy["source_diagnosis_policy"],
        "source_diagnosis_audit": policy["source_diagnosis_audit"],
        "probe_context_policy": policy["probe_context_policy"],
        "probe_context_interpretation": policy["probe_context_interpretation"],
        "repository_internal_only": True,
        "result_language_scope": "descriptive_only_no_claim",
        "pipeline_correctness_only": True,
        "weak_checkpoint_context": True,
        "unavailable_state_is_not_decoder_failure": True,
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "paper_outcome_value_usage": "forbidden",
        "approved_retry_inputs": [
            f"artifacts/{_B123_JSONL}", f"artifacts/{_B123_SUMMARY}",
            f"artifacts/{_B123_TABLE}", f"artifacts/{_B123_REPORT}",
        ],
        "approved_repair_inputs": [
            f"artifacts/{_B121_DIAG}", f"artifacts/{_B121_REPORT}",
        ],
        "approved_diagnosis_inputs": [
            f"artifacts/{_B119_DIAG}", f"artifacts/{_B119_TABLE}", f"artifacts/{_B119_REPORT}",
        ],
        "approved_probe_reference_inputs": approved_probe_reference_inputs,
        "approved_probe_reference_inputs_absence_reason": info.get("probe_absence_reason"),
        "approved_source_inputs": approval_meta.get("future_static_source_inspection_scope", []),
        "approved_probe_source_inputs": approved_probe_source_inputs,
        "approved_probe_source_inputs_absence_reason": (
            "probe_script_absent_from_gated_head_exists_on_diverged_branch_2694b35_only"
            if not info["probe_script_present"] else None
        ),
        "b123_unavailable_reasons_by_case": {
            rec["case_id"]: [
                r["reason_code"] for r in rec["unavailable_field_reasons"]
                if isinstance(r, dict) and "reason_code" in r
            ]
            for rec in b123["records"]
        },
        "b123_unavailable_record_analysis": record_analysis,
        "probe_success_path_summary": probe_summary,
        "probe_to_gated_path_comparison": path_comparison,
        "probe_success_path_comparison": {
            "comparison_basis": "approval_metadata_and_source_structure_only",
            "probe_reference_available": info["probe_reference_available"],
            "comparison_limitation": "probe_on_diverged_branch_structural_comparison_limited_to_approval_metadata_paths",
            "conclusion_scope": "structural_gaps_identified_no_performance_comparison_no_claim_established",
        },
        "integration_gap_hypotheses": gap_hypotheses,
        "recommended_next_gates": next_gates,
        "recommended_next_approval": next_gates[0],
        "generated_artifact_paths": [
            f"artifacts/{_B125_DIAG}", f"artifacts/{_B125_TABLE}", f"artifacts/{_B125_REPORT}",
        ],
        "artifact_inventory_before": _PRE_INVENTORY,
        "artifact_inventory_after_expected": _POST_INVENTORY,
        "closed_claims": [
            "no_repository_performance_claim", "no_model_vs_baseline_better_worse_claim",
            "no_model_accuracy_claim", "no_checkpoint_performance_claim",
            "no_statistical_significance_claim", "no_paper_comparison_claim",
            "no_paper_reproduction_claim", "no_speedup_latency_throughput_claim",
            "no_lower_higher_ler_claim", "no_threshold_optimization_success_claim",
            "no_production_threshold_selection_claim", "no_raw_tensor_export_claim",
            "no_decoder_failure_claim_from_unavailable_state",
        ],
        "no_model_vs_baseline_better_worse_claim": True,
        "no_speedup_latency_throughput_claim": True,
        "no_lower_higher_ler_claim": True,
        "no_threshold_optimization_success_claim": True,
        "no_production_threshold_selection_claim": True,
    }

# ── validation ─────────────────────────────────────────────────────────────────

def validate_controlled_followup_retry_unavailable_diagnosis_artifact(artifact: dict) -> None:
    _REQUIRED_KEYS = [
        "schema_version", "artifact_policy", "approval_policy",
        "future_execution_policy", "source_approval_policy",
        "source_retry_policy", "source_retry_commit", "source_retry_audit",
        "source_retry_export_record_mode", "source_retry_jsonl_record_count",
        "source_repair_policy", "source_repair_audit",
        "source_diagnosis_policy", "source_diagnosis_audit",
        "probe_context_policy", "probe_context_interpretation",
        "repository_internal_only", "result_language_scope",
        "pipeline_correctness_only", "weak_checkpoint_context",
        "unavailable_state_is_not_decoder_failure",
        "paper_comparison_scope", "paper_reproduction_scope", "paper_outcome_value_usage",
        "approved_retry_inputs", "approved_repair_inputs", "approved_diagnosis_inputs",
        "approved_probe_reference_inputs", "approved_probe_reference_inputs_absence_reason",
        "approved_source_inputs", "approved_probe_source_inputs",
        "approved_probe_source_inputs_absence_reason",
        "b123_unavailable_reasons_by_case", "b123_unavailable_record_analysis",
        "probe_success_path_summary", "probe_to_gated_path_comparison",
        "probe_success_path_comparison", "integration_gap_hypotheses",
        "recommended_next_gates", "recommended_next_approval",
        "generated_artifact_paths", "artifact_inventory_before",
        "artifact_inventory_after_expected", "closed_claims",
        "no_model_vs_baseline_better_worse_claim",
        "no_speedup_latency_throughput_claim", "no_lower_higher_ler_claim",
        "no_threshold_optimization_success_claim",
        "no_production_threshold_selection_claim",
    ]
    for key in _REQUIRED_KEYS:
        if key not in artifact:
            raise ValueError(f"artifact missing required key: {key}")
    if artifact["schema_version"] != "controlled_followup_retry_unavailable_diagnosis_with_probe_path_comparison_v0":
        raise ValueError("artifact schema_version mismatch")
    if artifact["approval_policy"] != "controlled_b124psxrd_followup_retry_unavailable_diagnosis_approval_gate":
        raise ValueError("artifact approval_policy mismatch")
    if artifact["future_execution_policy"] != "controlled_b125psxdi_followup_retry_unavailable_diagnosis_with_probe_path_comparison":
        raise ValueError("artifact future_execution_policy mismatch")
    if not artifact.get("approved_probe_reference_inputs") and not artifact.get("approved_probe_reference_inputs_absence_reason"):
        raise ValueError("artifact missing probe reference absence reason")
    if not artifact.get("approved_probe_source_inputs") and not artifact.get("approved_probe_source_inputs_absence_reason"):
        raise ValueError("artifact missing probe source absence reason")
    analysis = artifact.get("b123_unavailable_record_analysis", [])
    if len(analysis) != _EXPECTED_RECORD_COUNT:
        raise ValueError(f"b123_unavailable_record_analysis must have {_EXPECTED_RECORD_COUNT} records, found {len(analysis)}")
    _REQUIRED_ANALYSIS_FIELDS = (
        "case_id", "export_record_mode", "attempted_after_followup_source_repair",
        "model_score_available", "target_available", "prediction_available",
        "baseline_context_available", "unavailable_field_reasons",
        "unavailable_reason_categories", "likely_blocking_stage",
        "probe_path_comparison_relevance", "next_debug_recommendation", "claim_boundary",
    )
    for rec in analysis:
        for field in _REQUIRED_ANALYSIS_FIELDS:
            if field not in rec:
                raise ValueError(f"analysis record missing field: {field}")
    hypotheses = artifact.get("integration_gap_hypotheses", [])
    if not hypotheses:
        raise ValueError("integration_gap_hypotheses must not be empty")
    _REQUIRED_H_FIELDS = (
        "hypothesis_id", "affected_stage", "b123_evidence",
        "probe_reference_evidence", "integration_interpretation",
        "proposed_next_gate", "non_goals", "claim_boundary",
    )
    for h in hypotheses:
        for field in _REQUIRED_H_FIELDS:
            if field not in h:
                raise ValueError(f"hypothesis missing field: {field}")
        if h["affected_stage"] not in _STAGE_PRIORITY:
            raise ValueError(f"hypothesis affected_stage not in allowed set: {h['affected_stage']}")
        if h["proposed_next_gate"] not in _ALLOWED_GATES:
            raise ValueError(f"hypothesis proposed_next_gate not in allowed set: {h['proposed_next_gate']}")
    next_gates = artifact.get("recommended_next_gates", [])
    if not next_gates:
        raise ValueError("recommended_next_gates must not be empty")
    for gate in next_gates:
        if gate not in _ALLOWED_GATES:
            raise ValueError(f"recommended gate not in allowed set: {gate}")
    if artifact.get("paper_outcome_value_usage") != "forbidden":
        raise ValueError("paper_outcome_value_usage must be forbidden")
    if artifact.get("unavailable_state_is_not_decoder_failure") is not True:
        raise ValueError("unavailable_state_is_not_decoder_failure must be True")

def build_followup_retry_unavailable_probe_path_comparison_table(artifact: dict) -> str:
    analysis = artifact["b123_unavailable_record_analysis"]
    info = inspect_probe_reference_availability()
    probe_ref_avail = info["probe_reference_available"]
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(list(_TABLE_COLUMNS))
    for rec in analysis:
        writer.writerow([
            rec["case_id"],
            rec["export_record_mode"],
            rec["target_available"],
            rec["model_score_available"],
            rec["prediction_available"],
            rec["baseline_context_available"],
            len(rec.get("unavailable_field_reasons", [])),
            probe_ref_avail,
            False,
            False,
            False,
            True,   # probe_training_included: structurally known from probe design
            False,  # gated_training_allowed: inference-only
            rec["likely_blocking_stage"],
            "target_gt_obs_extraction_repair_approval",
            True,   # pipeline_correctness_only
            True,   # weak_checkpoint_context
        ])
    return out.getvalue()

def validate_followup_retry_unavailable_probe_path_comparison_table(text: str) -> None:
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        raise ValueError("comparison table is empty")
    if list(rows[0]) != list(_TABLE_COLUMNS):
        raise ValueError(f"table columns mismatch: {rows[0]}")
    data_rows = [r for r in rows[1:] if any(c.strip() for c in r)]
    if len(data_rows) != _EXPECTED_RECORD_COUNT:
        raise ValueError(f"table must have {_EXPECTED_RECORD_COUNT} data rows, found {len(data_rows)}")
    _FORBIDDEN_COLS = {
        "accuracy", "precision", "recall", "f1", "failure_fraction",
        "logical_error_rate", "ler", "speed", "latency", "throughput",
        "best_threshold_as_production", "model_better_than_baseline", "model_worse_than_baseline",
    }
    if _FORBIDDEN_COLS & set(rows[0]):
        raise ValueError(f"table contains forbidden columns: {_FORBIDDEN_COLS & set(rows[0])}")

def build_followup_retry_unavailable_diagnosis_report(artifact: dict) -> str:
    probe_summary = artifact.get("probe_success_path_summary", {})
    analysis = artifact.get("b123_unavailable_record_analysis", [])
    hypotheses = artifact.get("integration_gap_hypotheses", [])
    next_gates = artifact.get("recommended_next_gates", [])

    lines = [
        "# Controlled follow-up retry unavailable diagnosis with probe path comparison report",
        "",
        "## Scope",
        "",
        "Repository-internal descriptive-only/no-claim diagnosis. Controlling approval: B124PSXRD.",
        "Scope: structural comparison of B123 gated unavailable path vs. weighted BCE MLP head 8-case probe success path (reference-only, separate track).",
        "No model accuracy claim. No checkpoint performance claim. No paper comparison. No performance claims.",
        "",
        "## Approval boundary",
        "",
        "Controlling approval: controlled_b124psxrd_followup_retry_unavailable_diagnosis_approval_gate.",
        "B124PSXRD-F1 aligned approval metadata. Audit-101PSXRD-R1 confirmed all checks pass.",
        "B125PSXDI diagnosis is authorized under this approval gate only.",
        "No execution beyond structural diagnosis and probe-reference structural comparison is approved.",
        "",
        "## B123 retry input",
        "",
        "B123PSXRI artifacts are the retry input for this diagnosis.",
        "Source retry policy: controlled_b123psxri_followup_retry_after_source_repair_execution.",
        "Source retry commit: 67f5e6e1d36ed286ce3db9b0f925a1601ba9dce3.",
        "Source retry audit: Audit-100PSXRI.",
        "B123 export record mode: per_case_unavailable_records_after_followup_source_repair.",
        f"B123 produced {_EXPECTED_RECORD_COUNT} per-case unavailable records.",
        "B123 did not produce 8000 per-sample materialized records.",
        "Unavailable state is not decoder failure.",
        "",
        "## B121 repair input",
        "",
        "B121PSXRI source repair artifacts are the source repair input.",
        "Source repair policy: controlled_b121psxri_followup_source_repair_implementation.",
        "Source repair audit: Audit-098PSXRI.",
        "",
        "## B119 diagnosis input",
        "",
        "B119PSXDI diagnosis artifacts are the prior diagnosis input.",
        "Source diagnosis policy: controlled_b119psxdi_post_repair_unavailable_diagnosis_execution.",
        "Source diagnosis audit: Audit-096PSXDI-R2.",
        "",
        "## Probe reference context",
        "",
        "Probe: weighted BCE MLP head 8-case robustness probe.",
        "Probe policy: weighted_bce_mlp_head_8case_probe_reference_only.",
        "Probe interpretation: separate_probe_track_reference_only_not_gated_pipeline_success.",
        "Probe commit: 2694b35 (chore: add weighted BCE MLP head 8-case robustness probe).",
        f"Probe script present on gated HEAD: {probe_summary.get('probe_script_on_gated_head', False)}.",
        f"Probe artifacts on working tree: {probe_summary.get('probe_artifacts_on_working_tree', False)}.",
    ]
    if probe_summary.get("probe_absence_reason"):
        lines.append(f"Probe reference absence reason: {probe_summary['probe_absence_reason']}.")
    lines += [
        "Probe results must not be used as repository performance claims.",
        "The diagnosis compares structural paths, not model quality.",
        "",
        "## Pipeline-correctness boundary",
        "",
        "pipeline_correctness_only: true.",
        "This diagnosis verifies only pipeline structural correctness.",
        "No performance metric is computed. No performance claim is established.",
        "The unavailable state reflects a structural pipeline gap, not model quality.",
        "",
        "## Weak-checkpoint context",
        "",
        "weak_checkpoint_context: true.",
        "The bounded checkpoint (checkpoint_bounded_controlled_training.pt) was present.",
        "The model score materializer was not safely available despite checkpoint presence.",
        "No checkpoint performance claim is established. No model quality claim is established.",
        "",
        "## B123 unavailable record mode",
        "",
        "B123 output mode: per_case_unavailable_records_after_followup_source_repair.",
        f"B123 produced {_EXPECTED_RECORD_COUNT} per-case unavailable records (one per approved case).",
        "B123 did not produce per-sample materialized records.",
        "No retry/export/materialization was run in B125PSXDI.",
        "No model inference was run. No checkpoint was loaded or deserialized.",
        "No Stim/PyMatching/torch execution was run. No probe execution was run.",
        "No training/retraining was run. No threshold sweep, calibration, evaluation, timing, or d=7 was run.",
        "No paper comparison was opened.",
        "",
        "## Per-case unavailable analysis",
        "",
        f"All {_EXPECTED_RECORD_COUNT} B123 cases remained unavailable after follow-up source repair.",
        "All cases share the same structural blocking pattern.",
        "Primary blocking stage across all cases: target_gt_obs_extraction.",
        "Secondary blocking stage: model_score_materialization (independently blocked).",
        "Prediction materialization: blocked downstream of target and score unavailability.",
        "Same-sample baseline context: blocked due to target_gt_obs and alignment dependencies.",
        "",
    ]
    for rec in analysis:
        lines += [
            f"Case {rec['case_id']}:",
            f"  target_available: {rec['target_available']}",
            f"  model_score_available: {rec['model_score_available']}",
            f"  prediction_available: {rec['prediction_available']}",
            f"  baseline_context_available: {rec['baseline_context_available']}",
            f"  likely_blocking_stage: {rec['likely_blocking_stage']}",
            f"  claim_boundary: {rec['claim_boundary']}",
            "",
        ]
    lines += [
        "## Probe success path summary",
        "",
        "Probe approach (on diverged branch, reference-only): case-local weighted BCE MLP head training.",
        "Probe target label construction: via case-local MLP head training (not via B123 gt_obs extraction).",
        "Probe score: MLP head forward pass output.",
        "Probe prediction: threshold-based classification from MLP head score.",
        "Probe training required: True.",
        "Gated pipeline training allowed: False (inference-only).",
        f"Probe reference available from gated HEAD: {probe_summary.get('probe_reference_available', False)}.",
        "",
        "## Probe-to-gated path comparison",
        "",
        "Comparison scope: structural source and path only. No performance claim.",
        "",
        "Target label path gap:",
        "  Probe: case-local MLP head training constructs labels (not gt_obs extraction).",
        "  B123: fixed-seed same-sample gt_obs extraction via gated runtime — not safely completed.",
        "  Gap: probe bypasses gt_obs extraction; B123 requires safe gt_obs extraction approval.",
        "",
        "Score path gap:",
        "  Probe: case-local MLP head forward pass after training.",
        "  B123: approved followup model score materializer — not safely available.",
        "  Gap: probe requires training; B123 is inference-only; materializer binding not safely completed.",
        "",
        "Prediction path gap:",
        "  Probe: threshold-based classification from trained MLP head score.",
        "  B123: blocked downstream of target and score unavailability.",
        "",
        "Training vs. inference boundary:",
        "  Probe used case-local MLP training. Gated pipeline is inference-only.",
        "  Adopting probe training approach requires bounded_mlp_head_training_integration_approval.",
        "",
        "Branch lineage gap:",
        "  Probe script and artifacts on diverged branch (2694b35). Absent from gated HEAD.",
        "  Direct reuse not possible without branch_reconciliation_or_probe_reference_capture_approval.",
        "",
        "## Integration gap hypotheses",
        "",
    ]
    for h in hypotheses:
        lines += [
            f"### {h['hypothesis_id']}: {h['affected_stage']}",
            "",
            f"B123 evidence: {h['b123_evidence']}.",
            f"Probe reference evidence: {h['probe_reference_evidence']}.",
            f"Integration interpretation: {h['integration_interpretation']}.",
            f"Proposed next gate: {h['proposed_next_gate']}.",
            f"Non-goals: {'; '.join(h['non_goals'])}.",
            f"Claim boundary: {h['claim_boundary']}.",
            "",
        ]
    lines += [
        "## Recommended next gates",
        "",
    ]
    for gate in next_gates:
        lines.append(f"- {gate}")
    lines += [
        "",
        "No immediate execution is recommended without a separate approval gate.",
        "The next step should be a separately approved integration repair or bounded training integration gate.",
        "",
        "## What remains closed",
        "",
        "No retry/export/materialization execution.",
        "No model inference.",
        "No checkpoint loading or deserialization.",
        "No Stim/PyMatching/torch execution.",
        "No probe execution.",
        "No training/retraining.",
        "No threshold sweep, calibration, evaluation, timing, or d=7.",
        "No paper comparison opened.",
        "No raw tensor export.",
        "Paper comparison scope: closed.",
        "Paper reproduction scope: closed.",
        "Paper outcome value usage: forbidden.",
        "",
        "## Required next audit",
        "",
        "Audit-101PSXDI is required next audit after B125PSXDI.",
        "",
        "## Closed claims",
        "",
        "- no_repository_performance_claim: True",
        "- no_model_vs_baseline_better_worse_claim: True",
        "- no_model_accuracy_claim: True",
        "- no_checkpoint_performance_claim: True",
        "- no_statistical_significance_claim: True",
        "- no_paper_comparison_claim: True",
        "- no_paper_reproduction_claim: True",
        "- no_speedup_latency_throughput_claim: True",
        "- no_lower_higher_ler_claim: True",
        "- no_threshold_optimization_success_claim: True",
        "- no_production_threshold_selection_claim: True",
        "- no_raw_tensor_export_claim: True",
        "- no_decoder_failure_claim_from_unavailable_state: True",
    ]
    return "\n".join(lines) + "\n"

def validate_followup_retry_unavailable_diagnosis_report(text: str) -> None:
    _REQUIRED_TITLE = "# Controlled follow-up retry unavailable diagnosis with probe path comparison report"
    _REQUIRED_SECTIONS = [
        "## Scope", "## Approval boundary", "## B123 retry input",
        "## B121 repair input", "## B119 diagnosis input", "## Probe reference context",
        "## Pipeline-correctness boundary", "## Weak-checkpoint context",
        "## B123 unavailable record mode", "## Per-case unavailable analysis",
        "## Probe success path summary", "## Probe-to-gated path comparison",
        "## Integration gap hypotheses", "## Recommended next gates",
        "## What remains closed", "## Required next audit", "## Closed claims",
    ]
    if _REQUIRED_TITLE not in text:
        raise ValueError(f"report missing required title")
    for section in _REQUIRED_SECTIONS:
        if section not in text:
            raise ValueError(f"report missing required section: {section}")
    _FORBIDDEN = [
        "model outperforms", "baseline outperforms", "statistically significant",
        "paper comparison succeeded", "reproduces paper", "matches paper",
        "performance improved", "performance regressed",
        "threshold optimization succeeded", "optimal threshold selected",
        "production threshold selected", "unavailable state proves decoder failure",
        "probe proves performance", "probe proves decoder quality",
    ]
    tl = text.lower()
    for pattern in _FORBIDDEN:
        if pattern.lower() in tl:
            raise ValueError(f"report contains forbidden claim language: {pattern}")

# ── write and validate ─────────────────────────────────────────────────────────

def write_controlled_followup_retry_unavailable_diagnosis_artifacts() -> dict:
    _assert_pre_inventory()
    _assert_b125_absent()
    artifact = build_controlled_followup_retry_unavailable_diagnosis_artifact()
    validate_controlled_followup_retry_unavailable_diagnosis_artifact(artifact)
    table_text = build_followup_retry_unavailable_probe_path_comparison_table(artifact)
    validate_followup_retry_unavailable_probe_path_comparison_table(table_text)
    report_text = build_followup_retry_unavailable_diagnosis_report(artifact)
    validate_followup_retry_unavailable_diagnosis_report(report_text)
    art = _artifacts()
    (art / _B125_DIAG).write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (art / _B125_TABLE).write_text(table_text, encoding="utf-8")
    (art / _B125_REPORT).write_text(report_text, encoding="utf-8")
    _assert_post_inventory()
    validate_controlled_followup_retry_unavailable_diagnosis_generated_files()
    return {
        "json": f"artifacts/{_B125_DIAG}",
        "csv": f"artifacts/{_B125_TABLE}",
        "md": f"artifacts/{_B125_REPORT}",
    }

def repair_controlled_followup_retry_unavailable_diagnosis_artifacts() -> dict:
    if _artifact_count() != _POST_INVENTORY:
        raise ValueError("B125PSXDI repair requires artifact inventory 96")
    art = _artifacts()
    for ps in (_B125_DIAG, _B125_TABLE, _B125_REPORT):
        if not (art / ps).is_file():
            raise FileNotFoundError(f"B125PSXDI repair artifact missing: {ps}")
    artifact = build_controlled_followup_retry_unavailable_diagnosis_artifact()
    validate_controlled_followup_retry_unavailable_diagnosis_artifact(artifact)
    table_text = build_followup_retry_unavailable_probe_path_comparison_table(artifact)
    validate_followup_retry_unavailable_probe_path_comparison_table(table_text)
    report_text = build_followup_retry_unavailable_diagnosis_report(artifact)
    validate_followup_retry_unavailable_diagnosis_report(report_text)
    (art / _B125_DIAG).write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (art / _B125_TABLE).write_text(table_text, encoding="utf-8")
    (art / _B125_REPORT).write_text(report_text, encoding="utf-8")
    _assert_post_inventory()
    validate_controlled_followup_retry_unavailable_diagnosis_generated_files()
    return {
        "json": f"artifacts/{_B125_DIAG}",
        "csv": f"artifacts/{_B125_TABLE}",
        "md": f"artifacts/{_B125_REPORT}",
    }

def validate_controlled_followup_retry_unavailable_diagnosis_generated_files() -> None:
    art = _artifacts()
    for ps in (_B125_DIAG, _B125_TABLE, _B125_REPORT):
        if not (art / ps).is_file():
            raise FileNotFoundError(f"B125PSXDI artifact missing after generation: {ps}")
    validate_controlled_followup_retry_unavailable_diagnosis_artifact(
        json.loads((art / _B125_DIAG).read_text(encoding="utf-8"))
    )
    validate_followup_retry_unavailable_probe_path_comparison_table(
        (art / _B125_TABLE).read_text(encoding="utf-8")
    )
    validate_followup_retry_unavailable_diagnosis_report(
        (art / _B125_REPORT).read_text(encoding="utf-8")
    )

# ── main ───────────────────────────────────────────────────────────────────────

def _main() -> int:
    validate_followup_retry_unavailable_diagnosis_approval()
    load_and_validate_b123_retry_artifacts()
    load_and_validate_b121_repair_artifacts()
    load_and_validate_b119_diagnosis_artifacts()
    write_controlled_followup_retry_unavailable_diagnosis_artifacts()
    print("controlled follow-up retry unavailable diagnosis with probe path comparison written")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
