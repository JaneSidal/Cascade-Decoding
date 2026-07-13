"""B173 bounded final LER-style diagnostic claim construction."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Final


GATE_ID: Final[str] = "B173PSXTR"
STATUS: Final[str] = "completed_bounded_final_ler_claim"
CURRENT_HEAD: Final[str] = "5a8473cd54cf00ea7b58036a3973af9be1264de9"
SOURCE_HEAD: Final[str] = CURRENT_HEAD
CLAIM_SCOPE: Final[str] = "bounded_8_record_diagnostic_ler_like_error_rate_only"
CLAIM_SAMPLE_COUNT: Final[int] = 8
PRE_GENERATION_ARTIFACT_COUNT: Final[int] = 189
POST_GENERATION_ARTIFACT_COUNT: Final[int] = 192
GENERATED_ARTIFACT_DELTA: Final[int] = 3

INPUT_B172_METRIC_ARTIFACT: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/"
    "bounded_metric_computation_and_report_consolidation.json"
)
JSON_PATH: Final[Path] = Path(
    "artifacts/per_sample_diagnostics/bounded_final_ler_claim.json"
)
TABLE_PATH: Final[Path] = Path(
    "artifacts/tables/bounded_final_ler_claim_table.csv"
)
REPORT_PATH: Final[Path] = Path(
    "artifacts/reports/bounded_final_ler_claim_report.md"
)
GENERATED_ARTIFACT_PATHS: Final[tuple[Path, ...]] = (
    JSON_PATH,
    TABLE_PATH,
    REPORT_PATH,
)
CLAIM_LIMITATIONS: Final[tuple[str, ...]] = (
    "only 8 bounded records",
    "not paper-level LER",
    "not benchmark",
    "not performance claim",
    "not d=7",
    "not threshold sweep",
    "not full dataset",
    "not larger-scale evaluation",
)
RECOMMENDED_NEXT_ACTIONS: Final[tuple[str, ...]] = (
    "inspect FN=4 / TP=0 behavior before making broader claims",
    "optionally run a larger bounded sample in a separate execution gate",
    "optionally compute confidence intervals only in a separate gate",
    "optionally plot bounded diagnostic outputs",
    "do not use this 8-record diagnostic as final paper-level LER",
)
CSV_COLUMNS: Final[tuple[str, ...]] = (
    "claim_scope",
    "claim_sample_count",
    "bounded_diagnostic_error_rate",
    "bounded_8_record_diagnostic_ler_like_error_rate",
    "bounded_exact_match_accuracy",
    "correct_count",
    "incorrect_count",
    "confusion_counts",
    "paper_level_ler_claim_allowed",
    "performance_claim_allowed",
    "benchmark_claim_allowed",
    "bounded_diagnostic_claim_allowed",
    "recommended_next_action",
)


def _root() -> Path:
    return Path(__file__).resolve().parents[3]


def _artifact_count() -> int:
    return sum(1 for path in (_root() / "artifacts").rglob("*") if path.is_file())


def _read_json(path: Path) -> dict[str, Any]:
    full_path = _root() / path
    if not full_path.is_file() or full_path.is_symlink():
        raise FileNotFoundError(f"B173 input artifact missing: {path}")
    return json.loads(full_path.read_text(encoding="utf-8"))


def _write_text(path: Path, text: str) -> None:
    full_path = _root() / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(text, encoding="utf-8")


def _validate_future_artifacts_absent() -> None:
    for path in GENERATED_ARTIFACT_PATHS:
        if (_root() / path).exists():
            raise FileExistsError(f"B173 artifact already exists: {path}")


def load_b172_metric_artifact() -> dict[str, Any]:
    """Load B172 metric artifact read-only for claim summarization."""

    artifact = _read_json(INPUT_B172_METRIC_ARTIFACT)
    validate_b172_metric_artifact(artifact)
    return artifact


def validate_b172_metric_artifact(artifact: dict[str, Any]) -> None:
    """Validate the bounded metric source without recomputing metrics."""

    if artifact.get("gate_id") != "B172PSXTR":
        raise ValueError("B173 input B172 gate mismatch")
    if artifact.get("metric_scope") != "bounded_8_record_diagnostic_only":
        raise ValueError("B173 input metric scope mismatch")
    expected_values = {
        "total_record_count": 8,
        "metric_ready_count": 8,
        "metric_computed_count": 8,
        "metric_blocked_count": 0,
        "correct_count": 4,
        "incorrect_count": 4,
        "accuracy": 0.5,
        "error_count": 4,
        "error_rate": 0.5,
        "binary_metric_status": "COMPUTED",
        "recall": 0.0,
        "balanced_accuracy": 0.5,
    }
    for key, expected in expected_values.items():
        if artifact.get(key) != expected:
            raise ValueError(f"B173 input B172 metric mismatch: {key}")
    if artifact.get("precision") is not None:
        raise ValueError("B173 input B172 precision mismatch")
    if artifact.get("f1") is not None:
        raise ValueError("B173 input B172 f1 mismatch")
    if artifact.get("confusion_counts") != {"fn": 4, "fp": 0, "tn": 4, "tp": 0}:
        raise ValueError("B173 input B172 confusion counts mismatch")
    if artifact.get("consolidation_summary", {}).get("actual_metrics_computed") is not True:
        raise ValueError("B173 input B172 computation status mismatch")


def build_bounded_metric_summary(b172_artifact: dict[str, Any]) -> dict[str, Any]:
    """Copy B172 metric values into the final claim summary."""

    validate_b172_metric_artifact(b172_artifact)
    return {
        "input_record_count": b172_artifact["total_record_count"],
        "metric_ready_input_count": b172_artifact["metric_ready_count"],
        "metric_computed_record_count": b172_artifact["metric_computed_count"],
        "metric_blocked_record_count": b172_artifact["metric_blocked_count"],
        "correct_count": b172_artifact["correct_count"],
        "incorrect_count": b172_artifact["incorrect_count"],
        "accuracy": b172_artifact["accuracy"],
        "error_count": b172_artifact["error_count"],
        "error_rate": b172_artifact["error_rate"],
        "binary_metric_status": b172_artifact["binary_metric_status"],
        "confusion_counts": b172_artifact["confusion_counts"],
        "precision": b172_artifact["precision"],
        "recall": b172_artifact["recall"],
        "f1": b172_artifact["f1"],
        "balanced_accuracy": b172_artifact["balanced_accuracy"],
        "metric_scope": b172_artifact["metric_scope"],
    }


def _claim_boundary() -> dict[str, bool]:
    return {
        "paper_level_ler_claim_allowed": False,
        "performance_claim_allowed": False,
        "benchmark_claim_allowed": False,
        "comparison_claim_allowed": False,
        "d7_claim_allowed": False,
        "threshold_claim_allowed": False,
        "larger_scale_claim_allowed": False,
        "full_dataset_claim_allowed": False,
        "bounded_diagnostic_claim_allowed": True,
    }


def _claim_text(summary: dict[str, Any]) -> str:
    return (
        "The bounded 8-record diagnostic LER-like error rate is "
        f"{summary['error_rate']}, with bounded exact-match accuracy "
        f"{summary['accuracy']}, using only the B172 bounded diagnostic "
        "metric artifact; this is not paper-level LER, not a benchmark, "
        "and not a performance claim."
    )


def build_bounded_final_ler_claim_artifact(
    b172_artifact: dict[str, Any],
) -> dict[str, Any]:
    """Build final bounded LER-style claim from copied B172 metrics."""

    summary = build_bounded_metric_summary(b172_artifact)
    claim = {
        "bounded_diagnostic_error_rate": summary["error_rate"],
        "bounded_8_record_diagnostic_ler_like_error_rate": summary["error_rate"],
        "bounded_exact_match_accuracy": summary["accuracy"],
        "claim_text": _claim_text(summary),
        "claim_status": "BOUNDED_DIAGNOSTIC_CLAIM_ONLY",
    }
    artifact = {
        "gate_id": GATE_ID,
        "status": STATUS,
        "current_head": CURRENT_HEAD,
        "source_head": SOURCE_HEAD,
        "input_b172_metric_artifact": str(INPUT_B172_METRIC_ARTIFACT),
        "claim_scope": CLAIM_SCOPE,
        "claim_sample_count": CLAIM_SAMPLE_COUNT,
        "bounded_metric_summary": summary,
        "bounded_ler_style_claim": claim,
        "claim_boundary": _claim_boundary(),
        "claim_limitations": list(CLAIM_LIMITATIONS),
        "recommended_next_actions": list(RECOMMENDED_NEXT_ACTIONS),
        "generated_artifact_paths": [str(path) for path in GENERATED_ARTIFACT_PATHS],
        "artifact_inventory_before": PRE_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_after": POST_GENERATION_ARTIFACT_COUNT,
        "artifact_inventory_delta": GENERATED_ARTIFACT_DELTA,
        "safety_checks": {
            "metrics_recomputed_in_b173": False,
            "metrics_not_recomputed_reason": "bounded_final_claim_summary_only",
            "no_model_inference": True,
            "no_checkpoint_loading_deserialization": True,
            "no_torch_stim_pymatching_execution": True,
            "no_training_retraining": True,
            "no_benchmark_timing_d7": True,
            "no_paper_comparison": True,
            "no_performance_claim": True,
            "no_raw_tensor_export": True,
            "no_docs_regeneration": True,
            "no_zip_regeneration": True,
            "no_evidence_zip": True,
            "no_new_samples": True,
            "no_target_modification": True,
            "no_prediction_or_score_modification": True,
        },
    }
    validate_bounded_final_ler_claim_artifact(artifact)
    return artifact


def validate_bounded_final_ler_claim_artifact(artifact: dict[str, Any]) -> None:
    required = {
        "gate_id",
        "status",
        "current_head",
        "source_head",
        "input_b172_metric_artifact",
        "claim_scope",
        "claim_sample_count",
        "bounded_metric_summary",
        "bounded_ler_style_claim",
        "claim_boundary",
        "claim_limitations",
        "recommended_next_actions",
        "safety_checks",
    }
    if not required <= set(artifact):
        raise ValueError("B173 artifact schema mismatch")
    if artifact["gate_id"] != GATE_ID:
        raise ValueError("B173 gate id mismatch")
    if artifact["claim_scope"] != CLAIM_SCOPE:
        raise ValueError("B173 claim scope mismatch")
    if artifact["claim_sample_count"] != CLAIM_SAMPLE_COUNT:
        raise ValueError("B173 claim sample count mismatch")
    summary = artifact["bounded_metric_summary"]
    claim = artifact["bounded_ler_style_claim"]
    if summary["input_record_count"] != 8:
        raise ValueError("B173 input record count mismatch")
    if summary["error_rate"] != 0.5 or summary["accuracy"] != 0.5:
        raise ValueError("B173 copied metric summary mismatch")
    if claim["bounded_diagnostic_error_rate"] != summary["error_rate"]:
        raise ValueError("B173 bounded diagnostic error rate mismatch")
    if claim["bounded_8_record_diagnostic_ler_like_error_rate"] != summary["error_rate"]:
        raise ValueError("B173 LER-style error rate mismatch")
    if claim["bounded_exact_match_accuracy"] != summary["accuracy"]:
        raise ValueError("B173 bounded accuracy mismatch")
    if "not paper-level LER" not in claim["claim_text"]:
        raise ValueError("B173 claim text missing paper-level limitation")
    if artifact["claim_boundary"] != _claim_boundary():
        raise ValueError("B173 claim boundary mismatch")
    for limitation in CLAIM_LIMITATIONS:
        if limitation not in artifact["claim_limitations"]:
            raise ValueError(f"B173 missing claim limitation: {limitation}")
    for action in RECOMMENDED_NEXT_ACTIONS:
        if action not in artifact["recommended_next_actions"]:
            raise ValueError(f"B173 missing recommended action: {action}")
    if artifact["safety_checks"]["metrics_recomputed_in_b173"] is not False:
        raise ValueError("B173 metrics recomputation check mismatch")
    for key, value in artifact["safety_checks"].items():
        if key in {"metrics_recomputed_in_b173", "metrics_not_recomputed_reason"}:
            continue
        if value is not True:
            raise ValueError(f"B173 safety check mismatch: {key}")


def build_bounded_final_ler_claim_table(artifact: dict[str, Any]) -> str:
    """Build B173 final claim CSV table."""

    validate_bounded_final_ler_claim_artifact(artifact)
    summary = artifact["bounded_metric_summary"]
    claim = artifact["bounded_ler_style_claim"]
    boundary = artifact["claim_boundary"]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerow(
        {
            "claim_scope": artifact["claim_scope"],
            "claim_sample_count": artifact["claim_sample_count"],
            "bounded_diagnostic_error_rate": claim["bounded_diagnostic_error_rate"],
            "bounded_8_record_diagnostic_ler_like_error_rate": claim[
                "bounded_8_record_diagnostic_ler_like_error_rate"
            ],
            "bounded_exact_match_accuracy": claim["bounded_exact_match_accuracy"],
            "correct_count": summary["correct_count"],
            "incorrect_count": summary["incorrect_count"],
            "confusion_counts": json.dumps(
                summary["confusion_counts"],
                sort_keys=True,
                separators=(",", ":"),
            ),
            "paper_level_ler_claim_allowed": str(
                boundary["paper_level_ler_claim_allowed"]
            ).lower(),
            "performance_claim_allowed": str(
                boundary["performance_claim_allowed"]
            ).lower(),
            "benchmark_claim_allowed": str(
                boundary["benchmark_claim_allowed"]
            ).lower(),
            "bounded_diagnostic_claim_allowed": str(
                boundary["bounded_diagnostic_claim_allowed"]
            ).lower(),
            "recommended_next_action": artifact["recommended_next_actions"][0],
        }
    )
    return output.getvalue()


def build_bounded_final_ler_claim_report(artifact: dict[str, Any]) -> str:
    """Build B173 final bounded claim Markdown report."""

    validate_bounded_final_ler_claim_artifact(artifact)
    summary = artifact["bounded_metric_summary"]
    claim = artifact["bounded_ler_style_claim"]
    lines = [
        "# B173PSXTR Bounded Final LER-Style Claim",
        "",
        "## Purpose",
        "Construct a final bounded diagnostic LER-style claim from the B172 bounded metric artifact without recomputing metrics.",
        "",
        "## Input",
        f"- B172 metric artifact: `{artifact['input_b172_metric_artifact']}`",
        "",
        "## Final Bounded Diagnostic Claim",
        f"- Claim scope: `{artifact['claim_scope']}`",
        f"- Claim sample count: {artifact['claim_sample_count']}",
        f"- Bounded diagnostic error rate: {claim['bounded_diagnostic_error_rate']}",
        f"- Bounded 8-record diagnostic LER-like error rate: {claim['bounded_8_record_diagnostic_ler_like_error_rate']}",
        f"- Bounded exact-match accuracy: {claim['bounded_exact_match_accuracy']}",
        f"- Exact claim text: {claim['claim_text']}",
        "",
        "## Bounded Metric Result",
        f"- Correct count: {summary['correct_count']}",
        f"- Incorrect count: {summary['incorrect_count']}",
        f"- Error count: {summary['error_count']}",
        f"- Accuracy: {summary['accuracy']}",
        f"- Error rate: {summary['error_rate']}",
        "",
        "## Confusion Count Interpretation",
        f"- Confusion counts: {summary['confusion_counts']}",
        "- The B172 bounded result has FN=4 and TP=0, so broader claims require separate follow-up inspection.",
        "",
        "## Claim Limitations",
    ]
    lines.extend(f"- {limitation}" for limitation in artifact["claim_limitations"])
    lines.extend(
        [
            "",
            "## Recommended Next Actions",
        ]
    )
    lines.extend(f"- {action}" for action in artifact["recommended_next_actions"])
    lines.extend(
        [
            "",
            "## Generated Artifacts",
            f"- `{JSON_PATH}`",
            f"- `{TABLE_PATH}`",
            f"- `{REPORT_PATH}`",
            "",
            "## Explicit Scope Statements",
            "- Metrics were not recomputed in B173.",
            "- This is not paper-level LER.",
            "- This is not a performance claim.",
            "- This is not a benchmark.",
            "- No model inference, checkpoint loading, torch/Stim/PyMatching execution, training, benchmarking, d=7 work, paper comparison, raw tensor export, docs regeneration, source zip regeneration, or evidence zip occurred.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_bounded_final_ler_claim_artifacts() -> dict[str, Any]:
    """Generate exactly the approved B173 final claim artifacts."""

    _validate_future_artifacts_absent()
    b172_artifact = load_b172_metric_artifact()
    artifact = build_bounded_final_ler_claim_artifact(b172_artifact)
    _write_text(JSON_PATH, json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    _write_text(TABLE_PATH, build_bounded_final_ler_claim_table(artifact))
    _write_text(REPORT_PATH, build_bounded_final_ler_claim_report(artifact))
    if _artifact_count() != POST_GENERATION_ARTIFACT_COUNT:
        raise ValueError("B173 artifact inventory after generation mismatch")
    return artifact


def main() -> None:
    write_bounded_final_ler_claim_artifacts()


if __name__ == "__main__":
    main()
