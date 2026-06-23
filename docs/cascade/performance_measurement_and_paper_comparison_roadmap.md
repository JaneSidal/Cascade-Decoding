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

B77 through B80 added a repository performance extension under explicit gates.
Audit-058 passed the repository performance report claim-language audit.


B83 through B85 added a repository-internal internal baseline interpretation
pipeline under explicit gates. Audit-063 passed the internal baseline
interpretation report claim-language audit.

Current status:

```text
paper references extracted as controlled metadata only
comparability matrix condition-alignment only
measured comparison report draft condition-alignment and non-comparability only
repository-internal dev-scale performance records generated under a controlled approval gate
repository performance summary descriptive-only/no-claim
repository performance report repository-internal descriptive observations only
internal baseline interpretation repository-internal descriptive-only/no-claim
no repo-vs-paper metric comparison
no paper reproduction claim
no repository performance claim
no preferential decoder conclusion
no model-vs-baseline better/worse claim
no statistical significance claim
```

## Measurement Workflow

Performance measurement must proceed through explicit stages:

```text
approval gate
execution
summary or report draft
audit
claim-language audit
```

No stage may skip directly from raw timing metadata or repository-internal
records to a conclusion.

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

## Repository Performance Workflow

Repository performance work currently proceeds through:

```text
B77 repository performance evaluation approval gate
B78 controlled repository performance evaluation execution
B79 controlled repository performance summary
B80 controlled repository performance report draft
Audit-058 claim-language audit
```

B79 provides descriptive-only repository-internal summaries. B80 is limited to
repository-internal descriptive observations. No repository performance claim,
model-vs-baseline better/worse claim, paper comparison, or paper reproduction
claim has been made.


## Internal Baseline Interpretation Workflow

Internal baseline interpretation proceeds through:

```text
B83 internal baseline interpretation approval gate
B84 controlled internal baseline interpretation artifact
B85 controlled internal baseline interpretation report draft
Audit-063 claim-language audit
```

This pipeline is repository-internal and descriptive-only/no-claim. No
preferential decoder conclusion, statistical significance, repository
performance claim, paper comparison, or paper reproduction has been established.

## Terms To Keep Separate

| Term | Meaning |
| --- | --- |
| Raw timing record | Recorded execution metadata from an approved bounded timing run. |
| Component timing | Future approved measurement of a named component boundary. |
| LER estimate | Bounded logical-error-rate estimate artifact with no claim-language promotion. |
| Repository-internal descriptive record | Controlled record used for internal reporting without metric-level interpretation. |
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
B77 repository performance evaluation approval gate: complete / audited
Audit-055 repository performance evaluation approval audit: PASS
B78 controlled repository performance evaluation execution: complete / audited
Audit-056 controlled repository performance evaluation audit: PASS
B79 controlled repository performance summary: complete / audited
Audit-057 controlled repository performance summary audit: PASS
B80 controlled repository performance report draft: complete / audited
Audit-058 repository performance report claim-language audit: PASS
B83 internal baseline interpretation approval gate: complete / audited
Audit-061 internal baseline interpretation approval audit: PASS
B84 controlled internal baseline interpretation artifact: complete / audited
Audit-062 internal baseline interpretation artifact audit: PASS
B85 controlled internal baseline interpretation report draft: complete / audited
Audit-063 internal baseline interpretation claim-language audit: PASS
B86 internal baseline interpretation docs refresh
Audit-064 internal baseline interpretation docs refresh audit
```

After Audit-064, the internal baseline interpretation documentation state is
refreshed and audited. Future work may proceed to larger-scale benchmark
planning or a paper-aligned comparison approval gate, but only under a separate
approval gate and claim-language audit.

Paper numerical results should not be copied into this repository unless a
later task includes clear provenance and explicit approval.
