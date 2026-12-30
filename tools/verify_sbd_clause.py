#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
# SPDX-License-Identifier: Apache-2.0
"""Verify the immutable Secure-By-Design clause INV-MD-SBD-000 byte-for-byte.

The clause body lives between two delimiters in
``00_MEETING_DAEMON_CHARTER/00_SECURE_BY_DESIGN_CONSTITUTION.md``. This gate hashes the
exact UTF-8 byte span between them and compares it with a pinned SHA-256 constant. Any
waiver, reword, whitespace change, missing delimiter, or duplicated delimiter fails.
"""

from __future__ import annotations

import argparse
import hashlib
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CLAUSE_PATH = ROOT / "00_MEETING_DAEMON_CHARTER" / "00_SECURE_BY_DESIGN_CONSTITUTION.md"

BEGIN_MARKER = b"<!-- BEGIN_IMMUTABLE_SBD_CLAUSE:INV-MD-SBD-000 -->"
END_MARKER = b"<!-- END_IMMUTABLE_SBD_CLAUSE:INV-MD-SBD-000 -->"

# Pinned digest of the byte span between BEGIN_MARKER and END_MARKER.
CLAUSE_SHA256 = "020d7c4f4118a72fa28901ee1a06c191fc671a6ed52b1d532cfeed1d928c3d5c"


def clause_bytes(raw: bytes) -> bytes:
    """Return the exact byte span between the clause delimiters."""
    begin_count = raw.count(BEGIN_MARKER)
    if begin_count != 1:
        raise ValueError(f"expected exactly one BEGIN_IMMUTABLE_SBD_CLAUSE marker, found {begin_count}")
    end_count = raw.count(END_MARKER)
    if end_count != 1:
        raise ValueError(f"expected exactly one END_IMMUTABLE_SBD_CLAUSE marker, found {end_count}")
    start = raw.index(BEGIN_MARKER) + len(BEGIN_MARKER)
    end = raw.index(END_MARKER)
    if end <= start:
        raise ValueError("END_IMMUTABLE_SBD_CLAUSE marker precedes BEGIN_IMMUTABLE_SBD_CLAUSE marker")
    return raw[start:end]


def clause_digest(raw: bytes) -> str:
    """Return the SHA-256 hex digest of the clause byte span."""
    return hashlib.sha256(clause_bytes(raw)).hexdigest()


def verify(path: Path | None = None) -> list[str]:
    """Return a list of failure reasons; an empty list means the clause is intact."""
    target = DEFAULT_CLAUSE_PATH if path is None else path
    try:
        raw = target.read_bytes()
    except OSError as exc:
        return [f"cannot read clause file: {exc}"]
    try:
        digest = clause_digest(raw)
    except ValueError as exc:
        return [str(exc)]
    if digest != CLAUSE_SHA256:
        return [
            "INV-MD-SBD-000 byte span does not match the pinned digest "
            f"(pinned={CLAUSE_SHA256} found={digest}); the clause is immutable and "
            "no waiver or revision is permitted"
        ]
    return []


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify the immutable INV-MD-SBD-000 clause digest.")
    parser.add_argument(
        "--clause-path",
        type=Path,
        default=DEFAULT_CLAUSE_PATH,
        help="path to the Secure-By-Design constitution document",
    )
    parser.add_argument(
        "--print-digest",
        action="store_true",
        help="print the observed digest alongside the verdict",
    )
    args = parser.parse_args(argv)

    try:
        raw = args.clause_path.read_bytes()
        span = clause_bytes(raw)
        observed: str | None = hashlib.sha256(span).hexdigest()
        span_len: int | None = len(span)
    except (OSError, ValueError):
        observed = None
        span_len = None

    errors = verify(args.clause_path)
    if errors:
        for error in errors:
            print(f"RI-SBD-CLAUSE=FAIL {error}")
        return 1

    if args.print_digest and observed is not None:
        print(f"RI-SBD-CLAUSE=PASS sha256={observed} bytes={span_len}")
    else:
        print("RI-SBD-CLAUSE=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
