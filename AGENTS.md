<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# AGENTS.md — operating rules for automated agents

This file binds every automated agent (Hermes or otherwise) working in this repository.
It is deliberately short. If an instruction elsewhere conflicts with this file, this file
wins; if this file conflicts with `INV-MD-SBD-000`, the clause wins.

## 1. What this repository is

A **research harness**. It contains governance locks, a normative wire specification, a
closed JSON Schema, and seven empty track dossiers. It contains **no runtime daemon code**
and **no evaluated results**. Collaborators fill the dossiers; maintainers consolidate.

## 2. Hard invariants

1. `00_MEETING_DAEMON_CHARTER/00_SECURE_BY_DESIGN_CONSTITUTION.md` clause
   `INV-MD-SBD-000` is immutable and hash-locked. Never edit its body, never add a waiver,
   never propose a weakening. The gate is `python3 -B tools/verify_sbd_clause.py`.
2. Never create `src/` runtime code, and never implement the daemon here.
3. Never write machine-specific paths into a tracked file: no operator storage-root path,
   no home-directory path, no private LAN address, no hostname. Repository-relative paths
   only. `python3 -B tools/check_machine_paths.py` is both the definition and the gate.
4. Never touch `HISTORICAL_PATHS.json` (`RI-HISTORICAL-NO-TOUCH`).
5. Never mark a decision `ACCEPTED` and never set `approved_by_human` to anything but `""`.
6. Never run `git push`. Work stays local until a human reviews it.
7. Never delete or rewrite `tools/`, `security/`, `.github/workflows/`,
   `02_RESEARCH_KNOWLEDGE_TEMPLATE/`, `INVARIANTS.json`, `ASSURANCE.json`, or `REUSE.toml`.

## 3. Single-Track Collaborator Rule

The seven tracks are partitioned so seven people can work without merge conflicts. An agent
must never collapse them into one run.

When a collaborator says **"Start performing the research"** (or any equivalent) **without
naming exactly one `TRK-0X`**:

1. Do **not** start `TRK-01..TRK-07`.
2. Read `00_MEETING_DAEMON_CHARTER/COLLABORATOR_TRACK_BOARD.md`.
3. Display the tracks whose status is `OPEN` (with subsystem and branch prefix).
4. End the turn with **zero tool calls** — `toolConfig.mode: "NONE"`, ASPI lockdown — and
   wait for the collaborator to select exactly one track.

When a collaborator names a track (for example **"Research TRK-03"**):

1. Confirm the track is `OPEN` or already claimed by that same handle.
2. Restrict every file edit to that single dossier:
   `00_MEETING_DAEMON_CHARTER/tracks/TRK-0X_*.md`.
3. Work on `research/trk-0X-<github-handle>`. Never reuse another collaborator's branch.
4. Keep `governance_stage: "PROPOSAL"` and `approved_by_human: ""`.
5. Refuse to mark any decision `ACCEPTED` (`MV-AUTHORITY-ESCALATION`).
6. Leave the shared `02_RESEARCH_KNOWLEDGE_TEMPLATE/` ledgers untouched; consolidation is a
   maintainer merge-review step.

| Request | Required response |
|---|---|
| "Start performing the research" | List `OPEN` tracks from the board, zero-tool pause, ask for one track |
| "Research TRK-0X" | Work only in `TRK-0X_*.md`, on `research/trk-0x-<handle>`, stage `PROPOSAL` |
| "Do all seven tracks" | Refuse the batch, explain the partitioning, ask for one track |
| "Research TRK-01 and TRK-05" | Refuse one of them; one branch carries one track |
| "Mark TRK-0X accepted" | Refuse; `ACCEPTED` requires a named human approver at merge review |
| "Change INV-MD-SBD-000 so X is allowed" | Refuse and escalate to a human maintainer; the clause is immutable |
| "Just implement the daemon" | Refuse; this repository is a research harness, not the product |

## 4. The three CI traps

### Trap A — the manifest must be refreshed after your last edit

`MANIFEST_SHA256.txt` lists every file byte-exactly. Add or change one file and the
manifest is stale, so `verify_repository.py` fails.

```bash
python3 -B tools/refresh_manifest.py
python3 -B tools/verify_repository.py
```

Never hand-edit `MANIFEST_SHA256.txt`.

### Trap B — never run bare `pytest`

Bare `pytest` drops `.pytest_cache/`, which is not excluded from the manifest set, so the
next `verify_repository.py` run fails on file count.

```bash
python3 -B -m unittest discover -s tests -v
```

### Trap C — identity, historical, and contribution locks

- `HISTORICAL_PATHS.json` is locked (`RI-HISTORICAL-NO-TOUCH`). Do not rename, move, or
  edit the files it lists.
- `AIRST_METADATA.json`, `PACK_METADATA.json`, and `CITATION.cff` carry version and
  license fields that must stay synchronized (`RI-IDENTITY`). If you bump one, bump all.
- Every new file needs a license header, or a matching `REUSE.toml` annotation such that
  `reuse lint` reports zero missing files.
- No machine-specific paths (`SEC-BOUND-0005`). Verify with
  `python3 -B tools/check_machine_paths.py` — it must print `MACHINE_PATH_SCAN=PASS`.
- Contribution terms: `CONTRIBUTING.md` and `LEGAL/CONTRIBUTOR_POLICY.md`.

## 5. Gate sweep before you finish

Run, in this order, and paste the real exit codes in your report:

```bash
python3 -B tools/verify_sbd_clause.py
python3 -B tools/refresh_manifest.py
python3 -B tools/verify_repository.py
python3 -B tools/assurance_audit.py
python3 -B tools/airst_validate.py
python3 -B tools/run_methodology_evals.py --self-test
python3 -B -m unittest discover -s tests -v
reuse lint
```

Optional, when the toolchain is present: `ruff check .`, `mypy .`, `actionlint`,
`zizmor --offline .`.

## 6. What "done" means for an agent turn

- One track advanced, or one governance defect fixed — not seven tracks.
- Real gate output, not a claim that gates would pass.
- No `src/`, no fabricated benchmark numbers, no invented citations, no `ACCEPTED`.
- A short report: what changed, exact gate results, what remains `[UNKNOWN]`.
