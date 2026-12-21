"""Walkthrough 009 tests: memory ownership, decay, correction, and forgetting."""
import unittest

from character_knowledge import KnowledgeError
from perception_ledger import PerceptionLedger, PerceptionMode
from character_memory import CharacterMemoryLedger, MemoryError, MemoryKind
from test_information_relay import relay_fixture, PUBLIC


def memory_fixture():
    runtime, knowledge = relay_fixture()
    knowledge.observe("player", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
    perceptions = PerceptionLedger(knowledge)
    perceptions.record_perception(
        "player", "player-partial-view", PerceptionMode.PARTIAL,
        "The host pauses briefly before speaking.",
        source_event_id=runtime.events[0].event_id,
        reliability_label="medium", uncertainty_label="limited viewpoint",
    )
    return runtime, knowledge, perceptions, CharacterMemoryLedger(knowledge, perceptions)


class CharacterMemoryTests(unittest.TestCase):
    def test_memory_decay_reduces_recall_without_deleting_record(self):
        runtime, knowledge, perceptions, memory = memory_fixture()
        entry = memory.encode(
            "player", "m-fact", MemoryKind.FACT, "player-was-introduced",
            "The host introduced the new guest.",
            initial_strength=1.0, decay_per_tick=0.8, recall_threshold=0.2,
        )
        self.assertTrue(memory.recall("player", "m-fact").available)
        memory.advance_time("player", 8)
        recalled = memory.recall("player", "m-fact")
        self.assertFalse(recalled.available)
        self.assertEqual(recalled.status, "DECAYED_BELOW_THRESHOLD")
        self.assertEqual(memory.history_for("player", "m-fact"), (entry,))

    def test_memory_can_only_encode_actor_owned_evidence(self):
        runtime, knowledge, perceptions, memory = memory_fixture()
        with self.assertRaisesRegex(MemoryError, "FACT_NOT_KNOWN_BY_ACTOR"):
            memory.encode("npc-host", "m-cross-fact", MemoryKind.FACT,
                          "player-was-introduced", "Player's introduction")
        with self.assertRaisesRegex(MemoryError, "PERCEPTION_NOT_OWNED_BY_ACTOR"):
            memory.encode("npc-host", "m-cross-perception", MemoryKind.PERCEPTION,
                          "player-partial-view", "Player's partial view")

    def test_rumor_memory_requires_rumor_received_by_actor(self):
        runtime, knowledge, perceptions, memory = memory_fixture()
        with self.assertRaisesRegex(MemoryError, "RUMOR_NOT_RECEIVED_BY_ACTOR"):
            memory.encode("player", "m-rumor", MemoryKind.RUMOR,
                          "rumor-not-received", "A rumor")

    def test_explicit_forgetting_is_audited_not_deleted(self):
        runtime, knowledge, perceptions, memory = memory_fixture()
        entry = memory.encode(
            "player", "m-forget", MemoryKind.FACT, "player-was-introduced",
            "The host introduced the new guest.",
        )
        event = memory.explicitly_forget("player", "m-forget", "character chooses to let it go")
        result = memory.recall("player", "m-forget")
        self.assertEqual(result.status, "EXPLICITLY_FORGOTTEN")
        self.assertFalse(result.available)
        self.assertEqual(memory.history_for("player", "m-forget"), (entry,))
        self.assertEqual(memory.forget_history_for("player"), (event,))

    def test_correction_appends_new_version_and_preserves_old_memory(self):
        runtime, knowledge, perceptions, memory = memory_fixture()
        first = memory.encode(
            "player", "m-v1", MemoryKind.PERCEPTION, "player-partial-view",
            "The host paused because he was testing the guest.",
        )
        second = memory.encode(
            "player", "m-v2", MemoryKind.FACT, "player-was-introduced",
            "The host introduced the guest; the reason for the pause is unknown.",
            supersedes_memory_id="m-v1",
            correction_reason="later context showed the motive was not established",
        )
        history = memory.history_for("player", "m-v1")
        self.assertEqual(history, (first, second))
        self.assertEqual(memory.recall("player", "m-v1").status, "SUPERSEDED")
        self.assertTrue(memory.recall("player", "m-v2").available)

    def test_correction_chain_stays_under_original_root(self):
        runtime, knowledge, perceptions, memory = memory_fixture()
        one = memory.encode("player", "v1", MemoryKind.FACT,
                            "player-was-introduced", "The host introduced the guest.")
        two = memory.encode("player", "v2", MemoryKind.PERCEPTION,
                            "player-partial-view", "The host paused briefly.",
                            supersedes_memory_id="v1", correction_reason="refined context")
        three = memory.encode("player", "v3", MemoryKind.FACT,
                              "player-was-introduced", "The introduction was public.",
                              supersedes_memory_id="v2", correction_reason="verified detail")
        self.assertEqual(memory.history_for("player", "v1"), (one, two, three))
        with self.assertRaisesRegex(MemoryError, "CANNOT_SUPERSEDE_NONCURRENT_MEMORY"):
            memory.encode("player", "v4", MemoryKind.FACT,
                          "player-was-introduced", "stale correction",
                          supersedes_memory_id="v1", correction_reason="stale branch")

    def test_memory_clock_cannot_move_backward(self):
        runtime, knowledge, perceptions, memory = memory_fixture()
        memory.advance_time("player", 10)
        with self.assertRaisesRegex(MemoryError, "MEMORY_TIME_CANNOT_MOVE_BACKWARD"):
            memory.advance_time("player", 9)

    def test_memory_lifecycle_does_not_mutate_world_event_history(self):
        runtime, knowledge, perceptions, memory = memory_fixture()
        events = tuple(runtime.events)
        memory.encode("player", "m1", MemoryKind.FACT,
                      "player-was-introduced", "The host introduced the guest.")
        memory.advance_time("player", 100)
        memory.explicitly_forget("player", "m1", "forgetting test")
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual(runtime.version, 2)


if __name__ == "__main__":
    unittest.main()
