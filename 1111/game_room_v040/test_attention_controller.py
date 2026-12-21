"""Walkthrough 011 tests: bounded attention and working-memory competition."""
import unittest

from attention_controller import (
    AttentionController, AttentionCue, AttentionError, CueSourceKind,
)
from perception_ledger import PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC


def attention_fixture():
    runtime, knowledge = relay_fixture()
    knowledge.observe("player", runtime.events[0].event_id,
                      "player-was-introduced", PUBLIC)
    perceptions = PerceptionLedger(knowledge)
    perceptions.record_perception(
        "player", "player-noticed-pause", PerceptionMode.PARTIAL,
        "The host pauses briefly.",
        source_event_id=runtime.events[0].event_id,
        reliability_label="medium", uncertainty_label="partial viewpoint",
    )
    return runtime, knowledge, perceptions, AttentionController(knowledge, perceptions)


class AttentionControllerTests(unittest.TestCase):
    def cues(self):
        return (
            AttentionCue("business", "player", CueSourceKind.FACT,
                         "player-was-introduced", "The host introduces a business contact.",
                         1.0, 0.8, 0.7, 0.8, "verified source fact"),
            AttentionCue("social", "player", CueSourceKind.PERCEPTION,
                         "player-noticed-pause", "The host pauses before speaking.",
                         0.7, 0.3, 0.9, 0.6, "partial viewpoint"),
            AttentionCue("noise", "player", CueSourceKind.FACT,
                         "player-was-introduced", "Background noise from another table.",
                         0.1, 0.1, 0.2, 0.0, "low relevance"),
        )

    def test_goal_and_urgency_rank_competing_cues(self):
        runtime, knowledge, perceptions, controller = attention_fixture()
        frame = controller.evaluate("player", "banquet", self.cues(), capacity=2)
        self.assertEqual([item.cue.cue_id for item in frame.selected],
                         ["business", "social"])
        self.assertEqual(frame.selected[0].status, "ATTENDED")

    def test_capacity_defers_unselected_cue_without_claiming_perception(self):
        runtime, knowledge, perceptions, controller = attention_fixture()
        frame = controller.evaluate("player", "banquet", self.cues(), capacity=1)
        self.assertEqual(len(frame.selected), 1)
        self.assertEqual(frame.unattended[0].status, "CAPACITY_DEFERRED")
        self.assertIn("not attended", frame.unattended[0].reason)

    def test_cue_must_be_grounded_in_actor_owned_evidence(self):
        runtime, knowledge, perceptions, controller = attention_fixture()
        cue = AttentionCue(
            "private", "player", CueSourceKind.FACT,
            "senior-guest-private-dispute", "A private business dispute.",
            1.0, 1.0, 1.0, 1.0,
        )
        with self.assertRaisesRegex(AttentionError, "CUE_FACT_NOT_KNOWN_BY_ACTOR"):
            controller.evaluate("player", "banquet", (cue,))

    def test_cross_actor_cue_is_rejected(self):
        runtime, knowledge, perceptions, controller = attention_fixture()
        cue = AttentionCue(
            "host-view", "npc-host", CueSourceKind.FACT,
            "player-was-introduced", "Host's private view.",
            1.0, 1.0, 1.0, 1.0,
        )
        with self.assertRaisesRegex(AttentionError, "CROSS_ACTOR_CUE"):
            controller.evaluate("player", "banquet", (cue,))

    def test_uncertainty_label_survives_attention_selection(self):
        runtime, knowledge, perceptions, controller = attention_fixture()
        frame = controller.evaluate("player", "banquet", self.cues(), capacity=2)
        selected = next(item for item in frame.selected if item.cue.cue_id == "social")
        self.assertEqual(selected.cue.uncertainty_label, "partial viewpoint")

    def test_minimum_threshold_marks_low_priority_cues_unattended(self):
        runtime, knowledge, perceptions, controller = attention_fixture()
        frame = controller.evaluate("player", "banquet", self.cues(),
                                    capacity=3, minimum_score=0.8)
        self.assertTrue(all(item.status == "BELOW_ATTENTION_THRESHOLD"
                            for item in frame.unattended))

    def test_duplicate_cue_ids_are_rejected(self):
        runtime, knowledge, perceptions, controller = attention_fixture()
        cue = self.cues()[0]
        with self.assertRaisesRegex(AttentionError, "DUPLICATE_CUE_ID"):
            controller.evaluate("player", "banquet", (cue, cue))

    def test_attention_evaluation_is_read_only(self):
        runtime, knowledge, perceptions, controller = attention_fixture()
        events = tuple(runtime.events)
        knowledge_before = knowledge.view_for("player")
        perceptions_before = perceptions.perceptions_for("player")
        controller.evaluate("player", "banquet", self.cues(), capacity=2)
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual(knowledge.view_for("player"), knowledge_before)
        self.assertEqual(perceptions.perceptions_for("player"), perceptions_before)


if __name__ == "__main__":
    unittest.main()
