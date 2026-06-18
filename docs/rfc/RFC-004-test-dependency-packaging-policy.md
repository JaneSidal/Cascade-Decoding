# RFC-004: Test, Dependency, Packaging, And Implementation-Readiness Policy

## 1. Status

```text
Status: Draft
Implementation: Not approved
Tests: Not approved
Benchmarks: Not approved
Performance claims: Not allowed
```

## 2. Purpose

RFC-004 defines policy for tests, dependency tiers, packaging, optional
dependencies, readiness gates, and documentation hygiene.

This RFC exists because Batches 1-8 produced a source skeleton, schema stubs,
Surface Code geometry smoke helpers, Stim validation and mapping smoke helpers,
model shape stubs, and adapter boundary shape traces. The project still lacks a
formal policy for how tests, dependencies, packaging, and implementation
readiness should be introduced.

RFC-004 is a policy document. It does not approve PyTorch implementation,
training, benchmarks, source-module expansion, packaging implementation, test
creation, dependency installation, or performance claims.

## 3. Current Project State

```text
RFC-001:
    paper-faithful Surface Code internal interface

RFC-002:
    unified decoder benchmark interface

RFC-003:
    PyTorch reference skeleton implementation plan

B1-B8:
    pure-Python skeleton and shape-trace phase completed
```

Current boundaries:

```text
no PyTorch model exists
no numerical forward exists
no training loop exists
no benchmarks exist
no formal test suite exists
no pyproject.toml exists
CASCADE_DECODING_MD_SOURCE.zip is markdown-only and excludes source code
```

The current source checks are inline smoke commands, not a committed test suite.

## 4. Testing Policy

Testing should proceed in staged levels.

```text
L0: inline smoke commands
    Current state.
    Python one-liners or here-doc smoke commands.
    Used before a formal test framework exists.

L1: smoke scripts
    Future optional stage.
    Reproducible scripts under scripts/smoke/.
    Still no pytest required.

L2: pytest smoke tests
    Future stage after dependency and packaging policy approval.
    Tests under tests/.
    May include schema, geometry, Stim validation, detector lattice, and shape
    trace coverage.

L3: numerical model smoke tests
    Future stage after PyTorch approval.
    Forward shape, no-NaN, BCE loss, and backward sanity checks.

L4: benchmark tests
    Future stage after RFC-005 or equivalent controlled benchmark policy.
    Controlled metrics only.
```

Current policy:

```text
L0 is allowed.
L1 is not automatically approved by RFC-004.
L2 is not automatically approved by RFC-004.
L3 is not automatically approved by RFC-004.
L4 is not automatically approved by RFC-004.
```

Each transition requires GPT review and user approval.

## 5. Dependency Policy

Dependency tiers:

```text
D0: Standard library only
    Always allowed for core schema and shape helpers.

D1: Stim optional
    Allowed only for Stim-specific validation and mapping functions.
    Stim must be imported inside functions.
    Package import must not fail if Stim is missing.

D2: PyTorch optional
    Not approved yet.
    Required only for future numerical model implementation.
    Must be introduced in a separate approved batch.

D3: PyMatching optional
    Not approved yet.
    Reserved for benchmark and baseline adapters.
    Must not be required by core package imports.

D4: pytest/dev dependencies
    Not approved yet.
    Reserved for formal tests after packaging policy approval.

D5: native backends
    CUDA, Triton, Kokkos, C++, pybind11, nanobind, and other native backends are
    future work only.
```

Package-level imports must remain lightweight. Optional heavy dependencies must
not be imported by package-level `__init__.py` files or ordinary core imports.

## 6. Packaging Policy

Current policy:

```text
Current import mode:
    PYTHONPATH=src

pyproject.toml:
    not yet approved

editable install:
    not yet approved

package metadata:
    not yet approved
```

Proposed future transition:

```text
Batch 10 candidate:
    introduce pyproject.toml
    define project metadata
    define optional dependencies
    enable editable install
```

RFC-004 does not create `pyproject.toml`. Packaging implementation requires a
separate approval.

## 7. Optional Dependency Design

Future optional dependency groups may use this candidate shape:

```text
[project.optional-dependencies]
stim = ["stim"]
torch = ["torch"]
pymatching = ["pymatching"]
dev = ["pytest"]
```

This is a policy candidate only.

Deferred decisions:

```text
exact dependency versions
CUDA-specific torch installation policy
minimum supported Python version
CI dependency matrix
```

No dependency is added by RFC-004.

## 8. Validation Failure Policy

Provisional failure behavior:

```text
Shape/schema smoke:
    invalid inputs should raise ValueError or TypeError.

Stim validation:
    validation functions should return structured results for expected
    validation failures.
    missing Stim should raise RuntimeError only when a Stim-specific function is
    called.

Future tests:
    smoke failures should be hard failures.

Future benchmarks:
    benchmark failures and confidence intervals are deferred to RFC-005.
```

The warning-vs-error split for full geometry validation remains open.

## 9. Implementation-Readiness Gates

Before PyTorch implementation can be approved, the project should satisfy or
explicitly defer:

```text
1. RFC-004 reviewed and committed.
2. Packaging/dependency decision made or explicitly deferred.
3. Smoke/test strategy chosen.
4. PyTorch optional dependency policy approved.
5. Minimal numerical scope defined.
6. No performance claims allowed.
7. No training before forward smoke passes.
```

Approval of RFC-004 alone does not approve PyTorch implementation.

## 10. Benchmark-Readiness Gates

Before benchmarks can be approved, the project should satisfy:

```text
1. RFC-005 benchmark protocol written and committed.
2. Metric definitions fixed.
3. Baseline decoder policies fixed.
4. Seed and sample-count policy fixed.
5. Result storage format fixed.
6. Confidence interval and reporting policy fixed.
```

LER claims remain prohibited until RFC-005 or an equivalent controlled benchmark
policy is approved.

## 11. Documentation And Zip Policy

Current documentation package rule:

```text
After documentation commits, regenerate CASCADE_DECODING_MD_SOURCE.zip.
```

The zip includes only markdown and planning documentation:

```text
README.md
AGENTS.md
HARNESS.md
CASCADE_DECODING_MASTER_PLAN.md
docs/**/*.md
```

The zip excludes source code and generated experiment artifacts.

The zip remains untracked and must not be staged or committed.

Source-only commits may regenerate the same markdown zip SHA. That is
acceptable because the zip excludes source code.

## 12. Proposed Next Roadmap After RFC-004

Candidate future steps, not approved by RFC-004:

```text
Batch 9 candidate:
    smoke script or test harness organization

Batch 10 candidate:
    pyproject.toml / packaging policy implementation

Batch 11 candidate:
    PyTorch minimal module skeleton

Batch 12 candidate:
    first numerical tensor forward smoke

Batch 13 candidate:
    tiny loss/backward sanity

RFC-005 candidate:
    controlled benchmark protocol
```

## 13. Open Questions

```text
pytest vs smoke scripts first
exact pyproject.toml timing
exact optional dependency groups
minimum supported Python version
Stim version policy
PyTorch CPU-only vs CUDA install policy
whether source smoke checks should become tests before PyTorch
validation warning/error split
CI policy
result artifact policy
```

## 14. Acceptance Criteria

RFC-004 is ready for review when it clearly records:

```text
testing levels
dependency tiers
packaging policy
optional dependency policy
validation failure policy
implementation-readiness gates
benchmark-readiness gates
zip/commit hygiene
open questions
no implementation approval
```

## 15. Change Report

```text
Files Changed:
    none

Files Created:
    docs/rfc/RFC-004-test-dependency-packaging-policy.md

Files Deleted:
    none

Decision Changes:
    none approved; RFC-004 proposes test, dependency, packaging, and readiness
    policy for GPT/user review

Interface Changes:
    none

Config Changes:
    none

Test Results:
    not run; documentation-only task

Documentation Changes:
    added RFC-004 draft

Git Status:
    to be reported by Codex after file creation

Need GPT Review:
    YES

Recommended Next Step:
    GPT RFC-004 review
```
