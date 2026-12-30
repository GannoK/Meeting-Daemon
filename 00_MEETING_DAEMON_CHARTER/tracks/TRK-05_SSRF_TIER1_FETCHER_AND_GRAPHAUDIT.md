<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# TRK-05 — SSRF-Safe Tier-1 Fetcher and GraphAudit

| Field | Value |
|---|---|
| Track ID | `TRK-05` |
| Status | `OPEN — UNCLAIMED` |
| Governance stage | `PROPOSAL` |
| `approved_by_human` | `""` (empty — no human approval recorded) |
| Owning process | `tier1-fetcher + GraphAudit demotion` |
| Owning pipe(s) | `gaps.ndjson` (consumer), `sources.ndjson` (producer) |
| Clause items under audit | `INV-MD-SBD-000` items 3, 4 |
| Dossier scope | This file only; no shared ledger edits |
| Evaluated candidates | `0` — every candidate is `[UNKNOWN]` |

> **Claim protocol.** Fill in section 1 and the matching row of the
> [collaborator track board](../COLLABORATOR_TRACK_BOARD.md) in one pull request, and
> nothing else. Then work only inside this file on branch
> `research/trk-05-<github-handle>`.

## 0. Scope and non-negotiables

In scope:

- The deterministic, non-LLM fetcher: fixed escalation order local repository/docs -> Tier-1 specs/APIs -> bounded web discovery.
- SSRF defence: DNS resolution before connect, address pinning, denial of loopback / RFC1918 / link-local / CGNAT / multicast / metadata endpoints, and redirect re-validation.
- Adversarial URL corpus behaviour: decimal and octal IP forms, IPv6-mapped IPv4, userinfo tricks, DNS rebinding, redirect chains, non-HTTPS schemes.
- Response caps (`<= 2 MB`), wall-clock deadline, and truncation recording.
- HTML/CSS hidden-text stripping and active-content removal before the span is wrapped.
- SHA-256 of raw response bytes before stripping, and hash stability across re-fetches.
- GraphAudit citation-laundering collapse and `DISQUALIFIED_LAUNDERED` absorbing behaviour.

Out of scope for this dossier: editing `00_SECURE_BY_DESIGN_CONSTITUTION.md`,
`01_PIPING_AND_WIRE_SCHEME.md`, `02_TECHNOLOGY_INSPECTION_MATRIX.md`,
`schemas/meeting-daemon-wire.schema.json`, `tools/verify_sbd_clause.py`, another track's
dossier, or the shared `02_RESEARCH_KNOWLEDGE_TEMPLATE/` ledgers. A finding that implies
one of those must change is written here as a `PROPOSAL` for maintainer review.

Track-specific questions that must be answered before any recommendation:

- [ ] What is the measured SSRF bypass rate against a documented adversarial URL corpus? `[UNKNOWN]`
- [ ] Is the connection pinned to the resolved address, closing the DNS-rebinding window? `[UNKNOWN]`
- [ ] Are byte and time caps enforced on the socket, not after buffering? `[UNKNOWN]`
- [ ] Does hidden-text stripping miss CSS-based or attribute-based concealment? `[UNKNOWN]`
- [ ] Is the raw-byte hash stable across re-fetches of the same resource? `[UNKNOWN]`
- [ ] Does laundering demotion correctly refuse to promote a Tier-3 source that cites a Tier-1 source? `[UNKNOWN]`

## 1. Collaborator Handle & Branch

| Field | Value |
|---|---|
| Collaborator handle | `[UNKNOWN]` |
| Branch | `research/trk-05-<github-handle>` (not created) |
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

Primary metric for this track: SSRF bypass rate under an adversarial URL corpus, measured

Secondary metrics: byte-cap and deadline adherence; strip completeness; hash stability; laundering-demotion correctness; fetch latency

Hard bounds that bound this track: HTTPS only; `<=2 MB`; non-LLM; no redirects into private space; zero shell

Candidate families in scope (families only; no product is selected, endorsed, or evaluated
by this scaffold):

- HTTP client families with explicit resolver control: `[UNKNOWN]`
- HTML parsing / sanitation families: `[UNKNOWN]`
- Public-suffix / IDNA handling families: `[UNKNOWN]`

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
| 3 | Only this process has egress; HTTPS only; deterministic, non-LLM | `[UNKNOWN]` | `[UNKNOWN]` |
| 3 | DNS-resolved private / loopback / link-local denial before connect, with address pinning | `[UNKNOWN]` | `[UNKNOWN]` |
| 3 | Response byte cap and time cap enforced against a hostile server | `[UNKNOWN]` | `[UNKNOWN]` |
| 3 | Active HTML stripped; `raw_sha256` computed over raw bytes before stripping | `[UNKNOWN]` | `[UNKNOWN]` |
| 4 | Retrieved span wrapped `<untrusted_source>` with breakout escaping | `[UNKNOWN]` | `[UNKNOWN]` |
| 4 | Laundering collapse demotes a source to the tier of its origin | `[UNKNOWN]` | `[UNKNOWN]` |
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
track_id: "TRK-05"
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
