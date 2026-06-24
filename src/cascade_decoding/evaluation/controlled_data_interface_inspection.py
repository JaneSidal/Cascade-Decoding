"""Controlled static data-interface inspection for B107DII."""

from __future__ import annotations

import copy
import csv
import json
from pathlib import Path
import re
from typing import Any, Final

from cascade_decoding.evaluation.data_interface_recovery_approval import (
    get_data_interface_recovery_approval_metadata,
    validate_data_interface_recovery_approval_metadata,
)


SCHEMA_VERSION: Final[str] = "controlled_data_interface_inspection_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b107dii_data_interface_inspection"
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b106dir_data_interface_recovery_approval_gate"
)
SOURCE_APPROVAL_COMMIT: Final[str] = "e6e54d12c0635e63efc90af8e7e2d6fd2f7e01c9"
INSPECTION_SCOPE: Final[str] = (
    "static_data_interface_mapping_for_score_target_prediction_baseline_availability"
)
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
TARGET_ENVIRONMENT: Final[str] = "base_python_static_inspection"
CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_controlled_training.pt"
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
INSPECTION_PATH: Final[Path] = Path(
    "artifacts/data_interface/controlled_data_interface_inspection.json"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/data_interface_recovery_inspection_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (INSPECTION_PATH, REPORT_PATH)
CLOSED_CLAIMS: Final[tuple[str, ...]] = (
    "no_repository_performance_claim",
    "no_model_vs_baseline_better_worse_claim",
    "no_statistical_significance_claim",
    "no_paper_comparison_claim",
    "no_paper_reproduction_claim",
    "no_generalization_claim",
    "no_speedup_latency_throughput_claim",
    "no_lower_higher_ler_claim",
    "no_threshold_optimization_success_claim",
    "no_production_threshold_selection_claim",
    "no_production_ready_checkpoint_claim",
    "no_raw_tensor_export_claim",
)
DATA_INTERFACE_BLOCKERS: Final[tuple[str, ...]] = (
    "score_probability_not_materialized_to_artifact",
    "target_gt_obs_not_materialized_to_artifact",
    "prediction_outcome_not_materialized_to_artifact",
    "same_sample_baseline_not_materialized_to_artifact",
    "downstream_threshold_calibration_paired_blocked",
)
RECOVERY_HYPOTHESES: Final[tuple[str, ...]] = (
    "model_output_interface_may_need_explicit_score_probability_export",
    "target_interface_may_need_explicit_gt_obs_materialization",
    "prediction_interface_may_need_pred_obs_materialization_at_reference_threshold",
    "baseline_interface_may_need_same_sample_prediction_alignment",
    "diagnostic_artifacts_may_need_score_target_prediction_baseline_fields",
)
RECOMMENDED_NEXT_GATES: Final[tuple[str, ...]] = (
    "B108DIF_data_interface_recovery_implementation_approval",
    "B109DII_controlled_data_interface_recovery_implementation",
    "B110PSX_retry_per_sample_export_after_data_interface_recovery",
    "threshold_sweep_retry_after_score_target_export",
    "calibration_after_score_probability_export",
    "paired_outcome_after_same_sample_baseline_export",
)
SOURCE_INSPECTION_FILES: Final[tuple[Path, ...]] = (
    Path("src/cascade_decoding/data/decode_batch.py"),
    Path("src/cascade_decoding/data/stim_generator.py"),
    Path("src/cascade_decoding/data/stim_surface_adapter.py"),
    Path("src/cascade_decoding/adapters/stim_batch.py"),
    Path("src/cascade_decoding/adapters/stim_lattice.py"),
    Path("src/cascade_decoding/adapters/stim_supervised.py"),
    Path("src/cascade_decoding/adapters/torch_cascade_adapter.py"),
    Path("src/cascade_decoding/adapters/torch_prediction.py"),
    Path("src/cascade_decoding/models/torch_cascade.py"),
    Path("src/cascade_decoding/models/torch_cascade_surface.py"),
    Path("src/cascade_decoding/models/torch_head.py"),
    Path("src/cascade_decoding/training/torch_step.py"),
    Path("src/cascade_decoding/training/torch_loop.py"),
    Path("src/cascade_decoding/evaluation/controlled_per_sample_score_target_export_execution.py"),
    Path("src/cascade_decoding/evaluation/controlled_threshold_sweep_diagnostic_execution.py"),
    Path("src/cascade_decoding/evaluation/same_sample_paired_counts.py"),
    Path("src/cascade_decoding/evaluation/torch_pymatching_same_sample_baseline.py"),
    Path("src/cascade_decoding/evaluation/metric_foundation.py"),
    Path("scripts/smoke/controlled_per_sample_score_target_export_execution_smoke.py"),
    Path("scripts/smoke/torch_prediction_smoke.py"),
    Path("scripts/smoke/torch_cascade_adapter_smoke.py"),
)
SOURCE_ROOTS: Final[tuple[str, ...]] = ("src/cascade_decoding/", "scripts/")
SEARCH_MARKERS: Final[tuple[str, ...]] = (
    "dets_and_obs",
    "gt_obs",
    "num_obs",
    "obs",
    "observable",
    "logical_observable",
    "logical target",
    "target",
    "label",
    "logit",
    "logits",
    "probability",
    "probabilities",
    "score",
    "raw_score",
    "pred_obs",
    "prediction",
    "prediction_at_reference_threshold",
    "PyMatching",
    "Matching",
    "pymatching",
    "baseline",
    "same_sample",
    "checkpoint",
    "forward",
    "model output",
    "threshold",
)
DOMAIN_MARKERS: Final[dict[str, tuple[str, ...]]] = {
    "model_output_interface_domain": (
        "logit",
        "logits",
        "probability",
        "probabilities",
        "score",
        "raw_score",
        "model output",
        "forward",
    ),
    "target_gt_obs_extraction_domain": (
        "dets_and_obs",
        "gt_obs",
        "num_obs",
        "obs",
        "observable",
        "logical_observable",
        "target",
        "label",
    ),
    "prediction_materialization_domain": (
        "pred_obs",
        "prediction",
        "prediction_at_reference_threshold",
        "threshold",
    ),
    "same_sample_baseline_alignment_domain": (
        "PyMatching",
        "Matching",
        "pymatching",
        "baseline",
        "same_sample",
    ),
}
SOURCE_DOMAIN_IDS: Final[tuple[str, ...]] = tuple(DOMAIN_MARKERS)
DOMAIN_IDS: Final[tuple[str, ...]] = (
    "model_output_interface_domain",
    "target_gt_obs_extraction_domain",
    "prediction_materialization_domain",
    "same_sample_baseline_alignment_domain",
    "artifact_schema_contract_domain",
    "retry_gate_recommendation_domain",
)
PROHIBITED_ACTIONS: Final[tuple[str, ...]] = (
    "run per-sample export",
    "run model inference",
    "load checkpoints",
    "deserialize checkpoints",
    "run threshold sweep",
    "run calibration diagnostics",
    "run training",
    "run retraining",
    "run evaluation or benchmark",
    "execute PyMatching, Stim, or torch",
    "modify source code",
    "modify docs",
    "modify artifacts",
    "create checkpoints",
    "export raw tensors",
    "parse PDFs",
    "fetch papers",
    "use paper outcome values",
    "open paper comparison",
    "claim repository performance",
)
CLAIM_BOUNDARY: Final[str] = (
    "repository-internal descriptive-only/no-claim static inspection; "
    "no performance, paper, model-vs-baseline, statistical, timing, LER, "
    "threshold-optimization, or production-readiness conclusion"
)
REPORT_SECTIONS: Final[tuple[str, ...]] = (
    "# Controlled data-interface recovery inspection report",
    "## Scope",
    "## Controlled approval input",
    "## Static inspection inputs",
    "## Source marker inspection",
    "## Artifact schema inspection",
    "## Model score/probability interface",
    "## Target and gt_obs interface",
    "## Prediction materialization interface",
    "## Same-sample baseline interface",
    "## Data-interface blockers",
    "## Recovery hypotheses",
    "## Recommended next gates",
    "## What remains closed",
    "## Required next audit",
    "## Closed claims",
)


def get_controlled_data_interface_inspection_policy() -> dict[str, Any]:
    """Return the fixed B107DII static-inspection policy without side effects."""

    approval = _approval_metadata()
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": approval["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "inspection_scope": INSPECTION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "target_environment": TARGET_ENVIRONMENT,
        "approved_read_only_artifact_inputs": list(
            approval["future_read_only_artifact_inputs"]
        ),
        "source_static_inspection_roots": list(approval["future_source_inspection_roots"]),
        "source_inspection_files": [str(path) for path in SOURCE_INSPECTION_FILES],
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "closed_claims": list(CLOSED_CLAIMS),
    }


def _approval_metadata() -> dict[str, Any]:
    metadata = get_data_interface_recovery_approval_metadata()
    validate_data_interface_recovery_approval_metadata(metadata)
    if metadata["approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("unexpected B106DIR approval policy")
    if metadata["future_execution_policy"] != ARTIFACT_POLICY:
        raise ValueError("unexpected B107DII execution policy")
    if metadata["future_generated_artifact_paths"] != [
        str(path) for path in GENERATED_ARTIFACT_PATHS
    ]:
        raise ValueError("unexpected B107DII generated artifact paths")
    return metadata


def _artifact_count() -> int:
    return sum(1 for path in Path("artifacts").rglob("*") if path.is_file())


def _validate_no_disallowed_state() -> None:
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    for path in GENERATED_ARTIFACT_PATHS:
        if path.exists():
            raise ValueError("B107DII artifacts already exist before generation")


def _load_json(path: Path, allowed_paths: set[Path]) -> dict[str, Any]:
    if path not in allowed_paths:
        raise ValueError("unapproved JSON artifact input")
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl_schema(path: Path, allowed_paths: set[Path]) -> dict[str, Any]:
    if path not in allowed_paths:
        raise ValueError("unapproved JSONL artifact input")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    field_names: set[str] = set()
    for line in lines:
        record = json.loads(line)
        field_names.update(record)
    return {
        "artifact_path": str(path),
        "record_count": len(lines),
        "field_names": sorted(field_names),
        "raw_records_included": False,
    }


def _load_csv_schema(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, [])
    return {
        "artifact_path": str(path),
        "header_fields": list(header),
        "raw_rows_included": False,
    }


def _load_text_schema(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    lower = text.lower()
    markers = [
        marker
        for marker in (
            "score",
            "target",
            "prediction",
            "baseline",
            "unavailable",
            "no claim",
        )
        if marker in lower
    ]
    return {
        "artifact_path": str(path),
        "observed_markers": markers,
        "raw_text_included": False,
    }


def _load_approved_artifact_schemas(
    metadata: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    approved = {Path(path) for path in metadata["future_read_only_artifact_inputs"]}
    schemas: dict[str, dict[str, Any]] = {}
    for path in approved:
        if not path.is_file():
            raise FileNotFoundError("approved read-only artifact input is missing")
        if path.suffix == ".json":
            data = _load_json(path, approved)
            schemas[str(path)] = {
                "artifact_path": str(path),
                "top_level_fields": sorted(data),
                "raw_json_included": False,
            }
        elif path.suffix == ".jsonl":
            schemas[str(path)] = _load_jsonl_schema(path, approved)
        elif path.suffix == ".csv":
            schemas[str(path)] = _load_csv_schema(path)
        elif path.suffix == ".md":
            schemas[str(path)] = _load_text_schema(path)
        else:
            raise ValueError("unsupported approved artifact type")
    return schemas


def _marker_hits(text: str, markers: tuple[str, ...]) -> list[str]:
    hits: list[str] = []
    for marker in markers:
        pattern = re.escape(marker)
        if re.search(pattern, text, flags=re.IGNORECASE):
            hits.append(marker)
    return hits


def _inspect_source_markers() -> dict[str, Any]:
    file_results: list[dict[str, Any]] = []
    marker_presence = {marker: False for marker in SEARCH_MARKERS}
    for path in SOURCE_INSPECTION_FILES:
        if not path.is_file():
            continue
        if not path.suffix in {".py", ".md", ".txt"}:
            continue
        if not any(str(path).startswith(root) for root in SOURCE_ROOTS):
            raise ValueError("source inspection path outside approved roots")
        text = path.read_text(encoding="utf-8")
        hits = _marker_hits(text, SEARCH_MARKERS)
        if hits:
            for marker in hits:
                marker_presence[marker] = True
            file_results.append(
                {
                    "source_path": str(path),
                    "matched_markers": hits,
                    "source_excerpt_included": False,
                }
            )
    return {
        "approved_source_roots": list(SOURCE_ROOTS),
        "tracked_text_source_files_inspected": [str(path) for path in SOURCE_INSPECTION_FILES],
        "marker_presence": marker_presence,
        "candidate_locations": file_results,
        "source_excerpts_included": False,
    }


def _candidate_locations_for_domain(
    source_summary: dict[str, Any],
    domain_id: str,
) -> list[dict[str, Any]]:
    markers = DOMAIN_MARKERS[domain_id]
    candidates = []
    for result in source_summary["candidate_locations"]:
        matched = [marker for marker in result["matched_markers"] if marker in markers]
        if matched:
            candidates.append(
                {
                    "source_path": result["source_path"],
                    "matched_markers": matched,
                    "source_excerpt_included": False,
                }
            )
    return candidates


def _source_domain(
    domain_id: str,
    goal: str,
    source_summary: dict[str, Any],
    missing_evidence: list[str],
    recovery_hypothesis: str,
) -> dict[str, Any]:
    candidates = _candidate_locations_for_domain(source_summary, domain_id)
    return {
        "domain_id": domain_id,
        "inspection_goal": goal,
        "approved_source_roots": list(SOURCE_ROOTS),
        "searched_markers": list(DOMAIN_MARKERS[domain_id]),
        "candidate_functions_or_modules_if_found": candidates,
        "observed_interface_contract_if_found": (
            "static_markers_present_without_confirmed_per_sample_artifact_materialization"
            if candidates
            else None
        ),
        "missing_interface_evidence": missing_evidence,
        "recovery_hypothesis": recovery_hypothesis,
        "prohibited_actions": list(PROHIBITED_ACTIONS),
        "claim_boundary": CLAIM_BOUNDARY,
    }


def _artifact_schema_summary(
    schemas: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    field_presence = {
        "score_or_probability_fields_observed": False,
        "target_or_gt_obs_fields_observed": False,
        "prediction_fields_observed": False,
        "same_sample_baseline_fields_observed": False,
    }
    for schema in schemas.values():
        fields = " ".join(
            str(item).lower()
            for value in schema.values()
            if isinstance(value, list)
            for item in value
        )
        if "score" in fields or "probability" in fields or "logit" in fields:
            field_presence["score_or_probability_fields_observed"] = True
        if "target" in fields or "gt_obs" in fields:
            field_presence["target_or_gt_obs_fields_observed"] = True
        if "prediction" in fields or "pred_obs" in fields:
            field_presence["prediction_fields_observed"] = True
        if "baseline" in fields or "same_sample" in fields:
            field_presence["same_sample_baseline_fields_observed"] = True
    return {
        "approved_artifact_schemas": schemas,
        "field_presence": field_presence,
        "raw_artifact_contents_included": False,
        "raw_jsonl_records_included": False,
    }


def _inspection_domains(
    source_summary: dict[str, Any],
    artifact_summary: dict[str, Any],
) -> list[dict[str, Any]]:
    return [
        _source_domain(
            "model_output_interface_domain",
            (
                "Identify where model logits, scores, or probabilities are produced, "
                "dropped, thresholded, or not exported."
            ),
            source_summary,
            ["no approved artifact exposes aligned per-sample score_probability values"],
            "Later recovery may add explicit score/probability materialization.",
        ),
        _source_domain(
            "target_gt_obs_extraction_domain",
            (
                "Identify where Stim dets_and_obs and observable columns are split "
                "into gt_obs or logical target."
            ),
            source_summary,
            ["no approved artifact exposes aligned per-sample gt_obs target values"],
            "Later recovery may add explicit gt_obs target materialization.",
        ),
        _source_domain(
            "prediction_materialization_domain",
            (
                "Identify where model prediction or pred_obs is materialized from "
                "score, probability, or reference threshold."
            ),
            source_summary,
            ["no approved artifact exposes aligned per-sample pred_obs values"],
            "Later recovery may add prediction materialization at a reference threshold.",
        ),
        _source_domain(
            "same_sample_baseline_alignment_domain",
            (
                "Identify whether PyMatching or baseline predictions are stored per "
                "sample and aligned to the same sample index."
            ),
            source_summary,
            ["no approved artifact exposes aligned same-sample baseline outcomes"],
            "Later recovery may add same-sample baseline alignment fields.",
        ),
        {
            "domain_id": "artifact_schema_contract_domain",
            "inspection_goal": (
                "Map which approved artifacts expose score, target, prediction, and "
                "baseline fields and which downstream diagnostics remain blocked."
            ),
            "approved_source_artifacts": sorted(artifact_summary["approved_artifact_schemas"]),
            "observed_artifact_fields": copy.deepcopy(artifact_summary["field_presence"]),
            "missing_artifact_fields": list(DATA_INTERFACE_BLOCKERS[:4]),
            "downstream_blocked_metrics": [
                "threshold_sweep_readiness",
                "confusion_metric_readiness",
                "paired_outcome_readiness",
            ],
            "recovery_hypothesis": (
                "Later schema work may add explicit aligned score, target, prediction, "
                "and baseline fields."
            ),
            "prohibited_actions": list(PROHIBITED_ACTIONS),
            "claim_boundary": CLAIM_BOUNDARY,
        },
        {
            "domain_id": "retry_gate_recommendation_domain",
            "inspection_goal": (
                "Recommend later approval gates for code or interface recovery without "
                "performing recovery in B107DII."
            ),
            "required_evidence_for_recovery": list(DATA_INTERFACE_BLOCKERS),
            "candidate_future_gates": list(RECOMMENDED_NEXT_GATES),
            "non_goals": [
                "execute recovery",
                "run inference",
                "run evaluation",
                "load checkpoints",
                "create performance claims",
            ],
            "claim_boundary": CLAIM_BOUNDARY,
        },
    ]


def run_controlled_data_interface_inspection() -> dict[str, Any]:
    """Run controlled static inspection and return the inspection artifact object."""

    metadata = _approval_metadata()
    if _artifact_count() != 67:
        raise ValueError("unexpected pre-generation artifact inventory count")
    _validate_no_disallowed_state()
    approved_artifact_schemas = _load_approved_artifact_schemas(metadata)
    source_summary = _inspect_source_markers()
    artifact_summary = _artifact_schema_summary(approved_artifact_schemas)
    checkpoint_exists = CHECKPOINT_PATH.is_file()
    domains = _inspection_domains(source_summary, artifact_summary)
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "inspection_scope": INSPECTION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "target_environment": TARGET_ENVIRONMENT,
        "source_static_inspection_roots": list(SOURCE_ROOTS),
        "approved_read_only_artifact_inputs": list(
            metadata["future_read_only_artifact_inputs"]
        ),
        "checkpoint_presence_check": {
            "checkpoint_artifact_path": str(CHECKPOINT_PATH),
            "checkpoint_exists": checkpoint_exists,
            "existence_only": True,
            "checkpoint_contents_read": False,
        },
        "checkpoint_loaded": False,
        "optional_debug_checkpoint_used": False,
        "source_marker_summary": source_summary,
        "artifact_schema_summary": artifact_summary,
        "inspection_domains": domains,
        "data_interface_blockers": list(DATA_INTERFACE_BLOCKERS),
        "recovery_hypotheses": list(RECOVERY_HYPOTHESES),
        "recommended_next_gates": list(RECOMMENDED_NEXT_GATES),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "closed_claims": list(CLOSED_CLAIMS),
    }
    validate_controlled_data_interface_inspection_artifact(artifact)
    return artifact


def _report_text(artifact: dict[str, Any]) -> str:
    lines = [
        "# Controlled data-interface recovery inspection report",
        "",
        "## Scope",
        "This report is repository-internal descriptive-only/no-claim static data-interface inspection.",
        "It records interface materialization blockers without establishing decoder performance.",
        "",
        "## Controlled approval input",
        "B106DIR approval is the controlling input.",
        "The inspection policy is controlled_b107dii_data_interface_inspection.",
        "",
        "## Static inspection inputs",
        "Inspection was static/read-only.",
        "Approved tracked source roots and approved diagnostic artifacts were inspected without raw dumps.",
        "The approved checkpoint was only checked for existence if checked.",
        "",
        "## Source marker inspection",
        "Source marker inspection recorded candidate locations without source excerpts.",
        "",
        "## Artifact schema inspection",
        "Artifact schema inspection recorded field availability without raw JSON dumps or raw JSONL records.",
        "",
        "## Model score/probability interface",
        "Model score/probability materialization remains unavailable in approved per-sample artifacts.",
        "",
        "## Target and gt_obs interface",
        "Target and gt_obs materialization remains unavailable in approved per-sample artifacts.",
        "",
        "## Prediction materialization interface",
        "Prediction materialization remains unavailable in approved per-sample artifacts.",
        "",
        "## Same-sample baseline interface",
        "Same-sample baseline materialization remains unavailable in approved per-sample artifacts.",
        "",
        "## Data-interface blockers",
    ]
    lines.extend(f"- {blocker}" for blocker in artifact["data_interface_blockers"])
    lines.extend(
        [
            "",
            "## Recovery hypotheses",
        ]
    )
    lines.extend(f"- {hypothesis}" for hypothesis in artifact["recovery_hypotheses"])
    lines.extend(
        [
            "",
            "## Recommended next gates",
        ]
    )
    lines.extend(f"- {gate}" for gate in artifact["recommended_next_gates"])
    lines.extend(
        [
            "",
            "## What remains closed",
            "No per-sample export was run.",
            "No model inference was run.",
            "No checkpoint was loaded or deserialized.",
            "No threshold sweep was run.",
            "No calibration diagnostics were run.",
            "No training or retraining was run.",
            "No d=7 cases were run.",
            "B103PSI remains per_case_unavailable_records with score/target/prediction/baseline/readiness unavailable.",
            "The current blocker is data-interface materialization, not decoder performance.",
            "Recovery implementation requires a later approval gate.",
            "B108DIF or equivalent data-interface recovery implementation approval is the recommended next implementation task.",
            "",
            "## Required next audit",
            "Audit-084DII is required next audit.",
            "",
            "## Closed claims",
            "No repository performance claim is established.",
            "No model-vs-baseline better/worse claim is established.",
            "No statistical significance claim is established.",
            "No paper comparison is established.",
            "No paper reproduction is established.",
            "No lower/higher LER claim is established.",
            "No threshold optimization success is established.",
            "No production threshold selection is established.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_controlled_data_interface_inspection_artifacts() -> dict[str, Any]:
    """Generate exactly the two approved B107DII artifacts."""

    artifact = run_controlled_data_interface_inspection()
    report = _report_text(artifact)
    validate_controlled_data_interface_recovery_inspection_report(report)
    INSPECTION_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    INSPECTION_PATH.write_text(
        json.dumps(artifact, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    REPORT_PATH.write_text(report, encoding="utf-8")
    validate_controlled_data_interface_inspection_generated_files()
    return {
        "status": "controlled_data_interface_inspection_artifacts_written",
        "artifact_count": 2,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
    }


def validate_controlled_data_interface_inspection_artifact(
    artifact: dict[str, Any],
) -> None:
    """Validate the B107DII inspection JSON object."""

    expected = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_approval_policy": SOURCE_APPROVAL_POLICY,
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "inspection_scope": INSPECTION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "repository_internal_only": True,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "target_environment": TARGET_ENVIRONMENT,
        "source_static_inspection_roots": list(SOURCE_ROOTS),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "checkpoint_loaded": False,
        "optional_debug_checkpoint_used": False,
    }
    for key, value in expected.items():
        if artifact.get(key) != value:
            raise ValueError("unexpected B107DII artifact field")
    metadata = _approval_metadata()
    if artifact.get("approved_read_only_artifact_inputs") != metadata[
        "future_read_only_artifact_inputs"
    ]:
        raise ValueError("approved inputs differ from B106DIR policy")
    checkpoint = artifact.get("checkpoint_presence_check")
    if not isinstance(checkpoint, dict):
        raise ValueError("checkpoint presence check must be an object")
    if checkpoint.get("checkpoint_artifact_path") != str(CHECKPOINT_PATH):
        raise ValueError("unexpected checkpoint path")
    if checkpoint.get("existence_only") is not True:
        raise ValueError("checkpoint check must be existence-only")
    if checkpoint.get("checkpoint_contents_read") is not False:
        raise ValueError("checkpoint contents must not be read")
    if not isinstance(artifact.get("source_marker_summary"), dict):
        raise ValueError("source marker summary must be present")
    if not isinstance(artifact.get("artifact_schema_summary"), dict):
        raise ValueError("artifact schema summary must be present")
    _validate_domains(artifact.get("inspection_domains"))
    for key, required in (
        ("data_interface_blockers", DATA_INTERFACE_BLOCKERS),
        ("recovery_hypotheses", RECOVERY_HYPOTHESES),
        ("recommended_next_gates", RECOMMENDED_NEXT_GATES),
        ("closed_claims", CLOSED_CLAIMS),
    ):
        value = artifact.get(key)
        if not isinstance(value, list) or not set(required).issubset(set(value)):
            raise ValueError(f"{key} is missing required values")
    serialized = json.dumps(artifact, sort_keys=True).lower()
    for forbidden in ("/home/", "sha256", "paper value"):
        if forbidden in serialized:
            raise ValueError("forbidden B107DII artifact content")


def _validate_domains(domains: Any) -> None:
    if not isinstance(domains, list):
        raise ValueError("inspection domains must be a list")
    domain_by_id = {
        domain.get("domain_id"): domain
        for domain in domains
        if isinstance(domain, dict) and isinstance(domain.get("domain_id"), str)
    }
    if tuple(domain_by_id) != DOMAIN_IDS:
        raise ValueError("inspection domain IDs differ from policy")
    for domain_id in SOURCE_DOMAIN_IDS:
        domain = domain_by_id[domain_id]
        for field in (
            "domain_id",
            "inspection_goal",
            "approved_source_roots",
            "searched_markers",
            "candidate_functions_or_modules_if_found",
            "observed_interface_contract_if_found",
            "missing_interface_evidence",
            "recovery_hypothesis",
            "prohibited_actions",
            "claim_boundary",
        ):
            if field not in domain:
                raise ValueError("source domain is missing a field")
        if domain["approved_source_roots"] != list(SOURCE_ROOTS):
            raise ValueError("source domain roots differ from policy")
    artifact_domain = domain_by_id["artifact_schema_contract_domain"]
    for field in (
        "domain_id",
        "inspection_goal",
        "approved_source_artifacts",
        "observed_artifact_fields",
        "missing_artifact_fields",
        "downstream_blocked_metrics",
        "recovery_hypothesis",
        "prohibited_actions",
        "claim_boundary",
    ):
        if field not in artifact_domain:
            raise ValueError("artifact domain is missing a field")
    retry_domain = domain_by_id["retry_gate_recommendation_domain"]
    for field in (
        "domain_id",
        "inspection_goal",
        "required_evidence_for_recovery",
        "candidate_future_gates",
        "non_goals",
        "claim_boundary",
    ):
        if field not in retry_domain:
            raise ValueError("retry domain is missing a field")


def validate_controlled_data_interface_recovery_inspection_report(text: str) -> None:
    """Validate the B107DII recovery inspection report text."""

    for section in REPORT_SECTIONS:
        if section not in text:
            raise ValueError("B107DII report is missing a required section")
    required_phrases = (
        "repository-internal descriptive-only/no-claim",
        "B106DIR approval is the controlling input.",
        "Inspection was static/read-only.",
        "No per-sample export was run.",
        "No model inference was run.",
        "No checkpoint was loaded or deserialized.",
        "No threshold sweep was run.",
        "No calibration diagnostics were run.",
        "No training or retraining was run.",
        "No d=7 cases were run.",
        "approved checkpoint was only checked for existence",
        "per_case_unavailable_records",
        "score/target/prediction/baseline/readiness unavailable",
        "data-interface materialization, not decoder performance",
        "Recovery implementation requires a later approval gate.",
        "B108DIF or equivalent data-interface recovery implementation approval",
        "No repository performance claim is established.",
        "No model-vs-baseline better/worse claim is established.",
        "No statistical significance claim is established.",
        "No paper comparison is established.",
        "No paper reproduction is established.",
        "No lower/higher LER claim is established.",
        "No threshold optimization success is established.",
        "No production threshold selection is established.",
        "Audit-084DII is required next audit.",
    )
    for phrase in required_phrases:
        if phrase not in text:
            raise ValueError("B107DII report is missing required language")
    lowered = text.lower()
    for forbidden in ("/home/", "sha256"):
        if forbidden in lowered:
            raise ValueError("forbidden B107DII report content")


def validate_controlled_data_interface_inspection_generated_files() -> None:
    """Validate generated B107DII files and artifact inventory."""

    if _artifact_count() != 69:
        raise ValueError("unexpected B107DII artifact inventory count")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")
    if not INSPECTION_PATH.is_file() or not REPORT_PATH.is_file():
        raise FileNotFoundError("B107DII artifacts are missing")
    artifact = json.loads(INSPECTION_PATH.read_text(encoding="utf-8"))
    validate_controlled_data_interface_inspection_artifact(artifact)
    validate_controlled_data_interface_recovery_inspection_report(
        REPORT_PATH.read_text(encoding="utf-8")
    )


def main() -> int:
    write_controlled_data_interface_inspection_artifacts()
    print("controlled data interface inspection written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
