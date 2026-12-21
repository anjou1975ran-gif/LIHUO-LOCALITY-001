import unittest
from test_memory_grounded_dialogue_047 import MemoryGroundedDialogue047Tests
from dialogue_claim_audit_048 import (
    DialogueClaimAuditor048, EvidencePosition048, ProposedDialogueClaim048,
    DialogueClaimAuditError048,
)


class DialogueClaimAuditor048Tests(unittest.TestCase):
    def setup_audit(self):
        case=MemoryGroundedDialogue047Tests()
        runtime,aftermath,memory,obs,dialogue=case.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host")
        auditor=DialogueClaimAuditor048(runtime)
        positions=(
            EvidencePosition048(obs[0].observation_id,"host_response_to_toast","declined","player","npc-host"),
            EvidencePosition048(obs[1].observation_id,"host_response_to_seating","accepted","player","npc-host"),
            EvidencePosition048(obs[2].observation_id,"business_introduction","discussed","player","npc-host"),
        )
        return runtime,packet,auditor,positions,obs

    def test_supported_claim_is_accepted_with_source_ids(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        claim=ProposedDialogueClaim048("c1","你當時婉拒了敬酒。","host_response_to_toast","declined")
        result=auditor.audit(packet=packet,proposed_claims=(claim,),evidence_positions=positions).results[0]
        self.assertEqual(result.status,"SUPPORTED_ACCEPTED")
        self.assertEqual(result.accepted_source_ids,(obs[0].observation_id,))

    def test_unsupported_claim_is_rejected_and_clarification_requested(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        claim=ProposedDialogueClaim048("c2","你答應替我安排婚事。","marriage_arrangement","promised")
        result=auditor.audit(packet=packet,proposed_claims=(claim,),evidence_positions=positions).results[0]
        self.assertEqual(result.status,"UNSUPPORTED_REJECTED")
        self.assertTrue(result.clarification_prompt)

    def test_contradictory_memories_are_preserved_not_ranked(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        conflicting=positions+(
            EvidencePosition048(obs[2].observation_id,"business_introduction","declined","player","npc-host"),
        )
        claim=ProposedDialogueClaim048("c3","你答應介紹朋友。","business_introduction","discussed")
        result=auditor.audit(packet=packet,proposed_claims=(claim,),evidence_positions=conflicting).results[0]
        self.assertEqual(result.status,"CONFLICT_REQUIRES_CLARIFICATION")
        self.assertEqual(len(result.conflicting_positions),2)
        self.assertEqual({x.value for x in result.conflicting_positions},{"discussed","declined"})

    def test_proposed_value_conflicting_with_consistent_memory_is_rejected(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        claim=ProposedDialogueClaim048("c4","你答應替我介紹朋友。","business_introduction","promised")
        result=auditor.audit(packet=packet,proposed_claims=(claim,),evidence_positions=positions).results[0]
        self.assertEqual(result.status,"CONTRADICTED_REJECTED")

    def test_other_actors_evidence_is_rejected(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        bad=positions+(EvidencePosition048(obs[0].observation_id,"x","y","npc-host","player"),)
        with self.assertRaisesRegex(DialogueClaimAuditError048,"EVIDENCE_POSITION_SCOPE_MISMATCH"):
            auditor.audit(packet=packet,proposed_claims=(),evidence_positions=bad)

    def test_source_not_in_packet_is_rejected(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        bad=(EvidencePosition048("foreign-source","x","y","player","npc-host"),)
        with self.assertRaisesRegex(DialogueClaimAuditError048,"EVIDENCE_SOURCE_NOT_IN_PACKET"):
            auditor.audit(packet=packet,proposed_claims=(),evidence_positions=bad)

    def test_duplicate_claim_id_is_rejected(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        c=ProposedDialogueClaim048("same","text","business_introduction","discussed")
        with self.assertRaisesRegex(DialogueClaimAuditError048,"CLAIM_ID_INVALID_OR_DUPLICATE"):
            auditor.audit(packet=packet,proposed_claims=(c,c),evidence_positions=positions)

    def test_accepted_claims_keep_provenance_and_report_is_read_only(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        before=(runtime.version,tuple(runtime.events),runtime.state_hash)
        report=auditor.audit(packet=packet,proposed_claims=(
            ProposedDialogueClaim048("c5","主人談過商業介紹。","business_introduction","discussed"),
        ),evidence_positions=positions)
        after=(runtime.version,tuple(runtime.events),runtime.state_hash)
        self.assertEqual(before,after)
        self.assertTrue(report.read_only)
        self.assertEqual(report.packet_source_ids,tuple(x.source_id for x in packet.claims))
        self.assertTrue(report.results[0].accepted_source_ids)

    def test_conflict_does_not_silently_select_highest_confidence(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        # Evidence positions deliberately contain no confidence-based winner.
        conflict=positions+(
            EvidencePosition048(obs[2].observation_id,"business_introduction","promised","player","npc-host"),
        )
        claim=ProposedDialogueClaim048("c6","主人答應介紹朋友。","business_introduction","promised")
        result=auditor.audit(packet=packet,proposed_claims=(claim,),evidence_positions=conflict).results[0]
        self.assertEqual(result.status,"CONFLICT_REQUIRES_CLARIFICATION")
        self.assertFalse(result.accepted_source_ids)

    def test_unknown_actor_and_invalid_claim_are_rejected(self):
        runtime,packet,auditor,positions,obs=self.setup_audit()
        badpacket=type(packet)(actor_id="ghost",counterpart_id="npc-host",
            context_keywords=(),claims=(),reply_seed="",grounding_mode="NO_RELEVANT_MEMORY",
            must_not_assert=(),no_memory_fallback="",world_version_at_build=runtime.version)
        with self.assertRaisesRegex(DialogueClaimAuditError048,"ACTOR_NOT_IN_WORLD"):
            auditor.audit(packet=badpacket,proposed_claims=(),evidence_positions=())
        bad=ProposedDialogueClaim048("","text","p","v")
        with self.assertRaisesRegex(DialogueClaimAuditError048,"CLAIM_ID_INVALID_OR_DUPLICATE"):
            auditor.audit(packet=packet,proposed_claims=(bad,),evidence_positions=positions)


if __name__=="__main__": unittest.main()
