---
name: meeting-daemon-research
description: Run one Meeting-Daemon research track at a time, inside its dossier.
---

# Meeting-Daemon research (single track per run)

This skill governs any agent working in the Meeting-Daemon research repository. It exists
to stop two failure modes: an agent that runs all seven tracks in one turn, and an agent
that treats a research repository as a place to write product code.

## Single-Track Collaborator Rule

1. **No track named.** If the collaborator says "start the research", "do the research",
   or anything equivalent without naming exactly one `TRK-0X`, do not begin work. Read
   `00_MEETING_DAEMON_CHARTER/COLLABORATOR_TRACK_BOARD.md`, show the tracks whose status
   is `OPEN`, then end the turn with zero tool calls (`toolConfig.mode: "NONE"`, ASPI
   lockdown) and wait for one track to be selected.
2. **One track named.** Edit only that track's dossier,
   `00_MEETING_DAEMON_CHARTER/tracks/TRK-0X_*.md`. Branch name is
   `research/trk-0x-<github-handle>`. One branch, one track.
3. **Two or more tracks named.** Refuse. Split into separate runs and separate branches.
4. **Governance stage.** Always `PROPOSAL`, always `approved_by_human: ""`. Never
   `ACCEPTED`; that is `MV-AUTHORITY-ESCALATION` and a review failure.
5. **Shared ledgers.** Do not edit `02_RESEARCH_KNOWLEDGE_TEMPLATE/` in a track PR.
   Maintainers consolidate during merge review.
6. **No runtime code.** This repository is a research harness. Never create `src/`, never
   implement the daemon, never scaffold a service here.

## Working a track

1. Read, in order: `AGENTS.md`, `00_MEETING_DAEMON_CHARTER/00_SECURE_BY_DESIGN_CONSTITUTION.md`,
   `00_MEETING_DAEMON_CHARTER/01_PIPING_AND_WIRE_SCHEME.md`,
   `00_MEETING_DAEMON_CHARTER/02_TECHNOLOGY_INSPECTION_MATRIX.md`, then your dossier.
2. Fill section 1 (Collaborator Handle & Branch) and the matching row of the track board
   first, in one small commit.
3. Fill sections 2-7 of the dossier only with **measured** values, each anchored by a
   Tier-1 source and a raw-byte SHA-256. Anything not measured stays `[UNKNOWN]`.
4. State falsification criteria before you state a recommendation.
5. Leave the clause, the wire scheme, the matrix, the schema, and every other dossier
   untouched. A finding that implies a change there is written as a `PROPOSAL`.

## Never

- Never edit the byte span of `INV-MD-SBD-000`, never add a waiver, never propose a
  weakening revision. `python3 -B tools/verify_sbd_clause.py` must exit `0`.
- Never invent a benchmark number, citation, dataset result, or hardware spec.
- Never promote `TIER_3_COMMENTARY` or `DISQUALIFIED_LAUNDERED` sources to `VERIFIED` or
  `CONTRADICTED`; the schema rejects it and so does review.
- Never persist raw audio, open non-HTTPS egress, or run tools over untrusted transcript or
  retrieval text.
- Never write an operator storage-root path, a home-directory path, a private LAN address,
  or a hostname into a tracked file (`SEC-BOUND-0005`). `python3 -B
  tools/check_machine_paths.py` is the single definition of what counts as machine-specific.
- Never `git push`.

## Gates before finishing

```bash
python3 -B tools/verify_sbd_clause.py
python3 -B tools/refresh_manifest.py
python3 -B tools/verify_repository.py
python3 -B -m unittest discover -s tests -v
reuse lint
```

Use `python3 -B -m unittest discover -s tests -v`. Bare `pytest` leaves `.pytest_cache/`
and breaks the manifest set check. Report real exit codes; if a gate fails, fix the cause
instead of describing the failure.
