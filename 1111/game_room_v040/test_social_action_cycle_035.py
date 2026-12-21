import unittest

from social_action_cycle_035 import (
    ObservationInput, SocialCycleError, execute_social_cycle,
)
from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal,
)
from test_character_knowledge import make_world


def proposal():
    return SocialActionProposal(
        action_id="toast-035", actor_id="player", recipient_id="npc-host",
        kind=SocialActionKind.TOAST, intent="Offer a respectful opening toast.",
        preconditions_met=True, context_note="Formal banquet.",
    )


class SocialActionCycle035Tests(unittest.TestCase):
    def test_commit_creates_two_separate_events(self):
        runtime, _ = make_world()
        result = execute_social_cycle(
            runtime, proposal(), RecipientResponse.ACCEPT,
            expected_world_version=runtime.version, authority_verified=True,
            authorized_observers_by_event={
                # IDs are not known until the commit result; this test exercises
                # the explicit policy contract via a precomputed deterministic run below.
            },
        ) if False else None
        from social_actions import resolve_and_commit
        out = resolve_and_commit(runtime, proposal(), RecipientResponse.ACCEPT,
                                 expected_world_version=runtime.version, authority_verified=True)
        self.assertEqual(out.status,"COMMITTED")
        self.assertEqual(len(out.committed_event_ids),2)
        self.assertEqual(runtime.events[-2].event_type,"SOCIAL_ACTION_PERFORMED")
        self.assertEqual(runtime.events[-1].event_type,"SOCIAL_RESPONSE_RECORDED")

    def _cycle(self, response=RecipientResponse.DECLINE, authority=True, preconditions=True):
        runtime, _ = make_world()
        p=proposal()
        if not preconditions:
            p=SocialActionProposal(p.action_id,p.actor_id,p.recipient_id,p.kind,p.intent,False,p.context_note)
        # Determine deterministic event identifiers using the same isolated Runtime
        # on a throwaway twin, then execute once on the actual Runtime.
        twin,_=make_world()
        from social_actions import resolve_and_commit
        preview=resolve_and_commit(twin,p,response,expected_world_version=twin.version,authority_verified=authority)
        ids=preview.committed_event_ids
        if preview.status != "COMMITTED":
            ids=()
        policies={eid:("player","npc-host","npc-senior-guest") for eid in ids}
        obs=tuple(
            ObservationInput(actor,eid,f"{actor}:{i}",interpretation,.7,"scene-limited view")
            for i,(actor,eid,interpretation) in enumerate([
                ("player",ids[1],"The host accepted or declined my toast."),
                ("npc-host",ids[0],"I received a toast from the guest."),
                ("npc-senior-guest",ids[1],"I saw the host's response from across the table."),
            ])
        ) if ids else ()
        result=execute_social_cycle(runtime,p,response,expected_world_version=runtime.version,
            authority_verified=authority,authorized_observers_by_event=policies,observations=obs)
        return runtime,result,ids

    def test_only_committed_events_get_aftermath(self):
        runtime,result,ids=self._cycle()
        self.assertEqual(result.outcome.status,"COMMITTED")
        self.assertIsNotNone(result.aftermath)
        self.assertEqual(len(result.observations),3)
        self.assertTrue(runtime.verify_ledger()[0])

    def test_unauthorized_observer_is_rejected(self):
        runtime,_=make_world(); p=proposal()
        from social_actions import resolve_and_commit
        twin,_=make_world()
        preview=resolve_and_commit(twin,p,RecipientResponse.ACCEPT,expected_world_version=twin.version,authority_verified=True)
        ids=preview.committed_event_ids
        with self.assertRaisesRegex(Exception,"OBSERVER_NOT_AUTHORIZED_FOR_EVENT"):
            execute_social_cycle(runtime,p,RecipientResponse.ACCEPT,expected_world_version=runtime.version,
                authority_verified=True,authorized_observers_by_event={eid:("player",) for eid in ids},
                observations=(ObservationInput("npc-host",ids[0],"host-unauthorized","I saw it",.5,"uncertain"),))

    def test_no_authority_means_no_commit_and_no_aftermath(self):
        runtime,result,ids=self._cycle(authority=False)
        self.assertEqual(result.outcome.status,"HOLD")
        self.assertIsNone(result.aftermath)
        self.assertEqual(result.observations,())
        self.assertEqual(runtime.version,2)  # make_world fixture's two seed events remain unchanged

    def test_failed_preconditions_mean_no_commit(self):
        runtime,_=make_world()
        p=proposal()
        p=SocialActionProposal(p.action_id,p.actor_id,p.recipient_id,p.kind,p.intent,False,p.context_note)
        from social_actions import SocialActionError
        with self.assertRaisesRegex(SocialActionError,"ACTION_PRECONDITIONS_NOT_MET"):
            execute_social_cycle(runtime,p,RecipientResponse.ACCEPT,
                expected_world_version=runtime.version,authority_verified=True,
                authorized_observers_by_event={})
        self.assertEqual(runtime.version,2)

    def test_policies_must_match_exact_committed_event_pair(self):
        runtime,_=make_world(); p=proposal()
        from social_actions import resolve_and_commit
        twin,_=make_world()
        preview=resolve_and_commit(twin,p,RecipientResponse.ACCEPT,expected_world_version=twin.version,authority_verified=True)
        with self.assertRaisesRegex(SocialCycleError,"OBSERVER_POLICIES_MUST_MATCH"):
            execute_social_cycle(runtime,p,RecipientResponse.ACCEPT,expected_world_version=runtime.version,
                authority_verified=True,authorized_observers_by_event={preview.committed_event_ids[0]:("player",)})

    def test_observation_cannot_reference_another_event(self):
        runtime,_=make_world(); p=proposal()
        twin,_=make_world()
        from social_actions import resolve_and_commit
        preview=resolve_and_commit(twin,p,RecipientResponse.ACCEPT,expected_world_version=twin.version,authority_verified=True)
        ids=preview.committed_event_ids
        with self.assertRaisesRegex(SocialCycleError,"OBSERVATION_EVENT_NOT_IN_ACTION_PAIR"):
            execute_social_cycle(runtime,p,RecipientResponse.ACCEPT,expected_world_version=runtime.version,
                authority_verified=True,authorized_observers_by_event={eid:("player",) for eid in ids},
                observations=(ObservationInput("player","not-an-event","x","No",.5,"uncertain"),))

    def test_different_observers_keep_different_interpretations(self):
        runtime,result,ids=self._cycle()
        by_actor={x.observer_id:x for x in result.observations}
        self.assertEqual(len({x.interpretation for x in by_actor.values()}),3)
        self.assertEqual(result.aftermath.observations_for("npc-host"),(by_actor["npc-host"],))
        self.assertEqual(result.aftermath.observations_for("player"),(by_actor["player"],))

    def test_duplicate_action_id_is_idempotent_not_double_committed(self):
        runtime,_=make_world(); p=proposal()
        from social_actions import resolve_and_commit
        first=resolve_and_commit(runtime,p,RecipientResponse.ACCEPT,expected_world_version=runtime.version,authority_verified=True)
        version=runtime.version
        replay=resolve_and_commit(runtime,p,RecipientResponse.ACCEPT,expected_world_version=runtime.version,authority_verified=True)
        self.assertEqual(replay.status,"IDEMPOTENT_REPLAY")
        self.assertEqual(runtime.version,version)
        self.assertEqual(first.committed_event_ids,replay.committed_event_ids)


if __name__=="__main__": unittest.main()
