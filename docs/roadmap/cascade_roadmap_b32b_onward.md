# Cascade-Decoding Roadmap After B45B

## Current Project State

Current HEAD:

```text
c501559b7f7e9c0fb0a98efead47c41e34943a5a
```

Current package status:

- `CASCADE_DECODING_MD_SOURCE.zip` has been regenerated after documentation changes.
- `CASCADE_DECODING_MD_SOURCE.zip` remains untracked.
- `CASCADE_DECODING_MD_SOURCE.zip` must not be staged or committed unless explicitly approved.

Current approval boundary:

- No real benchmark has been approved.
- No runtime timing has been approved.
- No large-shot evaluation has been approved.
- No persistent result artifacts have been approved.
- No plot/table generation has been approved.
- No performance or paper reproduction claim has been approved.

## Completed Stages B33 Through B45B

| Stage | Type | Commit | Status | Allowed boundary | Still forbidden boundary |
| --- | --- | --- | --- | --- | --- |
| B33 | smoke | not recorded here | PASS | minimal supervised train smoke | real training, Dataset/DataLoader, checkpoint artifacts, benchmark execution, claims |
| Audit-011 | audit | not recorded here | PASS | boundary verification only | implementation changes, benchmark behavior, artifacts |
| B34 | policy | not recorded here | PASS | training artifact policy | artifact writing or checkpoint implementation |
| B35 | policy | not recorded here | PASS | evaluation interface policy | evaluation execution or LER claim |
| B35B | smoke | not recorded here | PASS | tiny evaluation smoke | benchmark result, artifacts, timing, claims |
| Audit-012 | audit | not recorded here | PASS | tiny evaluation boundary verification | optimizer/backward drift, artifacts, timing |
| B36 | policy | not recorded here | PASS | PyMatching comparison policy | comparison execution or better/worse claim |
| B36A | smoke | not recorded here | PASS | tiny PyMatching comparison smoke | model-vs-PyMatching performance claim |
| Audit-013 | audit | `009e186f39ab7b9eb95892f3ad1769d1e425cf19` | PASS | PyMatching comparison smoke boundary audit | timing, artifacts, comparison claims |
| B37 | policy | not recorded here | PASS | benchmark harness policy | benchmark execution, result artifacts, timing |
| B37A | implementation skeleton | `847ad69` | PASS | benchmark harness skeleton | timing, result artifacts, large shots, claims |
| Audit-014 | audit | no commit | PASS | benchmark skeleton boundary audit | implementation drift |
| B38 | smoke | `cd95429` | PASS | benchmark dry-run smoke | real benchmark execution, result artifacts, claims |
| Audit-015 | audit | no commit | PASS | benchmark dry-run boundary audit | dry-run treated as result |
| B39 | policy | `e9bf35b` | PASS | checkpoint format policy | checkpoint implementation beyond policy |
| B40 recovery | smoke | `bf1507f` | PASS | checkpoint tempfile save/load smoke | committed checkpoints, optimizer/scheduler/EMA state |
| Audit-016 | audit | no commit | PASS | checkpoint smoke boundary audit | checkpoint artifact drift |
| B41 | policy | `5905a14` | PASS | training loop policy | real training loop implementation |
| B42 | implementation skeleton | `ac22027` | PASS | bounded training loop skeleton, `max_steps <= 2` | real training run, Dataset/DataLoader, artifacts, claims |
| Audit-017 | audit | no commit | PASS | bounded loop boundary audit | training-scope drift |
| B43 | policy | `c634e34` | PASS | statistical evaluation policy | statistical evaluation execution, large shots, claims |
| B43A | implementation skeleton | `4d411c6` | PASS | statistical result schema | intervals on real data, sampling, model execution, artifacts |
| Audit-018 | audit | no commit | PASS | statistical result schema boundary audit | evaluation-scope drift |
| B43B | smoke | `9f354d3` | PASS | synthetic Wilson interval smoke | real statistical evaluation, real samples, claims |
| Audit-019 | audit | no commit | PASS | synthetic interval boundary audit | interval behavior promoted to result |
| B44 | policy | `754f975` | PASS | runtime timing policy | timing implementation, speed claims, timing artifacts |
| B44A recovery | implementation skeleton | `ec821cb` | PASS | runtime timing schema skeleton | timer calls, measured runtime values, artifacts, claims |
| Audit-020 | audit | no commit | PASS | runtime timing schema boundary audit | timing implementation drift |
| B45 | policy | `43ce5f6` | PASS | real benchmark candidate policy | benchmark implementation, execution, timing, artifacts, claims |
| B45A | implementation skeleton | `c31a18aed4f4667a9a49736e305ffa60fb4fd7f8` | PASS | benchmark candidate config schema, schema-only caps/gates validation | execution, timing, artifacts, plots/tables, claims |
| Audit-021 | audit | no commit | PASS | benchmark candidate config schema boundary audit | hidden execution, timing, artifacts, claim drift |
| B45B | implementation skeleton | `c501559b7f7e9c0fb0a98efead47c41e34943a5a` | PASS | benchmark candidate dry-run metadata, metadata-only expansion | execution, timing, artifacts, plots/tables, claims |
| Audit-022 | audit | no commit | PASS | benchmark candidate dry-run boundary audit | dry-run promoted to benchmark execution |

## Current Architecture Boundary

### Base And Package Boundary

- Base import remains torch-free.
- Training namespace import remains torch-free.
- Benchmark namespace import remains dependency-free.
- Checkpoint namespace import remains torch-free.
- Evaluation namespace import remains dependency-free.

### Training Boundary

- One-step `torch_train_step` primitive exists.
- Bounded loop skeleton exists with `max_steps <= 2`.
- No real training run is approved.
- No Dataset/DataLoader path is approved.
- No persistent training artifacts are approved.

### Evaluation Boundary

- Tiny evaluation smoke exists.
- Tiny LER values are smoke-only sanity.
- Statistical result schema exists.
- Synthetic Wilson interval smoke exists.
- No real statistical evaluation is approved.
- No large-shot evaluation is approved.
- No performance claim is approved.

### PyMatching Boundary

- Tiny PyMatching comparison smoke exists.
- No better/worse comparison is approved.
- No PyMatching performance claim is approved.
- No benchmark result is approved.

### Benchmark Boundary

- Benchmark config skeleton exists.
- Benchmark dry-run metadata exists.
- Runtime timing schema exists.
- `BenchmarkCandidateConfig` exists.
- `BenchmarkCandidateCaps` and closed gates exist.
- `BenchmarkCandidateDryRunPlan` exists.
- `BenchmarkCandidateDryRunCase` exists.
- Candidate config can be expanded into metadata-only dry-run cases.
- Dry-run expansion is metadata-only across task / memory_basis / distance / rounds.
- The first candidate remains tiny schema/dry-run only.
- No sampling is performed by the candidate dry-run path.
- No model inference is performed by the candidate dry-run path.
- No PyMatching execution is performed by the candidate dry-run path.
- No LER/statistical evaluation execution is performed by the candidate dry-run path.
- No runtime timing is performed by the candidate dry-run path.
- No artifacts are written by the candidate dry-run path.
- No plots/tables are generated by the candidate dry-run path.
- No benchmark, performance, or reproduction claim is approved.
- No real benchmark execution is approved.
- No runtime timing is approved.
- No result artifacts are approved.
- No plots/tables are approved.
- No speedup claim is approved.

### Checkpoint Boundary

- Checkpoint schema exists.
- Checkpoint save/load smoke uses tempfile only.
- `torch.save` and `torch.load` are isolated in the checkpoint `torch_io` module.
- No checkpoint artifacts remain in the repository.
- No trained checkpoint is approved.
- Optimizer, scheduler, and EMA checkpoint state remain unapproved.

## Next Recommended Stages

### B45C-policy

Bounded tiny execution candidate policy gate.

Boundary:

- docs-only
- must specify whether B45C may execute anything
- no timing
- no artifacts
- no claim unless separately approved

### Audit After B45C-policy

Verify that the B45C approval boundary remains explicit and does not silently authorize timing, artifacts, plots/tables, or claims.

### B45C

Optional bounded tiny execution candidate only if explicitly approved.

Boundary:

- very small fixed caps
- must remain bounded
- no timing
- no artifacts
- no plots/tables
- no performance claim

### Audit After B45C

Verify that any tiny execution remains bounded and is not represented as a benchmark result.

### Later

Real benchmark execution only after explicit approval and audit.

## Risk If Skipped

| Stage | Risk |
| --- | --- |
| B45A skipped | Real benchmark candidate configuration may become ad-hoc; required caps, model provenance, task/noise/seed/statistical/timing/artifact fields may be missing or inconsistent. |
| Audit after B45A skipped | Schema may accidentally permit execution, timing, artifacts, or claim fields without approval. |
| B45B skipped | Benchmark candidate plan may not be dry-run validated before execution; invalid caps or missing metadata may be discovered only during real runs. |
| B45B dry-run skipped or not audited | Execution-like behavior may enter before metadata gates are validated. |
| Roadmap not updated after B45B | Future batches may confuse metadata-only dry-run with real benchmark execution. |
| B45C-policy skipped | Tiny execution may open without a clear approval boundary. |
| B45C done too broadly | Tiny execution may be mistaken for a benchmark result. |
| Timing/artifacts/claims added during B45C | The project may accidentally cross into real benchmark territory without audit. |

## Required Staging Decisions

- B45A must be schema-only.
- Audit after B45A must be separate.
- B45B must remain dry-run metadata validation only.
- Audit after B45B must be separate.
- B45C must require separate approval and must remain bounded.
- Real benchmark execution must require explicit approval and audit.
- Runtime timing, result artifacts, plots/tables, and performance language each require separate approval gates.

### Still Forbidden

The following remain forbidden until separately approved:

```text
real benchmark execution
runtime timing
large-shot evaluation
persistent result artifacts
result tables or plots
unbounded training loop
epoch loop
Dataset/DataLoader
trained checkpoint use
optimizer/scheduler/EMA checkpoint state
model-vs-PyMatching performance claim
LER improved
benchmark result
speedup
runtime improvement
paper reproduction claim
trained model performance claim
```

The forbidden phrases above are recorded only as policy boundaries. They are not claims about project results.

## Markdown Source Package Policy

- `CASCADE_DECODING_MD_SOURCE.zip` is regenerated after docs/markdown changes.
- `CASCADE_DECODING_MD_SOURCE.zip` remains untracked.
- `CASCADE_DECODING_MD_SOURCE.zip` must not be staged or committed.

## Safe Language

Allowed language:

```text
smoke passed
boundary validated
controlled generator
minimal supervised train smoke
tiny evaluation smoke
tiny PyMatching comparison smoke
benchmark harness policy
benchmark dry-run metadata
runtime timing schema
statistical result schema
synthetic interval smoke
real benchmark candidate policy
benchmark candidate config schema
benchmark candidate dry-run metadata
no benchmark execution
no performance claim
```

Forbidden language without future approval:

```text
training started
model learned
LER improved
benchmark result
PyMatching outperformed
speedup
faster than PyMatching
runtime improvement
state-of-the-art
production-ready
trained model performance
paper reproduction
```
