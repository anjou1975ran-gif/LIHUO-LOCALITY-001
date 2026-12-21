import unittest
from dataclasses import replace

from test_selective_contextual_recall_046 import setup_recall
from selective_contextual_recall_046 import SelectiveContextualRecall046
from memory_grounded_dialogue_047 import (
    MemoryGroundedDialogue047,DialogueGroundingError047,
)


class MemoryGroundedDialogue047Tests(unittest.TestCase):
    def setup_dialogue(self):
        runtime,aftermath,memory,observations=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        dialogue=MemoryGroundedDialogue047(runtime,aftermath,memory,recall)
        return runtime,aftermath,memory,observations,dialogue

    def test_relevant_memory_produces_grounded_reply_seed(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host",
            context_keywords=("business","introduction"))
        self.assertEqual(packet.grounding_mode,"GROUNDED_MEMORY")
        self.assertTrue(packet.claims)
        self.assertIn(packet.claims[-1].source_id,packet.reply_seed)

    def test_every_claim_has_actor_owned_source(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host")
        own_ids={x.observation_id for x in aftermath.observations_for("player")}
        revision_ids={x.revision_id for x in memory.own_history("player","npc-host")}
        self.assertTrue(all(x.source_id in own_ids|revision_ids for x in packet.claims))

    def test_relationship_claim_links_to_owned_basis_observation(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host")
        revisions=[x for x in packet.claims if x.source_kind=="RELATIONSHIP_REVISION"]
        self.assertTrue(revisions)
        self.assertTrue(all(x.basis_observation_id in {o.observation_id for o in obs}
                            for x in revisions))

    def test_no_relevant_memory_uses_honest_fallback(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host",
            context_keywords=("wedding","mountain","unrelated"))
        self.assertEqual(packet.grounding_mode,"NO_RELEVANT_MEMORY")
        self.assertEqual(packet.claims,())
        self.assertEqual(packet.reply_seed,packet.no_memory_fallback)

    def test_low_confidence_memory_is_qualified(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host",
            context_keywords=("relationship","estimate"),min_confidence=.0)
        # Relationship interpretations are deliberately below the 0.75 threshold.
        low=next(x for x in packet.claims if x.confidence<.75)
        self.assertIn(low.uncertainty_label,packet.reply_seed)
        self.assertEqual(packet.grounding_mode,"TENTATIVE_MEMORY")

    def test_counterpart_private_observations_are_not_exposed(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host")
        other_ids={x.observation_id for x in aftermath.observations_for("npc-host")}
        self.assertTrue(all(x.source_id not in other_ids for x in packet.claims))

    def test_forged_cross_actor_recall_item_is_rejected(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        original=dialogue.recall_service.recall
        def forged(**kwargs):
            rows=original(**kwargs)
            return (replace(rows[0],actor_id="npc-host"),)
        dialogue.recall_service.recall=forged
        with self.assertRaisesRegex(DialogueGroundingError047,"RECALLED_ITEM_SCOPE_MISMATCH"):
            dialogue.build_packet(actor_id="player",counterpart_id="npc-host")

    def test_forged_unknown_source_is_rejected(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        original=dialogue.recall_service.recall
        def forged(**kwargs):
            rows=original(**kwargs)
            return (replace(rows[0],source_id="not-a-real-source"),)
        dialogue.recall_service.recall=forged
        with self.assertRaisesRegex(DialogueGroundingError047,"OBSERVATION_SOURCE_NOT_OWNED"):
            dialogue.build_packet(actor_id="player",counterpart_id="npc-host")

    def test_packet_does_not_mutate_runtime_or_memory(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        before=(runtime.version,tuple(runtime.events),runtime.state_hash,
                tuple(memory.own_history("player","npc-host")))
        dialogue.build_packet(actor_id="player",counterpart_id="npc-host",
            context_keywords=("business","introduction"))
        after=(runtime.version,tuple(runtime.events),runtime.state_hash,
               tuple(memory.own_history("player","npc-host")))
        self.assertEqual(before,after)
        self.assertTrue(runtime.verify_ledger()[0])

    def test_grounding_guardrails_are_explicit(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host")
        self.assertGreaterEqual(len(packet.must_not_assert),4)
        self.assertTrue(all("Do not" in rule for rule in packet.must_not_assert))

    def test_unknown_actor_and_self_dialogue_are_rejected(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        with self.assertRaisesRegex(DialogueGroundingError047,"ACTOR_NOT_IN_WORLD"):
            dialogue.build_packet(actor_id="ghost",counterpart_id="npc-host")
        with self.assertRaisesRegex(DialogueGroundingError047,"SELF_DIALOGUE_NOT_ALLOWED"):
            dialogue.build_packet(actor_id="player",counterpart_id="player")

    def test_claims_preserve_time_confidence_and_uncertainty(self):
        runtime,aftermath,memory,obs,dialogue=self.setup_dialogue()
        packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host")
        self.assertEqual(list(packet.claims),
            sorted(packet.claims,key=lambda x:(x.recorded_at_world_version,x.source_id)))
        self.assertTrue(all(0<=x.confidence<=1 and x.uncertainty_label
                            for x in packet.claims))


if __name__=="__main__": unittest.main()
