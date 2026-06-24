"""Controlled B98TRR bounded retraining curve interpretation report."""

from __future__ import annotations

import copy
from dataclasses import dataclass
import json
from pathlib import Path
import statistics
from typing import Any, Final


SOURCE_EXECUTION_COMMIT: Final[str] = "2a19f8b99ed1d9d872ae1d475981abd1b0b6f1ff"
SOURCE_HISTORY_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_history.json"
)
SOURCE_SUMMARY_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_summary.json"
)
SOURCE_REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_retraining_curve_diagnostic_report_draft.md"
)
INTERPRETATION_PATH: Final[Path] = Path(
    "artifacts/training_diagnostics/controlled_bounded_retraining_curve_interpretation.json"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_retraining_curve_interpretation_report.md"
)
OPTIONAL_CHECKPOINT_PATH: Final[Path] = Path(
    "artifacts/checkpoints/checkpoint_bounded_retraining_debug.pt"
)
SCHEMA_VERSION: Final[str] = "controlled_bounded_retraining_curve_interpretation_v0"
ARTIFACT_POLICY: Final[str] = "controlled_b98trr_bounded_retraining_curve_interpretation_report"
SOURCE_HISTORY_POLICY: Final[str] = "controlled_b97tri_bounded_retraining_curve_plotting_execution"
SOURCE_SUMMARY_POLICY: Final[str] = (
    "controlled_b97tri_bounded_retraining_curve_plotting_execution_summary"
)
SOURCE_APPROVAL_POLICY: Final[str] = (
    "controlled_b96tr_bounded_retraining_curve_plotting_approval_gate"
)
SOURCE_APPROVAL_COMMIT: Final[str] = "e5cf278ad1e1694018c0569a5977a084f961adea"
INTERPRETATION_SCOPE: Final[str] = (
    "bounded_retraining_curve_repository_internal_descriptive_interpretation"
)
RETRAINING_SCOPE: Final[str] = "bounded_d3_d5_training_debug_with_curve_plotting"
RESULT_LANGUAGE_SCOPE: Final[str] = "descriptive_only_no_claim"
GENERATED_ARTIFACT_PATHS: Final[tuple[str, ...]] = (
    str(INTERPRETATION_PATH),
    str(REPORT_PATH),
)
REQUIRED_NEXT_DIAGNOSTICS: Final[tuple[str, ...]] = (
    "threshold_sweep_diagnostic",
    "calibration_diagnostic",
    "paired_outcome_breakdown",
    "per_sample_logits_probability_target_export_gate",
    "predecoder_syndrome_density_diagnostic",
    "paper_aligned_d7_after_metric_interpretation",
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
    "no_production_ready_checkpoint_claim": True,
}


@dataclass(frozen=True)
class _Sources:
    history: dict[str, Any]
    summary: dict[str, Any]
    report_text: str


def get_bounded_retraining_curve_interpretation_policy() -> dict[str, Any]:
    """Return fixed B98TRR interpretation policy metadata without side effects."""

    return {
        "schema_version": "bounded_retraining_curve_interpretation_policy_v0",
        "artifact_policy": ARTIFACT_POLICY,
        "source_history_artifact_path": str(SOURCE_HISTORY_PATH),
        "source_summary_artifact_path": str(SOURCE_SUMMARY_PATH),
        "source_report_artifact_path": str(SOURCE_REPORT_PATH),
        "generated_artifact_paths": list(GENERATED_ARTIFACT_PATHS),
        "interpretation_scope": INTERPRETATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "repository_internal_only": True,
        "expected_artifact_inventory_count": 55,
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }


def _load_json(path: Path) -> dict[str, Any]:
    if path not in (SOURCE_HISTORY_PATH, SOURCE_SUMMARY_PATH):
        raise ValueError("B98TRR only reads fixed B97TRI JSON source artifacts")
    return json.loads(path.read_text(encoding="utf-8"))


def _load_report(path: Path) -> str:
    if path != SOURCE_REPORT_PATH:
        raise ValueError("B98TRR only reads the fixed B97TRI diagnostic report draft")
    return path.read_text(encoding="utf-8")


def _validate_history(history: dict[str, Any]) -> None:
    required = (
        "schema_version",
        "artifact_policy",
        "source_approval_policy",
        "source_approval_commit",
        "retraining_scope",
        "result_language_scope",
        "paper_artifact_usage",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "repository_internal_only",
        "optional_debug_checkpoint_created",
        "epoch_records",
        "metric_availability_flags",
        "missing_metric_reasons",
        "closed_claims",
    )
    for key in required:
        if key not in history:
            raise ValueError(f"missing history key: {key}")
    if history["schema_version"] != "controlled_bounded_retraining_curve_history_v0":
        raise ValueError("unexpected history schema")
    if history["artifact_policy"] != SOURCE_HISTORY_POLICY:
        raise ValueError("unexpected history policy")
    if history["source_approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("unexpected source approval policy")
    if history["source_approval_commit"] != SOURCE_APPROVAL_COMMIT:
        raise ValueError("unexpected source approval commit")
    if history["retraining_scope"] != RETRAINING_SCOPE:
        raise ValueError("unexpected retraining scope")
    if history["result_language_scope"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("unexpected result language scope")
    if history["paper_artifact_usage"] != "none":
        raise ValueError("paper artifact usage must be none")
    if history["paper_comparison_scope"] != "closed":
        raise ValueError("paper comparison must remain closed")
    if history["paper_reproduction_scope"] != "closed":
        raise ValueError("paper reproduction must remain closed")
    if history["repository_internal_only"] is not True:
        raise ValueError("history must remain repository internal")
    if history["optional_debug_checkpoint_created"] is not False:
        raise ValueError("optional debug checkpoint must not be created")
    records = history["epoch_records"]
    if not isinstance(records, list) or not 1 <= len(records) <= 10:
        raise ValueError("epoch record count must be in [1, 10]")
    flags = history["metric_availability_flags"]
    if flags.get("loss_curve_available") is not True:
        raise ValueError("loss curve must be available")
    if flags.get("accuracy_curve_available") is not True:
        raise ValueError("accuracy curve must be available")
    if "positive_class_metrics_available" not in flags:
        raise ValueError("positive metric availability flag is required")
    if flags.get("per_sample_export_created") is not False:
        raise ValueError("per-sample export must not exist")
    for record in records:
        for field in ("train_loss", "validation_loss", "train_accuracy", "validation_accuracy"):
            if not isinstance(record.get(field), (int, float)):
                raise ValueError(f"{field} must be numeric in source history")


def _validate_summary(summary: dict[str, Any]) -> None:
    required = (
        "schema_version",
        "artifact_policy",
        "source_history_artifact_path",
        "source_approval_policy",
        "source_approval_commit",
        "retraining_scope",
        "result_language_scope",
        "repository_internal_only",
        "optional_debug_checkpoint_created",
        "metric_availability_flags",
        "missing_metric_reasons",
        "closed_claims",
    )
    for key in required:
        if key not in summary:
            raise ValueError(f"missing summary key: {key}")
    if summary["schema_version"] != "controlled_bounded_retraining_curve_summary_v0":
        raise ValueError("unexpected summary schema")
    if summary["artifact_policy"] != SOURCE_SUMMARY_POLICY:
        raise ValueError("unexpected summary policy")
    if summary["source_history_artifact_path"] != str(SOURCE_HISTORY_PATH):
        raise ValueError("unexpected source history path")
    if summary["source_approval_policy"] != SOURCE_APPROVAL_POLICY:
        raise ValueError("unexpected source approval policy")
    if summary["source_approval_commit"] != SOURCE_APPROVAL_COMMIT:
        raise ValueError("unexpected source approval commit")
    if summary["retraining_scope"] != RETRAINING_SCOPE:
        raise ValueError("unexpected retraining scope")
    if summary["result_language_scope"] != RESULT_LANGUAGE_SCOPE:
        raise ValueError("unexpected result language scope")
    if summary["repository_internal_only"] is not True:
        raise ValueError("summary must remain repository internal")
    if summary["optional_debug_checkpoint_created"] is not False:
        raise ValueError("optional debug checkpoint must not be created")


def _validate_source_report(text: str) -> None:
    for required in (
        "# Controlled bounded retraining curve diagnostic report draft",
        "## Scope",
        "## Training and validation curves",
        "## Required next audit",
    ):
        if required not in text:
            raise ValueError("B97TRI report continuity check failed")


def _load_and_validate_sources() -> _Sources:
    history = _load_json(SOURCE_HISTORY_PATH)
    summary = _load_json(SOURCE_SUMMARY_PATH)
    report_text = _load_report(SOURCE_REPORT_PATH)
    _validate_history(history)
    _validate_summary(summary)
    _validate_source_report(report_text)
    return _Sources(history=history, summary=summary, report_text=report_text)


def _availability_label(history: dict[str, Any]) -> str:
    flags = history["metric_availability_flags"]
    if flags.get("positive_class_metrics_available") and flags.get("balanced_accuracy_available"):
        return "available"
    if flags.get("positive_class_metrics_available") or flags.get("balanced_accuracy_available"):
        return "partial"
    return "unavailable"


def _delta_label(records: list[dict[str, Any]], field: str) -> str:
    values = [float(record[field]) for record in records]
    if len(values) < 2:
        return "single_point_only"
    delta = values[-1] - values[0]
    if delta < 0:
        return "final_below_initial_descriptive_delta"
    if delta > 0:
        return "final_above_initial_descriptive_delta"
    return "final_equal_initial_descriptive_delta"


def _gap_label(records: list[dict[str, Any]]) -> str:
    gaps = [
        abs(float(record["train_loss"]) - float(record["validation_loss"]))
        for record in records
    ]
    if not gaps:
        return "unavailable"
    if statistics.fmean(gaps) == 0:
        return "zero_gap_descriptive_state"
    return "nonzero_gap_descriptive_state"


def _record(
    *,
    record_id: str,
    record_type: str,
    source_metric_group: str,
    descriptive_observation: str,
    supporting_fields: tuple[str, ...],
) -> dict[str, Any]:
    return {
        "record_id": record_id,
        "record_type": record_type,
        "source_metric_group": source_metric_group,
        "descriptive_observation": descriptive_observation,
        "supporting_fields": list(supporting_fields),
        "claim_boundary": "repository_internal_descriptive_only_no_claim",
    }


def _curve_interpretation_records(history: dict[str, Any]) -> list[dict[str, Any]]:
    records = history["epoch_records"]
    positive_status = _availability_label(history)
    return [
        _record(
            record_id="loss_curve_record",
            record_type="curve_availability_and_delta",
            source_metric_group="loss_curve_metrics",
            descriptive_observation=f"loss_curve_available_with_{_delta_label(records, 'validation_loss')}",
            supporting_fields=("train_loss", "validation_loss", "epoch_records"),
        ),
        _record(
            record_id="accuracy_curve_record",
            record_type="curve_availability_and_delta",
            source_metric_group="accuracy_curve_metrics",
            descriptive_observation=f"accuracy_curve_available_with_{_delta_label(records, 'validation_accuracy')}",
            supporting_fields=("train_accuracy", "validation_accuracy", "epoch_records"),
        ),
        _record(
            record_id="positive_metric_availability_record",
            record_type="metric_availability",
            source_metric_group="positive_class_metrics",
            descriptive_observation=f"positive_metric_availability_is_{positive_status}",
            supporting_fields=("metric_availability_flags", "missing_metric_reasons"),
        ),
        _record(
            record_id="train_validation_gap_record",
            record_type="descriptive_gap_state",
            source_metric_group="loss_curve_metrics",
            descriptive_observation=f"train_validation_gap_is_{_gap_label(records)}",
            supporting_fields=("train_loss", "validation_loss"),
        ),
        _record(
            record_id="checkpoint_selection_record",
            record_type="checkpoint_policy_state",
            source_metric_group="training_configuration_metrics",
            descriptive_observation="optional_debug_checkpoint_not_created_and_selection_claim_closed",
            supporting_fields=("optional_debug_checkpoint_created", "closed_claims"),
        ),
        _record(
            record_id="missing_metric_record",
            record_type="missing_metric_state",
            source_metric_group="metric_availability",
            descriptive_observation="missing_metric_reasons_recorded_without_inventing_values",
            supporting_fields=("missing_metric_reasons",),
        ),
    ]


def _metric_availability_interpretation(history: dict[str, Any]) -> dict[str, Any]:
    flags = history["metric_availability_flags"]
    return {
        "loss_curve_availability": "available" if flags["loss_curve_available"] else "unavailable",
        "accuracy_curve_availability": "available" if flags["accuracy_curve_available"] else "unavailable",
        "positive_metric_availability": _availability_label(history),
        "per_sample_export_created": False,
        "interpretation_boundary": "descriptive_only_no_claim",
    }


def build_bounded_retraining_curve_interpretation_artifact() -> dict[str, Any]:
    """Build the B98TRR interpretation artifact from fixed B97TRI sources."""

    sources = _load_and_validate_sources()
    records = sources.history["epoch_records"]
    artifact = {
        "schema_version": SCHEMA_VERSION,
        "artifact_policy": ARTIFACT_POLICY,
        "source_history_policy": SOURCE_HISTORY_POLICY,
        "source_summary_policy": SOURCE_SUMMARY_POLICY,
        "source_execution_commit": SOURCE_EXECUTION_COMMIT,
        "source_history_artifact_path": str(SOURCE_HISTORY_PATH),
        "source_summary_artifact_path": str(SOURCE_SUMMARY_PATH),
        "interpretation_scope": INTERPRETATION_SCOPE,
        "result_language_scope": RESULT_LANGUAGE_SCOPE,
        "paper_artifact_usage": "none",
        "paper_comparison_scope": "closed",
        "paper_reproduction_scope": "closed",
        "repository_internal_only": True,
        "optional_debug_checkpoint_created": False,
        "source_epoch_record_count": len(records),
        "source_loss_curve_availability": "available",
        "source_accuracy_curve_availability": "available",
        "source_positive_metric_availability": _availability_label(sources.history),
        "generated_artifact_paths": list(GENERATED_ARTIFACT_PATHS),
        "curve_interpretation_records": _curve_interpretation_records(sources.history),
        "metric_availability_interpretation": _metric_availability_interpretation(
            sources.history
        ),
        "recommended_next_diagnostics": list(REQUIRED_NEXT_DIAGNOSTICS),
        "closed_claims": copy.deepcopy(CLOSED_CLAIMS),
    }
    validate_bounded_retraining_curve_interpretation_artifact(artifact)
    return artifact


def _write_json(path: Path, value: dict[str, Any]) -> None:
    if path != INTERPRETATION_PATH:
        raise ValueError("B98TRR only writes the fixed interpretation JSON")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _report_text(artifact: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# Controlled bounded retraining curve interpretation report",
            "",
            "## Scope",
            "",
            "This report is repository-internal descriptive-only/no-claim material.",
            "",
            "## Controlled inputs",
            "",
            "B97TRI history and summary artifacts are the only metric sources.",
            "No retraining was re-run in B98TRR.",
            "No evaluation was run in B98TRR.",
            "",
            "## Source curve availability",
            "",
            "The source loss curve is available.",
            "The source accuracy curve is available.",
            "Positive metric availability is partial.",
            "",
            "## Descriptive curve interpretation",
            "",
            "Curve interpretation records are descriptive-only/no-claim and require follow-up diagnostics before downstream interpretation.",
            "",
            "## Metric availability interpretation",
            "",
            "Missing metric state is recorded without inventing unavailable values.",
            "",
            "## Remaining diagnostic gaps",
            "",
            "Threshold sweep, calibration, paired outcome, and pre-decoder metrics remain recommended next diagnostics.",
            "",
            "## Recommended next diagnostics",
            "",
            "Recommended diagnostics include threshold_sweep_diagnostic, calibration_diagnostic, paired_outcome_breakdown, per_sample_logits_probability_target_export_gate, predecoder_syndrome_density_diagnostic, and paper_aligned_d7_after_metric_interpretation.",
            "",
            "## Interpretation boundaries",
            "",
            "No d=7 training was run.",
            "No paper comparison was opened.",
            "Paper reproduction remains closed.",
            "The optional debug checkpoint was not created.",
            "No repository performance claim is established.",
            "No model-vs-baseline better/worse claim is established.",
            "No statistical significance claim is established.",
            "No speedup/latency/throughput claim is established.",
            "No lower/higher LER claim is established.",
            "No production-ready checkpoint claim is established.",
            "",
            "## Required next audit",
            "",
            "Audit-076TRR is required before any downstream use.",
            "",
            "## Closed claims",
            "",
            "Closed claims remain encoded in the interpretation JSON.",
            "",
        ]
    )


def _write_report(path: Path, artifact: dict[str, Any]) -> None:
    if path != REPORT_PATH:
        raise ValueError("B98TRR only writes the fixed report path")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_report_text(artifact), encoding="utf-8")


def write_bounded_retraining_curve_interpretation_artifacts() -> dict[str, Any]:
    """Write exactly the two approved B98TRR artifacts."""

    if INTERPRETATION_PATH.exists() or REPORT_PATH.exists():
        raise FileExistsError("B98TRR artifacts already exist")
    if OPTIONAL_CHECKPOINT_PATH.exists():
        raise FileExistsError("optional debug checkpoint must not exist")
    artifact = build_bounded_retraining_curve_interpretation_artifact()
    _write_json(INTERPRETATION_PATH, artifact)
    _write_report(REPORT_PATH, artifact)
    validate_bounded_retraining_curve_interpretation_generated_files()
    return {
        "status": "written",
        "generated_artifact_count": 2,
        "optional_debug_checkpoint_created": False,
    }


def validate_bounded_retraining_curve_interpretation_artifact(artifact: dict[str, Any]) -> None:
    """Validate the B98TRR interpretation artifact schema."""

    required = (
        "schema_version",
        "artifact_policy",
        "source_history_policy",
        "source_summary_policy",
        "source_execution_commit",
        "source_history_artifact_path",
        "source_summary_artifact_path",
        "interpretation_scope",
        "result_language_scope",
        "paper_artifact_usage",
        "paper_comparison_scope",
        "paper_reproduction_scope",
        "repository_internal_only",
        "optional_debug_checkpoint_created",
        "source_epoch_record_count",
        "source_loss_curve_availability",
        "source_accuracy_curve_availability",
        "source_positive_metric_availability",
        "generated_artifact_paths",
        "curve_interpretation_records",
        "metric_availability_interpretation",
        "recommended_next_diagnostics",
        "closed_claims",
    )
    for key in required:
        if key not in artifact:
            raise ValueError(f"missing B98TRR artifact key: {key}")
    if artifact["schema_version"] != SCHEMA_VERSION:
        raise ValueError("unexpected interpretation schema")
    if artifact["artifact_policy"] != ARTIFACT_POLICY:
        raise ValueError("unexpected interpretation policy")
    if artifact["source_history_policy"] != SOURCE_HISTORY_POLICY:
        raise ValueError("unexpected source history policy")
    if artifact["source_summary_policy"] != SOURCE_SUMMARY_POLICY:
        raise ValueError("unexpected source summary policy")
    if artifact["source_execution_commit"] != SOURCE_EXECUTION_COMMIT:
        raise ValueError("unexpected source execution commit")
    if artifact["interpretation_scope"] != INTERPRETATION_SCOPE:
        raise ValueError("unexpected interpretation scope")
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
    if artifact["optional_debug_checkpoint_created"] is not False:
        raise ValueError("optional debug checkpoint must not be created")
    if artifact["source_epoch_record_count"] != 10:
        raise ValueError("B98TRR expects the audited ten-epoch B97TRI source")
    if artifact["source_loss_curve_availability"] != "available":
        raise ValueError("loss curve availability drifted")
    if artifact["source_accuracy_curve_availability"] != "available":
        raise ValueError("accuracy curve availability drifted")
    if artifact["source_positive_metric_availability"] != "partial":
        raise ValueError("positive metric availability drifted")
    if artifact["generated_artifact_paths"] != list(GENERATED_ARTIFACT_PATHS):
        raise ValueError("generated artifact path drift")
    record_ids = {record.get("record_id") for record in artifact["curve_interpretation_records"]}
    for record_id in (
        "loss_curve_record",
        "accuracy_curve_record",
        "positive_metric_availability_record",
        "train_validation_gap_record",
        "checkpoint_selection_record",
        "missing_metric_record",
    ):
        if record_id not in record_ids:
            raise ValueError(f"missing interpretation record: {record_id}")
    for record in artifact["curve_interpretation_records"]:
        for key in (
            "record_id",
            "record_type",
            "source_metric_group",
            "descriptive_observation",
            "supporting_fields",
            "claim_boundary",
        ):
            if key not in record:
                raise ValueError("interpretation record schema drift")
        if record["claim_boundary"] != "repository_internal_descriptive_only_no_claim":
            raise ValueError("interpretation record claim boundary drift")
    for diagnostic in REQUIRED_NEXT_DIAGNOSTICS:
        if diagnostic not in artifact["recommended_next_diagnostics"]:
            raise ValueError(f"missing recommended diagnostic: {diagnostic}")
    if artifact["closed_claims"] != CLOSED_CLAIMS:
        raise ValueError("closed claims drifted")


def _validate_report_file() -> None:
    text = REPORT_PATH.read_text(encoding="utf-8")
    required = (
        "# Controlled bounded retraining curve interpretation report",
        "## Scope",
        "## Controlled inputs",
        "## Source curve availability",
        "## Descriptive curve interpretation",
        "## Metric availability interpretation",
        "## Remaining diagnostic gaps",
        "## Recommended next diagnostics",
        "## Interpretation boundaries",
        "## Required next audit",
        "## Closed claims",
        "repository-internal descriptive-only/no-claim",
        "B97TRI history and summary artifacts are the only metric sources.",
        "No retraining was re-run in B98TRR.",
        "No evaluation was run in B98TRR.",
        "No d=7 training was run.",
        "No paper comparison was opened.",
        "Paper reproduction remains closed.",
        "The optional debug checkpoint was not created.",
        "No repository performance claim is established.",
        "No model-vs-baseline better/worse claim is established.",
        "No statistical significance claim is established.",
        "No speedup/latency/throughput claim is established.",
        "No lower/higher LER claim is established.",
        "No production-ready checkpoint claim is established.",
        "Audit-076TRR",
    )
    for item in required:
        if item not in text:
            raise ValueError(f"report missing required text: {item}")
    if "|" in text:
        raise ValueError("report must not contain Markdown tables")


def validate_bounded_retraining_curve_interpretation_generated_files() -> None:
    """Validate the two B98TRR generated artifacts."""

    if not INTERPRETATION_PATH.is_file():
        raise FileNotFoundError(str(INTERPRETATION_PATH))
    if not REPORT_PATH.is_file():
        raise FileNotFoundError(str(REPORT_PATH))
    if OPTIONAL_CHECKPOINT_PATH.exists():
        raise ValueError("optional debug checkpoint must not exist")
    artifact = json.loads(INTERPRETATION_PATH.read_text(encoding="utf-8"))
    validate_bounded_retraining_curve_interpretation_artifact(artifact)
    _validate_report_file()
    inventory_count = sum(1 for path in Path("artifacts").rglob("*") if path.is_file())
    if inventory_count != 55:
        raise ValueError("artifact inventory count must be 55 after B98TRR")


def main() -> int:
    write_bounded_retraining_curve_interpretation_artifacts()
    print("bounded retraining curve interpretation report written")
    return 0


__all__ = [
    "get_bounded_retraining_curve_interpretation_policy",
    "build_bounded_retraining_curve_interpretation_artifact",
    "write_bounded_retraining_curve_interpretation_artifacts",
    "validate_bounded_retraining_curve_interpretation_artifact",
    "validate_bounded_retraining_curve_interpretation_generated_files",
]


if __name__ == "__main__":
    raise SystemExit(main())
