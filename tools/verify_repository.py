#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import NoReturn

from check_machine_paths import find_violations as find_machine_paths
from verify_sbd_clause import verify as verify_sbd_clause

from airst_validate import run_all as airst_run_all
from assurance_audit import audit as assurance_audit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "OPEN_THIS_FIRST.md",
    "LICENSE",
    "COPYRIGHT.md",
    "LICENSE_HISTORY.md",
    "THIRD_PARTY_NOTICES.md",
    "ATTRIBUTION.md",
    "PACK_METADATA.json",
    "AIRST_METADATA.json",
    "INVARIANTS.json",
    "COMPONENT_REGISTRY.json",
    "HISTORICAL_PATHS.json",
    "DERIVATIVE_CONTRACT.md",
    "MANIFEST_SHA256.txt",
    "SECURITY.md",
    "GOVERNANCE.md",
    "MAINTAINERS.md",
    "ASSURANCE.json",
    "assurance/CONTROL_DOMAINS.md",
    "schemas/airst-metadata.schema.json",
    "schemas/invariants.schema.json",
    "schemas/component-registry.schema.json",
    "schemas/derivative-mutation-manifest.schema.json",
    "schemas/assurance.schema.json",
    "schemas/methodology-evals.schema.json",
    "schemas/methodology-result.schema.json",
    "schemas/qualification-bundle.schema.json",
    "requirements-dev.txt",
    "requirements-lint.txt",
    "pyproject.toml",
    ".gitattributes",
    "NOTICE",
    "REUSE.toml",
    "security/security_profile.yaml",
    "security/SECURITY_BOUNDARIES.md",
    "schemas/security-control-evidence.schema.json",
    "tools/security_evidence_bridge.py",
    "LEGAL/IP_OWNERSHIP_POLICY.md",
    "LEGAL/CONTRIBUTOR_POLICY.md",
    "LEGAL/AI_ASSISTED_AUTHORSHIP_POLICY.md",
    "02_RESEARCH_KNOWLEDGE_TEMPLATE/60_EVIDENCE_LEDGER.md",
    "02_RESEARCH_KNOWLEDGE_TEMPLATE/70_CLAIMS_LEDGER.md",
    "02_RESEARCH_KNOWLEDGE_TEMPLATE/90_CANDIDATE_INTERPRETATIONS.md",
    "02_RESEARCH_KNOWLEDGE_TEMPLATE/100_RECOMMENDATIONS.md",
    "02_RESEARCH_KNOWLEDGE_TEMPLATE/110_ACCEPTED_DECISIONS.md",
    "07_TEMPLATES/10_RESEARCH_PROVENANCE_TEMPLATE.json",
    "07_TEMPLATES/11_CLAIM_EVIDENCE_GRAPH_TEMPLATE.json",
    "07_TEMPLATES/12_SOURCE_RECORD_TEMPLATE.json",
    "07_TEMPLATES/13_DERIVATIVE_MUTATION_MANIFEST_TEMPLATE.json",
    "evals/methodology/CASES.json",
    "evals/methodology/CONTROL_MAP.json",
    "tools/airst_validate.py",
    "tools/schema_validation.py",
    "tools/parent_snapshot.py",
    "tools/run_methodology_evals.py",
    "tools/resolve_derivative.py",
    "tools/instantiate_derivative.py",
    "tools/check_parent_compatibility.py",
    "tools/generate_qualification_bundle.py",
    "tools/generate_handoff.py",
    "HARDENING/AIRST-HARDENING-001-PLAN.md",
    "HARDENING/AIRST-HARDENING-001-ACCEPTANCE.json",
    "HARDENING/PR-9-RECONCILIATION-2026-10-11.md",
    "AGENTS.md",
    "PARTNER_START_HERE.md",
    "00_MEETING_DAEMON_CHARTER/00_SECURE_BY_DESIGN_CONSTITUTION.md",
    "00_MEETING_DAEMON_CHARTER/01_PIPING_AND_WIRE_SCHEME.md",
    "00_MEETING_DAEMON_CHARTER/02_TECHNOLOGY_INSPECTION_MATRIX.md",
    "00_MEETING_DAEMON_CHARTER/COLLABORATOR_TRACK_BOARD.md",
    "schemas/meeting-daemon-wire.schema.json",
    "tools/verify_sbd_clause.py",
    "tools/refresh_manifest.py",
    "tools/check_machine_paths.py",
    "tests/test_machine_path_scan.py",
    ".agents/skills/meeting-daemon-research/SKILL.md",
]


def fail(msg: str) -> NoReturn:
    print(f"FAIL: {msg}")
    raise SystemExit(1)


for rel in REQUIRED:
    if not (ROOT / rel).is_file():
        fail(f"required file missing: {rel}")

manifest = ROOT / "MANIFEST_SHA256.txt"
seen = set()
for lineno, raw in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
    if not raw.strip():
        continue
    match = re.fullmatch(r"([0-9a-f]{64})  (.+)", raw)
    if not match:
        fail(f"invalid manifest line {lineno}")
    expected, rel = match.groups()
    path = ROOT / rel
    if not path.is_file():
        fail(f"manifest file missing: {rel}")
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        fail(f"checksum mismatch: {rel}")
    seen.add(rel)

expected_files = {
    p.relative_to(ROOT).as_posix()
    for p in ROOT.rglob("*")
    if p.is_file()
    and p.name != "MANIFEST_SHA256.txt"
    and ".git" not in p.parts
    and "__pycache__" not in p.parts
    and "dist" not in p.parts
}
if seen != expected_files:
    missing = sorted(expected_files - seen)
    stale = sorted(seen - expected_files)
    if missing:
        print("Manifest missing entries:")
        for rel in missing:
            print(f"  {rel}")
    if stale:
        print("Manifest has stale entries:")
        for rel in stale:
            print(f"  {rel}")
    fail("manifest set does not exactly match repository files")

link_pattern = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
for md in ROOT.rglob("*.md"):
    text = md.read_text(encoding="utf-8", errors="replace")
    for match in link_pattern.finditer(text):
        target = match.group(1).strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        local = target.split("#", 1)[0]
        if local and not (md.parent / local).resolve().exists():
            fail(f"broken local link in {md.relative_to(ROOT)}: {target}")

sbd_failures = verify_sbd_clause()
if sbd_failures:
    for item in sbd_failures:
        print(f"SBD_CLAUSE_FAIL: {item}")
    fail("INV-MD-SBD-000 immutable Secure-By-Design clause verification failed")

machine_path_findings = find_machine_paths()
if machine_path_findings:
    for item in machine_path_findings:
        print(f"MACHINE_PATH_VIOLATION: {item}")
    fail("machine-specific path or private LAN address in a tracked file (SEC-BOUND-0005)")

assurance_failures, manual_controls = assurance_audit()
if assurance_failures:
    for item in assurance_failures:
        print(f"ASSURANCE_FAIL: {item}")
    fail(f"assurance policy failures: {len(assurance_failures)}")

airst_results = airst_run_all()
airst_failures = {cid: findings for cid, findings in airst_results.items() if findings}
if airst_failures:
    for cid, findings in airst_failures.items():
        for item in findings:
            print(f"{cid}_FAIL: {item}")
    fail(f"AIRST validation failures: {len(airst_failures)} controls")

print(
    f"REPOSITORY_VERIFY=PASS files={len(expected_files)} "
    f"manual_controls={len(manual_controls)} airst_controls={len(airst_results)} "
    "sbd_clause=INV-MD-SBD-000 machine_paths=clean"
)
