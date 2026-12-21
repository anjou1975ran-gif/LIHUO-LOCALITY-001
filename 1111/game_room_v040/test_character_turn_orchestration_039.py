import unittest

from banquet_social_projection_034 import ActorBanquetView, DisclosureRisk, SocialOption
from actor_candidate_generation_037 import ActorActionPolicy037
from scene_decision_arbitration_036 import ActorDecisionProfile
from character_turn_orchestration_039 import (
    CharacterTurnError039, run_character_turn039,
)
from social_actions import RecipientResponse
from test_character_knowledge import make_world


def view(actor, facts):
    return ActorBanquetView(
        actor,"banquet-039",tuple(facts),(),(),(),(),(),(),(),
        (SocialOption("GREET",True,"greet"),SocialOption("WAIT_AND_OBSERVE",True,"wait")),
        (),"separate actor view",
    )


def policy(actor, actions, recipients=("npc-host",)):
    return ActorActionPolicy037(actor,tuple(actions),tuple(recipients),.8,.7,.6,.1,f"{actor}-policy")


def profile(actor, weights=(.5,.3,.2), risk=.2):
    return ActorDecisionProfile(actor,*weights,risk,f"{actor}-profile")


class CharacterTurn039Tests(unittest.TestCase):
    def test_end_to_end_pending_proposal_does_not_commit(self):
        runtime,_=make_world(); version=runtime.version
        result=run_character_turn039(runtime,view("player",("invitation","deal-terms")),
            policy("player",("GREET","ASK_FOLLOW_UP")),profile("player"),
            proposal_id="turn-pending")
        self.assertEqual(result.status,"PROPOSAL_PENDING")
        self.assertIsNotNone(result.pending_proposal)
        self.assertIsNone(result.execution)
        self.assertEqual(runtime.version,version)

    def test_end_to_end_recipient_decline_commits_two_facts(self):
        runtime,_=make_world()
        result=run_character_turn039(runtime,view("player",("invitation",)),
            policy("player",("GREET",)),profile("player"),proposal_id="turn-decline",
            recipient_response=RecipientResponse.DECLINE,
            authority_verified=True,preconditions_met=True)
        self.assertEqual(result.status,"COMMITTED")
        self.assertEqual(len(result.execution.committed_event_ids),2)
        self.assertEqual(runtime.events[-1].value["response"],"DECLINE")

    def test_no_authority_holds_end_to_end(self):
        runtime,_=make_world()
        result=run_character_turn039(runtime,view("player",("invitation",)),
            policy("player",("GREET",)),profile("player"),proposal_id="turn-hold",
            recipient_response=RecipientResponse.ACCEPT,
            authority_verified=False,preconditions_met=True)
        self.assertEqual(result.status,"HOLD")
        self.assertEqual(runtime.version,2)
        self.assertEqual(result.execution.committed_event_ids,())

    def test_wait_returns_no_action_without_proposal(self):
        runtime,_=make_world()
        result=run_character_turn039(runtime,view("player",("invitation",)),
            policy("player",("WAIT_AND_OBSERVE",)),profile("player"),
            proposal_id="turn-wait")
        self.assertEqual(result.status,"NO_ACTION_WAITING")
        self.assertIsNone(result.pending_proposal)
        self.assertEqual(runtime.version,2)

    def test_actor_cannot_use_another_profiles_or_policies(self):
        runtime,_=make_world()
        with self.assertRaisesRegex(CharacterTurnError039,"ACTOR_CONTEXT_MISMATCH"):
            run_character_turn039(runtime,view("player",("invitation",)),
                policy("npc-host",("GREET",)),profile("player"),proposal_id="bad-actor")

    def test_candidate_questions_are_scoped_to_actor_facts(self):
        runtime,_=make_world()
        result=run_character_turn039(runtime,view("player",("public-invitation",)),
            policy("player",("ASK_FOLLOW_UP",)),profile("player"),proposal_id="known-only")
        self.assertTrue(all(
            set(next(c.required_fact_ids for c in __import__(
                "actor_candidate_generation_037").ActorCandidateGenerator037().generate(
                    view("player",("public-invitation",)),
                    policy("player",("ASK_FOLLOW_UP",))
                ) if c.candidate_id==cid)).issubset({"public-invitation"})
            for cid in result.candidate_ids
        ))

    def test_unknown_private_fact_does_not_leak_between_actor_views(self):
        runtime,_=make_world()
        guest_view=view("player",("public-invitation","guest-private-deal"))
        companion_view=view("npc-senior-guest",("public-invitation",))
        guest=run_character_turn039(runtime,guest_view,
            policy("player",("ASK_FOLLOW_UP",)),profile("player"),proposal_id="guest")
        companion=run_character_turn039(runtime,companion_view,
            policy("npc-senior-guest",("ASK_FOLLOW_UP",)),profile("npc-senior-guest"),
            proposal_id="companion")
        self.assertTrue(any("guest-private-deal" in x for x in guest.candidate_ids))
        self.assertFalse(any("guest-private-deal" in x for x in companion.candidate_ids))

    def test_recipient_must_exist_in_runtime(self):
        runtime,_=make_world()
        with self.assertRaisesRegex(CharacterTurnError039,"RECIPIENT_NOT_IN_RUNTIME"):
            run_character_turn039(runtime,view("player",("invitation",)),
                policy("player",("GREET",),("ghost",)),profile("player"),proposal_id="ghost")

    def test_wait_rejects_a_fake_recipient_response(self):
        runtime,_=make_world()
        with self.assertRaisesRegex(CharacterTurnError039,"WAIT_HAS_NO_RECIPIENT_RESPONSE"):
            run_character_turn039(runtime,view("player",("invitation",)),
                policy("player",("WAIT_AND_OBSERVE",)),profile("player"),
                proposal_id="wait-response",recipient_response=RecipientResponse.ACCEPT)

    def test_ledger_remains_valid_after_integrated_commit(self):
        runtime,_=make_world()
        run_character_turn039(runtime,view("player",("invitation",)),
            policy("player",("GREET",)),profile("player"),proposal_id="ledger-valid",
            recipient_response=RecipientResponse.COUNTER,
            authority_verified=True,preconditions_met=True)
        self.assertEqual(runtime.verify_ledger(),(True,()))


if __name__=="__main__": unittest.main()
