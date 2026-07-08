from pathlib import Path

from cascade_decoding.evaluation.post_repair_per_sample_export_retry_approval import (
    get_post_repair_per_sample_export_retry_approval_metadata,
    validate_post_repair_per_sample_export_retry_approval_metadata,
)


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"

B115_ARTIFACTS = [
    ARTIFACTS / "per_sample_diagnostics" / "controlled_targeted_interface_repair.json",
    ARTIFACTS / "reports" / "targeted_interface_repair_report.md",
]

B117_ARTIFACTS = [
    ARTIFACTS / "per_sample_diagnostics" / "controlled_post_repair_per_sample_export_records.jsonl",
    ARTIFACTS / "per_sample_diagnostics" / "controlled_post_repair_per_sample_export_summary.json",
    ARTIFACTS / "tables" / "post_repair_per_sample_export_availability_table.csv",
    ARTIFACTS / "reports" / "post_repair_per_sample_export_report.md",
]

OPTIONAL_DEBUG_CHECKPOINT = (
    ARTIFACTS / "checkpoints" / "checkpoint_bounded_retraining_debug.pt"
)

INIT_FILE = ROOT / "src" / "cascade_decoding" / "evaluation" / "__init__.py"


def _count_artifacts() -> int:
    return sum(1 for path in ARTIFACTS.rglob("*") if path.is_file())


def main() -> None:
    metadata = get_post_repair_per_sample_export_retry_approval_metadata()
    validate_post_repair_per_sample_export_retry_approval_metadata(metadata)

    for artifact in B115_ARTIFACTS:
        assert artifact.exists()

    for artifact in B117_ARTIFACTS:
        assert not artifact.exists()

    assert not OPTIONAL_DEBUG_CHECKPOINT.exists()
    assert _count_artifacts() == 80

    init_text = INIT_FILE.read_text(encoding="utf-8")
    assert "post_repair_per_sample_export_retry_approval" not in init_text

    print("post-repair per-sample export retry approval smoke ok")


if __name__ == "__main__":
    main()
