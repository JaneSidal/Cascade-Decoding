# Cascade-Decoding Master Plan

## Project

Cascade-Decoding is a clean-room paper-faithful Cascade reference repository.

The first target remains Surface Code memory decoding. Broader code families,
native backends, and external integration adapters remain future work unless a
later approval gate explicitly changes scope.

## Current Status

```text
repository performance pipeline audited complete through Audit-058
```

Current audited HEAD after B80 and Audit-058:

```text
549fadb71fe3f6bddd63b0b2b244cc9a1fea4c9a
```

The current outputs are bounded controlled artifacts only. They are repository
artifacts for workflow validation and repository-internal descriptive records,
not benchmark conclusions, not paper reproduction, and not evidence for
model-vs-baseline or repo-vs-paper conclusions.

Current normal status after B80 and Audit-058:

```text
?? CASCADE_DECODING_MD_SOURCE.zip
?? artifacts/
```

Current approved artifact inventory count:

```text
17
```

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

The bounded implementation path from B49 through B80 established a controlled
artifact pipeline around existing smoke-scale workflows:

| Range | Summary |
| --- | --- |
| B49-B54 | Approval gates, checkpoint dry-run and bounded checkpoint handoff behavior. |
| B55-B60 | Controlled training/evaluation gate structure and safe artifact policies. |
| B61-B66 | Same-sample summaries, bounded estimate/curve artifacts, and neutral presentation artifacts. |
| B67-B68 | Runtime timing approval gate and raw bounded smoke-scale timing artifact. |
| B69 | Final bounded report draft generated from existing approved artifacts only. |
| B73-B75 | Controlled paper-reference metadata, comparability matrix, and measured-comparison report draft. |
| B77-B80 | Repository performance approval gate, descriptive evaluation artifact, summary artifact, and report draft. |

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
B73 controlled paper-reference metadata artifact
B74 controlled comparability matrix artifact
B75 controlled measured-comparison report draft artifact
B78 controlled repository performance evaluation artifact
B79 controlled repository performance summary artifact
B80 controlled repository performance report draft artifact
```

## Completed Audit Summary

Audit-039 through Audit-047 audited the later bounded pipeline stages, including
training boundary gates, artifact inventory, runtime timing policy, and final
claim-language safety.

Measured-comparison extension status:

```text
B73 controlled paper reference extraction: complete
Audit-051: PASS
B74 controlled comparability matrix: complete
Audit-052: PASS
B75 controlled measured comparison report draft: complete
Audit-053: PASS
```

The B73-B75 measured-comparison pipeline is audited complete through Audit-053.
It supports controlled paper-reference metadata, condition-alignment summary,
and non-comparability under current artifacts only. Metric-level comparison
remains closed, paper-result recreation is not assessed, and future protocol is
required before any aligned reproduction or metric-level comparison protocol.

Repository performance extension status:

```text
B77 repository performance evaluation approval gate: complete
Audit-055: PASS
B78 controlled repository performance evaluation execution: complete
Audit-056: PASS
B79 controlled repository performance summary: complete
Audit-057: PASS
B80 controlled repository performance report draft: complete
Audit-058: PASS
```

The B77-B80 repository performance pipeline is audited complete through
Audit-058. It records repository-internal descriptive records and a
claim-language-audited report draft under the current controlled dev-scale
artifacts only. It does not establish a repository performance claim, a
model-vs-baseline better/worse claim, speedup, latency, throughput, lower or
higher LER, statistical significance, paper reproduction, or repo-vs-paper
metric comparison.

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
repository-internal descriptive records
descriptive-only/no-claim
not statistically meaningful
no model-vs-baseline conclusion
no model-vs-PyMatching conclusion
no performance conclusion
no paper-level reproduction claim
future comparison requires comparability audit
future presentation artifacts require an approval gate
```

Current docs and artifacts must not state performance, speed, latency,
throughput, improvement, regression, paper reproduction, or comparative
conclusions.

## Next Roadmap

```text
B81 repository performance docs refresh
Audit-059 repository performance docs refresh audit
B82 controlled repository performance presentation artifacts or equivalent approved presentation gate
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
