#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
# SPDX-License-Identifier: Apache-2.0
"""Fail when an operator machine path or LAN address leaks into a tracked file.

``SEC-BOUND-0005`` requires every repository file to use repository-relative paths.
This module is the single definition of "machine-specific": the governance documents
point here instead of restating the patterns, so the rule cannot drift and the
documentation cannot trip its own check.

Usage:
    python3 -B tools/check_machine_paths.py            # scan the whole repository
    python3 -B tools/check_machine_paths.py PATH ...   # scan specific files or trees

Exit codes: ``0`` clean, ``1`` at least one violation found.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXCLUDED_PARTS = frozenset({".git", "__pycache__", "dist", "node_modules", ".pytest_cache"})
EXCLUDED_SUFFIXES = frozenset(
    {
        ".pyc",
        ".pyo",
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".ico",
        ".pdf",
        ".zip",
        ".gz",
        ".whl",
        ".woff",
        ".woff2",
    }
)

# Only these two files may contain the forbidden shapes: this scanner, which has to
# spell them out to detect them, and the test that proves the scanner works.
ALLOWLIST = frozenset(
    {
        "tools/check_machine_paths.py",
        "tests/test_machine_path_scan.py",
    }
)

RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"/storage/AI\b"), "operator storage root path"),
    (re.compile(r"/home/[A-Za-z0-9._-]+"), "operator home directory path"),
    (re.compile(r"\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"), "RFC1918 private address"),
    (re.compile(r"\b192\.168\.\d{1,3}\.\d{1,3}\b"), "RFC1918 private address"),
    (re.compile(r"\b172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}\b"), "RFC1918 private address"),
)


def iter_text_files(paths: Iterable[Path] | None = None) -> list[Path]:
    """Return the files to scan: the whole repository when ``paths`` is ``None``."""
    candidates: list[Path] = []
    if paths is None:
        candidates = [path for path in ROOT.rglob("*") if path.is_file()]
    else:
        for entry in paths:
            resolved = entry.resolve()
            if resolved.is_dir():
                candidates.extend(path for path in resolved.rglob("*") if path.is_file())
            elif resolved.is_file():
                candidates.append(resolved)
    selected = []
    for path in candidates:
        if EXCLUDED_PARTS.intersection(path.parts):
            continue
        if path.suffix in EXCLUDED_SUFFIXES:
            continue
        selected.append(path)
    return sorted(selected)


def repo_relative(path: Path) -> str:
    """Return the POSIX path relative to the repository root, or the absolute path."""
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def scan_text(rel: str, text: str) -> list[str]:
    """Return human-readable violations for one already-decoded file."""
    if rel in ALLOWLIST:
        return []
    findings: list[str] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for pattern, description in RULES:
            if pattern.search(line):
                findings.append(f"{rel}:{lineno}: {description}: {line.strip()[:120]}")
    return findings


def find_violations(paths: Iterable[Path] | None = None) -> list[str]:
    """Return every machine-specific path or private address found in the scan set."""
    findings: list[str] = []
    for path in iter_text_files(paths):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        findings.extend(scan_text(repo_relative(path), text))
    return findings


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Detect operator machine paths and private LAN addresses in tracked files."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="files or directories to scan; defaults to the whole repository",
    )
    args = parser.parse_args(argv)

    scanned = iter_text_files(args.paths or None)
    findings = find_violations(args.paths or None)
    if findings:
        for item in findings:
            print(f"MACHINE_PATH_VIOLATION: {item}")
        print(f"MACHINE_PATH_SCAN=FAIL files={len(scanned)} violations={len(findings)}")
        return 1
    print(f"MACHINE_PATH_SCAN=PASS files={len(scanned)} violations=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
