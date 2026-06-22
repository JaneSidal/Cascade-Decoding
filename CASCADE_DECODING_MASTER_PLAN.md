# Cascade-Decoding Master Plan

## Project

Cascade-Decoding is a clean-room paper-faithful Cascade reference repository.

The first target remains Surface Code memory decoding. Broader code families,
native backends, and external integration adapters remain future work unless a
later approval gate explicitly changes scope.

## Current Status

```text
final bounded artifact pipeline audited
```

Current audited HEAD:

```text
9f58cfcee939b950a490b83fa57b4c50aee86bd3
```

The current outputs are bounded smoke-scale artifacts only. They are controlled
repository artifacts for workflow validation, not benchmark conclusions, not
paper reproduction, and not evidence for model-vs-PyMatching conclusions.

## Primary Interfaces

### Benchmark Interface

Canonical benchmark contract:

```text
dets_and_obs -> pred_obs
```

or:

```text
dets + gt_obs -> pred_obs
```

### Model Internal Interface

Reference model path:

```text
raw detector lattice
embedding
geometry-aware convolution
check-to-data scatter
logical-support pooling
logical observable head
```

The benchmark interface and model internal interface remain separate.

## Completed Bounded Pipeline Summary

The bounded implementation path from B49 through B69 established a controlled
artifact pipeline around existing smoke-scale workflows:

| Range | Summary |
| --- | --- |
| B49-B54 | Approval gates, checkpoint dry-run and bounded checkpoint handoff behavior. |
| B55-B60 | Controlled training/evaluation gate structure and safe artifact policies. |
| B61-B66 | Same-sample summaries, bounded estimate/curve artifacts, and neutral presentation artifacts. |
| B67-B68 | Runtime timing approval gate and raw bounded smoke-scale timing artifact. |
| B69 | Final bounded report draft generated from existing approved artifacts only. |

Artifact-producing milestones:

```text
B51 checkpoint handoff artifact
B54 controlled training checkpoint artifact
B61 same-sample statistical summary artifact
B63 bounded LER estimate artifact
B65 bounded single-point curve artifact
B66 presentation table, plot, and report artifacts
B68 raw bounded runtime timing artifact
B69 final bounded report draft artifact
```

## Completed Audit Summary

Audit-039 through Audit-047 audited the later bounded pipeline stages, including
training boundary gates, artifact inventory, runtime timing policy, and final
claim-language safety.

Audit-047 result:

```text
final bounded artifact pipeline audited
```

The final report remains an existing-artifact draft with bounded smoke-scale
scope. It must not be promoted into project documentation, benchmark reporting,
paper comparison, or claim language without a later approved audit.

## Artifact Policy

The `artifacts/` directory is generated output storage. Approved artifacts are
untracked and must remain uncommitted. `CASCADE_DECODING_MD_SOURCE.zip` is also
untracked and regenerated only when a documentation batch requires it.

GitHub push safety rule:

```text
git push sends tracked source and documentation only
artifacts/ and CASCADE_DECODING_MD_SOURCE.zip remain untracked
```

## Claim-Language Boundary

Allowed language for current outputs:

```text
bounded smoke-scale
controlled artifact
existing-artifact draft
raw timing record
not statistically meaningful
no model-vs-PyMatching conclusion
no performance conclusion
no paper-level reproduction claim
future comparison requires comparability audit
```

Current docs and artifacts must not state performance, speed, latency,
throughput, improvement, regression, paper reproduction, or comparative
conclusions.

## Next Roadmap

```text
B70R docs refresh
Audit-048 docs refresh audit
B71 performance measurement approval gate
Audit-049
B72 bounded performance measurement execution
Audit-050
B73 paper reference extraction
Audit-051
B74 controlled comparability matrix
Audit-052
B75 measured comparison report draft
Audit-053 final measured-comparison claim audit
```

## Future Work

```text
BB Code support
qLDPC support
generalized convolution
C++ backend
CUDA backend
Kokkos backend
native bindings
TensorRT or other inference acceleration
Ising-Decoding adapter or backport
```
