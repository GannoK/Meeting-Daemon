<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# Technology Inspection Matrix

Status: SCAFFOLD — every track `OPEN — UNCLAIMED`, every candidate `[UNKNOWN]`
Owner: external collaborators, one track per claim
Governing clause: `INV-MD-SBD-000` (immutable, hash-locked)

This matrix is the routing table for the seven research tracks. It records **what must be
inspected and how it must be evidenced**. It records **no evaluated result, no benchmark
number, no winner, and no recommendation**. Those are collaborator deliverables, and each
one belongs in that track's own dossier, never in this file.

A candidate technology is admissible only if it survives all six gates below. A candidate
that fails gate 4 (Secure By Design) or gate 6 (license) is disqualified from the
production skeleton permanently, per `INV-MD-SBD-000` item 6.

## 1. The seven tracks

| Track | Dossier | Owning stage | Governing clause items | Status |
|---|---|---|---|---|
| `TRK-01` | [TRK-01_AUDIO_CAPTURE_AND_AEC.md](tracks/TRK-01_AUDIO_CAPTURE_AND_AEC.md) | `audio-tap` | 2, 3, 5 | `OPEN — UNCLAIMED` |
| `TRK-02` | [TRK-02_TWO_SPEED_ASR_AND_ALIGNMENT.md](tracks/TRK-02_TWO_SPEED_ASR_AND_ALIGNMENT.md) | `asr-diarizer` (fast + slow path) | 2, 3, 4 | `OPEN — UNCLAIMED` |
| `TRK-03` | [TRK-03_OVERLAP_DIARIZATION_AND_IP_AUDIT.md](tracks/TRK-03_OVERLAP_DIARIZATION_AND_IP_AUDIT.md) | `asr-diarizer` (diarization) | 2, 3, 4, 6 | `OPEN — UNCLAIMED` |
| `TRK-04` | [TRK-04_DECONTEXTUALIZER_AND_KNOWLEDGE_GAPS.md](tracks/TRK-04_DECONTEXTUALIZER_AND_KNOWLEDGE_GAPS.md) | `claim-gap-router` | 2, 3, 4 | `OPEN — UNCLAIMED` |
| `TRK-05` | [TRK-05_SSRF_TIER1_FETCHER_AND_GRAPHAUDIT.md](tracks/TRK-05_SSRF_TIER1_FETCHER_AND_GRAPHAUDIT.md) | `tier1-fetcher` + GraphAudit | 3, 4 | `OPEN — UNCLAIMED` |
| `TRK-06` | [TRK-06_STATE_DIFF_MERMAID_AND_CODE_AST.md](tracks/TRK-06_STATE_DIFF_MERMAID_AND_CODE_AST.md) | `judge-and-compiler` (artifacts) | 4, 5 | `OPEN — UNCLAIMED` |
| `TRK-07` | [TRK-07_OS_SANDBOX_AND_NDJSON_IPC.md](tracks/TRK-07_OS_SANDBOX_AND_NDJSON_IPC.md) | all five pipes | 2, 3, 5 | `OPEN — UNCLAIMED` |

Track state lives on the [collaborator track board](COLLABORATOR_TRACK_BOARD.md). This
table mirrors it and is updated only during maintainer merge review.

## 2. The six inspection gates

Every row of every Candidate Stack Matrix must pass all six. A blank cell is `[UNKNOWN]`,
never "assumed fine".

| Gate | Question | Required evidence |
|---|---|---|
| 1 | Accuracy / reliability | Measured metric on a named dataset and named hardware, with the exact command or harness recorded. No vendor marketing figure is Tier-1. |
| 2 | Latency / resource envelope | Measured p50 and p95 latency, real-time factor, peak VRAM/RSS, and behaviour under backpressure, on named hardware. |
| 3 | Operational robustness | Behaviour on silence, crosstalk, codec switching, device loss, and 8-hour sessions; failure mode recorded, not just the happy path. |
| 4 | Secure By Design | Clause-by-clause `INV-MD-SBD-000` audit. Any requirement to collapse processes, enable tools over untrusted data, open non-HTTPS egress, or persist raw audio is an automatic fail. |
| 5 | Memory safety / CVE posture | Language and allocator model; open CVE history for the exact version; whether untrusted media crosses a memory-unsafe parser. |
| 6 | License / IP (`ADR-IP-0001`) | Code license, model weights license, redistribution and attribution terms, commercial-use restrictions, patent grant, network-copyleft exposure. Weights are audited separately from code. |

`ADR-IP-0001` is the Guild licensing decision record that governs this repository's
acceptance rules. It is referenced here as the binding rule set; its text is not vendored
in this repository. If a collaborator cannot establish the license of an artifact, the
correct state is `[UNKNOWN]` with the artifact blocked, not "probably fine".

## 3. Metrics that must be measured, not asserted

| Track | Primary metric | Secondary metrics | Bounded by |
|---|---|---|---|
| `TRK-01` | AEC echo-return-loss enhancement (ERLE, dB) | capture-to-ring-buffer latency; ring-buffer high-water mark; consent-gate bypass attempts | 60 s ring buffer, zero disk writes |
| `TRK-02` | Word error rate (WER) on clean and crosstalk audio | partial caption latency; committed-utterance latency; real-time factor; peak VRAM | `<1.5 s` partial, `3–10 s` commit |
| `TRK-03` | Diarization error rate (DER) under crosstalk | speaker-count error; overlap-detection F1; attribution confidence calibration | quarantine on `OVERLAP` / `SPEAKER_UNCERTAIN` |
| `TRK-04` | Trigger precision and recall over the four gap triggers | 12-turn coreference resolution accuracy; speech-act filter precision; dedup collapse rate; VOI tokens spent per promoted verdict | VOI token bucket |
| `TRK-05` | SSRF bypass rate under an adversarial URL corpus | byte-cap and deadline adherence; strip completeness; hash stability across re-fetches; laundering-demotion correctness | `<=2 MB`, HTTPS only, no LLM |
| `TRK-06` | Malicious-diagram rejection rate at `securityLevel: 'strict'` | AST-validation coverage; `classDef` badge correctness; fail-closed `rev_{n-1}` retention | strict CSP, no inline script |
| `TRK-07` | Egress attempts blocked at the network boundary | pipe permission and `max_line_bytes` enforcement; file-write denial; crash and backpressure behaviour | `0600`, 65 536 bytes, zero egress |

No value in this table may be filled in from a vendor datasheet, a blog post, or an
aggregator. Tier-1 evidence only: the vendor's own specification or API documentation, the
project's own repository and release artifacts, or an audited secondary source. Every
retained artifact is anchored by the SHA-256 of its raw retrieved bytes.

## 4. What "done" looks like for a track

1. Candidate Stack Matrix fully populated, or explicitly `[UNKNOWN]` with the blocker
   named.
2. Every retained claim carries a Tier-1 evidence row with a SHA-256 anchor.
3. `INV-MD-SBD-000` audit completed clause by clause with `PASS` / `FAIL` / `[UNKNOWN]`.
4. `ADR-IP-0001` license check completed for code **and** weights.
5. Falsification criteria stated before the recommendation.
6. A `PROPOSAL` recommendation, `approved_by_human: ""`, never `ACCEPTED`.

## 5. Explicitly out of scope for this repository

- Running `TRK-01..TRK-07` evaluations from a scaffold commit.
- Creating `src/` runtime daemon code.
- Selecting a winning library, model, or protocol.
- Populating benchmark conclusions that a collaborator did not measure.
- Any edit to `INV-MD-SBD-000`.
