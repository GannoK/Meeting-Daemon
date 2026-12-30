<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# Piping and Wire Scheme

Status: NORMATIVE SCAFFOLD — no implementation exists in this repository
Implements: `INV-MD-SBD-000` items 2, 3, 4, 5.

This document fixes the *shape* of the production skeleton so that the seven research
tracks (`TRK-01..TRK-07`) can be evaluated against a stable target. It deliberately names
no winning library, model, or runtime. Candidate selection is a collaborator deliverable.

## 1. Six processes, five pipes

Unidirectional only. No shared memory, no sockets between stages, no callbacks. Every pipe
is a length-capped NDJSON stream (or raw PCM for `pcm.pipe`) writable by exactly one
producer and readable by exactly one consumer.

```text
 (1) audio-tap            (2) asr-diarizer        (3) claim-gap-router
  ch0 local mic            two-speed split         12-turn de-contextualizer
  ch1 remote loopback      forced alignment        speech-act filter
  60s RAM ring buffer      overlap-aware diarize   semantic dedup
  consent state machine    zero network            VOI token bucket
        |                        |                        |
        |      pcm.pipe          |   utterances.ndjson    |    gaps.ndjson
        +----------------------->+----------------------->+
                                                          |
 (6) ui-sidecar <---- verdicts.ndjson ---- (5) judge-and-compiler <---- sources.ndjson ---- (4) tier1-fetcher
  127.0.0.1 only          (verdicts +          zero network, mode NONE        deterministic, non-LLM
  strict CSP              artifacts)           GraphAudit, tier/verdict      HTTPS only, SSRF denied
  Mermaid strict                               orthogonality, AST checks     <=2 MB, SHA-256 raw
  human sign-off                                                             <untrusted_source>
```

| # | Process | Reads | Writes | Network | `toolConfig.mode` | Persistent state |
|---|---|---|---|---|---|---|
| 1 | `audio-tap` | device capture + loopback | `pcm.pipe` | none | `NONE` | none (RAM ring buffer only) |
| 2 | `asr-diarizer` | `pcm.pipe` | `utterances.ndjson` | none | `NONE` | model files only (read-only) |
| 3 | `claim-gap-router` | `utterances.ndjson` | `gaps.ndjson` | none | `NONE` | none |
| 4 | `tier1-fetcher` | `gaps.ndjson` | `sources.ndjson` | HTTPS out, deny-by-default | `NONE` (deterministic, no LLM) | bounded cache, hash-addressed |
| 5 | `judge-and-compiler` | `sources.ndjson` | `verdicts.ndjson` | none | `NONE` | revision store `rev_{n}` |
| 6 | `ui-sidecar` | `verdicts.ndjson` | nothing (read-only viewer) | loopback bind only | `NONE` | UI state only |

`ui-sidecar` binds `127.0.0.1` exclusively. No `0.0.0.0`, no `[::]`, no LAN exposure.

## 2. The five pipes

| Pipe | Producer → Consumer | Media | Frames |
|---|---|---|---|
| `pcm.pipe` | audio-tap → asr-diarizer | raw PCM, fixed frame size, no headers | none (opaque audio) |
| `utterances.ndjson` | asr-diarizer → claim-gap-router | NDJSON | `CaptionPartial`, `UtteranceCommitted` |
| `gaps.ndjson` | claim-gap-router → tier1-fetcher | NDJSON | `KnowledgeGapDetected`, `LookupJob` |
| `sources.ndjson` | tier1-fetcher → judge-and-compiler | NDJSON | `SourceRecord` |
| `verdicts.ndjson` | judge-and-compiler → ui-sidecar | NDJSON | `ClaimVerdict`, `ArtifactRendered` |

`CaptionPartial` frames are advisory, `ui_only: true`, and MUST be ignored by
`claim-gap-router`; they exist so the UI can show text before reconciliation completes.

Pipe discipline (all five NDJSON pipes):

- `max_line_bytes = 65536`. A longer line is a protocol violation: the consumer closes the
  pipe, discards the partial frame, and emits no verdict from it.
- Permissions `0600`, owner-only, created by the producer before the consumer starts.
- Exactly one writer and one reader per pipe; no seeks, no truncation, no re-reads.
- Backpressure is blocking for `utterances`, `gaps`, `sources`, `verdicts`. For
  `CaptionPartial` only, the consumer may drop the oldest frame instead of blocking.
- Malformed JSON, unknown `message_type`, or a schema-invalid frame is dropped and counted;
  it never becomes evidence.

## 3. Audio capture and consent (`audio-tap`)

- `ch0`: local microphone. `ch1`: deterministic remote loopback (host AEC reference).
- AEC is applied deterministically before the ring buffer; the host identifier used for AEC
  is stable per machine and never leaves the process.
- 60 second bounded RAM ring buffer. No disk write path exists in this process.
- Consent state machine: `NO_CONSENT` → `CONSENT_REQUESTED` → `CONSENT_CONFIRMED` →
  `RECORDING` → `TURN_COMMITTED` | `SESSION_ABORTED`.
- Capture is impossible before `CONSENT_CONFIRMED`. On `TURN_COMMITTED` the corresponding
  ring-buffer span is evicted by default (`retain_audio = false`). Retention requires an
  explicit, per-session, human-set flag and is a research question, not a default.

## 4. Two-speed ASR and diarization (`asr-diarizer`)

- Fast path: `CaptionPartial`, target `<1.5 s`, UI-only, never evidence.
- Slow path: `UtteranceCommitted`, target `3–10 s`, forced word alignment, reconciled
  against the fast path, overlap-aware diarization.
- Quarantine gates. A committed utterance carries zero or more of `OVERLAP`,
  `LOW_ASR_CONFIDENCE`, `SPEAKER_UNCERTAIN`. Any flag caps the maximum promotable verdict
  at `[NUANCED]` / `[UNKNOWN]`; quarantined text may not support `[VERIFIED]` or
  `[CONTRADICTED]`.
- Every committed utterance is wrapped as `<untrusted_transcript span_id="...">` with
  breakout escaping applied (`<`, `>`, quotes, fence markers) before any downstream stage
  sees it.

## 5. Claim and gap routing (`claim-gap-router`)

- 12-turn coreference window de-contextualizes the claim into a standalone proposition.
- Speech-act filter drops questions, hedges, jokes, and back-channel from claim candidacy.
- Semantic dedup collapses repeats before spend.
- Knowledge-Gap Detector triggers, exactly four:
  `EXPLICIT_SPOKEN_GAP`, `LIVE_KAC_PREMISE`, `LEXICAL_JARGON_COLLISION`,
  `CROSS_TURN_CONTRADICTION`.
- VOI token bucket rate-limits lookups per session; exhaustion produces `[UNKNOWN]`, never
  an unbounded fetch loop.
- `mode: "NONE"`, zero network, zero shell, zero file writes outside its own pipe.

## 6. Tier-1 retrieval (`tier1-fetcher`)

Deterministic, non-LLM, single-purpose. Escalation order is fixed:

1. local repository and bundled documentation;
2. Tier-1 specifications and vendor APIs;
3. bounded web discovery.

Hard rules:

- HTTPS only; any other scheme is refused before a socket opens.
- DNS is resolved first, and the connection is pinned to the resolved address. Loopback,
  RFC1918, link-local, CGNAT, multicast, and metadata-endpoint addresses are denied
  (`SSRF_DENIED`). Redirects are re-validated against the same rules, or refused.
- Response cap `<= 2 MB` and a hard wall-clock deadline; truncation is recorded.
- Active HTML stripping: `script`, `style`, `noscript`, `template`, HTML comments, and
  CSS-hidden text are removed before the span is wrapped.
- `raw_sha256` is computed over the raw response bytes, before stripping.
- Output span is wrapped `<untrusted_source span_id="..." raw_sha256="...">`.

## 7. Epistemic judging and artifact compilation (`judge-and-compiler`)

- `mode: "NONE"`, zero network, zero shell, zero arbitrary file writes.
- GraphAudit collapses citation laundering: a source that only cites another source is
  demoted to the tier of its origin, and `DISQUALIFIED_LAUNDERED` is absorbing.
- `SourceAuthorityTier` and `EpistemicVerdictTag` are orthogonal. Tier-3 or
  disqualified sources, overlapped speech, and unattributed speech cannot yield
  `[VERIFIED]` or `[CONTRADICTED]`. This is enforced in
  `schemas/meeting-daemon-wire.schema.json`, not only in prose.
- Quote integrity: every verdict quotes an exact span, records its byte offset, and pins
  `quote_sha256`.
- Artifacts: a typed JSON graph diff is rendered to Mermaid with epistemic `classDef`
  badges. Mermaid is emitted only with `securityLevel: 'strict'`. Code blocks must pass an
  AST check and are stamped `[TIER-1 EXTRACT]` or
  `[SYNTHESIZED SKETCH — UNVERIFIED]`.
- Fail-closed retention: `rev_{n-1}` is retained whenever compilation, validation, or
  rendering fails. A failed revision is never published as current.

## 8. UI sidecar (`ui-sidecar`)

- Read-only viewer. Bind `127.0.0.1` only. Strict CSP, no inline script, no remote assets.
- Mermaid `securityLevel: 'strict'`; unvalidated diagrams are not rendered.
- Human sign-off is required to move a proposal from `PROPOSAL` to `HUMAN_ACCEPTED`.
  The sidecar cannot write verdicts back into the pipeline.

## 9. Frame contract

All seven frame types are defined, closed, in
`schemas/meeting-daemon-wire.schema.json`:

`CaptionPartial`, `UtteranceCommitted`, `KnowledgeGapDetected`, `LookupJob`,
`SourceRecord`, `ClaimVerdict`, `ArtifactRendered`.

Any field added to a frame is a schema change reviewed under `GOVERNANCE.md`; a frame that
does not validate is dropped, never coerced.
