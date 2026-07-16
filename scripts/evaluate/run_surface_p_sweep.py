"""Evaluate one trained Surface checkpoint across physical error rates."""

from __future__ import annotations
import argparse, csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from cascade_decoding.evaluation.evaluate_observable_decoder import evaluate_checkpoint

def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("checkpoint", type=Path)
    p.add_argument("--p-values", type=float, nargs="+", default=[.0001,.0002,.0005,.001,.002,.005])
    p.add_argument("--samples", type=int, default=100000); p.add_argument("--seed", type=int, default=1780)
    args = p.parse_args(); checkpoint = args.checkpoint.resolve(); model_dir = checkpoint.parent.parent
    output = model_dir / "evaluation/p_sweep"; output.mkdir(parents=True, exist_ok=True)
    import torch
    payload = torch.load(checkpoint, map_location="cpu", weights_only=False)
    distance = int(payload["geometry_config"]["distance"]); epoch = int(payload.get("epoch", 0))
    rows=[]
    for index, value in enumerate(args.p_values):
        noise={key: value for key in ("after_clifford_depolarization","after_reset_flip_probability","before_measure_flip_probability","before_round_data_depolarization")}
        row=evaluate_checkpoint(checkpoint_path=checkpoint, distance=distance, checkpoint_epoch=epoch, samples=args.samples, seed=args.seed+index, noise=noise)
        rows.append({"physical_error_rate":value,"logical_error_rate":row["observed_failure_rate"],"failure_count":row["failure_count"],"sample_count":row["sample_count"],"checkpoint_path":str(checkpoint)})
    (output/"ler_vs_p.json").write_text(json.dumps({"family":"surface","rows":rows},indent=2)+"\n")
    with (output/"ler_vs_p.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    try:
        import matplotlib.pyplot as plt
        x=[row["physical_error_rate"] for row in rows]
        y=[max(float(row["logical_error_rate"]),0.5/row["sample_count"]) for row in rows]
        fig,ax=plt.subplots(); ax.loglog(x,y,marker="o"); ax.grid(True,which="both")
        ax.set_xlabel("Physical error rate p"); ax.set_ylabel("Logical error rate")
        fig.tight_layout(); fig.savefig(output/"ler_vs_p.png",dpi=180); plt.close(fig)
    except ImportError:
        pass
    print(output/"ler_vs_p.csv")

if __name__ == "__main__": main()
