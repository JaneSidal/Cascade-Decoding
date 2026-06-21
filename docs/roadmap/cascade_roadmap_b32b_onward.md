# Cascade-Decoding Roadmap After B45

## Current Project State

Current HEAD:

```text
43ce5f6bec48d2acb525a99e1d51ff6c05077841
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

## Completed Stages B33 Through B45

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

### B45A

Real benchmark candidate config schema.

Boundary:

- pure schema only
- no execution
- no timing
- no artifacts
- no claim

### Audit After B45A

Verify that the benchmark candidate schema remains metadata-only and does not permit hidden execution, timing, artifact writing, or claim fields.

### B45B

Real benchmark candidate dry-run.

Boundary:

- metadata only
- validates caps and gates
- no execution

### Audit After B45B

Verify that the dry-run remains metadata validation and does not become execution-like or artifact-producing.

### B45C

Optional tiny execution candidate only if separately approved.

Boundary:

- must remain bounded
- no timing unless separately approved
- no claim unless separately approved

### Later

Real benchmark execution only after explicit approval and audit.

## Risk If Skipped

| Stage | Risk |
| --- | --- |
| B45A skipped | Real benchmark candidate configuration may become ad-hoc; required caps, model provenance, task/noise/seed/statistical/timing/artifact fields may be missing or inconsistent. |
| Audit after B45A skipped | Schema may accidentally permit execution, timing, artifacts, or claim fields without approval. |
| B45B skipped | Benchmark candidate plan may not be dry-run validated before execution; invalid caps or missing metadata may be discovered only during real runs. |
| Audit after B45B skipped | Dry-run may silently become execution-like or artifact-producing. |
| B45C done too early | Tiny execution may be mistaken for benchmark result; performance language may leak before statistical/timing/artifact gates are fully enforced. |

## Required Staging Decisions

- B45A must be schema-only.
- Audit after B45A must be separate.
- B45B must remain dry-run metadata validation only.
- Audit after B45B must be separate.
- B45C must require separate approval and must remain bounded.
- Real benchmark execution must require explicit approval and audit.
- Runtime timing, result artifacts, plots/tables, and performance language each require separate approval gates.

## Still Forbidden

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
```

The forbidden phrases above are recorded only as policy boundaries. They are not claims about project results.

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
