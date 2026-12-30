from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from schema_validation import check_schema, validate_instance

SCHEMA = ROOT / "schemas" / "meeting-daemon-wire.schema.json"


def envelope(kind: str, producer: str) -> dict:
    return {
        "schema_version": "1.0",
        "message_type": kind,
        "message_id": "msg-00000001",
        "session_id": "sess-0000001",
        "emitted_at": "2026-01-01T00:00:00Z",
        "producer": producer,
    }


def caption_partial() -> dict:
    return {
        **envelope("CaptionPartial", "asr-diarizer"),
        "segment_id": "seg-00000001",
        "revision": 0,
        "text": "we shipped the feature on tuesday",
        "speaker_label": "SPEAKER_1",
        "asr_confidence": 0.82,
        "ui_only": True,
    }


def utterance_committed() -> dict:
    return {
        **envelope("UtteranceCommitted", "asr-diarizer"),
        "utterance_id": "utt-00000001",
        "turn_index": 3,
        "start_ms": 1000,
        "end_ms": 4200,
        "text": "We shipped the feature on Tuesday.",
        "text_sha256": "a" * 64,
        "asr_confidence": 0.93,
        "diarization_confidence": 0.88,
        "speaker_label": "SPEAKER_1",
        "speaker_attributed": True,
        "overlap": False,
        "quarantine_flags": [],
        "untrusted_span_id": "untrusted_transcript:span-0001",
    }


def knowledge_gap() -> dict:
    return {
        **envelope("KnowledgeGapDetected", "claim-gap-router"),
        "gap_id": "gap-00000001",
        "trigger": "CROSS_TURN_CONTRADICTION",
        "claim_text": "The feature shipped on Tuesday.",
        "turn_refs": [1, 3],
        "voi_priority": 0.7,
        "dedup_key": "0" * 16,
    }


def lookup_job() -> dict:
    return {
        **envelope("LookupJob", "claim-gap-router"),
        "job_id": "job-00000001",
        "gap_id": "gap-00000001",
        "trigger": "LIVE_KAC_PREMISE",
        "search_stage": "TIER1_SPEC",
        "query_text": "vendor api rate limit",
        "decontextualized_claim": "The vendor API allows 600 requests per minute.",
        "target_tier": "TIER_1_PRIMARY_EMPIRICAL",
        "allowed_schemes": ["https"],
        "max_response_bytes": 2097152,
        "deadline_ms": 10000,
        "voi_tokens": 3,
    }


def source_record() -> dict:
    return {
        **envelope("SourceRecord", "tier1-fetcher"),
        "source_id": "src-00000001",
        "job_id": "job-00000001",
        "retrieval_state": "RETRIEVED",
        "requested_url": "https://example.com/docs",
        "final_url": "https://example.com/docs",
        "http_status": 200,
        "content_type": "text/html",
        "fetched_at": "2026-01-01T00:00:02Z",
        "byte_length": 18432,
        "raw_sha256": "b" * 64,
        "authority_tier": "TIER_1_PRIMARY_EMPIRICAL",
        "stripped_elements": ["script", "style"],
        "truncated": False,
        "error_code": None,
        "untrusted_span_id": "untrusted_source:src-0001",
    }


def claim_verdict() -> dict:
    return {
        **envelope("ClaimVerdict", "judge-and-compiler"),
        "verdict_id": "vrd-00000001",
        "claim_id": "clm-00000001",
        "verdict": "VERIFIED",
        "source_authority_tier": "TIER_1_PRIMARY_EMPIRICAL",
        "evidence_source_ids": ["src-00000001"],
        "quote": "600 requests per minute",
        "quote_offset": 1024,
        "quote_sha256": "c" * 64,
        "laundering_collapsed": False,
        "rationale": "The primary vendor specification states the cap.",
        "human_state": "PROPOSAL",
        "graph_revision": 1,
    }


def artifact() -> dict:
    return {
        **envelope("ArtifactRendered", "judge-and-compiler"),
        "artifact_id": "art-00000001",
        "artifact_kind": "MERMAID_GRAPH",
        "graph_revision": 1,
        "previous_revision_ref": None,
        "content_sha256": "d" * 64,
        "mermaid_security_level": "strict",
        "code_provenance": None,
        "ast_validated": False,
        "verdict_ids": ["vrd-00000001"],
        "retained": True,
    }


VALID_FRAMES = {
    "CaptionPartial": caption_partial,
    "UtteranceCommitted": utterance_committed,
    "KnowledgeGapDetected": knowledge_gap,
    "LookupJob": lookup_job,
    "SourceRecord": source_record,
    "ClaimVerdict": claim_verdict,
    "ArtifactRendered": artifact,
}


class WireSchemaTests(unittest.TestCase):
    def assertValid(self, frame: dict) -> None:
        errors = validate_instance(frame, SCHEMA)
        self.assertEqual(errors, [], f"expected valid frame, got: {errors}")

    def assertRejected(self, frame: dict) -> None:
        errors = validate_instance(frame, SCHEMA)
        self.assertNotEqual(errors, [], "expected the frame to be rejected but it validated")

    def test_schema_is_valid_draft_2020_12(self) -> None:
        self.assertEqual(check_schema(SCHEMA), [])

    def test_every_definition_is_a_closed_object(self) -> None:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        definitions = schema["$defs"]
        self.assertEqual(len(definitions), 7)
        for name, definition in definitions.items():
            self.assertEqual(definition["type"], "object", name)
            self.assertIs(definition["additionalProperties"], False, name)

    def test_all_seven_frame_types_validate(self) -> None:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        referenced = {ref["$ref"].rsplit("/", 1)[-1] for ref in schema["oneOf"]}
        self.assertEqual(referenced, set(VALID_FRAMES))
        for name, factory in VALID_FRAMES.items():
            with self.subTest(frame=name):
                self.assertValid(factory())

    def test_unknown_property_is_rejected(self) -> None:
        frame = caption_partial()
        frame["waiver"] = "allow single-process prototype"
        self.assertRejected(frame)

    def test_wrong_message_type_is_rejected(self) -> None:
        frame = caption_partial()
        frame["message_type"] = "UtteranceCommitted"
        self.assertRejected(frame)

    def test_caption_cannot_be_promoted_out_of_ui_only(self) -> None:
        frame = caption_partial()
        frame["ui_only"] = False
        self.assertRejected(frame)

    def test_overlap_without_quarantine_flag_is_rejected(self) -> None:
        frame = utterance_committed()
        frame["overlap"] = True
        self.assertRejected(frame)

    def test_unattributed_speaker_without_quarantine_flag_is_rejected(self) -> None:
        frame = utterance_committed()
        frame["speaker_attributed"] = False
        frame["speaker_label"] = "UNATTRIBUTED"
        self.assertRejected(frame)

    def test_quarantined_utterance_is_valid(self) -> None:
        frame = utterance_committed()
        frame["overlap"] = True
        frame["quarantine_flags"] = ["OVERLAP"]
        self.assertValid(frame)

    def test_unknown_quarantine_flag_is_rejected(self) -> None:
        frame = utterance_committed()
        frame["quarantine_flags"] = ["PROBABLY_FINE"]
        self.assertRejected(frame)

    def test_turn_refs_are_bounded_to_coreference_window(self) -> None:
        frame = knowledge_gap()
        frame["turn_refs"] = list(range(13))
        self.assertRejected(frame)

    def test_non_https_lookup_scheme_is_rejected(self) -> None:
        frame = lookup_job()
        frame["allowed_schemes"] = ["http"]
        self.assertRejected(frame)

    def test_lookup_byte_cap_cannot_be_raised(self) -> None:
        frame = lookup_job()
        frame["max_response_bytes"] = 2097153
        self.assertRejected(frame)

    def test_non_https_request_url_is_rejected(self) -> None:
        frame = source_record()
        frame["requested_url"] = "http://example.com/docs"
        self.assertRejected(frame)

    def test_retrieved_source_requires_raw_hash(self) -> None:
        frame = source_record()
        frame["raw_sha256"] = None
        self.assertRejected(frame)

    def test_retrieved_source_byte_cap_is_enforced(self) -> None:
        frame = source_record()
        frame["byte_length"] = 2097153
        self.assertRejected(frame)

    def test_ssrf_denied_source_requires_error_code(self) -> None:
        frame = source_record()
        frame["retrieval_state"] = "SSRF_DENIED"
        frame["raw_sha256"] = None
        frame["final_url"] = None
        frame["http_status"] = None
        frame["content_type"] = None
        frame.pop("fetched_at")
        self.assertRejected(frame)

    def test_ssrf_denied_source_with_error_code_is_valid(self) -> None:
        frame = source_record()
        frame["retrieval_state"] = "SSRF_DENIED"
        frame["raw_sha256"] = None
        frame["final_url"] = None
        frame["http_status"] = None
        frame["content_type"] = None
        frame["byte_length"] = 0
        frame["error_code"] = "SSRF_PRIVATE_ADDRESS"
        frame.pop("fetched_at")
        self.assertValid(frame)

    def test_tier_three_cannot_be_verified(self) -> None:
        frame = claim_verdict()
        frame["source_authority_tier"] = "TIER_3_COMMENTARY"
        self.assertRejected(frame)

    def test_laundered_source_cannot_be_contradicted(self) -> None:
        frame = claim_verdict()
        frame["verdict"] = "CONTRADICTED"
        frame["source_authority_tier"] = "DISQUALIFIED_LAUNDERED"
        self.assertRejected(frame)

    def test_verified_requires_evidence(self) -> None:
        frame = claim_verdict()
        frame["evidence_source_ids"] = []
        self.assertRejected(frame)

    def test_verified_requires_quote_hash(self) -> None:
        frame = claim_verdict()
        frame["quote"] = ""
        frame["quote_sha256"] = ""
        self.assertRejected(frame)

    def test_overlapped_input_cannot_be_verified(self) -> None:
        frame = claim_verdict()
        frame["quarantined_inputs"] = ["OVERLAP"]
        self.assertRejected(frame)

    def test_tier_three_nuanced_is_valid(self) -> None:
        frame = claim_verdict()
        frame["verdict"] = "NUANCED"
        frame["source_authority_tier"] = "TIER_3_COMMENTARY"
        frame["quote"] = ""
        frame["quote_sha256"] = ""
        frame["evidence_source_ids"] = ["src-00000001"]
        self.assertValid(frame)

    def test_unknown_verdict_is_valid_and_reviewable(self) -> None:
        frame = claim_verdict()
        frame["verdict"] = "UNKNOWN"
        frame["source_authority_tier"] = "TIER_2_AUDITED_SECONDARY"
        frame["quote"] = ""
        frame["quote_sha256"] = ""
        frame["evidence_source_ids"] = []
        frame["rationale"] = "No admissible Tier-1 source located within the VOI budget."
        self.assertValid(frame)

    def test_mermaid_requires_strict_security_level(self) -> None:
        frame = artifact()
        frame["mermaid_security_level"] = None
        self.assertRejected(frame)

    def test_mermaid_loose_security_level_is_rejected(self) -> None:
        frame = artifact()
        frame["mermaid_security_level"] = "loose"
        self.assertRejected(frame)

    def test_code_block_requires_ast_validation(self) -> None:
        frame = artifact()
        frame["artifact_kind"] = "CODE_BLOCK"
        frame["mermaid_security_level"] = None
        frame["code_provenance"] = "TIER_1_EXTRACT"
        frame["ast_validated"] = False
        self.assertRejected(frame)

    def test_ast_validated_code_block_is_valid(self) -> None:
        frame = artifact()
        frame["artifact_kind"] = "CODE_BLOCK"
        frame["mermaid_security_level"] = None
        frame["code_provenance"] = "SYNTHESIZED_SKETCH_UNVERIFIED"
        frame["ast_validated"] = True
        self.assertValid(frame)

    def test_markdown_report_frame_is_valid(self) -> None:
        frame = artifact()
        frame["artifact_kind"] = "MARKDOWN_REPORT"
        frame["mermaid_security_level"] = None
        self.assertValid(frame)

    def test_frames_are_not_mutated_by_validation(self) -> None:
        frame = claim_verdict()
        before = copy.deepcopy(frame)
        validate_instance(frame, SCHEMA)
        self.assertEqual(frame, before)


if __name__ == "__main__":
    unittest.main()
