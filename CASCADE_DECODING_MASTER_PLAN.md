# Cascade-Decoding Master Plan

## Project

Cascade-Decoding is a clean-room paper-faithful Cascade reference repository.

The first target remains Surface Code memory decoding. Broader code families,
native backends, and external integration adapters remain future work unless a
later approval gate explicitly changes scope.

## Current Status

```text
bounded retraining diagnostics track audited complete through Audit-076TRR
```

Current audited HEAD after B98TRR and Audit-076TRR:

```text
283f9e88329ca480d52a915e22671eb6b278dd3a
```

The current outputs are controlled repository artifacts for workflow validation
and repository-internal descriptive records. They are not repository performance
claims, not preferential benchmark conclusions, not paper reproduction, and not
evidence for model-vs-baseline or repo-vs-paper conclusions.

Current normal status after B98TRR and Audit-076TRR:

```text
?? CASCADE_DECODING_MD_SOURCE.zip
?? artifacts/
```

Current approved artifact inventory count:

```text
55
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

The bounded implementation path from B49 through B89I established a controlled
artifact pipeline around existing smoke-scale and repository-internal workflows:

| Range | Summary |
| --- | --- |
| B49-B54 | Approval gates, checkpoint dry-run and bounded checkpoint handoff behavior. |
| B55-B60 | Controlled training/evaluation gate structure and safe artifact policies. |
| B61-B66 | Same-sample summaries, bounded estimate/curve artifacts, and neutral presentation artifacts. |
| B67-B68 | Runtime timing approval gate and raw bounded smoke-scale timing artifact. |
| B69 | Final bounded report draft generated from existing approved artifacts only. |
| B73-B75 | Controlled paper-reference metadata, comparability matrix, and measured-comparison report draft. |
| B77-B80 | Repository performance approval gate, descriptive evaluation artifact, summary artifact, and report draft. |
| B83-B85 | Internal baseline interpretation approval gate, interpretation artifact, and report draft. |
| B87-B89I | Larger-scale benchmark approval gate, controlled execution artifact, and integrated descriptive artifacts. |
| B96TR-B98TRR | Bounded d=3,d=5 retraining diagnostics approval, execution, and interpretation/report integration. |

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
B84 controlled internal baseline interpretation artifact
B85 controlled internal baseline interpretation report draft artifact
B88 controlled larger-scale benchmark execution artifact
B89I larger-scale benchmark summary, report, table, plot, and presentation artifacts
B97TRI bounded retraining curve history, summary, table, plots, and diagnostic report artifacts
B98TRR bounded retraining curve interpretation artifact and interpretation report
```

## Completed Audit Summary

Audit-039 through Audit-067I audited the later bounded pipeline stages,
including training boundary gates, artifact inventory, runtime timing policy,
claim-language safety, repository-internal performance tracks, and the
larger-scale benchmark track.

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
model-vs-baseline better/worse claim, speedup, latency, throughput, LER
direction, statistical significance, paper reproduction, or repo-vs-paper
metric comparison.

Internal baseline interpretation extension status:

```text
B83 internal baseline interpretation approval gate: complete
Audit-061: PASS
B84 controlled internal baseline interpretation artifact: complete
Audit-062: PASS
B85 controlled internal baseline interpretation report draft: complete
Audit-063: PASS
```

The B83-B85 internal baseline interpretation pipeline is audited complete
through Audit-063. It records repository-internal descriptive-only/no-claim
interpretation artifacts and a claim-language-audited report draft. It does not
establish a repository performance claim, a preferential decoder conclusion, a
model-vs-baseline better/worse claim, statistical significance, paper
comparison, or paper reproduction.

Larger-scale benchmark extension status:

```text
B87 larger-scale benchmark approval gate: complete
Audit-065: PASS
B88 controlled larger-scale benchmark execution: complete
Audit-066: PASS
B89I integrated larger-scale benchmark artifacts: complete
Audit-067I: PASS
```

The B87-B89I larger-scale benchmark track is audited complete through
Audit-067I. It records repository-internal descriptive-only/no-claim artifacts
from the approved first-stage larger-scale cases. It does not establish a
repository performance claim, a preferential decoder conclusion, a
model-vs-baseline better/worse claim, statistical significance,
speedup/latency/throughput claims, lower/higher LER claims, paper comparison,
or paper reproduction.

Bounded retraining diagnostics extension status:

```text
B96TR bounded retraining curve approval gate: complete
Audit-074TR: PASS
B97TRI controlled bounded retraining curve execution: complete
Audit-075TRI: PASS
B98TRR bounded retraining curve interpretation/report integration: complete
Audit-076TRR: PASS
```

The B96TR-B98TRR bounded d=3,d=5 retraining diagnostics track is audited
complete through Audit-076TRR. B97TRI recorded ten epoch records with loss
curve availability `available`, accuracy curve availability `available`,
positive metric availability `partial`, and optional debug checkpoint creation
set to `false`. B98TRR created curve interpretation artifacts, recorded
recommended next diagnostics, and did not re-run retraining, evaluation,
threshold/calibration execution, or paper comparison. This track remains
repository-internal descriptive-only/no-claim and does not establish repository
performance, model-vs-baseline better/worse, statistical significance,
speedup/latency/throughput, lower/higher LER, paper comparison, paper
reproduction, or production-ready checkpoint claims.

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
larger-scale benchmark track audited complete through Audit-067I
bounded retraining diagnostics track audited complete through Audit-076TRR
```

Current docs and artifacts must not state performance, speed, latency,
throughput, improvement, regression, paper reproduction, or comparative
conclusions. Speedup, latency, throughput, lower/higher LER, and paper
comparison language may appear only as closed/no-claim boundaries.

## Next Roadmap

```text
Audit-077TRD bounded retraining diagnostics docs refresh audit
threshold sweep diagnostic approval/execution
calibration diagnostic approval/execution
paired outcome breakdown
per-sample logits/probability/target export gate
predecoder syndrome-density diagnostic
paper-aligned d=7 only after metric interpretation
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
larger shots or expanded seeds only through a new approval gate
paper-aligned comparison only through an explicit approval gate
```
