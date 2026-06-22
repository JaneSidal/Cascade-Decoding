# Performance Measurement And Paper Comparison Roadmap

## Current Boundary

The B68 timing artifact is a raw bounded smoke-scale timing record only.

It does not authorize speed, latency, throughput, benchmark, or performance
claims. It also does not authorize model-vs-PyMatching conclusions or paper
reproduction claims.

The B69 final bounded report draft is an existing-artifact draft. B71 through
B75 added controlled performance-measurement, paper-reference metadata,
comparability, and measured-report boundaries. Audit-053 passed the final
measured-comparison claim-language audit.

Current status:

```text
paper references extracted as controlled metadata only
comparability matrix condition-alignment only
measured comparison report draft condition-alignment and non-comparability only
no repo-vs-paper metric comparison
no paper reproduction claim
no repository performance claim
```

## Measurement Workflow

Performance measurement must proceed through explicit stages:

```text
approval gate
execution
audit
report draft
claim-language audit
```

No stage may skip directly from raw timing metadata to a conclusion.

## Paper Comparison Workflow

Paper comparison must proceed through:

```text
paper reference extraction
comparability matrix
measured comparison report
final claim audit
```

Reference papers may be future comparison targets:

```text
Chamberland et al. AI-based pre-decoders for surface codes
Gu et al. Scalable Neural Decoders / Cascade
```

Current repository artifacts do not claim to match or reproduce those papers.

The current bounded smoke-scale artifacts are not directly comparable for
metric-level paper comparison. Future protocol is required before any aligned
reproduction or metric-level comparison protocol.

## Terms To Keep Separate

| Term | Meaning |
| --- | --- |
| Raw timing record | Recorded execution metadata from an approved bounded timing run. |
| Component timing | Future approved measurement of a named component boundary. |
| LER estimate | Bounded logical-error-rate estimate artifact with no claim-language promotion. |
| Paper reference metric | Extracted metric from a cited paper with provenance. |
| Comparability claim | A future audited statement that two measurements can be compared under stated assumptions. |
| Reproduction claim | A future audited statement that a paper result was reproduced under compatible conditions. |

The current project does not make a reproduction claim.

## Required Comparability Dimensions

Direct comparison requires matching or explicitly accounting for:

```text
code family
task
noise model
distance
rounds
physical error rate
shots
hardware
precision
batch size
timing definition
LER definition
```

If any dimension differs, the comparison report must say so before any claim
language is considered.

## Roadmap

```text
B71 performance measurement approval gate: complete / audited
B72 bounded performance measurement execution: complete / audited
B73 paper reference extraction: complete / audited
B74 controlled comparability matrix: complete / audited
B75 measured comparison report draft: complete / audited
Audit-053 final measured-comparison claim audit: PASS
B76 measured-comparison docs refresh
Audit-054 measured-comparison docs refresh audit
```

After Audit-054, the measured-comparison documentation state is refreshed and
audited. Future work requires a new approval gate before any actual aligned
reproduction or metric-level comparison protocol.

Paper numerical results should not be copied into this repository unless a
later task includes clear provenance and explicit approval.
