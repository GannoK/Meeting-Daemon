<!--
SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
SPDX-License-Identifier: LicenseRef-GTS-Docs-NonCompeting
-->

# Partner Start Here

You are looking at the **research baseline** for the Meeting-Daemon: the governance locks,
the wire contract, and seven empty research tracks that partners fill in. Reading time is
about ten minutes. The first pull request is about twenty.

## 1. What this repository is, and is not

**Is:** a research harness used by partners and by Hermes to evaluate, verify, and
red-team the design of a future production Meeting-Daemon. It holds an immutable
Secure-By-Design clause, a normative piping and wire specification, a closed JSON Schema
for the seven wire frame types, and seven track dossiers.

**Is not:** the product. There is no `src/`, no daemon, no model, no vendor selection, no
benchmark conclusion. Any file that claims a winner today is wrong by construction.

The one thing you cannot change is the clause. Everything else is a tracked argument.

## 2. The shape you are auditing

Six processes, five unidirectional pipes, one process with network egress:

```text
audio-tap --> pcm.pipe --> asr-diarizer --> utterances.ndjson --> claim-gap-router
                                                                          |
                                                                    gaps.ndjson
                                                                          |
                                                                          v
ui-sidecar <-- verdicts.ndjson <-- judge-and-compiler <-- sources.ndjson <-- tier1-fetcher
```

- Only `tier1-fetcher` may touch the network, and only over HTTPS, with a byte cap, a
  deadline, SSRF denial, and no LLM in the loop.
- Every other process runs with zero network and no tool access.
- Pipes are `0600`, one writer, one reader, 65 536-byte maximum line.
- Pipes carry seven closed frame types: `CaptionPartial`, `UtteranceCommitted`,
  `KnowledgeGapDetected`, `LookupJob`, `SourceRecord`, `ClaimVerdict`, `ArtifactRendered`.
- The UI sidecar binds `127.0.0.1` only and cannot write back into the pipeline.

Read the full specification in `00_MEETING_DAEMON_CHARTER/01_PIPING_AND_WIRE_SCHEME.md`.

## 3. Claim exactly one track

| Track | Subsystem | Dossier |
|---|---|---|
| `TRK-01` | Audio capture & AEC | `00_MEETING_DAEMON_CHARTER/tracks/TRK-01_AUDIO_CAPTURE_AND_AEC.md` |
| `TRK-02` | Two-speed ASR & forced alignment | `00_MEETING_DAEMON_CHARTER/tracks/TRK-02_TWO_SPEED_ASR_AND_ALIGNMENT.md` |
| `TRK-03` | Overlap diarization & model-license audit | `00_MEETING_DAEMON_CHARTER/tracks/TRK-03_OVERLAP_DIARIZATION_AND_IP_AUDIT.md` |
| `TRK-04` | De-contextualizer & knowledge gaps | `00_MEETING_DAEMON_CHARTER/tracks/TRK-04_DECONTEXTUALIZER_AND_KNOWLEDGE_GAPS.md` |
| `TRK-05` | SSRF-safe Tier-1 fetcher & GraphAudit | `00_MEETING_DAEMON_CHARTER/tracks/TRK-05_SSRF_TIER1_FETCHER_AND_GRAPHAUDIT.md` |
| `TRK-06` | State diff, Mermaid & code AST | `00_MEETING_DAEMON_CHARTER/tracks/TRK-06_STATE_DIFF_MERMAID_AND_CODE_AST.md` |
| `TRK-07` | OS sandbox & NDJSON IPC | `00_MEETING_DAEMON_CHARTER/tracks/TRK-07_OS_SANDBOX_AND_NDJSON_IPC.md` |

All seven start `OPEN` on the [collaborator track board](00_MEETING_DAEMON_CHARTER/COLLABORATOR_TRACK_BOARD.md).

Claim procedure:

1. Pick one track. Not two.
2. Create `research/trk-0X-<your-github-handle>` from the baseline branch.
3. In one small commit, fill `## 1. Collaborator Handle & Branch` in your dossier and the
   matching row of the track board.
4. Do all research writing inside your dossier.
5. Open the pull request. Keep `governance_stage: "PROPOSAL"` and
   `approved_by_human: ""` — a collaborator cannot accept a decision.

## 4. The three traps that fail first-time PRs

### Trap A — a stale manifest

`MANIFEST_SHA256.txt` lists every file byte-exactly. Every edit invalidates it.

```bash
python3 -B tools/refresh_manifest.py
python3 -B tools/verify_repository.py
```

Use the helper. Never hand-edit the manifest, and never commit a partial manifest.

### Trap B — bare `pytest` cache pollution

Bare `pytest` creates `.pytest_cache/`, which is not excluded from the manifest set, so the
next repository verification fails on file count. Run the suite the supported way:

```bash
python3 -B -m unittest discover -s tests -v
```

### Trap C — identity, historical, and contribution locks

- `HISTORICAL_PATHS.json` is a frozen list (`RI-HISTORICAL-NO-TOUCH`). Do not rename, move,
  or edit those files.
- `AIRST_METADATA.json`, `PACK_METADATA.json`, and `CITATION.cff` must stay synchronized on
  version and license (`RI-IDENTITY`). Change one, change all three.
- License hygiene is mechanical: every new file needs a header or a `REUSE.toml`
  annotation, and `reuse lint` must report zero missing files.
- No machine-specific paths (`SEC-BOUND-0005`). Check with
  `python3 -B tools/check_machine_paths.py`; it must print `MACHINE_PATH_SCAN=PASS`.
- Contribution terms live in `CONTRIBUTING.md` and `LEGAL/CONTRIBUTOR_POLICY.md`.

## 5. Evidence standard

- A candidate row in your Candidate Stack Matrix needs a **measured** value, on **named**
  hardware, with the **harness** named. Vendor datasheets are orientation, not evidence.
- Every retained claim gets a Tier-1 evidence row with a raw-byte SHA-256 anchor and a byte
  offset or section reference.
- `TIER_1_PRIMARY_EMPIRICAL` and `TIER_2_AUDITED_SECONDARY` may support a conclusion.
  `TIER_3_COMMENTARY` may only orient a search.
- `DISQUALIFIED_LAUNDERED` is absorbing: a source that only cites another source takes the
  tier of its origin. GraphAudit enforces this.
- Unmeasured means `[UNKNOWN]`. There is no penalty for `[UNKNOWN]`; there is a
  disqualification for a fabricated number.

## 6. Security rules your PR is checked against

1. `INV-MD-SBD-000` is immutable and hash-locked. `python3 -B tools/verify_sbd_clause.py`
   must exit `0`. A PR that edits the clause body, adds a waiver, or duplicates a delimiter
   fails CI and is closed.
2. No candidate may be recommended if it requires collapsing process separation, enabling
   tools over untrusted data, non-HTTPS egress, default raw-audio persistence, or
   unvalidated Mermaid / unparsed code.
3. Retrieval is HTTPS only, `<= 2 MB`, deadline-bounded, SSRF-denied, and never performed
   by a model.
4. Overlapped or unattributed speech, and any Tier-3 or laundered source, cannot yield
   `[VERIFIED]` or `[CONTRADICTED]`. This is a schema constraint, not a style rule.
5. Only `127.0.0.1` binds. Never `0.0.0.0`, never `[::]`.

## 7. Run the gates locally before you push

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

All eight must pass. If one fails, fix the cause; do not edit the gate.

## 8. Using Hermes on this repository

Hermes is bound by `AGENTS.md`. Two behaviours matter to you:

- If you say "start the research" without naming a single `TRK-0X`, Hermes will show the
  `OPEN` tracks and stop, with zero tool calls, until you pick exactly one.
- Once you name a track, Hermes will edit only that dossier, on a branch named
  `research/trk-0x-<handle>`, and will refuse to mark anything `ACCEPTED`.

## 9. Review: what gets a PR merged

- One track, one dossier, one board row.
- Candidate matrix populated with measured values or explicit `[UNKNOWN]` plus blocker.
- Tier-1 evidence with SHA-256 anchors and byte offsets.
- Clause-by-clause `INV-MD-SBD-000` audit and a code **and** weights license audit.
- Falsification criteria that predate the recommendation.
- `PROPOSAL` recommendation, `approved_by_human: ""`.
- All gates green, manifest fresh, no machine-specific paths.

Maintainers consolidate accepted findings into `02_RESEARCH_KNOWLEDGE_TEMPLATE/` during
merge review. That consolidation is the only place a decision becomes `ACCEPTED`.
