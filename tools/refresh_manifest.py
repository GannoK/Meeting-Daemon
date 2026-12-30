#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
# SPDX-License-Identifier: Apache-2.0
"""Rebuild MANIFEST_SHA256.txt deterministically.

The repository manifest lists every tracked-by-content file except ``.git``,
``__pycache__``, ``dist``, and the manifest itself, sorted by POSIX path, in the exact
``<sha256>  <relpath>`` format that ``tools/verify_repository.py`` expects.

Usage:
    python3 -B tools/refresh_manifest.py           # rewrite MANIFEST_SHA256.txt
    python3 -B tools/refresh_manifest.py --check   # exit 1 if it is stale
"""

from __future__ import annotations

import argparse
import hashlib
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_NAME = "MANIFEST_SHA256.txt"
EXCLUDED_PARTS = {".git", "__pycache__", "dist"}
IGNORED_NAMES = {MANIFEST_NAME}
IGNORED_SUFFIXES = {".pyc", ".pyo"}


def iter_manifest_files() -> list[Path]:
    """Return the repository files that belong in the manifest, sorted by POSIX path."""
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if EXCLUDED_PARTS.intersection(rel.parts):
            continue
        if path.name in IGNORED_NAMES or path.suffix in IGNORED_SUFFIXES:
            continue
        files.append(rel)
    return sorted(files, key=lambda item: item.as_posix())


def build_manifest() -> str:
    """Return the full manifest text (trailing newline included)."""
    lines = []
    for rel in iter_manifest_files():
        digest = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        lines.append(f"{digest}  {rel.as_posix()}")
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rebuild or check MANIFEST_SHA256.txt.")
    parser.add_argument("--check", action="store_true", help="report staleness instead of rewriting")
    args = parser.parse_args(argv)

    manifest = ROOT / MANIFEST_NAME
    expected = build_manifest()
    current = manifest.read_text(encoding="utf-8") if manifest.exists() else ""
    if current == expected:
        print(f"MANIFEST_REFRESH=UNCHANGED files={expected.count(chr(10))}")
        return 0
    if args.check:
        print("MANIFEST_REFRESH=STALE run: python3 -B tools/refresh_manifest.py")
        return 1
    manifest.write_text(expected, encoding="utf-8", newline="\n")
    print(f"MANIFEST_REFRESH=WROTE files={expected.count(chr(10))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
