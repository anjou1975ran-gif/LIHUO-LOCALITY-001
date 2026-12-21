"""Walkthrough 015 tests: asymmetric knowledge and per-character reactions."""
import unittest

from social_reactions import (
    CharacterReactionPlanner, InformationStatus, ReactionError,
)
from test_information_relay import relay_fixture, PUBLIC


def reaction_fixture():
    runtime, knowledge = relay_fixture()
    knowledge.observe("npc-host", runtime.events[0].event_id,
                      "player-was-introduced", PUBLIC)
    rumor = knowledge.relay(
        "npc-host", "npc-companion", "player-was-introduced",
        "The host seems to know the new guest quite well.",
        transformation="paraphrase",
        uncertainty_label="second-hand interpretation; not verified",
    )
    return runtime, knowledge, rumor, CharacterReactionPlanner(knowledge)


class AsymmetricReactionTests(unittest.TestCase):
    def test_direct_witness_can_acknowledge_or_ask_follow_up(self):
        runtime, knowledge, rumor, planner = reaction_fixture()
        plan = planner.plan("npc-host", "player-was-introduced")
        self.assertEqual(plan.information_status, InformationStatus.KNOWN_FACT)
        self.assertIn("ACKNOWLEDGE", plan.candidate_reactions)
        self.assertIn("ASK_FOLLOW_UP", plan.candidate_reactions)
        self.assertEqual(plan.source_rumor_ids, ())

    def test_rumor_recipient_can_only_verify_or_seek_source(self):
        runtime, knowledge, rumor, planner = reaction_fixture()
        plan = planner.plan("npc-companion", "player-was-introduced")
        self.assertEqual(plan.information_status, InformationStatus.RUMOR_ONLY)
        self.assertNotIn("ACKNOWLEDGE", plan.candidate_reactions)
        self.assertIn("VERIFY_DISCREETLY", plan.candidate_reactions)
        self.assertEqual(plan.uncertainty_labels,
                         ("second-hand interpretation; not verified",))

    def test_character_without_access_gets_no_event_specific_reaction(self):
        runtime, knowledge, rumor, planner = reaction_fixture()
        plan = planner.plan("npc-senior-guest", "player-was-introduced")
        self.assertEqual(plan.information_status, InformationStatus.NO_ACCESS)
        self.assertEqual(plan.candidate_reactions, ())
        self.assertEqual(plan.source_observation_ids, ())
        self.assertEqual(plan.source_rumor_ids, ())

    def test_rumor_does_not_become_verified_knowledge(self):
        runtime, knowledge, rumor, planner = reaction_fixture()
        self.assertEqual(knowledge.view_for("npc-companion")[0], ())
        self.assertEqual(knowledge.rumors_for("npc-companion"), (rumor,))
        self.assertEqual(
            planner.plan("npc-companion", "player-was-introduced").information_status,
            InformationStatus.RUMOR_ONLY,
        )

    def test_same_event_has_different_plans_for_different_characters(self):
        runtime, knowledge, rumor, planner = reaction_fixture()
        statuses = {
            actor: planner.plan(actor, "player-was-introduced").information_status
            for actor in ("npc-host", "npc-companion", "npc-senior-guest")
        }
        self.assertEqual(statuses["npc-host"], InformationStatus.KNOWN_FACT)
        self.assertEqual(statuses["npc-companion"], InformationStatus.RUMOR_ONLY)
        self.assertEqual(statuses["npc-senior-guest"], InformationStatus.NO_ACCESS)

    def test_unknown_actor_is_rejected(self):
        runtime, knowledge, rumor, planner = reaction_fixture()
        with self.assertRaisesRegex(ReactionError, "ACTOR_NOT_IN_WORLD"):
            planner.plan("ghost", "player-was-introduced")

    def test_empty_fact_id_is_rejected(self):
        runtime, knowledge, rumor, planner = reaction_fixture()
        with self.assertRaisesRegex(ReactionError, "FACT_ID_REQUIRED"):
            planner.plan("npc-host", " ")

    def test_planning_is_read_only_and_does_not_commit_world_action(self):
        runtime, knowledge, rumor, planner = reaction_fixture()
        events_before = tuple(runtime.events)
        host_before = knowledge.view_for("npc-host")
        companion_before = knowledge.view_for("npc-companion")
        planner.plan("npc-host", "player-was-introduced")
        planner.plan("npc-companion", "player-was-introduced")
        planner.plan("npc-senior-guest", "player-was-introduced")
        self.assertEqual(tuple(runtime.events), events_before)
        self.assertEqual(knowledge.view_for("npc-host"), host_before)
        self.assertEqual(knowledge.view_for("npc-companion"), companion_before)


if __name__ == "__main__":
    unittest.main()
