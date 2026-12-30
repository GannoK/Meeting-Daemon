from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import verify_sbd_clause

CLAUSE_FILE = ROOT / "00_MEETING_DAEMON_CHARTER" / "00_SECURE_BY_DESIGN_CONSTITUTION.md"
VERIFIER = ROOT / "tools" / "verify_sbd_clause.py"
REPOSITORY_GATE = ROOT / "tools" / "verify_repository.py"


class SbdClauseLockTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_verifier(self, path: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(VERIFIER), "--clause-path", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )

    def mutated_copy(self, old: bytes, new: bytes) -> Path:
        raw = CLAUSE_FILE.read_bytes()
        self.assertIn(old, raw, "mutation anchor no longer present in the constitution")
        target = self.root / "constitution.md"
        target.write_bytes(raw.replace(old, new, 1))
        return target

    def test_intact_clause_passes_in_process(self) -> None:
        self.assertEqual(verify_sbd_clause.verify(), [])

    def test_intact_clause_passes_by_cli(self) -> None:
        result = self.run_verifier(CLAUSE_FILE)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("RI-SBD-CLAUSE=PASS", result.stdout)

    def test_pinned_digest_matches_clause_file(self) -> None:
        raw = CLAUSE_FILE.read_bytes()
        self.assertEqual(verify_sbd_clause.clause_digest(raw), verify_sbd_clause.CLAUSE_SHA256)
        self.assertEqual(len(verify_sbd_clause.CLAUSE_SHA256), 64)

    def test_waiver_insertion_fails(self) -> None:
        target = self.mutated_copy(
            b"No exceptions, waivers",
            b"No exceptions, waivers (waived for the MVP schedule) and",
        )
        self.assertNotEqual(verify_sbd_clause.clause_digest(target.read_bytes()), verify_sbd_clause.CLAUSE_SHA256)
        result = self.run_verifier(target)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("RI-SBD-CLAUSE=FAIL", result.stdout)

    def test_single_byte_edit_fails(self) -> None:
        target = self.mutated_copy(b"65536", b"65537")
        result = self.run_verifier(target)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_single_character_edit_fails(self) -> None:
        target = self.mutated_copy(b"orthogonal to Claim Verdict", b"orthogonal to claim verdict")
        result = self.run_verifier(target)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_missing_end_delimiter_fails(self) -> None:
        target = self.mutated_copy(verify_sbd_clause.END_MARKER, b"")
        result = self.run_verifier(target)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("END_IMMUTABLE_SBD_CLAUSE", result.stdout)

    def test_missing_begin_delimiter_fails(self) -> None:
        target = self.mutated_copy(verify_sbd_clause.BEGIN_MARKER, b"")
        result = self.run_verifier(target)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("BEGIN_IMMUTABLE_SBD_CLAUSE", result.stdout)

    def test_duplicate_delimiter_fails(self) -> None:
        raw = CLAUSE_FILE.read_bytes()
        target = self.root / "constitution.md"
        target.write_bytes(raw + b"\n" + verify_sbd_clause.BEGIN_MARKER + b"\n")
        result = self.run_verifier(target)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_missing_file_fails(self) -> None:
        result = self.run_verifier(self.root / "does-not-exist.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_repository_gate_calls_the_clause_verifier(self) -> None:
        text = REPOSITORY_GATE.read_text(encoding="utf-8")
        self.assertIn("from verify_sbd_clause import verify", text)
        self.assertIn("SBD_CLAUSE_FAIL", text)
        self.assertIn("INV-MD-SBD-000", text)

    def test_clause_document_is_single_delimited_span(self) -> None:
        raw = CLAUSE_FILE.read_bytes()
        self.assertEqual(raw.count(verify_sbd_clause.BEGIN_MARKER), 1)
        self.assertEqual(raw.count(verify_sbd_clause.END_MARKER), 1)


if __name__ == "__main__":
    unittest.main()
