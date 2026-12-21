import unittest
from memory_revision_033 import MemoryRevisionLedger, MemoryRevisionError, MemoryState
from relationship_time_032 import RelationshipTimeLedger
from test_character_knowledge import make_world


def fixture():
    runtime,knowledge=make_world(); hist=RelationshipTimeLedger(runtime); event=runtime.events[0]
    hist.record_history(history_id="banquet",event_id=event.event_id,actor_ids=("player","npc-host"),label="Host introduced player.")
    obs=knowledge.observe("player",event.event_id,"player-was-introduced","host-introduces-player-to-room")
    ledger=MemoryRevisionLedger(runtime,knowledge,hist)
    return runtime,knowledge,hist,ledger,obs


class MemoryRevision033Tests(unittest.TestCase):
    def test_correction_appends_revision_and_preserves_previous_account(self):
        r,k,h,l,o=fixture(); l.create(revision_id="r1",actor_id="player",history_id="banquet",account="The host ignored me.",confidence=.6)
        l.correct(revision_id="r2",actor_id="player",history_id="banquet",account="The host introduced me.",confidence=.9,evidence_observation_ids=(o.observation_id,),reason="Reviewed original event evidence.")
        self.assertEqual(l.current("player","banquet").state,MemoryState.ACTIVE)
        self.assertEqual(l.revisions["r1"].state,MemoryState.SUPERSEDED)
        self.assertEqual(l.revisions["r1"].account,"The host ignored me.")
        self.assertEqual(len(l.history("player","banquet")),2)

    def test_correction_requires_actor_owned_evidence(self):
        r,k,h,l,o=fixture(); l.create(revision_id="r1",actor_id="player",history_id="banquet",account="Old account.",confidence=.5)
        with self.assertRaisesRegex(MemoryRevisionError,"EVIDENCE_NOT_OWNED"):
            l.correct(revision_id="r2",actor_id="player",history_id="banquet",account="New account.",confidence=.8,evidence_observation_ids=("npc-host:fake",),reason="Correction.")

    def test_evidence_from_different_history_is_rejected(self):
        r,k,h,l,o=fixture(); l.create(revision_id="r1",actor_id="player",history_id="banquet",account="Old account.",confidence=.5)
        # actor-owned evidence may still refer to a different event
        other=r.events[1]
        k.observe("npc-host",other.event_id,"senior-guest-private-dispute","senior-guest-discloses-business-dispute-to-host")
        other_obs=k.view_for("npc-host")[0][-1]
        l.create(revision_id="host-r1",actor_id="npc-host",history_id="banquet",account="Original host memory.",confidence=.6)
        with self.assertRaisesRegex(MemoryRevisionError,"EVIDENCE_HISTORY_MISMATCH"):
            l.correct(revision_id="host-r2",actor_id="npc-host",history_id="banquet",account="New account.",confidence=.8,evidence_observation_ids=(other_obs.observation_id,),reason="Wrong event.")

    def test_forgetting_creates_tombstone_without_deleting_history(self):
        r,k,h,l,o=fixture(); l.create(revision_id="r1",actor_id="player",history_id="banquet",account="Old account.",confidence=.5)
        l.forget(revision_id="r2",actor_id="player",history_id="banquet",reason="Actor no longer retains this memory.")
        self.assertEqual(l.current("player","banquet").state,MemoryState.FORGOTTEN)
        self.assertEqual(l.revisions["r1"].state,MemoryState.SUPERSEDED)
        self.assertEqual(l.revisions["r1"].account,"Old account.")
        self.assertEqual(len(l.history("player","banquet")),2)

    def test_forgotten_memory_cannot_be_corrected_without_new_memory(self):
        r,k,h,l,o=fixture(); l.create(revision_id="r1",actor_id="player",history_id="banquet",account="Old account.",confidence=.5)
        l.forget(revision_id="r2",actor_id="player",history_id="banquet",reason="Forgotten.")
        with self.assertRaisesRegex(MemoryRevisionError,"MEMORY_ALREADY_FORGOTTEN"):
            l.correct(revision_id="r3",actor_id="player",history_id="banquet",account="New account.",confidence=.8,evidence_observation_ids=(o.observation_id,),reason="Correction.")

    def test_nonparticipant_cannot_create_memory(self):
        r,k,h,l,o=fixture()
        with self.assertRaisesRegex(MemoryRevisionError,"ACTOR_NOT_PARTY_TO_HISTORY"):
            l.create(revision_id="r1",actor_id="npc-companion",history_id="banquet",account="Memory.",confidence=.5)

    def test_revision_confidence_range_is_validated(self):
        r,k,h,l,o=fixture()
        with self.assertRaisesRegex(MemoryRevisionError,"CONFIDENCE_OUT_OF_RANGE"):
            l.create(revision_id="r1",actor_id="player",history_id="banquet",account="Memory.",confidence=2)

    def test_memory_revision_does_not_rewrite_world_event(self):
        r,k,h,l,o=fixture(); events=tuple(r.events); version=r.version
        l.create(revision_id="r1",actor_id="player",history_id="banquet",account="Memory.",confidence=.5)
        l.correct(revision_id="r2",actor_id="player",history_id="banquet",account="Corrected.",confidence=.9,evidence_observation_ids=(o.observation_id,),reason="Evidence review.")
        self.assertEqual(tuple(r.events),events); self.assertEqual(r.version,version)


if __name__=="__main__": unittest.main()
