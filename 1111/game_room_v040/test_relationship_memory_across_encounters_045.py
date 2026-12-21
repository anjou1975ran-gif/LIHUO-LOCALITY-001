import unittest

from social_action_aftermath import SocialActionAftermathLedger,ActionObservationPolicy
from social_actions import RecipientResponse,SocialActionKind,SocialActionProposal,resolve_and_commit
from relationship_memory_across_encounters_045 import (
    RelationshipMemoryAcrossEncounters045,RelationshipMemoryError045,
)
from test_character_knowledge import make_world
from relationship_consequence_043 import RelationshipConsequenceError043


def perform_encounter(runtime, aftermath, action_id, response=RecipientResponse.DECLINE):
    proposal=SocialActionProposal(action_id,"player","npc-host",SocialActionKind.TOAST,
        "Offer a respectful toast.",True)
    outcome=resolve_and_commit(runtime,proposal,response,
        expected_world_version=runtime.version,authority_verified=True)
    ids=outcome.committed_event_ids
    guest_obs=aftermath.observe(observer_id="player",event_id=ids[1],
        observation_id=f"{action_id}-guest-observation",
        interpretation=f"Guest sees host response during {action_id}.",
        confidence=.8,uncertainty_label="intent may be ambiguous")
    host_obs=aftermath.observe(observer_id="npc-host",event_id=ids[0],
        observation_id=f"{action_id}-host-observation",
        interpretation=f"Host sees guest toast during {action_id}.",
        confidence=.85,uncertainty_label="first impression is incomplete")
    return guest_obs,host_obs


def setup_two_encounters():
    runtime,_=make_world()
    outcomes=[]
    for action_id,response in (("banquet-one",RecipientResponse.DECLINE),
                               ("banquet-two",RecipientResponse.ACCEPT)):
        proposal=SocialActionProposal(action_id,"player","npc-host",SocialActionKind.TOAST,
            "Offer a respectful toast.",True)
        outcomes.append(resolve_and_commit(runtime,proposal,response,
            expected_world_version=runtime.version,authority_verified=True))
    policies=tuple(ActionObservationPolicy(event_id,("player","npc-host"))
        for outcome in outcomes for event_id in outcome.committed_event_ids)
    aftermath=SocialActionAftermathLedger(runtime,policies)
    encounters=[]
    for action_id,outcome in zip(("banquet-one","banquet-two"),outcomes):
        ids=outcome.committed_event_ids
        guest_obs=aftermath.observe(observer_id="player",event_id=ids[1],
            observation_id=f"{action_id}-guest-observation",
            interpretation=f"Guest sees host response during {action_id}.",
            confidence=.8,uncertainty_label="intent may be ambiguous")
        host_obs=aftermath.observe(observer_id="npc-host",event_id=ids[0],
            observation_id=f"{action_id}-host-observation",
            interpretation=f"Host sees guest toast during {action_id}.",
            confidence=.85,uncertainty_label="first impression is incomplete")
        encounters.append((guest_obs,host_obs))
    return runtime,aftermath,encounters[0],encounters[1]


class RelationshipMemoryAcrossEncounters045Tests(unittest.TestCase):
    def test_second_encounter_carries_forward_first_state(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        one=memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="guest-r1",observation_id=first[0].observation_id,
            trust_delta=-.08,respect_delta=.04,confidence=.8,
            uncertainty_label="first meeting, cautious",
            interpretation="Guest is cautious after first refusal.")
        two=memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="guest-r2",observation_id=second[0].observation_id,
            trust_delta=.12,respect_delta=.02,confidence=.85,
            uncertainty_label="second meeting, improved response",
            interpretation="Guest becomes more trusting after a warmer response.")
        self.assertAlmostEqual(one.trust,.42)
        self.assertAlmostEqual(two.trust,.54)
        self.assertEqual(two.version_number,2)
        self.assertEqual(two.supersedes_revision_id,one.revision_id)

    def test_second_encounter_does_not_reset_unmodified_dimensions(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        one=memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="r1",observation_id=first[0].observation_id,
            familiarity_delta=.1,trust_delta=-.1,respect_delta=.08,
            uncertainty_label="first",interpretation="First view.")
        two=memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="r2",observation_id=second[0].observation_id,
            familiarity_delta=.05,trust_delta=0,respect_delta=0,
            uncertainty_label="second",interpretation="Familiarity grows.")
        self.assertAlmostEqual(two.familiarity,.65)
        self.assertEqual(two.trust,one.trust)
        self.assertEqual(two.respect,one.respect)

    def test_each_actor_keeps_separate_cross_encounter_memory(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        guest=memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="guest-r1",observation_id=first[0].observation_id,
            trust_delta=-.1,uncertainty_label="guest view",interpretation="Guest cautious.")
        host=memory.assess_encounter(actor_id="npc-host",counterpart_id="player",
            revision_id="host-r1",observation_id=first[1].observation_id,
            trust_delta=.15,uncertainty_label="host view",interpretation="Host positive.")
        self.assertEqual(memory.current_state("player","npc-host").trust,.4)
        self.assertEqual(memory.current_state("npc-host","player").trust,.65)
        self.assertNotEqual(guest.trust,host.trust)

    def test_other_actor_cannot_overwrite_private_memory(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        memory.assess_encounter(actor_id="npc-host",counterpart_id="player",
            revision_id="host-r1",observation_id=first[1].observation_id,
            trust_delta=.1,uncertainty_label="private",interpretation="Host view.")
        self.assertEqual(memory.own_history("player","npc-host"),())
        self.assertEqual(len(memory.own_history("npc-host","player")),1)

    def test_actor_cannot_use_counterpart_observation(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        with self.assertRaisesRegex(RelationshipMemoryError045,"BASIS_OBSERVATION_NOT_OWNED"):
            memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
                revision_id="forged",observation_id=first[1].observation_id,
                trust_delta=.2,uncertainty_label="x",interpretation="forged")

    def test_same_encounter_cannot_be_double_counted(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="r1",observation_id=first[0].observation_id,
            trust_delta=.05,uncertainty_label="x",interpretation="first")
        with self.assertRaisesRegex(RelationshipMemoryError045,"ENCOUNTER_ALREADY_ASSESSED"):
            memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
                revision_id="r2",observation_id=first[0].observation_id,
                trust_delta=.05,uncertainty_label="x",interpretation="duplicate")

    def test_distinct_encounter_required_for_next_revision(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="r1",observation_id=first[0].observation_id,
            trust_delta=.05,uncertainty_label="x",interpretation="first")
        with self.assertRaisesRegex(RelationshipMemoryError045,"ENCOUNTER_ALREADY_ASSESSED"):
            memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
                revision_id="r2",observation_id=first[0].observation_id,
                trust_delta=.1,uncertainty_label="x",interpretation="replay")

    def test_relationship_history_is_append_only(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="r1",observation_id=first[0].observation_id,
            trust_delta=-.1,uncertainty_label="x",interpretation="first")
        memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="r2",observation_id=second[0].observation_id,
            trust_delta=.1,uncertainty_label="y",interpretation="second")
        history=memory.own_history("player","npc-host")
        self.assertEqual([x.revision_id for x in history],["r1","r2"])
        self.assertEqual(history[0].trust,.4)

    def test_runtime_world_facts_unchanged_by_memory(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        before=(runtime.version,tuple(runtime.events),runtime.state_hash)
        memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="r1",observation_id=first[0].observation_id,
            trust_delta=.1,uncertainty_label="x",interpretation="first")
        memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id="r2",observation_id=second[0].observation_id,
            trust_delta=.1,uncertainty_label="y",interpretation="second")
        self.assertEqual(before,(runtime.version,tuple(runtime.events),runtime.state_hash))
        self.assertTrue(runtime.verify_ledger()[0])

    def test_unknown_or_out_of_range_memory_is_rejected(self):
        runtime,aftermath,first,second=setup_two_encounters()
        memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
        with self.assertRaisesRegex(RelationshipConsequenceError043,"RELATIONSHIP_SCORE_OUT_OF_RANGE"):
            memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
                revision_id="bad",observation_id=first[0].observation_id,
                trust_delta=.8,uncertainty_label="x",interpretation="out of range")


if __name__=="__main__": unittest.main()
