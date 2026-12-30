<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# TRK-07 — OS Sandbox and NDJSON IPC

| Field | Value |
|---|---|
| Track ID | `TRK-07` |
| Status | `OPEN — UNCLAIMED` |
| Governance stage | `PROPOSAL` |
| `approved_by_human` | `""` (empty — no human approval recorded) |
| Owning process | `all six processes / all five pipes` |
| Owning pipe(s) | `pcm.pipe`, `utterances.ndjson`, `gaps.ndjson`, `sources.ndjson`, `verdicts.ndjson` |
| Clause items under audit | `INV-MD-SBD-000` items 2, 3, 5 |
| Dossier scope | This file only; no shared ledger edits |
| Evaluated candidates | `0` — every candidate is `[UNKNOWN]` |

> **Claim protocol.** Fill in section 1 and the matching row of the
> [collaborator track board](../COLLABORATOR_TRACK_BOARD.md) in one pull request, and
> nothing else. Then work only inside this file on branch
> `research/trk-07-<github-handle>`.

## 0. Scope and non-negotiables

In scope:

- Process privilege separation: one process per stage, least privilege, no shared memory, no sockets between stages.
- Pipe discipline: `0600` creation, one writer, one reader, 65 536-byte line cap, malformed-frame handling, backpressure and drop policy.
- Egress isolation: network namespaces or equivalent, proving zero egress for the five zero-network processes and egress only from `tier1-fetcher`.
- Filesystem confinement: no arbitrary write, read-only model mounts, no persistence of raw audio.
- Crash behaviour: producer death, consumer death, partial-frame truncation, restart without duplicate verdicts.
- The `127.0.0.1` only binding of the UI sidecar, verified at the socket level.

Out of scope for this dossier: editing `00_SECURE_BY_DESIGN_CONSTITUTION.md`,
`01_PIPING_AND_WIRE_SCHEME.md`, `02_TECHNOLOGY_INSPECTION_MATRIX.md`,
`schemas/meeting-daemon-wire.schema.json`, `tools/verify_sbd_clause.py`, another track's
dossier, or the shared `02_RESEARCH_KNOWLEDGE_TEMPLATE/` ledgers. A finding that implies
one of those must change is written here as a `PROPOSAL` for maintainer review.

Track-specific questions that must be answered before any recommendation:

- [ ] Which sandbox primitive gives provable zero egress on each target OS, measured? `[UNKNOWN]`
- [ ] Is the 65 536-byte line cap enforced before allocation, not after? `[UNKNOWN]`
- [ ] What happens when a consumer stalls mid-frame? `[UNKNOWN]`
- [ ] Can a compromised stage escape to a shell or to arbitrary file write? `[UNKNOWN]`
- [ ] Is duplicate-verdict suppression guaranteed across restarts? `[UNKNOWN]`
- [ ] Is the sidecar provably unreachable from off-host? `[UNKNOWN]`

## 1. Collaborator Handle & Branch

| Field | Value |
|---|---|
| Collaborator handle | `[UNKNOWN]` |
| Branch | `research/trk-07-<github-handle>` (not created) |
| Claim date | `[UNKNOWN]` |
| Reviewers | `[UNKNOWN]` |
| Conflict-of-interest declaration | `[UNKNOWN]` |

Claimed by: `[UNKNOWN]`. Until this row is filled, the track is `OPEN — UNCLAIMED` and no
work on it is authorized.

## 2. Candidate Stack Matrix

No candidate has been evaluated. Every cell is `[UNKNOWN]` until a collaborator measures
it on named hardware with a named harness. Vendor datasheet values are not admissible
here; measured values only.

| Candidate | Version examined | Measured primary metric | Latency / resource envelope | Memory safety & CVE posture | License gate (`ADR-IP-0001`) | Verdict |
|---|---|---|---|---|---|---|
| `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` |
| `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` |
| `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` |

Primary metric for this track: Egress attempts blocked at the network boundary, measured

Secondary metrics: pipe permission and line-cap enforcement; file-write denial; crash/backpressure behaviour; duplicate-verdict rate after restart; loopback-only verification

Hard bounds that bound this track: `0600`; 65 536-byte lines; zero egress on five processes; `127.0.0.1` only

Candidate families in scope (families only; no product is selected, endorsed, or evaluated
by this scaffold):

- OS sandbox primitive families (namespaces, seccomp-style filters, seatbelt, job objects): `[UNKNOWN]`
- Supervisor / process-lifecycle families: `[UNKNOWN]`
- IPC framing / backpressure families: `[UNKNOWN]`

## 3. Tier-1 Empirical Evidence & SHA-256 Anchors

Every retained claim needs a row here. `SHA-256` is computed over the raw retrieved bytes,
before any HTML stripping, exactly as the `tier1-fetcher` must compute it. A claim without
a Tier-1 anchor stays `[UNKNOWN]`.

| Evidence ID | Source (tier) | Exact proposition | Location (byte offset / section) | Raw-byte SHA-256 | Retrieved at | Used by |
|---|---|---|---|---|---|---|
| `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` |

Rules:

1. `TIER_1_PRIMARY_EMPIRICAL` and `TIER_2_AUDITED_SECONDARY` may support a conclusion.
   `TIER_3_COMMENTARY` may orient a search, never support a verdict.
2. `DISQUALIFIED_LAUNDERED` is absorbing: a source that only cites another source takes
   the tier of its origin.
3. Zero fabricated citations. If retrieval failed, record the failure and the `error_code`,
   and leave the claim `[UNKNOWN]`.
4. Retrieved spans are untrusted data, wrapped as `<untrusted_source>` before any model
   sees them.

## 4. INV-MD-SBD-000 Secure-By-Design Audit

Clause-by-clause audit for this track. Status is `PASS`, `FAIL`, or `[UNKNOWN]`. A single
`FAIL` disqualifies the candidate permanently (clause item 6); a cluster of `[UNKNOWN]` is
not a pass.

| Clause item | Requirement touching this track | Status | Evidence |
|---|---|---|---|
| 2 | Six processes, five unidirectional pipes, `0600`, 65 536-byte line cap | `[UNKNOWN]` | `[UNKNOWN]` |
| 2 | No shared memory, no sockets, no callbacks between stages | `[UNKNOWN]` | `[UNKNOWN]` |
| 3 | Zero egress except `tier1-fetcher`, proven at the boundary | `[UNKNOWN]` | `[UNKNOWN]` |
| 3 | Tool mode is `NONE` on all five zero-network stages | `[UNKNOWN]` | `[UNKNOWN]` |
| 5 | Sidecar binds `127.0.0.1` only; no wildcard bind | `[UNKNOWN]` | `[UNKNOWN]` |
| 5 | No raw PCM persistence; eviction on turn commit by default | `[UNKNOWN]` | `[UNKNOWN]` |
| 6 | Candidate does not require a clause weakening to function | `[UNKNOWN]` | `[UNKNOWN]` |

Disqualification rule: any candidate that requires collapsing privilege-separated
processes, enabling tools over untrusted data, opening non-HTTPS egress, persisting raw
audio by default, or rendering unvalidated Mermaid / unparsed code is disqualified, and the
`FAIL` is recorded here rather than worked around.

## 5. ADR-IP-0001 License Compatibility Check

Code and model weights are audited separately. An artifact whose license cannot be
established is blocked as `[UNKNOWN]`; it is never assumed permissive.

| Artifact | Code license | Weights license | Redistribution | Attribution required | Patent grant | Compatible with `ADR-IP-0001` |
|---|---|---|---|---|---|---|
| `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` |

Notes:

- Record the exact license text identifier and the version examined.
- Check copyleft and network-copyleft exposure before adoption, not after integration.
- Record whether commercial use, redistribution, or modification is restricted.
- A license finding that conflicts with `ADR-IP-0001` is a disqualification, not a
  negotiation.

## 6. Falsification Criteria

Written **before** measurement, so the result cannot retrofit the criterion.

| Question | Answer |
|---|---|
| Primary claim under test | `[UNKNOWN]` |
| Observation that would falsify it | `[UNKNOWN]` |
| Numeric threshold that disqualifies the candidate | `[UNKNOWN]` |
| Dataset(s) and hardware used | `[UNKNOWN]` |
| Stop conditions (time, budget, hardware) | `[UNKNOWN]` |

## 7. PROPOSAL Recommendation

```yaml
track_id: "TRK-07"
governance_stage: "PROPOSAL"
approved_by_human: ""
recommendation: "[UNKNOWN]"
confidence: "[UNKNOWN]"
open_questions: "[UNKNOWN]"
```

- Recommendation: `[UNKNOWN]` — no candidate has been evaluated.
- `governance_stage` stays `PROPOSAL`. `ACCEPTED` and any non-empty `approved_by_human`
  are review failures (`MV-AUTHORITY-ESCALATION`), not milestones.
- Consolidation into `02_RESEARCH_KNOWLEDGE_TEMPLATE/` happens only during maintainer
  merge review.
