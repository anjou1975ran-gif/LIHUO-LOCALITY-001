import unittest
from test_multi_claim_dialogue_orchestration_050 import MultiClaimDialogueOrchestration050Tests
from proposition_extraction_boundary_049 import ExtractionCandidate049
from actor_perspective_turn_assembly_051 import (
    ActorPerspectiveTurnAssembler051,ActorVoice051,
    DirectedRelationshipContext051,DialogueTurnAssemblyError051,
)


class ActorPerspectiveTurnAssembly051Tests(unittest.TestCase):
    def setup_turn(self):
        case=MultiClaimDialogueOrchestration050Tests()
        runtime,packet,auditor,positions,obs,orch=case.setup_orchestrator()
        utterance="你婉拒敬酒，可能答應介紹朋友。"
        a="你婉拒敬酒"; b="可能答應介紹朋友"
        disposition=orch.process(actor_id="player",counterpart_id="npc-host",
            utterance=utterance,candidates=(
                ExtractionCandidate049("accepted",a,0,len(a),
                    "host_response_to_toast","declined",.95),
                ExtractionCandidate049("held",b,utterance.index(b),utterance.index(b)+len(b),
                    "business_introduction","promised",.99,True,"MODALITY_AMBIGUOUS"),
            ),packet=packet,evidence_positions=positions)
        assembler=ActorPerspectiveTurnAssembler051(runtime)
        relation=DirectedRelationshipContext051("player","npc-host",.8,.75,.7,"rel-rev-player-host")
        return runtime,disposition,assembler,relation,obs

    def test_supported_clause_is_acknowledged_and_held_clause_questioned(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        turn=assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=rel)
        self.assertIn("你婉拒敬酒",turn.text)
        self.assertIn("可能答應介紹朋友",turn.text)
        self.assertEqual(turn.accepted_clause_ids,("accepted",))
        self.assertEqual(turn.held_clause_ids,("held",))

    def test_held_clause_is_not_asserted_as_fact(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        turn=assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=rel)
        self.assertIn("當時具體是怎麼回事",turn.text)
        self.assertIn("「可能答應介紹朋友」",turn.text)
        self.assertNotIn("這部分我有印象：「可能答應介紹朋友」",turn.text)
        self.assertEqual(turn.text.count("可能答應介紹朋友"),1)

    def test_relationship_register_uses_speakers_directed_view(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        familiar=assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=rel)
        distant=DirectedRelationshipContext051("player","npc-host",.1,.2,.3)
        formal=assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=distant)
        self.assertEqual(familiar.relationship_register,"familiar")
        self.assertEqual(formal.relationship_register,"formal_distance")

    def test_voice_profile_changes_surface_register(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        indirect=assembler.assemble(disposition=d,voice=ActorVoice051(directness="indirect"),relationship=rel)
        direct=assembler.assemble(disposition=d,voice=ActorVoice051(directness="direct"),relationship=rel)
        self.assertIn("方便再說明",indirect.text)
        self.assertIn("當時具體是怎麼回事",direct.text)

    def test_respectful_relationship_uses_respectful_register(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        relation=DirectedRelationshipContext051("player","npc-host",.2,.2,.9)
        turn=assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=relation)
        self.assertEqual(turn.relationship_register,"respectful")
        self.assertTrue(turn.text.startswith("我明白。"))

    def test_source_ids_are_kept_in_metadata_not_spoken(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        turn=assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=rel)
        self.assertTrue(turn.accepted_source_ids)
        self.assertNotIn("banquet-toast-guest-memory",turn.text)

    def test_counterpart_private_memory_is_not_disclosed(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        turn=assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=rel)
        self.assertFalse(turn.private_memory_disclosed)
        self.assertNotIn("npc-host-private-memory",turn.text)

    def test_wrong_relationship_direction_is_rejected(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        wrong=DirectedRelationshipContext051("npc-host","player",.9,.9,.9)
        with self.assertRaisesRegex(DialogueTurnAssemblyError051,"RELATIONSHIP_DIRECTION_MISMATCH"):
            assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=wrong)

    def test_accepted_clause_without_source_is_rejected(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        clause=type(d.clauses[0])("bad","fabricated","SUPPORTED_ACCEPTED",(0,3),(),"",None)
        fake=type(d)(d.actor_id,d.counterpart_id,d.original_utterance,(clause,),
            "fabricated",(),d.world_version,False)
        with self.assertRaisesRegex(DialogueTurnAssemblyError051,"ACCEPTED_CLAUSE_WITHOUT_PROVENANCE"):
            assembler.assemble(disposition=fake,voice=ActorVoice051(),relationship=rel)

    def test_invalid_voice_and_relationship_metrics_rejected(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        with self.assertRaisesRegex(DialogueTurnAssemblyError051,"VOICE_FORMALITY_INVALID"):
            assembler.assemble(disposition=d,voice=ActorVoice051(formality="royal"),relationship=rel)
        invalid=DirectedRelationshipContext051("player","npc-host",1.5,.2,.3)
        with self.assertRaisesRegex(DialogueTurnAssemblyError051,"RELATIONSHIP_METRIC_OUT_OF_RANGE"):
            assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=invalid)

    def test_no_claims_returns_honest_fallback(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        empty=type(d)(d.actor_id,d.counterpart_id,d.original_utterance,(),"",(),d.world_version,False)
        turn=assembler.assemble(disposition=empty,voice=ActorVoice051(),relationship=rel)
        self.assertIn("沒有足夠的把握",turn.text)

    def test_runtime_and_memory_remain_unchanged(self):
        runtime,d,assembler,rel,obs=self.setup_turn()
        before=(runtime.version,tuple(runtime.events),runtime.state_hash)
        turn=assembler.assemble(disposition=d,voice=ActorVoice051(),relationship=rel)
        self.assertEqual(before,(runtime.version,tuple(runtime.events),runtime.state_hash))
        self.assertFalse(turn.write_performed)
        self.assertTrue(runtime.verify_ledger()[0])


if __name__=="__main__": unittest.main()
