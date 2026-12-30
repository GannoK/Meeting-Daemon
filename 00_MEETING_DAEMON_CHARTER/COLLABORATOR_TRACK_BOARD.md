<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# Collaborator Track Board

Status: SCAFFOLD — all seven tracks `OPEN`
Rule: one collaborator, one track, one dossier, one branch.

This board is the single place that records who is working on what. It is deliberately
tiny so that concurrent claims do not conflict. A track is **claimed** only by filling in
its row here in the same pull request that fills in the `Collaborator Handle & Branch`
section of that track's dossier.

## 1. Current state

| Track | Subsystem | Collaborator | Branch | Status | PR |
|---|---|---|---|---|---|
| `TRK-01` | Audio capture & AEC | `[UNCLAIMED]` | `—` | `OPEN` | `—` |
| `TRK-02` | Two-speed ASR & forced alignment | `[UNCLAIMED]` | `—` | `OPEN` | `—` |
| `TRK-03` | Overlap diarization & model-license audit | `[UNCLAIMED]` | `—` | `OPEN` | `—` |
| `TRK-04` | De-contextualizer & knowledge gaps | `[UNCLAIMED]` | `—` | `OPEN` | `—` |
| `TRK-05` | SSRF-safe Tier-1 fetcher & GraphAudit | `[UNCLAIMED]` | `—` | `OPEN` | `—` |
| `TRK-06` | State diff, Mermaid & code AST | `[UNCLAIMED]` | `—` | `OPEN` | `—` |
| `TRK-07` | OS sandbox & NDJSON IPC | `[UNCLAIMED]` | `—` | `OPEN` | `—` |

Allowed status values: `OPEN`, `CLAIMED`, `IN_REVIEW`, `CHANGES_REQUESTED`,
`CONSOLIDATED`. `CONSOLIDATED` is set by a maintainer after merge review, never by the
collaborator.

## 2. Branch naming

```text
research/trk-0X-<github-handle>
```

Examples: `research/trk-03-neopabo`, `research/trk-05-H-Ali13381`. One branch per track.
Never mix two tracks in one branch. Never reuse another collaborator's branch.

## 3. Where your findings go

Write every finding inside **your** dossier:

```text
00_MEETING_DAEMON_CHARTER/tracks/TRK-0X_*.md
```

Do **not** edit the shared research ledgers in `02_RESEARCH_KNOWLEDGE_TEMPLATE/` in the
same pull request. Those ledgers (`60_EVIDENCE_LEDGER.md`, `70_CLAIMS_LEDGER.md`,
`90_CANDIDATE_INTERPRETATIONS.md`, `100_RECOMMENDATIONS.md`,
`110_ACCEPTED_DECISIONS.md`, and the rest) are consolidated by a maintainer during merge
review. Seven collaborators writing to one ledger is the merge conflict this partition
exists to prevent.

Do **not** edit another track's dossier, `00_SECURE_BY_DESIGN_CONSTITUTION.md`,
`01_PIPING_AND_WIRE_SCHEME.md`, `02_TECHNOLOGY_INSPECTION_MATRIX.md`,
`schemas/meeting-daemon-wire.schema.json`, `tools/verify_sbd_clause.py`, or this board's
status column. If your finding implies one of those must change, say so in your dossier
under `PROPOSAL` and let a maintainer decide.

## 4. Governance state for every track PR

```yaml
governance_stage: "PROPOSAL"
approved_by_human: ""
```

A collaborator cannot mark a decision `ACCEPTED`. Authority escalation (`MV-AUTHORITY-ESCALATION`)
is a review failure, not a shortcut. Acceptance requires a named human approver and is
recorded in `02_RESEARCH_KNOWLEDGE_TEMPLATE/110_ACCEPTED_DECISIONS.md` during merge review.

## 5. Before you open the pull request

1. `python3 -B tools/verify_sbd_clause.py` — must exit `0`. Never edit the clause.
2. `python3 -B tools/refresh_manifest.py` — must run after your last file edit, because
   `MANIFEST_SHA256.txt` must list every file byte-exactly.
3. `python3 -B tools/verify_repository.py` — must exit `0`.
4. `python3 -B -m unittest discover -s tests -v` — must pass. Do **not** run bare
   `pytest`; it drops `.pytest_cache/` and breaks the manifest set check.
5. `reuse lint` — must report zero missing license files.
6. Run `python3 -B tools/check_machine_paths.py` — it must print
   `MACHINE_PATH_SCAN=PASS`. It is the single definition of machine-specific paths.
7. Confirm your changes touch one dossier plus this board's one row, nothing else.

## 6. Read next

- [Secure-By-Design constitution](00_SECURE_BY_DESIGN_CONSTITUTION.md) — immutable clause.
- [Piping and wire scheme](01_PIPING_AND_WIRE_SCHEME.md) — the topology you are auditing.
- [Technology inspection matrix](02_TECHNOLOGY_INSPECTION_MATRIX.md) — the six gates.
- [Partner start here](../PARTNER_START_HERE.md) — onboarding and the three CI traps.
- [Contributing](../CONTRIBUTING.md) and [contributor policy](../LEGAL/CONTRIBUTOR_POLICY.md).
