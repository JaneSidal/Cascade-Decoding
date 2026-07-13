"""Build paper-style BB baseline setup artifacts."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.codes.bb import (  # noqa: E402
    BBStimNoiseConfig,
    bb_logical_supports_to_observable_specs,
    build_bb_paper_baseline_setup,
    dependency_status,
    extract_bb_logical_supports,
    make_bb144_code_geometry,
    make_ldpc_dependency_error,
    run_bp_osd_baseline,
)


DEFAULT_OUTPUT = Path("artifacts/current_bb/paper_baseline/bb_paper_baseline_setup.json")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build paper-style BB BP-OSD baseline setup diagnostics."
    )
    parser.add_argument(
        "--mode",
        choices=("setup", "bp-osd"),
        default="setup",
        help="setup writes offline decoding metadata; bp-osd requires optional ldpc.",
    )
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--physical-error-rate", type=float, default=0.004)
    parser.add_argument("--shots", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=1780)
    parser.add_argument("--max-iter", type=int, default=64)
    parser.add_argument("--bp-method", default="minimum_sum")
    parser.add_argument("--schedule", default="parallel")
    parser.add_argument("--osd-method", default="OSD_CS")
    parser.add_argument("--osd-order", type=int, default=7)
    parser.add_argument("--omp-thread-count", type=int, default=1)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--allow-missing-ldpc",
        action="store_true",
        help="In bp-osd mode, write setup metadata instead of failing when ldpc is absent.",
    )
    return parser.parse_args()


def _noise_config(physical_error_rate: float) -> BBStimNoiseConfig:
    return BBStimNoiseConfig(
        after_clifford_depolarization=float(physical_error_rate),
        before_round_data_depolarization=float(physical_error_rate),
        before_measure_flip_probability=float(physical_error_rate),
        after_reset_flip_probability=float(physical_error_rate),
    )


def _write_json(path: Path, payload: dict[str, object]) -> None:
    full_path = REPO_ROOT / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run_from_args(args: argparse.Namespace) -> dict[str, object]:
    geometry = make_bb144_code_geometry()
    supports = extract_bb_logical_supports(geometry)
    z_specs = bb_logical_supports_to_observable_specs(supports.z_logicals)
    setup = build_bb_paper_baseline_setup(
        geometry=geometry,
        rounds=args.rounds,
        logical_observables=z_specs,
        noise=_noise_config(args.physical_error_rate),
    )
    payload = {
        **setup.metadata,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": args.mode,
        "output_path": str(args.output),
        "logical_support_metadata": dict(supports.metadata),
        "logical_count": int(supports.logical_count),
    }
    if args.mode == "bp-osd" and not dependency_status()["ldpc"]:
        payload["bp_osd_status"] = "missing_optional_ldpc_dependency"
        _write_json(args.output, payload)
        if not args.allow_missing_ldpc:
            raise make_ldpc_dependency_error()
    elif args.mode == "bp-osd":
        result = run_bp_osd_baseline(
            setup,
            shots=args.shots,
            seed=args.seed,
            max_iter=args.max_iter,
            bp_method=args.bp_method,
            schedule=args.schedule,
            osd_method=args.osd_method,
            osd_order=args.osd_order,
            omp_thread_count=args.omp_thread_count,
        )
        payload["bp_osd_status"] = "completed"
        payload["decode_result"] = {
            **result.metadata,
            "failures": int(result.failures),
            "observed_failure_rate": float(result.observed_failure_rate),
            "observable_accuracy": float(result.observable_accuracy),
        }
        _write_json(args.output, payload)
    else:
        payload["bp_osd_status"] = "setup_only"
        _write_json(args.output, payload)
    return payload


def main() -> None:
    payload = run_from_args(_parse_args())
    print(json.dumps(payload, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
