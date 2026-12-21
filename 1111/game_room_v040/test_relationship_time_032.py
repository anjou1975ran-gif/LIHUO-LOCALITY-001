import unittest
from relationship_time_032 import RelationshipTimeLedger, RelationshipTimeError, Status
from test_character_knowledge import make_world


def fixture():
    runtime,knowledge=make_world(); ledger=RelationshipTimeLedger(runtime); event=runtime.events[0]
    ledger.record_history(history_id="banquet",event_id=event.event_id,actor_ids=("player","npc-host"),label="Host introduced player.")
    return runtime,knowledge,ledger,event


class RelationshipTime032Tests(unittest.TestCase):
    def test_same_event_has_actor_specific_memories(self):
        r,k,l,e=fixture()
        l.remember(memory_id="m1",actor_id="player",history_id="banquet",account="Warm welcome.",confidence=.9)
        l.remember(memory_id="m2",actor_id="npc-host",history_id="banquet",account="Routine introduction.",confidence=.8)
        self.assertNotEqual(l.memories_for("player")[0].account,l.memories_for("npc-host")[0].account)
        self.assertEqual(l.histories["banquet"].event_id,e.event_id)

    def test_nonparticipant_cannot_claim_memory(self):
        r,k,l,e=fixture()
        with self.assertRaisesRegex(RelationshipTimeError,"ACTOR_NOT_PARTY_TO_HISTORY"):
            l.remember(memory_id="m",actor_id="npc-companion",history_id="banquet",account="I remember.",confidence=.5)

    def test_offer_requires_counterparty_acceptance(self):
        r,k,l,e=fixture(); l.propose(commitment_id="p",proposer_id="npc-host",counterparty_id="player",scope="intro",terms="meet senior guest")
        self.assertEqual(l.commitment("p").status,Status.OFFERED)
        with self.assertRaisesRegex(RelationshipTimeError,"ONLY_COUNTERPARTY_MAY_ACCEPT"): l.accept("p",actor_id="npc-companion")
        l.accept("p",actor_id="player"); self.assertEqual(l.commitment("p").status,Status.ACTIVE)

    def test_review_age_does_not_auto_expire(self):
        r,k,l,e=fixture(); l.propose(commitment_id="p",proposer_id="npc-host",counterparty_id="player",scope="intro",terms="meet guest",review_after=0)
        l.accept("p",actor_id="player")
        self.assertTrue(l.review_due("p")); self.assertEqual(l.commitment("p").status,Status.ACTIVE)

    def test_rejected_renegotiation_keeps_original_terms(self):
        r,k,l,e=fixture(); l.propose(commitment_id="p",proposer_id="npc-host",counterparty_id="player",scope="intro",terms="one guest"); l.accept("p",actor_id="player")
        l.propose_renegotiation(offer_id="o",original_id="p",proposer_id="npc-host",scope="market",terms="two contacts")
        l.respond_renegotiation("o",actor_id="player",accept=False)
        self.assertEqual(l.commitment("p").status,Status.ACTIVE); self.assertEqual(l.commitment("p").terms,"one guest")

    def test_accepted_renegotiation_preserves_superseded_history(self):
        r,k,l,e=fixture(); l.propose(commitment_id="p",proposer_id="npc-host",counterparty_id="player",scope="intro",terms="one guest"); l.accept("p",actor_id="player")
        l.propose_renegotiation(offer_id="o",original_id="p",proposer_id="player",scope="briefing",terms="public market briefing")
        l.respond_renegotiation("o",actor_id="npc-host",accept=True)
        self.assertEqual(l.commitment("p").status,Status.SUPERSEDED)
        self.assertEqual(l.commitment("p").terms,"one guest")
        self.assertEqual(l.commitment("renegotiated:o").status,Status.ACTIVE)

    def test_old_commitment_without_expiry_never_auto_expires(self):
        r,k,l,e=fixture(); l.propose(commitment_id="p",proposer_id="npc-host",counterparty_id="player",scope="intro",terms="one guest"); l.accept("p",actor_id="player")
        with self.assertRaisesRegex(RelationshipTimeError,"NOT_EXPIRED_BY_EXPLICIT_TERM"): l.expire("p")
        self.assertEqual(l.commitment("p").status,Status.ACTIVE)

    def test_expiry_requires_explicit_term_and_due_version(self):
        r,k,l,e=fixture(); l.propose(commitment_id="p",proposer_id="npc-host",counterparty_id="player",scope="intro",terms="one guest",expires_at=r.version+1); l.accept("p",actor_id="player")
        with self.assertRaisesRegex(RelationshipTimeError,"NOT_EXPIRED_BY_EXPLICIT_TERM"): l.expire("p")
        self.assertEqual(l.commitment("p").status,Status.ACTIVE)

    def test_memory_confidence_range(self):
        r,k,l,e=fixture()
        with self.assertRaisesRegex(RelationshipTimeError,"MEMORY_CONFIDENCE_OUT_OF_RANGE"):
            l.remember(memory_id="m",actor_id="player",history_id="banquet",account="Memory.",confidence=1.2)

    def test_relationship_memory_does_not_change_runtime(self):
        r,k,l,e=fixture(); events=tuple(r.events); version=r.version
        l.remember(memory_id="m",actor_id="player",history_id="banquet",account="Memory.",confidence=.7)
        self.assertEqual(tuple(r.events),events); self.assertEqual(r.version,version)


if __name__=="__main__": unittest.main()
