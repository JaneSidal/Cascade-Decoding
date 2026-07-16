"""Collect per-p evaluation JSON files and generate CSV/JSON/PNG."""

from __future__ import annotations
import argparse, csv, json
from pathlib import Path

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--family", required=True)
    args = parser.parse_args()
    candidates = list(args.root.glob("p_*/metrics/*checkpoint_ler.json"))
    rows = []
    for path in candidates:
        artifact = json.loads(path.read_text())
        for record in artifact.get("checkpoint_ler", []):
            cfg = record.get("diagnostic_config", {})
            rows.append({
                "physical_error_rate": float(cfg["physical_error_rate"]),
                "logical_error_rate": float(record["observed_failure_rate"]),
                "failure_count": int(record["failure_count"]),
                "sample_count": int(record["sample_count"]),
                "checkpoint_path": record["checkpoint_path"],
            })
    rows.sort(key=lambda row: row["physical_error_rate"])
    if not rows:
        raise RuntimeError(f"no p-sweep records found below {args.root}")
    args.root.mkdir(parents=True, exist_ok=True)
    (args.root / "ler_vs_p.json").write_text(json.dumps({"family": args.family, "rows": rows}, indent=2) + "\n")
    with (args.root / "ler_vs_p.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    try:
        import matplotlib.pyplot as plt
        x = [row["physical_error_rate"] for row in rows]
        y = [max(row["logical_error_rate"], 0.5 / row["sample_count"]) for row in rows]
        fig, ax = plt.subplots(); ax.loglog(x, y, marker="o"); ax.grid(True, which="both")
        ax.set_xlabel("Physical error rate p"); ax.set_ylabel("Logical error rate")
        fig.tight_layout(); fig.savefig(args.root / "ler_vs_p.png", dpi=180); plt.close(fig)
    except ImportError:
        pass
    print(args.root / "ler_vs_p.csv")

if __name__ == "__main__": main()
