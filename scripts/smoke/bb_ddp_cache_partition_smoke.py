"""Validate disjoint rank slices from one shuffled BB disk-cache batch."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_ROOT = REPO_ROOT / "scripts"
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))

import torch  # noqa: E402

import run_bb_training_diagnostic as diagnostic  # noqa: E402


def main() -> None:
    with TemporaryDirectory() as temporary_directory:
        cache_path = Path(temporary_directory)
        shots = 16
        shard_name = "shard_000000.pt"
        torch.save(
            {
                "schema_version": diagnostic.SAMPLE_CACHE_SHARD_SCHEMA_VERSION,
                "shard_index": 0,
                "shots": shots,
                "tensors": {
                    "raw_detector_bits": torch.arange(shots, dtype=torch.float32).reshape(shots, 1),
                    "gt_obs": torch.zeros((shots, 1), dtype=torch.float32),
                },
            },
            cache_path / shard_name,
        )
        (cache_path / "manifest.json").write_text(
            json.dumps(
                {
                    "schema_version": diagnostic.SAMPLE_CACHE_SCHEMA_VERSION,
                    "model_input": "raw-detector-mlp",
                    "rounds": 6,
                    "physical_error_rate": 0.002,
                    "shard_size": shots,
                    "shards": [{"index": 0, "file": shard_name, "shots": shots}],
                }
            ),
            encoding="utf-8",
        )
        readers = [
            diagnostic.BBDiskSampleCache(
                path=cache_path,
                model_input="raw-detector-mlp",
                rounds=6,
                physical_error_rate=0.002,
                batch_size=2,
                device=torch.device("cpu"),
                generator=torch.Generator(device="cpu").manual_seed(19),
                distributed_rank=rank,
                distributed_world_size=4,
            )
            for rank in range(4)
        ]
        first_global_batch = [
            int(value)
            for reader in readers
            for value in reader.next_batch()["raw_detector_bits"].reshape(-1).tolist()
        ]
        second_global_batch = [
            int(value)
            for reader in readers
            for value in reader.next_batch()["raw_detector_bits"].reshape(-1).tolist()
        ]
        assert len(first_global_batch) == len(set(first_global_batch)) == 8
        assert len(second_global_batch) == len(set(second_global_batch)) == 8
        assert set(first_global_batch).isdisjoint(second_global_batch)
    print("bb ddp cache partition smoke ok")


if __name__ == "__main__":
    main()
