import unittest
from test_dialogue_claim_audit_048 import DialogueClaimAuditor048Tests
from proposition_extraction_boundary_049 import (
    PropositionExtractionBoundary049,ExtractionCandidate049,
)
from multi_claim_dialogue_orchestration_050 import (
    MultiClaimDialogueOrchestrator050,MultiClaimOrchestrationError050,
)


class MultiClaimDialogueOrchestration050Tests(unittest.TestCase):
    def setup_orchestrator(self):
        case=DialogueClaimAuditor048Tests()
        runtime,packet,auditor,positions,obs=case.setup_audit()
        extraction=PropositionExtractionBoundary049(runtime,auditor)
        orchestrator=MultiClaimDialogueOrchestrator050(runtime,extraction,auditor)
        return runtime,packet,auditor,positions,obs,orchestrator

    def test_supported_clauses_pass_independently(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        utterance="你婉拒敬酒，接受座位安排。"
        a="你婉拒敬酒"; b="接受座位安排"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=utterance,
            candidates=(
                ExtractionCandidate049("a",a,0,len(a),"host_response_to_toast","declined",.95),
                ExtractionCandidate049("b",b,utterance.index(b),utterance.index(b)+len(b),
                    "host_response_to_seating","accepted",.94),
            ),packet=packet,evidence_positions=positions)
        self.assertEqual([x.status for x in result.clauses],
                         ["SUPPORTED_ACCEPTED","SUPPORTED_ACCEPTED"])

    def test_partial_hold_does_not_contaminate_supported_clause(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        utterance="你婉拒敬酒，可能答應介紹朋友。"
        a="你婉拒敬酒"; b="可能答應介紹朋友"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=utterance,
            candidates=(
                ExtractionCandidate049("a",a,0,len(a),"host_response_to_toast","declined",.95),
                ExtractionCandidate049("b",b,utterance.index(b),utterance.index(b)+len(b),
                    "business_introduction","promised",.99,True,"MODALITY_AMBIGUOUS"),
            ),packet=packet,evidence_positions=positions)
        self.assertEqual(result.clauses[0].status,"SUPPORTED_ACCEPTED")
        self.assertEqual(result.clauses[1].status,"HOLD_FOR_CLARIFICATION")
        self.assertIn(a,result.accepted_response)
        self.assertNotIn(b,result.accepted_response)
        self.assertIn(b,result.held_clauses)

    def test_unsupported_high_confidence_clause_is_not_assembled(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        u="你答應安排婚事。"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
            candidates=(ExtractionCandidate049("x",u,0,len(u),"marriage_arrangement","promised",.99),),
            packet=packet,evidence_positions=positions)
        self.assertEqual(result.clauses[0].status,"UNSUPPORTED_REJECTED")
        self.assertNotIn(u,result.accepted_response)

    def test_conflicting_evidence_remains_conflict(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        conflict=positions+(
            type(positions[2])(obs[2].observation_id,"business_introduction","declined","player","npc-host"),
        )
        u="你談過商業介紹。"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
            candidates=(ExtractionCandidate049("x",u,0,len(u),"business_introduction","discussed",.95),),
            packet=packet,evidence_positions=conflict)
        self.assertEqual(result.clauses[0].status,"CONFLICT_REQUIRES_CLARIFICATION")

    def test_original_utterance_and_clause_spans_preserved(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        u="你婉拒敬酒，接受座位安排。"; a="你婉拒敬酒"; b="接受座位安排"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
            candidates=(
                ExtractionCandidate049("a",a,0,len(a),"host_response_to_toast","declined",.95),
                ExtractionCandidate049("b",b,u.index(b),u.index(b)+len(b),"host_response_to_seating","accepted",.95),
            ),packet=packet,evidence_positions=positions)
        self.assertEqual(result.original_utterance,u)
        self.assertEqual(result.clauses[1].source_span,(u.index(b),u.index(b)+len(b)))

    def test_accepted_clauses_keep_provenance(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        u="你婉拒敬酒。"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
            candidates=(ExtractionCandidate049("a",u,0,len(u),"host_response_to_toast","declined",.95),),
            packet=packet,evidence_positions=positions)
        self.assertEqual(result.clauses[0].accepted_source_ids,(obs[0].observation_id,))

    def test_all_held_produces_no_assertive_clause(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        u="你可能答應安排婚事。"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
            candidates=(ExtractionCandidate049("a",u,0,len(u),"marriage_arrangement","promised",.99,True),),
            packet=packet,evidence_positions=positions)
        self.assertFalse(result.accepted_response.startswith(u))
        self.assertTrue(result.held_clauses)

    def test_duplicate_candidate_ids_are_rejected(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        u="你婉拒敬酒。"; item=ExtractionCandidate049("dup",u,0,len(u),"host_response_to_toast","declined",.95)
        with self.assertRaises(ValueError):
            orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
                candidates=(item,item),packet=packet,evidence_positions=positions)

    def test_cross_scope_packet_is_rejected(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        wrong=type(packet)(actor_id="npc-host",counterpart_id="player",context_keywords=(),
            claims=(),reply_seed="",grounding_mode="NO_RELEVANT_MEMORY",must_not_assert=(),
            no_memory_fallback="",world_version_at_build=runtime.version)
        with self.assertRaisesRegex(MultiClaimOrchestrationError050,"PACKET_SCOPE_MISMATCH"):
            orch.process(actor_id="player",counterpart_id="npc-host",utterance="x",
                candidates=(),packet=wrong,evidence_positions=())

    def test_no_runtime_or_memory_mutation(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        before=(runtime.version,tuple(runtime.events),runtime.state_hash)
        u="你婉拒敬酒。"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
            candidates=(ExtractionCandidate049("a",u,0,len(u),"host_response_to_toast","declined",.95),),
            packet=packet,evidence_positions=positions)
        self.assertEqual(before,(runtime.version,tuple(runtime.events),runtime.state_hash))
        self.assertFalse(result.write_performed)
        self.assertTrue(runtime.verify_ledger()[0])

    def test_empty_candidates_preserve_original_and_honest_fallback(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        u="我想起上次的事情。"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
            candidates=(),packet=packet,evidence_positions=positions)
        self.assertEqual(result.original_utterance,u)
        self.assertEqual(result.clauses,())
        self.assertTrue(result.accepted_response.startswith("目前沒有足夠證據"))

    def test_held_and_rejected_are_distinguished(self):
        runtime,packet,auditor,positions,obs,orch=self.setup_orchestrator()
        u="你答應安排婚事。"
        result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
            candidates=(ExtractionCandidate049("a",u,0,len(u),"marriage_arrangement","promised",.95),),
            packet=packet,evidence_positions=positions)
        self.assertEqual(result.clauses[0].status,"UNSUPPORTED_REJECTED")
        self.assertNotEqual(result.clauses[0].status,"HOLD_FOR_CLARIFICATION")


if __name__=="__main__": unittest.main()
