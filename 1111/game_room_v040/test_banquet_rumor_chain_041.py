import unittest

from banquet_rumor_chain_041 import BanquetRumorChain041, RumorSource041
from character_knowledge import KnowledgeError, RumorNoticeType
from test_character_knowledge import make_world


def setup_chain():
    runtime,_=make_world()
    source=RumorSource041(
        runtime.events[1].event_id,
        "senior-guest-private-dispute",
        "The senior guest disclosed a business dispute to the host.",
        ("npc-host","npc-senior-guest"),
        (("npc-host","player"),("player","npc-companion")),
    )
    chain=BanquetRumorChain041(runtime,source)
    chain.observe_source("npc-host")
    chain.observe_source("npc-senior-guest")
    return runtime,chain


class BanquetRumorChain041Tests(unittest.TestCase):
    def test_rumor_chain_preserves_source_and_uncertainty(self):
        runtime,chain=setup_chain()
        first=chain.start_rumor("npc-host","player",
            "There may be a disagreement over a commercial arrangement.",
            "host's cautious paraphrase; not independently verified")
        second=chain.forward_rumor("player","npc-companion",first.rumor_id)
        self.assertEqual(second.original_source_event_id,first.original_source_event_id)
        self.assertEqual(second.parent_rumor_id,first.rumor_id)
        self.assertEqual(second.hop_count,2)
        self.assertEqual(second.relay_chain,("npc-host","player","npc-companion"))
        self.assertEqual(second.uncertainty_label,first.uncertainty_label)

    def test_forwarded_rumor_never_becomes_verified_observation(self):
        runtime,chain=setup_chain()
        first=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        second=chain.forward_rumor("player","npc-companion",first.rumor_id)
        for actor in ("player","npc-companion"):
            facts={x.fact_id for x in chain.ledger.view_for(actor)[0]}
            self.assertNotIn("senior-guest-private-dispute",facts)
        self.assertEqual(len(chain.ledger.rumors_for("npc-companion")),1)

    def test_only_verified_source_holder_can_issue_correction(self):
        runtime,chain=setup_chain()
        rumor=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        with self.assertRaisesRegex(KnowledgeError,"NOTICE_ISSUER_LACKS_VERIFIED_SOURCE"):
            chain.correct_rumor("npc-companion","player",rumor.rumor_id,
                "There is no dispute.","I heard it second-hand.")

    def test_correction_can_be_forwarded_to_direct_rumor_descendant(self):
        runtime,chain=setup_chain()
        first=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        child=chain.forward_rumor("player","npc-companion",first.rumor_id)
        notice=chain.correct_rumor("npc-host","player",first.rumor_id,
            "The host confirms no active dispute exists.",
            "The original statement was misunderstood.")
        forwarded=chain.forward_notice("player","npc-companion",notice.notice_id,child.rumor_id)
        self.assertEqual(forwarded.parent_notice_id,notice.notice_id)
        self.assertEqual(forwarded.target_rumor_id,child.rumor_id)
        self.assertEqual(forwarded.notice_chain,("npc-host","player","npc-companion"))
        self.assertEqual(forwarded.notice_type,RumorNoticeType.CORRECT)

    def test_correction_does_not_delete_or_rewrite_original_rumor(self):
        runtime,chain=setup_chain()
        rumor=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        original=(rumor.transmitted_claim,rumor.uncertainty_label,rumor.rumor_id)
        chain.correct_rumor("npc-host","player",rumor.rumor_id,
            "No active dispute exists.","Correction after checking the source.")
        retained=chain.ledger.rumors_for("player")[0]
        self.assertEqual((retained.transmitted_claim,retained.uncertainty_label,retained.rumor_id),original)
        self.assertEqual(len(chain.ledger.notices_for("player")),1)

    def test_retraction_is_a_notice_not_a_deletion(self):
        runtime,chain=setup_chain()
        rumor=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        notice=chain.retract_rumor("npc-host","player",rumor.rumor_id,"Withdraw the unverified statement.")
        self.assertEqual(notice.notice_type,RumorNoticeType.RETRACT)
        self.assertIsNone(notice.corrected_claim)
        self.assertEqual(len(chain.ledger.rumors_for("player")),1)

    def test_unauthorized_rumor_forward_is_rejected(self):
        runtime,chain=setup_chain()
        rumor=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        with self.assertRaisesRegex(KnowledgeError,"RUMOR_RELAY_NOT_AUTHORIZED"):
            chain.forward_rumor("player","npc-senior-guest",rumor.rumor_id)

    def test_rumor_cycle_is_rejected(self):
        runtime,chain=setup_chain()
        rumor=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        with self.assertRaisesRegex(KnowledgeError,"RUMOR_RELAY_CYCLE_DETECTED"):
            chain.forward_rumor("player","npc-host",rumor.rumor_id)

    def test_notice_cannot_be_forwarded_to_non_holder_or_unrelated_rumor(self):
        runtime,chain=setup_chain()
        rumor=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        notice=chain.correct_rumor("npc-host","player",rumor.rumor_id,
            "No active dispute exists.","Correction.")
        with self.assertRaisesRegex(KnowledgeError,"RECIPIENT_DOES_NOT_HOLD_TARGET_RUMOR"):
            chain.forward_notice("player","npc-companion",notice.notice_id,"missing-child")

    def test_rumor_activity_does_not_mutate_runtime(self):
        runtime,chain=setup_chain()
        before=(runtime.version,tuple(runtime.events),runtime.state_hash)
        rumor=chain.start_rumor("npc-host","player","Maybe there is a dispute.","uncertain")
        chain.forward_rumor("player","npc-companion",rumor.rumor_id)
        chain.correct_rumor("npc-host","player",rumor.rumor_id,
            "No active dispute exists.","Verified correction.")
        after=(runtime.version,tuple(runtime.events),runtime.state_hash)
        self.assertEqual(before,after)
        self.assertTrue(chain.ledger.world_ledger_unchanged())


if __name__=="__main__": unittest.main()
