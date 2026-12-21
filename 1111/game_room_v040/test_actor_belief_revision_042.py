import unittest

from banquet_rumor_chain_041 import BanquetRumorChain041, RumorSource041
from actor_belief_revision_042 import (
    ActorBeliefRevisionLedger042, BeliefRevisionError042, NoticeAssessment042,
)
from character_knowledge import RumorNoticeType
from test_character_knowledge import make_world


def setup_case():
    runtime,_=make_world()
    chain=BanquetRumorChain041(runtime,RumorSource041(
        runtime.events[1].event_id,"private-dispute",
        "The senior guest disclosed a business dispute to the host.",
        ("npc-host","npc-senior-guest"),(("npc-host","player"),("npc-senior-guest","player"),("player","npc-companion"))))
    chain.observe_source("npc-host")
    chain.observe_source("npc-senior-guest")
    rumor=chain.start_rumor("npc-host","player","There may be a commercial dispute.","unverified paraphrase")
    notice=chain.correct_rumor("npc-host","player",rumor.rumor_id,
        "The host confirms there is no active dispute.","The source was checked and the paraphrase was inaccurate.")
    ledger=ActorBeliefRevisionLedger042(runtime,chain.ledger)
    return runtime,chain,ledger,rumor,notice


class ActorBeliefRevision042Tests(unittest.TestCase):
    def test_accept_correction_creates_actor_owned_revision(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        revision=ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
            notice_id=notice.notice_id,revision_id="rev-1",
            assessment=NoticeAssessment042.ACCEPT_CORRECTION,
            uncertainty_label="accepted correction from source holder")
        self.assertEqual(revision.belief_statement,notice.corrected_claim)
        self.assertEqual(revision.version_number,1)

    def test_reject_correction_does_not_promote_rumor_to_fact(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        revision=ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
            notice_id=notice.notice_id,revision_id="rev-reject",
            assessment=NoticeAssessment042.REJECT_CORRECTION,
            uncertainty_label="correction disputed")
        self.assertIn("unverified",revision.belief_statement)
        self.assertNotIn("private-dispute",{x.fact_id for x in chain.ledger.view_for("player")[0]})

    def test_suspend_judgment_keeps_uncertainty_explicit(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        revision=ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
            notice_id=notice.notice_id,revision_id="rev-suspend",
            assessment=NoticeAssessment042.SUSPEND_JUDGMENT,
            uncertainty_label="awaiting independent verification")
        self.assertIn("suspends judgment",revision.belief_statement)
        self.assertEqual(revision.uncertainty_label,"awaiting independent verification")

    def test_other_actor_cannot_revise_rumor_not_held(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        with self.assertRaisesRegex(BeliefRevisionError042,"ACTOR_DOES_NOT_HOLD_RUMOR"):
            ledger.revise(actor_id="npc-companion",rumor_id=rumor.rumor_id,
                notice_id=notice.notice_id,revision_id="bad",
                assessment=NoticeAssessment042.ACCEPT_CORRECTION,uncertainty_label="x")

    def test_notice_must_belong_to_recipient(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        child=chain.forward_rumor("player","npc-companion",rumor.rumor_id)
        forwarded=chain.forward_notice("player","npc-companion",notice.notice_id,child.rumor_id)
        with self.assertRaisesRegex(BeliefRevisionError042,"ACTOR_DOES_NOT_HOLD_NOTICE"):
            ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
                notice_id=forwarded.notice_id,revision_id="bad",
                assessment=NoticeAssessment042.ACCEPT_CORRECTION,uncertainty_label="x")

    def test_notice_must_target_same_rumor(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        second=chain.start_rumor("npc-senior-guest","player","Another possible issue.","uncertain")
        with self.assertRaisesRegex(BeliefRevisionError042,"NOTICE_RUMOR_MISMATCH"):
            ledger.revise(actor_id="player",rumor_id=second.rumor_id,
                notice_id=notice.notice_id,revision_id="bad",
                assessment=NoticeAssessment042.ACCEPT_CORRECTION,uncertainty_label="x")

    def test_retraction_cannot_be_accepted_as_correction(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        retract=chain.retract_rumor("npc-host","player",rumor.rumor_id,"Withdraw statement.")
        with self.assertRaisesRegex(BeliefRevisionError042,"ACCEPT_REQUIRES_CORRECTION_NOTICE"):
            ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
                notice_id=retract.notice_id,revision_id="bad",
                assessment=NoticeAssessment042.ACCEPT_CORRECTION,uncertainty_label="x")

    def test_revision_history_is_append_only_and_supersession_checked(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        first=ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
            notice_id=notice.notice_id,revision_id="rev-1",
            assessment=NoticeAssessment042.SUSPEND_JUDGMENT,uncertainty_label="uncertain")
        second=ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
            notice_id=notice.notice_id,revision_id="rev-2",
            assessment=NoticeAssessment042.ACCEPT_CORRECTION,
            uncertainty_label="source correction accepted",supersedes_revision_id=first.revision_id)
        self.assertEqual([x.revision_id for x in ledger.history("player",rumor.rumor_id)],["rev-1","rev-2"])
        with self.assertRaisesRegex(BeliefRevisionError042,"STALE_BELIEF_REVISION"):
            ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
                notice_id=notice.notice_id,revision_id="rev-3",
                assessment=NoticeAssessment042.REJECT_CORRECTION,uncertainty_label="x",
                supersedes_revision_id="rev-1")

    def test_rumor_and_verified_observation_are_not_overwritten(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        original=(rumor.transmitted_claim,rumor.uncertainty_label)
        ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
            notice_id=notice.notice_id,revision_id="rev-1",
            assessment=NoticeAssessment042.ACCEPT_CORRECTION,uncertainty_label="accepted")
        retained=chain.ledger.rumors_for("player")[0]
        self.assertEqual((retained.transmitted_claim,retained.uncertainty_label),original)
        self.assertEqual(chain.ledger.view_for("player")[0],())

    def test_belief_revision_does_not_mutate_runtime(self):
        runtime,chain,ledger,rumor,notice=setup_case()
        before=(runtime.version,tuple(runtime.events),runtime.state_hash)
        ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,
            notice_id=notice.notice_id,revision_id="rev-1",
            assessment=NoticeAssessment042.ACCEPT_CORRECTION,uncertainty_label="accepted")
        self.assertEqual(before,(runtime.version,tuple(runtime.events),runtime.state_hash))


if __name__=="__main__": unittest.main()
