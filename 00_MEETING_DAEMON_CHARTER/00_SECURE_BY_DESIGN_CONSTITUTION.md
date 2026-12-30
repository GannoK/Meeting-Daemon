<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# Secure-By-Design Constitution

Status: RATIFIED — IMMUTABLE
Scope: the Meeting-Daemon research baseline and every production skeleton derived from it.
Enforcement: `tools/verify_sbd_clause.py`, invoked by `tools/verify_repository.py` and CI.

This charter records the one clause in this repository that is not editable by ordinary
pull request. The clause body is delimited by the `BEGIN_IMMUTABLE_SBD_CLAUSE` and
`END_IMMUTABLE_SBD_CLAUSE` markers below. The exact UTF-8 byte span between those two
markers is pinned by SHA-256 in `tools/verify_sbd_clause.py`. A single inserted character,
a deleted comma, a reworded sentence, a "temporary" waiver paragraph, or a duplicated
marker fails the gate with exit code 1.

Amending the clause is not supported. A proposal that requires weakening it is out of
scope for this repository and disqualifies the candidate technology, model, protocol, or
design pattern that requires the weakening.

<!-- BEGIN_IMMUTABLE_SBD_CLAUSE:INV-MD-SBD-000 -->
**Clause `INV-MD-SBD-000` (Immutable Secure-By-Design Mandate — No Exceptions, No Revisions Permitted):**

1. The production Meeting-Daemon skeleton researched in this repository MUST be architected Secure By Design from day zero. No exceptions, waivers, `"fix-after-MVP"` deferrals, or weakening revisions to this clause are permitted.
2. **Privilege-Separated OS Processes:** Audio capture, ASR/diarization, claim/gap routing, external Tier-1 fetching, zero-tool epistemic judging, and localhost UI rendering MUST execute in privilege-separated processes connected by unidirectional length-capped NDJSON pipes (`max_line_bytes = 65536`, `0600` permissions).
3. **Network & Tool Airlock:** Audio capture, ASR/diarization, claim/gap routing, epistemic judging, and artifact compilation MUST run with zero outbound network capability and `toolConfig.mode = "NONE"` (zero shell, zero arbitrary file write, zero interactive ASPI clarification turns over untrusted data). Outbound HTTPS retrieval is restricted exclusively to a deterministic, non-LLM `tier1-fetcher` enforcing DNS-resolved private/link-local IP SSRF denial, response byte/time caps, active-HTML stripping, and SHA-256 raw-byte hashing.
4. **Untrusted Data & Epistemic Promotion Lock:** Spoken transcript spans (`<untrusted_transcript>`) and retrieved source spans (`<untrusted_source>`) MUST be breakout-escaped and treated strictly as untrusted data. Source Authority Tier (`TIER_1_PRIMARY_EMPIRICAL`, `TIER_2_AUDITED_SECONDARY`, `TIER_3_COMMENTARY`, `DISQUALIFIED_LAUNDERED`) MUST remain orthogonal to Claim Verdict (`[VERIFIED]`, `[CONTRADICTED]`, `[NUANCED]`, `[INFERENCE]`, `[UNKNOWN]`), prohibiting `[VERIFIED]` or `[CONTRADICTED]` verdicts from Tier-3 commentary or overlapped/unattributed speech.
5. **Consent, Ephemeral Audio & Strict-CSP Rendering:** Raw PCM audio MUST remain gated behind explicit session consent (`CONSENT_CONFIRMED`), reside only in a bounded RAM ring buffer evicted upon turn commit by default, and block unvalidated Mermaid (`securityLevel: 'strict'` required) or unparsed AST code blocks from reaching the `127.0.0.1`-bound sidecar.
6. **Automatic Research Disqualification:** Any candidate library, model checkpoint, protocol, or design pattern evaluated in `TRK-01..TRK-07` that violates items 1–5 or `ADR-IP-0001` licensing rules is disqualified from the production skeleton.
<!-- END_IMMUTABLE_SBD_CLAUSE:INV-MD-SBD-000 -->

## How the lock is verified

1. `tools/verify_sbd_clause.py` reads this file as raw bytes.
2. It requires exactly one `BEGIN` marker and exactly one `END` marker, in that order.
3. It hashes the bytes strictly between the markers and compares the digest to the pinned
   constant `CLAUSE_SHA256` in that script.
4. It exits `0` only when the digest matches, and `1` on a missing delimiter, a duplicate
   marker, an unreadable file, or any byte-level edit inside the clause body.

`tests/test_sbd_clause_lock.py` proves both directions: the intact clause exits `0`, and a
simulated waiver, a one-byte edit, a removed delimiter, and a duplicated delimiter each
exit `1`. Removing the verifier from `tools/verify_repository.py` also fails that test.

## What this clause forbids in practice

- A single-process "prototype" that captures audio, calls a model, and renders UI in one
  address space.
- Any tool-enabled agent loop reading untrusted transcript or retrieval text.
- Shell execution, arbitrary file writes, or interactive clarification turns driven by
  untrusted data.
- Unbounded retrieval, non-HTTPS retrieval, redirects into private address space, or
  retrieval performed by an LLM.
- Promoting Tier-3 commentary, overlapped speech, or unattributed speech to
  `[VERIFIED]` / `[CONTRADICTED]`.
- Persisting raw PCM by default, or rendering unvalidated Mermaid / unparsed code blocks.

## Related documents

- `00_MEETING_DAEMON_CHARTER/01_PIPING_AND_WIRE_SCHEME.md` — the six-process, five-pipe
  topology that satisfies item 2, and the frame types carried on each pipe.
- `schemas/meeting-daemon-wire.schema.json` — the closed wire contract, including the
  tier/verdict orthogonality encoded as a schema constraint.
- `00_MEETING_DAEMON_CHARTER/COLLABORATOR_TRACK_BOARD.md` — which track audits which
  clause item.
- `security/SECURITY_BOUNDARIES.md` — repository-level security boundaries.
