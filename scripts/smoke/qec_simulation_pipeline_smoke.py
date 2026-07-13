"""Smoke for the standard QEC simulation wrapper pipeline."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cascade_decoding.circuits import CircuitConfig, make_surface_code_memory_circuit  # noqa: E402
from cascade_decoding.evaluation.metrics import logical_error_rate, logical_failure_count  # noqa: E402
from cascade_decoding.noise import make_noise_config  # noqa: E402
from cascade_decoding.evaluation.ler_plot import load_failure_rate_rows  # noqa: E402
from cascade_decoding.plotting import run_ler_plot  # noqa: E402
from cascade_decoding.simulation import sample_surface_code_memory, sample_to_dataset  # noqa: E402


def main() -> None:
    circuit = CircuitConfig(distance=3, rounds=3, memory_basis="x")
    noise = make_noise_config(physical_error_rate=0.001)
    stim_circuit = make_surface_code_memory_circuit(circuit, noise)
    assert stim_circuit.num_detectors > 0
    assert stim_circuit.num_observables == 1

    sample = sample_surface_code_memory(
        circuit=circuit,
        noise=noise,
        shots=4,
        seed=123,
    )
    dataset = sample_to_dataset(sample)
    assert dataset.metadata["distance"] == 3
    assert dataset.metadata["shots"] == 4
    assert getattr(dataset.detector_lattice, "shape", None)[0] == 4
    assert getattr(dataset.observable_flips, "shape", None)[0] == 4

    failures = logical_failure_count(dataset.observable_flips, dataset.observable_flips)
    assert failures == 0
    assert logical_error_rate(failures=failures, shots=4) == 0.0

    if load_failure_rate_rows():
        artifact = run_ler_plot()
        assert artifact["schema_version"] == "ler_plot_v0"
        assert artifact["plots"]
    print("qec simulation pipeline smoke ok")


if __name__ == "__main__":
    main()
