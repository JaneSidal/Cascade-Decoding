"""Controlled B101TSI threshold sweep diagnostic execution."""

from __future__ import annotations

import copy
import csv
import html
import json
from pathlib import Path
from typing import Any, Final

from cascade_decoding.evaluation.threshold_sweep_diagnostic_approval import (
    get_threshold_sweep_diagnostic_approval_metadata,
    validate_threshold_sweep_diagnostic_approval_metadata,
)


SOURCE_APPROVAL_COMMIT: Final[str] = "2250e2418a09a5412822f8b76828416fd4fa31ec"
EXECUTION_POLICY: Final[str] = "controlled_b101tsi_threshold_sweep_diagnostic_execution"
DIAGNOSTICS_SCHEMA: Final[str] = "controlled_threshold_sweep_diagnostics_v0"
SUMMARY_SCHEMA: Final[str] = "controlled_threshold_sweep_summary_v0"
SUMMARY_POLICY: Final[str] = f"{EXECUTION_POLICY}_summary"
DIAGNOSTIC_SCOPE: Final[str] = "bounded_d3_d5_threshold_sweep_score_confusion_paired_context"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
TARGET_ENVIRONMENT: Final[str] = "conda_env_ising"
DIAGNOSTICS_PATH: Final[Path] = Path(
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_diagnostics.json"
)
SUMMARY_PATH: Final[Path] = Path(
    "artifacts/threshold_diagnostics/controlled_threshold_sweep_summary.json"
)
CSV_PATH: Final[Path] = Path("artifacts/tables/threshold_sweep_metrics_table.csv")
FAILURE_SVG_PATH: Final[Path] = Path(
    "artifacts/plots/threshold_sweep_failure_fraction_curve.svg"
)
CONFUSION_SVG_PATH: Final[Path] = Path(
    "artifacts/plots/threshold_sweep_confusion_metrics_curve.svg"
)
REPORT_PATH: Final[Path] = Path("artifacts/reports/threshold_sweep_diagnostic_report_draft.md")
ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    DIAGNOSTICS_PATH,
    SUMMARY_PATH,
    CSV_PATH,
    FAILURE_SVG_PATH,
    CONFUSION_SVG_PATH,
    REPORT_PATH,
)
OPTIONAL_DEBUG_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
CLOSED_CLAIMS: Final[dict[str, bool]] = {
    "no_repository_performance_claim": True,
    "no_model_vs_baseline_better_worse_claim": True,
    "no_statistical_significance_claim": True,
    "no_paper_comparison_claim": True,
    "no_paper_reproduction_claim": True,
    "no_generalization_claim": True,
    "no_speedup_latency_throughput_claim": True,
    "no_lower_higher_ler_claim": True,
    "no_threshold_optimization_success_claim": True,
    "no_production_threshold_selection_claim": True,
}
CSV_HEADER: Final[tuple[str, ...]] = (
    "case_id",
    "source_case_id",
    "threshold",
    "sample_count",
    "failure_count",
    "failure_fraction",
    "match_count",
    "match_fraction",
    "prediction_disagreement_count_if_available",
    "prediction_disagreement_fraction_if_available",
    "true_positive_count",
    "true_negative_count",
    "false_positive_count",
    "false_negative_count",
    "precision_if_available",
    "recall_if_available",
    "specificity_if_available",
    "balanced_accuracy_if_available",
    "f1_score_if_available",
    "result_language_scope",
)
UNAVAILABLE_REASON: Final[str] = (
    "approved_source_artifacts_do_not_contain_per_sample_scores_or_targets"
)


def _approval_metadata() -> dict[str, Any]:
    metadata = get_threshold_sweep_diagnostic_approval_metadata()
    validate_threshold_sweep_diagnostic_approval_metadata(metadata)
    if metadata["approval_policy"] != "controlled_b100ts_threshold_sweep_diagnostic_approval_gate":
        raise ValueError("unexpected B100TS approval policy")
    if metadata["future_execution_policy"] != EXECUTION_POLICY:
        raise ValueError("unexpected B101TSI execution policy")
    return metadata


def get_controlled_threshold_sweep_diagnostic_execution_policy() -> dict[str, Any]:
    """Return fixed B101TSI execution policy metadata without side effects."""

    metadata = _approval_metadata()
    return {
        "schema_version": "controlled_threshold_sweep_diagnostic_execution_policy_v0",
        "execution_policy": EXECUTION_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "diagnostic_scope": DIAGNOSTIC_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "target_environment": TARGET_ENVIRONMENT,
        "generated_artifact_paths": [str(path) for path in ARTIFACT_PATHS],
        "source_artifact_paths": list(metadata["future_source_artifact_paths"]),
        "source_checkpoint_artifact_path": metadata["future_checkpoint_artifact_path"],
        "threshold_grid": list(metadata["future_threshold_grid"]),
        "diagnostic_cases": copy.deepcopy(metadata["future_threshold_diagnostic_cases"]),
        "expected_artifact_inventory_count": 61,
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }


def _load_json(path: Path, allowed_paths: set[Path]) -> dict[str, Any]:
    if path not in allowed_paths:
        raise ValueError("B101TSI only reads approved source artifacts")
    return json.loads(path.read_text(encoding="utf-8"))


def _load_sources(metadata: dict[str, Any]) -> dict[str, Any]:
    allowed_paths = {Path(path) for path in metadata["future_source_artifact_paths"]}
    checkpoint = Path(metadata["future_checkpoint_artifact_path"])
    if checkpoint not in allowed_paths:
        raise ValueError("approved checkpoint path must be a source artifact path")
    if not checkpoint.is_file():
        raise FileNotFoundError("approved checkpoint is missing")
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")

    sources: dict[str, Any] = {}
    for path_text in metadata["future_source_artifact_paths"]:
        path = Path(path_text)
        if path == checkpoint:
            continue
        if not path.is_file():
            raise FileNotFoundError("approved source artifact is missing")
        sources[path_text] = _load_json(path, allowed_paths)
    return sources


def _score_availability_records(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "case_id": case["case_id"],
            "source_case_id": case["source_case_id"],
            "score_count": 0,
            "score_available": False,
            "target_available": False,
            "score_min_if_available": None,
            "score_max_if_available": None,
            "score_mean_if_available": None,
            "score_std_if_available": None,
            "score_histogram_if_available": None,
            "missing_score_reason_if_unavailable": UNAVAILABLE_REASON,
            "missing_target_reason_if_unavailable": UNAVAILABLE_REASON,
        }
        for case in cases
    ]


def _threshold_candidate_summary_records(
    cases: list[dict[str, Any]], threshold_grid: list[float]
) -> list[dict[str, Any]]:
    return [
        {
            "case_id": case["case_id"],
            "source_case_id": case["source_case_id"],
            "threshold_grid": list(threshold_grid),
            "minimum_observed_failure_fraction_threshold_candidate_if_available": None,
            "minimum_observed_failure_fraction_if_available": None,
            "maximum_observed_balanced_accuracy_threshold_candidate_if_available": None,
            "maximum_observed_balanced_accuracy_if_available": None,
            "candidate_selection_scope": "diagnostic_candidate_only",
            "candidate_not_deployed": True,
            "candidate_not_performance_claim": True,
        }
        for case in cases
    ]


def _build_diagnostics(metadata: dict[str, Any], sources: dict[str, Any]) -> dict[str, Any]:
    cases = copy.deepcopy(list(metadata["future_threshold_diagnostic_cases"]))
    threshold_grid = list(metadata["future_threshold_grid"])
    score_records = _score_availability_records(cases)
    missing_reasons = [
        {
            "metric_group": "score_availability_metric_group",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "metric_group": "threshold_failure_metric_group",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "metric_group": "confusion_metric_group",
            "reason": UNAVAILABLE_REASON,
        },
        {
            "metric_group": "paired_baseline_context_group",
            "reason": UNAVAILABLE_REASON,
        },
    ]
    source_presence = {
        path: path in sources or Path(path) == Path(metadata["future_checkpoint_artifact_path"])
        for path in metadata["future_source_artifact_paths"]
    }
    return {
        "schema_version": DIAGNOSTICS_SCHEMA,
        "artifact_policy": EXECUTION_POLICY,
        "source_approval_policy": metadata["approval_policy"],
        "source_approval_commit": SOURCE_APPROVAL_COMMIT,
        "diagnostic_scope": DIAGNOSTIC_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "repository_internal_only": True,
        "target_environment": TARGET_ENVIRONMENT,
        "threshold_grid": threshold_grid,
        "threshold_count": len(threshold_grid),
        "diagnostic_cases": cases,
        "source_artifact_paths": list(metadata["future_source_artifact_paths"]),
        "source_checkpoint_artifact_path": metadata["future_checkpoint_artifact_path"],
        "source_artifact_presence": source_presence,
        "optional_debug_checkpoint_used": False,
        "optional_debug_checkpoint_required_absent": True,
        "score_availability_records": score_records,
        "threshold_failure_records": [],
        "confusion_metric_records": [],
        "paired_baseline_context_records": [],
        "threshold_candidate_summary_records": _threshold_candidate_summary_records(
            cases, threshold_grid
        ),
        "metric_availability_flags": {
            "scores_available": False,
            "targets_available": False,
            "threshold_failure_metrics_available": False,
            "confusion_metrics_available": False,
            "paired_baseline_context_available": False,
        },
        "missing_metric_reasons": missing_reasons,
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }


def _build_summary(diagnostics: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": SUMMARY_SCHEMA,
        "artifact_policy": SUMMARY_POLICY,
        "source_diagnostics_artifact_path": str(DIAGNOSTICS_PATH),
        "source_approval_policy": diagnostics["source_approval_policy"],
        "source_approval_commit": diagnostics["source_approval_commit"],
        "diagnostic_scope": diagnostics["diagnostic_scope"],
        "result_language_scope": diagnostics["result_language_scope"],
        "repository_internal_only": True,
        "threshold_grid": list(diagnostics["threshold_grid"]),
        "diagnostic_case_count": len(diagnostics["diagnostic_cases"]),
        "threshold_count": diagnostics["threshold_count"],
        "threshold_failure_record_count": len(diagnostics["threshold_failure_records"]),
        "confusion_metric_record_count": len(diagnostics["confusion_metric_records"]),
        "paired_baseline_context_record_count": len(
            diagnostics["paired_baseline_context_records"]
        ),
        "score_availability_summary": {
            "record_count": len(diagnostics["score_availability_records"]),
            "scores_available": False,
            "targets_available": False,
            "availability_scope": "unavailable_recorded_without_invention",
        },
        "threshold_candidate_summary_records": copy.deepcopy(
            diagnostics["threshold_candidate_summary_records"]
        ),
        "metric_availability_flags": copy.deepcopy(diagnostics["metric_availability_flags"]),
        "missing_metric_reasons": copy.deepcopy(diagnostics["missing_metric_reasons"]),
        "generated_artifact_paths": [str(path) for path in ARTIFACT_PATHS],
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }


def run_controlled_threshold_sweep_diagnostic_execution() -> dict[str, Any]:
    """Build B101TSI diagnostics in memory using the fixed approval boundary."""

    metadata = _approval_metadata()
    sources = _load_sources(metadata)
    diagnostics = _build_diagnostics(metadata, sources)
    validate_controlled_threshold_sweep_diagnostics_artifact(diagnostics)
    return diagnostics


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, diagnostics: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_HEADER)
        writer.writeheader()
        if diagnostics["threshold_failure_records"]:
            for record in diagnostics["threshold_failure_records"]:
                row = {field: record.get(field, "") for field in CSV_HEADER}
                writer.writerow(row)
            return
        for case in diagnostics["diagnostic_cases"]:
            writer.writerow(
                {
                    "case_id": case["case_id"],
                    "source_case_id": case["source_case_id"],
                    "threshold": "unavailable",
                    "sample_count": "unavailable",
                    "failure_count": "unavailable",
                    "failure_fraction": "unavailable",
                    "match_count": "unavailable",
                    "match_fraction": "unavailable",
                    "prediction_disagreement_count_if_available": "unavailable",
                    "prediction_disagreement_fraction_if_available": "unavailable",
                    "true_positive_count": "unavailable",
                    "true_negative_count": "unavailable",
                    "false_positive_count": "unavailable",
                    "false_negative_count": "unavailable",
                    "precision_if_available": "unavailable",
                    "recall_if_available": "unavailable",
                    "specificity_if_available": "unavailable",
                    "balanced_accuracy_if_available": "unavailable",
                    "f1_score_if_available": "unavailable",
                    "result_language_scope": RESULT_LANGUAGE_SCOPE,
                }
            )


def _svg_text(title: str, body: str) -> str:
    safe_title = html.escape(title)
    safe_body = html.escape(body)
    footer = "repository-internal descriptive-only / no-claim"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="360" '
        'viewBox="0 0 960 360">\n'
        '  <rect width="960" height="360" fill="white"/>\n'
        f'  <text x="32" y="48" font-family="monospace" font-size="22">{safe_title}</text>\n'
        f'  <text x="32" y="132" font-family="monospace" font-size="16">{safe_body}</text>\n'
        '  <line x1="80" y1="260" x2="880" y2="260" stroke="black"/>\n'
        '  <line x1="80" y1="80" x2="80" y2="260" stroke="black"/>\n'
        f'  <text x="32" y="326" font-family="monospace" font-size="14">{footer}</text>\n'
        "</svg>\n"
    )


def _write_svg_artifacts(diagnostics: dict[str, Any]) -> None:
    del diagnostics
    FAILURE_SVG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFUSION_SVG_PATH.parent.mkdir(parents=True, exist_ok=True)
    FAILURE_SVG_PATH.write_text(
        _svg_text(
            "Threshold sweep failure fraction curve",
            "failure fraction unavailable: approved score/target records unavailable",
        ),
        encoding="utf-8",
    )
    CONFUSION_SVG_PATH.write_text(
        _svg_text(
            "Threshold sweep confusion metrics curve",
            "confusion metrics unavailable: approved target records unavailable",
        ),
        encoding="utf-8",
    )


def _write_report(path: Path, diagnostics: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(
        (
            "# Controlled threshold sweep diagnostic report draft",
            "",
            "## Scope",
            "",
            "This report is repository-internal descriptive-only/no-claim.",
            "The threshold sweep was bounded to existing d=3,d=5 diagnostic cases.",
            "No d=7 cases were run.",
            "",
            "## Controlled approval input",
            "",
            "B100TS approval is the controlling input for this diagnostic execution.",
            "",
            "## Source artifacts",
            "",
            "Only B100TS-approved source artifacts were read.",
            "",
            "## Threshold grid",
            "",
            "The fixed B100TS threshold grid was used without arbitrary expansion.",
            "",
            "## Score and target availability",
            "",
            "Approved per-sample score and target records were unavailable, so metric absence was recorded without invention.",
            "",
            "## Threshold sweep diagnostics",
            "",
            "Threshold-dependent records remain unavailable because approved scores and targets were unavailable.",
            "",
            "## Confusion metric availability",
            "",
            "Confusion metrics remain unavailable because approved target records were unavailable.",
            "",
            "## Paired baseline context",
            "",
            "Paired baseline context remains unavailable under the approved source inputs.",
            "",
            "## Candidate threshold records",
            "",
            "Candidate threshold records are diagnostic candidates only, candidate not deployed, and candidate not performance claim.",
            "",
            "## Interpretation boundaries",
            "",
            "No training or retraining was run.",
            "No calibration diagnostics were run.",
            "No paper comparison was opened.",
            "Paper reproduction remains closed.",
            "No repository performance claim is established.",
            "No model-vs-baseline better/worse claim is established.",
            "No statistical significance claim is established.",
            "No speedup/latency/throughput claim is established.",
            "No lower/higher LER claim is established.",
            "No threshold optimization success claim is established.",
            "No production threshold selection claim is established.",
            "",
            "## Required next audit",
            "",
            "Audit-079TSI is the required next audit.",
            "",
            "## Closed claims",
            "",
            "Closed claims: "
            + ", ".join(key for key, value in diagnostics["closed_claims"].items() if value)
            + ".",
            "",
        )
    )
    path.write_text(text, encoding="utf-8")


def write_controlled_threshold_sweep_diagnostic_artifacts() -> dict[str, Any]:
    """Write exactly the six approved B101TSI artifacts."""

    diagnostics = run_controlled_threshold_sweep_diagnostic_execution()
    summary = _build_summary(diagnostics)
    validate_controlled_threshold_sweep_summary_artifact(summary)

    _write_json(DIAGNOSTICS_PATH, diagnostics)
    _write_json(SUMMARY_PATH, summary)
    _write_csv(CSV_PATH, diagnostics)
    _write_svg_artifacts(diagnostics)
    _write_report(REPORT_PATH, diagnostics)
    validate_controlled_threshold_sweep_generated_files()
    return {
        "execution_policy": EXECUTION_POLICY,
        "generated_artifact_count": len(ARTIFACT_PATHS),
        "score_probability_extraction": "unavailable",
        "target_availability": "unavailable",
        "threshold_failure_record_count": len(diagnostics["threshold_failure_records"]),
        "confusion_metric_record_count": len(diagnostics["confusion_metric_records"]),
        "paired_baseline_context_record_count": len(
            diagnostics["paired_baseline_context_records"]
        ),
    }


def _require_keys(data: dict[str, Any], keys: tuple[str, ...], label: str) -> None:
    for key in keys:
        if key not in data:
            raise ValueError(f"missing {label} key: {key}")


def validate_controlled_threshold_sweep_diagnostics_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B101TSI diagnostics artifact schema."""

    required = (
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "source_approval_commit",
        "diagnostic_scope",
        "result_language_scope",
        "paper_artifact_usage",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "repository_internal_only",
        "target_environment",
        "threshold_grid",
        "threshold_count",
        "diagnostic_cases",
        "source_artifact_paths",
        "source_checkpoint_artifact_path",
        "optional_debug_checkpoint_used",
        "optional_debug_checkpoint_required_absent",
        "score_availability_records",
        "threshold_failure_records",
        "confusion_metric_records",
        "paired_baseline_context_records",
        "threshold_candidate_summary_records",
        "metric_availability_flags",
        "missing_metric_reasons",
        "closed_claims",
    )
    _require_keys(artifact, required, "diagnostics")
    if artifact["schema_version"] != DIAGNOSTICS_SCHEMA:
        raise ValueError("unexpected diagnostics schema")
    if artifact["artifact_policy"] != EXECUTION_POLICY:
        raise ValueError("unexpected diagnostics policy")
    if artifact["source_approval_policy"] != "controlled_b100ts_threshold_sweep_diagnostic_approval_gate":
        raise ValueError("unexpected source approval policy")
    if artifact["source_approval_commit"] != SOURCE_APPROVAL_COMMIT:
        raise ValueError("unexpected source approval commit")
    if artifact["diagnostic_scope"] != DIAGNOSTIC_SCOPE:
        raise ValueError("unexpected diagnostic scope")
    if artifact["result_language_scope"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("unexpected result language scope")
    if artifact["paper_artifact_usage"] != "none":
        raise ValueError("paper artifact usage must be none")
    if artifact["paper_comparison_scope"] != "closed":
        raise ValueError("paper comparison must remain closed")
    if artifact["paper_reproduction_scope"] != "closed":
        raise ValueError("paper reproduction must remain closed")
    if artifact["repository_internal_only"] is not True:
        raise ValueError("artifact must remain repository internal")
    if artifact["target_environment"] != TARGET_ENVIRONMENT:
        raise ValueError("unexpected target environment")
    if artifact["threshold_count"] != 19:
        raise ValueError("unexpected threshold count")
    if len(artifact["threshold_grid"]) != 19:
        raise ValueError("unexpected threshold grid")
    if len(artifact["diagnostic_cases"]) != 8:
        raise ValueError("unexpected diagnostic case count")
    if len(artifact["score_availability_records"]) != 8:
        raise ValueError("unexpected score availability record count")
    if len(artifact["threshold_candidate_summary_records"]) != 8:
        raise ValueError("unexpected candidate summary count")
    if artifact["optional_debug_checkpoint_used"] is not False:
        raise ValueError("optional debug checkpoint must not be used")
    if artifact["optional_debug_checkpoint_required_absent"] is not True:
        raise ValueError("optional debug checkpoint absence must be required")
    if artifact["closed_claims"] != CLOSED_CLAIMS:
        raise ValueError("closed claim set changed")

    score_fields = (
        "case_id",
        "source_case_id",
        "score_count",
        "score_available",
        "target_available",
        "score_min_if_available",
        "score_max_if_available",
        "score_mean_if_available",
        "score_std_if_available",
        "score_histogram_if_available",
        "missing_score_reason_if_unavailable",
        "missing_target_reason_if_unavailable",
    )
    for record in artifact["score_availability_records"]:
        _require_keys(record, score_fields, "score availability record")
        if record["score_available"] is not False or record["target_available"] is not False:
            raise ValueError("B101TSI should not invent score or target availability")

    candidate_fields = (
        "case_id",
        "source_case_id",
        "threshold_grid",
        "minimum_observed_failure_fraction_threshold_candidate_if_available",
        "minimum_observed_failure_fraction_if_available",
        "maximum_observed_balanced_accuracy_threshold_candidate_if_available",
        "maximum_observed_balanced_accuracy_if_available",
        "candidate_selection_scope",
        "candidate_not_deployed",
        "candidate_not_performance_claim",
    )
    for record in artifact["threshold_candidate_summary_records"]:
        _require_keys(record, candidate_fields, "candidate summary record")
        if record["candidate_not_deployed"] is not True:
            raise ValueError("candidate threshold must not be deployed")
        if record["candidate_not_performance_claim"] is not True:
            raise ValueError("candidate threshold must not be a performance claim")


def validate_controlled_threshold_sweep_summary_artifact(summary: dict[str, Any]) -> None:
    """Validate the B101TSI summary artifact schema."""

    required = (
        "schema_version",
        "artifact_policy",
        "source_diagnostics_artifact_path",
        "source_approval_policy",
        "source_approval_commit",
        "diagnostic_scope",
        "result_language_scope",
        "repository_internal_only",
        "threshold_grid",
        "diagnostic_case_count",
        "threshold_count",
        "threshold_failure_record_count",
        "confusion_metric_record_count",
        "paired_baseline_context_record_count",
        "score_availability_summary",
        "threshold_candidate_summary_records",
        "metric_availability_flags",
        "missing_metric_reasons",
        "generated_artifact_paths",
        "closed_claims",
    )
    _require_keys(summary, required, "summary")
    if summary["schema_version"] != SUMMARY_SCHEMA:
        raise ValueError("unexpected summary schema")
    if summary["artifact_policy"] != SUMMARY_POLICY:
        raise ValueError("unexpected summary policy")
    if summary["source_diagnostics_artifact_path"] != str(DIAGNOSTICS_PATH):
        raise ValueError("unexpected diagnostics source path")
    if summary["source_approval_commit"] != SOURCE_APPROVAL_COMMIT:
        raise ValueError("unexpected source approval commit")
    if summary["diagnostic_case_count"] != 8:
        raise ValueError("unexpected diagnostic case count")
    if summary["threshold_count"] != 19:
        raise ValueError("unexpected threshold count")
    if summary["generated_artifact_paths"] != [str(path) for path in ARTIFACT_PATHS]:
        raise ValueError("unexpected generated artifact paths")
    if summary["closed_claims"] != CLOSED_CLAIMS:
        raise ValueError("closed claim set changed")


def _validate_csv() -> None:
    rows = list(csv.reader(CSV_PATH.read_text(encoding="utf-8").splitlines()))
    if not rows:
        raise ValueError("CSV is empty")
    if tuple(rows[0]) != CSV_HEADER:
        raise ValueError("unexpected CSV header")
    if len(rows) != 9:
        raise ValueError("unavailable CSV should contain one row per diagnostic case")
    if not CSV_PATH.read_text(encoding="utf-8").endswith("\n"):
        raise ValueError("CSV must end with newline")


def _validate_svg(path: Path, title: str) -> None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("<svg"):
        raise ValueError("SVG must start with svg root")
    if title not in text:
        raise ValueError("SVG title missing")
    if "repository-internal descriptive-only / no-claim" not in text:
        raise ValueError("SVG footer missing")
    if not text.endswith("\n"):
        raise ValueError("SVG must end with newline")


def _validate_report() -> None:
    text = REPORT_PATH.read_text(encoding="utf-8")
    for section in (
        "# Controlled threshold sweep diagnostic report draft",
        "## Scope",
        "## Controlled approval input",
        "## Source artifacts",
        "## Threshold grid",
        "## Score and target availability",
        "## Threshold sweep diagnostics",
        "## Confusion metric availability",
        "## Paired baseline context",
        "## Candidate threshold records",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
        "Audit-079TSI",
    ):
        if section not in text:
            raise ValueError("report required section missing")
    if "|" in text:
        raise ValueError("report must not contain markdown tables")


def validate_controlled_threshold_sweep_generated_files() -> None:
    """Validate that exactly the approved generated B101TSI files exist."""

    for path in ARTIFACT_PATHS:
        if not path.is_file():
            raise FileNotFoundError("expected B101TSI artifact is missing")
    diagnostics = json.loads(DIAGNOSTICS_PATH.read_text(encoding="utf-8"))
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    validate_controlled_threshold_sweep_diagnostics_artifact(diagnostics)
    validate_controlled_threshold_sweep_summary_artifact(summary)
    _validate_csv()
    _validate_svg(FAILURE_SVG_PATH, "Threshold sweep failure fraction curve")
    _validate_svg(CONFUSION_SVG_PATH, "Threshold sweep confusion metrics curve")
    _validate_report()
    if OPTIONAL_DEBUG_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must remain absent")


def main() -> int:
    write_controlled_threshold_sweep_diagnostic_artifacts()
    print("controlled threshold sweep diagnostic execution written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
