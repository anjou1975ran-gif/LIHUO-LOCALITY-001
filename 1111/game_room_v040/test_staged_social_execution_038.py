import unittest
from dataclasses import replace

from scene_decision_arbitration_036 import ActorDecision
from social_actions import RecipientResponse
from staged_social_execution_038 import (
    StagedActionError, resolve_staged_proposal038, stage_selected_decision038,
)
from test_character_knowledge import make_world


def decision(action="GREET", recipient="npc-host"):
    return ActorDecision(
        actor_id="player",scene_id="banquet-01",selected_candidate_id="greet:npc-host",
        selected_action=action,selected_recipient_id=recipient,assessment_rows=(),
        rationale="Actor chose a polite greeting.",profile_source="player-profile",
        decision_basis_fact_ids=("invitation",),runtime_mutated=False,boundary="proposal only",
    )


def stage(runtime, action="GREET"):
    return stage_selected_decision038(decision(action),proposal_id="proposal-038",
                                      expected_world_version=runtime.version)


class StagedSocialExecution038Tests(unittest.TestCase):
    def test_staging_does_not_mutate_runtime(self):
        runtime,_=make_world(); version=runtime.version
        pending=stage(runtime)
        self.assertEqual(pending.status,"PENDING_RECIPIENT_RESPONSE")
        self.assertEqual(runtime.version,version)
        self.assertEqual(runtime.events[-1].event_type,"SEED_EVENT")

    def test_missing_response_is_rejected(self):
        runtime,_=make_world(); pending=stage(runtime)
        with self.assertRaisesRegex(StagedActionError,"EXPLICIT_RECIPIENT_RESPONSE_REQUIRED"):
            resolve_staged_proposal038(runtime,pending,None,authority_verified=True,preconditions_met=True)
        self.assertEqual(runtime.version,2)

    def test_recipient_decline_is_still_a_committed_response(self):
        runtime,_=make_world(); pending=stage(runtime)
        result=resolve_staged_proposal038(runtime,pending,RecipientResponse.DECLINE,
            authority_verified=True,preconditions_met=True)
        self.assertEqual(result.status,"COMMITTED")
        self.assertEqual(len(result.committed_event_ids),2)
        self.assertEqual(runtime.version,4)
        self.assertEqual(runtime.events[-1].value["response"],"DECLINE")

    def test_no_authority_holds_without_mutation(self):
        runtime,_=make_world(); pending=stage(runtime)
        result=resolve_staged_proposal038(runtime,pending,RecipientResponse.ACCEPT,
            authority_verified=False,preconditions_met=True)
        self.assertEqual(result.status,"HOLD")
        self.assertEqual(runtime.version,2)
        self.assertEqual(result.committed_event_ids,())

    def test_failed_preconditions_hold_without_mutation(self):
        runtime,_=make_world(); pending=stage(runtime)
        result=resolve_staged_proposal038(runtime,pending,RecipientResponse.ACCEPT,
            authority_verified=True,preconditions_met=False)
        self.assertEqual(result.status,"HOLD")
        self.assertEqual(runtime.version,2)

    def test_world_version_change_holds_stale_proposal(self):
        runtime,_=make_world(); pending=stage(runtime)
        from world_runtime import WorldTransaction
        runtime.commit(WorldTransaction("external","external-idem",runtime.world_id,"player",
            runtime.version,({"entity_id":"player","attribute":"note","event_type":"UNRELATED",
                              "value":"changed"},),True,True))
        result=resolve_staged_proposal038(runtime,pending,RecipientResponse.ACCEPT,
            authority_verified=True,preconditions_met=True)
        self.assertEqual(result.status,"HOLD")
        self.assertIn("WORLD_VERSION_CONFLICT",result.reasons)
        self.assertEqual(runtime.version,3)

    def test_wait_is_not_falsely_committed_as_action(self):
        runtime,_=make_world()
        with self.assertRaisesRegex(StagedActionError,"WAIT_IS_NON_ACTION"):
            stage(runtime,"WAIT_AND_OBSERVE")
        self.assertEqual(runtime.version,2)

    def test_invalid_recipient_rejected_at_staging(self):
        runtime,_=make_world()
        with self.assertRaisesRegex(StagedActionError,"VALID_RECIPIENT_REQUIRED"):
            stage_selected_decision038(decision(recipient=None),proposal_id="p",expected_world_version=2)

    def test_action_mapping_is_explicit(self):
        runtime,_=make_world(); pending=stage(runtime,"ASK_FOLLOW_UP")
        result=resolve_staged_proposal038(runtime,pending,RecipientResponse.COUNTER,
            authority_verified=True,preconditions_met=True)
        self.assertEqual(result.status,"COMMITTED")
        self.assertEqual(runtime.events[-2].value["kind"],"ASK_FOLLOW_UP")
        self.assertEqual(runtime.events[-1].value["response"],"COUNTER")

    def test_ledger_valid_after_commit(self):
        runtime,_=make_world(); pending=stage(runtime)
        resolve_staged_proposal038(runtime,pending,RecipientResponse.ACCEPT,
            authority_verified=True,preconditions_met=True)
        self.assertEqual(runtime.verify_ledger(),(True,()))

    def test_mutating_decision_cannot_be_staged(self):
        runtime,_=make_world()
        with self.assertRaisesRegex(StagedActionError,"DECISION_ALREADY_MUTATED_RUNTIME"):
            stage_selected_decision038(replace(decision(),runtime_mutated=True),
                proposal_id="p",expected_world_version=runtime.version)


if __name__=="__main__": unittest.main()
