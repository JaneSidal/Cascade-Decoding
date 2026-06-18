# RFC-002: Unified Decoder Benchmark Interface

## Status

Draft.

## Scope

Define the benchmark-facing interface shared by Cascade-Decoding and future adapters.

No implementation is approved by this RFC.

No benchmark result or performance claim is made.

---

## Project Decision

Canonical benchmark interface:

```text
dets_and_obs -> pred_obs
```

or:

```text
dets + gt_obs -> pred_obs
```

This interface is separate from the Cascade model internal interface.

---

## Meaning

```text
dets_and_obs: detector events with logical observables appended
dets: detector events only
gt_obs: ground-truth logical observables
pred_obs: predicted logical observables
```

---

## Adapter Policy

Ising-Decoding may later consume Cascade-Decoding through an adapter.

The adapter should translate integration-specific representations into the benchmark or model boundary without changing the clean-room Cascade core.

---

## Future Work

```text
metric definitions
dataset format
batch schema
adapter schema
controlled benchmark protocol
```
