import unittest
from test_dialogue_claim_audit_048 import DialogueClaimAuditor048Tests
from proposition_extraction_boundary_049 import (
    PropositionExtractionBoundary049,ExtractionCandidate049,
    PropositionExtractionError049,
)


class PropositionExtractionBoundary049Tests(unittest.TestCase):
    def setup_boundary(self):
        case=DialogueClaimAuditor048Tests()
        runtime,packet,auditor,positions,obs=case.setup_audit()
        boundary=PropositionExtractionBoundary049(runtime,auditor)
        return runtime,packet,auditor,positions,obs,boundary

    def test_clear_candidate_is_ready_for_048_audit(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你當時婉拒了敬酒。"
        item=ExtractionCandidate049("c1",utterance,0,len(utterance),
            "host_response_to_toast","declined",.96)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        self.assertEqual(batch.reviews[0].status,"READY_FOR_EVIDENCE_AUDIT")

    def test_ambiguous_candidate_is_held(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你可能答應了，也可能只是考慮。"
        item=ExtractionCandidate049("c2",utterance,0,len(utterance),
            "business_introduction","promised",.99,True,"MODALITY_AMBIGUOUS")
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        self.assertEqual(batch.reviews[0].status,"HOLD_FOR_CLARIFICATION")
        self.assertEqual(batch.reviews[0].hold_reason,"MODALITY_AMBIGUOUS")

    def test_low_confidence_candidate_is_held(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你答應介紹朋友。"
        item=ExtractionCandidate049("c3",utterance,0,len(utterance),
            "business_introduction","promised",.42)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        self.assertEqual(batch.reviews[0].hold_reason,"EXTRACTION_CONFIDENCE_BELOW_THRESHOLD")

    def test_multiple_claims_are_kept_separate(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你婉拒敬酒，並接受座位安排。"
        first="你婉拒敬酒"
        second="接受座位安排"
        items=(
            ExtractionCandidate049("c4a",first,0,len(first),"host_response_to_toast","declined",.93),
            ExtractionCandidate049("c4b",second,utterance.index(second),utterance.index(second)+len(second),
                "host_response_to_seating","accepted",.91),
        )
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=items)
        self.assertEqual(len(batch.reviews),2)
        self.assertTrue(all(x.status=="READY_FOR_EVIDENCE_AUDIT" for x in batch.reviews))

    def test_forged_source_span_is_held(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你婉拒敬酒。"
        item=ExtractionCandidate049("c5","你答應敬酒。",0,5,
            "host_response_to_toast","accepted",.99)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        self.assertEqual(batch.reviews[0].hold_reason,"SOURCE_SPAN_DOES_NOT_MATCH_UTTERANCE")

    def test_incomplete_candidate_is_held(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="這件事。"
        item=ExtractionCandidate049("c6",utterance,0,len(utterance),"","",.99)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        self.assertEqual(batch.reviews[0].hold_reason,"PROPOSITION_INCOMPLETE")

    def test_ready_candidates_must_pass_048_audit(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你當時婉拒了敬酒。"
        item=ExtractionCandidate049("c7",utterance,0,len(utterance),
            "host_response_to_toast","declined",.95)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        report=boundary.audit_ready(batch=batch,packet=packet,evidence_positions=positions)
        self.assertEqual(report.results[0].status,"SUPPORTED_ACCEPTED")

    def test_unsupported_extracted_candidate_still_rejected_by_048(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你答應安排婚事。"
        item=ExtractionCandidate049("c8",utterance,0,len(utterance),
            "marriage_arrangement","promised",.98)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        report=boundary.audit_ready(batch=batch,packet=packet,evidence_positions=positions)
        self.assertEqual(report.results[0].status,"UNSUPPORTED_REJECTED")

    def test_world_version_change_requires_fresh_review(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你當時婉拒了敬酒。"
        item=ExtractionCandidate049("c9",utterance,0,len(utterance),
            "host_response_to_toast","declined",.95)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        class AdvancedVersionView:
            def __init__(self, wrapped):
                self.wrapped=wrapped
            @property
            def version(self):
                return self.wrapped.version+1
            @property
            def state(self):
                return self.wrapped.state
        boundary.runtime=AdvancedVersionView(runtime)
        with self.assertRaisesRegex(PropositionExtractionError049,"WORLD_VERSION_CHANGED_REQUIRES_REVIEW"):
            boundary.audit_ready(batch=batch,packet=packet,evidence_positions=positions)

    def test_duplicate_candidate_id_rejected(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你當時婉拒了敬酒。"
        item=ExtractionCandidate049("dup",utterance,0,len(utterance),
            "host_response_to_toast","declined",.95)
        with self.assertRaisesRegex(PropositionExtractionError049,"CANDIDATE_ID_INVALID_OR_DUPLICATE"):
            boundary.review(actor_id="player",counterpart_id="npc-host",
                utterance=utterance,candidates=(item,item))

    def test_cross_scope_batch_rejected(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        utterance="你當時婉拒了敬酒。"
        item=ExtractionCandidate049("c10",utterance,0,len(utterance),
            "host_response_to_toast","declined",.95)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        other_packet=type(packet)(actor_id="npc-host",counterpart_id="player",
            context_keywords=(),claims=(),reply_seed="",grounding_mode="NO_RELEVANT_MEMORY",
            must_not_assert=(),no_memory_fallback="",world_version_at_build=runtime.version)
        with self.assertRaisesRegex(PropositionExtractionError049,"BATCH_PACKET_SCOPE_MISMATCH"):
            boundary.audit_ready(batch=batch,packet=other_packet,evidence_positions=())

    def test_extraction_does_not_write_world_or_memory(self):
        runtime,packet,auditor,positions,obs,boundary=self.setup_boundary()
        before=(runtime.version,tuple(runtime.events),runtime.state_hash)
        utterance="你當時婉拒了敬酒。"
        item=ExtractionCandidate049("c11",utterance,0,len(utterance),
            "host_response_to_toast","declined",.95)
        batch=boundary.review(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(item,))
        boundary.audit_ready(batch=batch,packet=packet,evidence_positions=positions)
        self.assertEqual(before,(runtime.version,tuple(runtime.events),runtime.state_hash))
        self.assertFalse(batch.write_performed)


if __name__=="__main__": unittest.main()
