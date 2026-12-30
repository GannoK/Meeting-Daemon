from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_machine_paths

SCANNER = ROOT / "tools" / "check_machine_paths.py"


class MachinePathScanTests(unittest.TestCase):
    """The scanner is the single definition of machine-specific paths, so it needs proof."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_repository_is_clean(self) -> None:
        self.assertEqual(check_machine_paths.find_violations(), [])

    def test_clean_text_has_no_findings(self) -> None:
        text = "Run `python3 -B tools/verify_repository.py` from the repository root.\n"
        self.assertEqual(check_machine_paths.scan_text("docs/example.md", text), [])

    def test_detects_storage_root_path(self) -> None:
        findings = check_machine_paths.scan_text("docs/example.md", "evidence: /storage/AI/research/run-01.jsonl\n")
        self.assertEqual(len(findings), 1)
        self.assertIn("operator storage root path", findings[0])

    def test_detects_home_directory_path(self) -> None:
        findings = check_machine_paths.scan_text("docs/example.md", "cache lives in /home/operator/.cache/daemon\n")
        self.assertEqual(len(findings), 1)
        self.assertIn("operator home directory path", findings[0])

    def test_detects_private_lan_addresses(self) -> None:
        for address in ("10.1.2.3", "192.168.4.5", "172.16.0.9", "172.31.255.1"):
            with self.subTest(address=address):
                findings = check_machine_paths.scan_text("docs/example.md", f"bind: {address}:8766\n")
                self.assertEqual(len(findings), 1, findings)
                self.assertIn("RFC1918 private address", findings[0])

    def test_public_addresses_and_versions_are_not_flagged(self) -> None:
        text = "released 1.2.3.4 and served from 127.0.0.1:8000 and 8.8.8.8\n"
        self.assertEqual(check_machine_paths.scan_text("docs/example.md", text), [])

    def test_allowlisted_files_may_name_the_patterns(self) -> None:
        text = "the forbidden prefixes are /storage/AI and /home/operator\n"
        for rel in sorted(check_machine_paths.ALLOWLIST):
            with self.subTest(rel=rel):
                self.assertEqual(check_machine_paths.scan_text(rel, text), [])

    def test_allowlist_entries_exist(self) -> None:
        for rel in sorted(check_machine_paths.ALLOWLIST):
            with self.subTest(rel=rel):
                self.assertTrue((ROOT / rel).is_file(), f"stale allowlist entry: {rel}")

    def test_cli_exits_nonzero_on_violation(self) -> None:
        target = self.root / "leak.md"
        target.write_text("path: /storage/AI/Meeting-Daemon\n", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-B", str(SCANNER), str(target)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("MACHINE_PATH_SCAN=FAIL", result.stdout)

    def test_cli_exits_zero_on_clean_tree(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(SCANNER)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("MACHINE_PATH_SCAN=PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
