<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# TRK-02 — Two-Speed ASR and Forced Alignment

| Field | Value |
|---|---|
| Track ID | `TRK-02` |
| Status | `OPEN — UNCLAIMED` |
| Governance stage | `PROPOSAL` |
| `approved_by_human` | `""` (empty — no human approval recorded) |
| Owning process | `asr-diarizer (fast path + slow path)` |
| Owning pipe(s) | `pcm.pipe` (consumer), `utterances.ndjson` (producer) |
| Clause items under audit | `INV-MD-SBD-000` items 2, 3, 4 |
| Dossier scope | This file only; no shared ledger edits |
| Evaluated candidates | `0` — every candidate is `[UNKNOWN]` |

> **Claim protocol.** Fill in section 1 and the matching row of the
> [collaborator track board](../COLLABORATOR_TRACK_BOARD.md) in one pull request, and
> nothing else. Then work only inside this file on branch
> `research/trk-02-<github-handle>`.

## 0. Scope and non-negotiables

In scope:

- Fast path producing `CaptionPartial` frames within `<1.5 s`, marked `ui_only: true`, never admissible as evidence.
- Slow path producing `UtteranceCommitted` frames in the `3-10 s` window, reconciled against the fast path.
- Forced word alignment and the exact byte offset a later quote check will use.
- Word error rate on clean speech and under crosstalk, with the harness named.
- Real-time factor, peak VRAM/RSS, and behaviour under CPU contention and backpressure.
- Quarantine gates: `LOW_ASR_CONFIDENCE` emission and the `[NUANCED]` / `[UNKNOWN]` cap.
- Breakout escaping of transcript text before it becomes `<untrusted_transcript>`.

Out of scope for this dossier: editing `00_SECURE_BY_DESIGN_CONSTITUTION.md`,
`01_PIPING_AND_WIRE_SCHEME.md`, `02_TECHNOLOGY_INSPECTION_MATRIX.md`,
`schemas/meeting-daemon-wire.schema.json`, `tools/verify_sbd_clause.py`, another track's
dossier, or the shared `02_RESEARCH_KNOWLEDGE_TEMPLATE/` ledgers. A finding that implies
one of those must change is written here as a `PROPOSAL` for maintainer review.

Track-specific questions that must be answered before any recommendation:

- [ ] Can the engine hit `<1.5 s` partial latency on the target hardware, and at what WER cost? `[UNKNOWN]`
- [ ] What is measured WER on clean speech, and on overlapped speech? `[UNKNOWN]`
- [ ] Does forced alignment survive disfluency, numbers, and proper nouns? `[UNKNOWN]`
- [ ] Is the engine fully offline, or does it phone home for weights, telemetry, or licensing? `[UNKNOWN]`
- [ ] How much VRAM/RSS does the selected model require at the target session length? `[UNKNOWN]`
- [ ] Does transcript escaping hold against fence-breakout and tag-injection input? `[UNKNOWN]`

## 1. Collaborator Handle & Branch

| Field | Value |
|---|---|
| Collaborator handle | `[UNKNOWN]` |
| Branch | `research/trk-02-<github-handle>` (not created) |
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

Primary metric for this track: Word error rate (WER) on clean and crosstalk audio, measured

Secondary metrics: partial caption latency p50/p95; committed-utterance latency p50/p95; real-time factor; peak VRAM/RSS; alignment offset error

Hard bounds that bound this track: `<1.5 s` partial; `3-10 s` commit; zero network; `0600` pipe; 65 536-byte frames

Candidate families in scope (families only; no product is selected, endorsed, or evaluated
by this scaffold):

- Open-weights ASR engine families (batch, streaming, and chunked): `[UNKNOWN]`
- Hosted ASR API families: presumed incompatible with the zero-network clause until proven otherwise; audit under clause item 3 `[UNKNOWN]`
- Forced-alignment / timestamp-refinement families: `[UNKNOWN]`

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
| 2 | ASR and alignment run in `asr-diarizer`, reading `pcm.pipe` and writing `utterances.ndjson` only | `[UNKNOWN]` | `[UNKNOWN]` |
| 3 | Zero outbound network; `toolConfig.mode` is `NONE`; no telemetry, no remote weight fetch, no license check | `[UNKNOWN]` | `[UNKNOWN]` |
| 4 | Transcript is breakout-escaped and wrapped `<untrusted_transcript>` before any router or model sees it | `[UNKNOWN]` | `[UNKNOWN]` |
| 4 | Fast-path captions are structurally `ui_only: true` and ignored as evidence | `[UNKNOWN]` | `[UNKNOWN]` |
| 5 | No raw PCM persistence; model files opened read-only | `[UNKNOWN]` | `[UNKNOWN]` |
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
track_id: "TRK-02"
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
