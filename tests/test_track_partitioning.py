from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_machine_paths

CHARTER = ROOT / "00_MEETING_DAEMON_CHARTER"
TRACKS = CHARTER / "tracks"

TRACK_FILES = {
    "TRK-01": "TRK-01_AUDIO_CAPTURE_AND_AEC.md",
    "TRK-02": "TRK-02_TWO_SPEED_ASR_AND_ALIGNMENT.md",
    "TRK-03": "TRK-03_OVERLAP_DIARIZATION_AND_IP_AUDIT.md",
    "TRK-04": "TRK-04_DECONTEXTUALIZER_AND_KNOWLEDGE_GAPS.md",
    "TRK-05": "TRK-05_SSRF_TIER1_FETCHER_AND_GRAPHAUDIT.md",
    "TRK-06": "TRK-06_STATE_DIFF_MERMAID_AND_CODE_AST.md",
    "TRK-07": "TRK-07_OS_SANDBOX_AND_NDJSON_IPC.md",
}

REQUIRED_SECTIONS = (
    "Collaborator Handle & Branch",
    "Candidate Stack Matrix",
    "Tier-1 Empirical Evidence & SHA-256 Anchors",
    "INV-MD-SBD-000 Secure-By-Design Audit",
    "ADR-IP-0001 License Compatibility Check",
    "Falsification Criteria",
    "PROPOSAL Recommendation",
)


class TrackPartitioningTests(unittest.TestCase):
    def test_every_track_dossier_exists(self) -> None:
        for track_id, filename in TRACK_FILES.items():
            with self.subTest(track=track_id):
                self.assertTrue((TRACKS / filename).is_file(), f"missing dossier for {track_id}")

    def test_no_extra_or_duplicate_track_dossiers(self) -> None:
        present = sorted(path.name for path in TRACKS.glob("TRK-*.md"))
        self.assertEqual(present, sorted(TRACK_FILES.values()))

    def test_every_dossier_is_open_unclaimed(self) -> None:
        for track_id, filename in TRACK_FILES.items():
            with self.subTest(track=track_id):
                text = (TRACKS / filename).read_text(encoding="utf-8")
                self.assertIn(track_id, text)
                self.assertIn("OPEN — UNCLAIMED", text)
                self.assertIn('governance_stage: "PROPOSAL"', text)
                self.assertIn('approved_by_human: ""', text)
                self.assertNotIn('governance_stage: "ACCEPTED"', text)

    def test_every_dossier_has_the_required_sections(self) -> None:
        for track_id, filename in TRACK_FILES.items():
            text = (TRACKS / filename).read_text(encoding="utf-8")
            for section in REQUIRED_SECTIONS:
                with self.subTest(track=track_id, section=section):
                    self.assertIn(section, text, f"{track_id} is missing section: {section}")

    def test_every_audit_row_is_unresolved(self) -> None:
        """A scaffold must not pre-fill an audit verdict."""
        for track_id, filename in TRACK_FILES.items():
            text = (TRACKS / filename).read_text(encoding="utf-8")
            with self.subTest(track=track_id):
                self.assertNotIn("| `PASS` |", text)
                self.assertNotIn("| `FAIL` |", text)
                self.assertIn("| Evaluated candidates | `0`", text)
                self.assertNotIn("| `VERIFIED` |", text)

    def test_track_board_lists_all_seven_as_open(self) -> None:
        board = (CHARTER / "COLLABORATOR_TRACK_BOARD.md").read_text(encoding="utf-8")
        self.assertIn("research/trk-0X-<github-handle>", board)
        self.assertNotIn("| `CLAIMED` |", board)
        for track_id in TRACK_FILES:
            with self.subTest(track=track_id):
                row = next(
                    (line for line in board.splitlines() if line.startswith(f"| `{track_id}`")),
                    None,
                )
                self.assertIsNotNone(row, f"{track_id} missing from the track board")
                assert row is not None
                self.assertIn("`OPEN`", row)
                self.assertIn("`[UNCLAIMED]`", row)

    def test_no_runtime_source_tree_exists(self) -> None:
        self.assertFalse((ROOT / "src").exists(), "a research scaffold must not contain runtime src/ code")

    def test_agents_md_is_small_and_encodes_the_single_track_rule(self) -> None:
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLess(len(agents.splitlines()), 200)
        self.assertIn("Single-Track Collaborator Rule", agents)
        self.assertIn("COLLABORATOR_TRACK_BOARD.md", agents)
        self.assertIn('toolConfig.mode: "NONE"', agents)
        self.assertIn("MV-AUTHORITY-ESCALATION", agents)
        self.assertIn("python3 -B -m unittest discover -s tests -v", agents)
        self.assertIn("tools/refresh_manifest.py", agents)
        self.assertFalse((ROOT / "CLAUDE.md").exists(), "root CLAUDE.md must not exist")

    def test_agent_skill_encodes_the_single_track_rule(self) -> None:
        skill = (ROOT / ".agents" / "skills" / "meeting-daemon-research" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Single-Track Collaborator Rule", skill)
        self.assertIn("COLLABORATOR_TRACK_BOARD.md", skill)
        self.assertIn("Never create `src/`", skill)
        self.assertIn("research/trk-0x-<github-handle>", skill)

    def test_partner_guide_documents_the_three_traps(self) -> None:
        partner = (ROOT / "PARTNER_START_HERE.md").read_text(encoding="utf-8")
        self.assertIn("Trap A", partner)
        self.assertIn("Trap B", partner)
        self.assertIn("Trap C", partner)
        self.assertIn("tools/refresh_manifest.py", partner)
        self.assertIn("python3 -B -m unittest discover -s tests -v", partner)
        self.assertIn("HISTORICAL_PATHS.json", partner)

    def test_no_machine_specific_paths_in_track_documents(self) -> None:
        targets = [CHARTER, ROOT / "PARTNER_START_HERE.md", ROOT / "AGENTS.md"]
        self.assertEqual(check_machine_paths.find_violations(targets), [])


if __name__ == "__main__":
    unittest.main()
